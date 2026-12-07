"""Offline tests for token counts in eval results (RM-PB-018 prerequisite).

A stub `claude` replays recorded stream-json fixtures (tests/fixtures/claude_stream), one owner turn per
result event. The fixtures follow the result-event shape Claude Code documents today (Agent SDK "Track cost
and usage" and the SDKResultMessage, ModelUsage and Usage types, read 7 December 2026). No model is called."""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import adapters  # noqa: E402
import aggregate  # noqa: E402
import run as runner  # noqa: E402
import strip_results  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "claude_stream"

# Replays the fixture: the init event at once, then for each owner message the events up to the next result.
REPLAY = """#!/usr/bin/env python3
import sys
events = open(sys.argv[1]).read().splitlines()
i = 0
def emit_until_result():
    global i
    while i < len(events):
        line = events[i]; i += 1
        print(line, flush=True)
        if '"type": "result"' in line:
            return True
    return False
print(events[0], flush=True); i = 1
for _ in sys.stdin:
    if i >= len(events):
        break  # the recording ends here: the process exits without answering this owner message
    if not emit_until_result():
        break  # the recording stops mid-turn: the process exits
"""


class Replay(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bos-eval-tokens-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def replay(self, fixture: str, replies=("Friday.",)):
        stub = self.tmp / "claude-replay"
        stub.write_text(REPLAY, encoding="utf-8")
        stub.chmod(0o700)
        adapter = adapters.ClaudeCodeAdapter(binary=str(stub))
        adapter.command = lambda read_dirs: [str(stub), str(FIXTURES / fixture)]
        ws = self.tmp / "ws"
        ws.mkdir(exist_ok=True)
        queue = list(replies)
        return adapter.run(ws, [], "Please register this.", lambda text: queue.pop(0) if queue else None,
                           {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "TMPDIR": str(self.tmp)}, 30)

    def test_running_model_usage_total_across_turns_and_models(self):
        out = self.replay("two_turns.jsonl")
        self.assertEqual("", out.error)
        # The last result's modelUsage, both models: not the sum of the per-turn results, not the last turn only.
        self.assertEqual({"input": 1600, "output": 500, "cache_read": 32000, "cache_write": 8500}, out.tokens)
        self.assertAlmostEqual(0.0185, out.cost_usd)

    def test_older_stream_without_model_usage_sums_per_turn_usage(self):
        out = self.replay("no_model_usage.jsonl")
        self.assertEqual("", out.error)
        self.assertEqual({"input": 1200, "output": 450, "cache_read": 32000, "cache_write": 8500}, out.tokens)

    def test_two_models_without_model_usage_are_unknown_not_an_undercount(self):
        # The per-turn usage would give 1,200 input tokens; the helper model's 400 are not in it.
        out = self.replay("two_models_no_model_usage.jsonl")
        self.assertEqual("", out.error)
        self.assertIsNone(out.tokens)

    def test_two_models_with_empty_model_usage_are_unknown(self):
        out = self.replay("two_models_empty_model_usage.jsonl")
        self.assertEqual("", out.error)
        self.assertIsNone(out.tokens)

    def test_crash_with_zeroed_result_makes_tokens_unknown(self):
        out = self.replay("crash.jsonl")
        self.assertTrue(out.error)
        self.assertIsNone(out.tokens)

    def test_budget_stop_is_not_a_clean_finish_so_tokens_are_unknown(self):
        out = self.replay("budget.jsonl", replies=())
        self.assertIn("error_max_budget_usd", out.error)
        self.assertIsNone(out.tokens)

    def test_interrupted_second_turn_does_not_keep_the_first_turns_total(self):
        # Turn 1 finishes with a full total; the process then dies on turn 2 without a single event.
        out = self.replay("interrupted.jsonl")
        self.assertIn("ended before its turn finished", out.error)
        self.assertEqual("result", out.events[-1]["type"])  # the last event seen is turn 1's result
        self.assertIsNone(out.tokens)

    def test_missing_counter_is_unknown_not_zero(self):
        out = self.replay("missing_counter.jsonl")
        self.assertEqual("", out.error)
        self.assertIsNone(out.tokens)

    def test_partial_or_mixed_counters_are_unknown(self):
        full = {"input_tokens": 1, "output_tokens": 2, "cache_read_input_tokens": 3, "cache_creation_input_tokens": 4}
        for usage in ({k: v for k, v in full.items() if k != "cache_read_input_tokens"}, dict(full, output_tokens=None),
                      dict(full, input_tokens=-1), dict(full, input_tokens=True)):
            tally = adapters.TokenTally()
            tally.note({"type": "system", "subtype": "init", "model": "m"})
            tally.add({"type": "result", "subtype": "success", "is_error": False, "usage": usage})
            self.assertIsNone(tally.result(), usage)
        for mu in ({}, None, [], {"m": "x"}):
            tally = adapters.TokenTally()
            tally.note({"type": "system", "subtype": "init", "model": "m"})
            tally.add({"type": "result", "subtype": "success", "is_error": False, "usage": full, "modelUsage": mu})
            self.assertIsNone(tally.result(), mu)  # an empty or malformed modelUsage never falls back to usage
        tally = adapters.TokenTally()
        tally.add({"type": "result", "subtype": "success", "is_error": False, "usage": full})
        self.assertIsNone(tally.result())  # usage only, but no model named: not known to be a single model
        tally.note({"type": "system", "subtype": "init", "model": "m"})
        self.assertEqual({"input": 1, "output": 2, "cache_read": 3, "cache_write": 4}, tally.result())
        mu = {"m": {"inputTokens": 1, "outputTokens": 2, "cacheReadInputTokens": 3, "cacheCreationInputTokens": 4}}
        tally.add({"type": "result", "subtype": "success", "is_error": False, "usage": full, "modelUsage": mu})
        self.assertIsNone(tally.result())  # one shape then the other: neither total is trustworthy

    def test_stream_stopping_mid_turn_makes_tokens_unknown(self):
        # Two owner messages but the fixture's second turn is cut off: the process ends before its result.
        events = (FIXTURES / "two_turns.jsonl").read_text(encoding="utf-8").splitlines()[:4]
        (self.tmp / "cut.jsonl").write_text("\n".join(events) + "\n", encoding="utf-8")
        stub = self.tmp / "claude-replay"
        stub.write_text(REPLAY, encoding="utf-8")
        stub.chmod(0o700)
        adapter = adapters.ClaudeCodeAdapter(binary=str(stub))
        adapter.command = lambda read_dirs: [str(stub), str(self.tmp / "cut.jsonl")]
        ws = self.tmp / "ws2"
        ws.mkdir()
        replies = ["Friday."]
        out = adapter.run(ws, [], "Please register this.", lambda t: replies.pop(0) if replies else None,
                          {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "TMPDIR": str(self.tmp)}, 30)
        self.assertIn("ended before its turn finished", out.error)
        self.assertIsNone(out.tokens)


def case(outcome, tokens, cost=0.01, scenario="com-01-register-promise", model="claude-haiku-5-5"):
    return {"scenario": scenario, "department": "commitments", "set": "climbing", "arm": "with", "sample": 1,
            "outcome": outcome, "graders": [], "quality_score": 1.0, "model": model, "cost_usd": cost,
            "tokens": tokens, "duration_s": 10.0, "agent_turns": 2}


def run_of(cases):
    return {"run_id": "20261207T120000Z", "started": "2026-12-07T12:00:00+00:00", "scenario_today": "2026-12-07",
            "duration_s": 30.0, "agent": {"adapter": "claude-code", "version": "9.9.9", "model": "claude-haiku-5-5", "model_flag": "haiku"},
            "repo": {"commit": "0" * 40, "dirty": False}, "samples": 1, "cost_usd": 0.03, "cost_reported_usd": 0.03,
            "cost_known_cases": len(cases), "cost_unknown_cases": 0, "totals": runner.totals_of(cases), "cases": cases}


T = {"input": 1000, "output": 400, "cache_read": 30000, "cache_write": 8000}


class Summaries(unittest.TestCase):
    def test_tokens_per_success_is_all_in_and_unknown_when_any_is_missing(self):
        g = [case("PASS", T), case("FAIL_TASK", T)]
        self.assertEqual({"input": 2000, "output": 800, "cache_read": 60000, "cache_write": 16000}, aggregate.tokens_per_success(g))
        self.assertIsNone(aggregate.tokens_per_success(g + [case("PASS", None)]))
        self.assertIsNone(aggregate.tokens_per_success([case("FAIL_TASK", T)]))

    def test_model_tables_and_models_md_show_tokens_next_to_cost(self):
        runs = [run_of([case("PASS", T), case("FAIL_TASK", T)])]
        table = aggregate.model_tables(runs)
        self.assertIn("All-in cost per success ($) | All-in tokens per success |", table)
        self.assertIn("| 0.0200 | 78,800 (in 2,000 / out 800 / cache read 60,000 / cache write 16,000) |", table)
        targets = {"arm": "with", "departments": {"commitments": {"min_pass_rate": 0.5, "max_safety_failures": 0}}}
        models = aggregate.models_md(runs, targets, "t")
        self.assertIn("| 0.0200 | 78,800 (in 2,000", models)

    def test_run_summary_lists_tokens_per_case(self):
        text = runner.summary_md(run_of([case("PASS", T), case("ERROR", None)]))
        self.assertIn("| Cost ($) | Tokens |", text)
        self.assertIn("| 0.0100 | 39,400 (in 1,000 / out 400 / cache read 30,000 / cache write 8,000) |", text)
        self.assertIn("| 0.0100 | n/a |", text)

    def test_runs_without_tokens_keep_their_summaries_unchanged(self):
        cases = [dict(case("PASS", None)), dict(case("FAIL_TASK", None))]
        for c in cases:
            del c["tokens"]
        runs = [run_of(cases)]
        self.assertNotIn("tokens", aggregate.model_tables(runs).lower())
        self.assertNotIn("Tokens", runner.summary_md(runs[0]))

    def test_published_schema_accepts_counts_and_refuses_anything_else(self):
        ok = strip_results.CASE_SPEC["tokens"]
        self.assertTrue(ok(T) and ok(None))
        self.assertFalse(ok(dict(T, input=-1)))
        self.assertFalse(ok(dict(T, input=1.5)))
        self.assertFalse(ok({k: v for k, v in T.items() if k != "cache_write"}))
        self.assertFalse(ok(dict(T, note="free text")))
        stripped = strip_results.strip_case(case("PASS", T))
        self.assertEqual(T, stripped["tokens"])


if __name__ == "__main__":
    unittest.main()
