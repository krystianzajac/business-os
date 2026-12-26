# Coding Playbook v8.1.0-rc.1: release candidate

**A release candidate for field testing. It is not a release and not certified.** It builds on 8.0.1 and leaves the pre-tool guard (`CONTROL/scripts/pretool_guard.py`) exactly as it is in 8.0.1. Scripts, tests and example settings files listed at the end: 35.

## What is new
- Onboarding: a first-10-minutes path at the top of START_HERE, a plain glossary, the plugin made optional and an identity check at the start of the first hour.
- A capture step in the done step for your private Intangible Assets Register, and two shared recipes: `stay-current` (a weekly update check that proposes an upgrade and never installs one) and `weekly-retro`.
- Review gates, `review_gate.py`: no start on a high-risk plan without a committed devil's advocate GO, and no high-risk merge without an evidenced record from a reviewer who is not the author. They enforce only after you install and protect them.
- Context tools, all optional: a `CLAUDE.md` form that imports `AGENTS.md` and restates the key rules, meant to be read again from disk after compaction (not tested in a real session), `test_digest.py` and `output_trim_hook.py` that keep a test's real exit code, and `ci_poll.py`.
- Agent copies: `copies_report.py` reports worktrees and scratch folders against a size budget and removes one finished worktree on request; the watchdog can warn about swap and heavy processes.
- `heavy_run.py` gains `--priority low` and `--max-hold-minutes`; without the new options its behaviour and exit codes are unchanged.
- Tests for saves that can arrive twice and for failed reads shown as "no data" plus rules for rollouts, severity, blocked cards, release evidence and agent-team conventions.
- The ZIP names its shared recipes folder `RECIPES/`, in capitals like the rest of the package.
- The shared recipe `agent-teams` has new rules for agents that prepare work for people: give the exact link, deliver only inside the approved audience, one writer at a time on a shared draft, and say what "checked" covers and what it does not. Every existing approval stays.

## What gets stricter
- A reviewer running on a different provider's model is required for every highest-risk change and every release, working on the exact commit.
- The review gate now refuses an agent that is on neither your builders list nor your reviewers list; before, an unknown agent could pass unchecked. It enforces only once you install and protect it.
- New agent-team conventions and quality tests, for example: every save is tested twice, and a failed read is never shown as "no data".
- The hook examples in `CONTROL/examples/` change what a hook does as soon as you merge them into your settings: the review gate can refuse an agent start or a merge, and the trim hook rewrites test commands.
- The first hour now requires scheduling the disk watchdog and installing the copies-report hook, and holds all authenticated work until the agent's own identity is shown.

## Who should take it
Take it only if you want to field-test it. If you stay on 8.0.1 and change nothing, nothing breaks. If you take it: name an owner for the register, add its question to your close step and set up the update check. The `CLAUDE.md` change replaces your project's file, so keep the stronger local controls you have. The hooks and scripts are optional: install them as `CONTROL/README.md` says, and prove in a fresh session that a failing test command still shows a failing exit status. If you are still on 8.0.0, update the guard first: copy `CONTROL/scripts/pretool_guard.py` from this package over your copy (and `CONTROL/tests/test_pretool_guard.py` if you keep the tests), then run those tests.

## How to go back
Go back to 8.0.1: download `Coding-Playbook-v8.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1, check it against SHA-256 `e2b632c3d4dbb00126eddcb26978cc4c49633c60a0519ca8cf9cd549196fe298`, and replace the folder. Then remove what you added from the new parts: the update-check job, the register question in your close step, any hook entry you merged into your settings, the review gates and the copied scripts, and restore your previous `CLAUDE.md`.

## What is not tested
None of the rules has been tried in a real project. The tests run the scripts with fake tools and check the wording: `python3 -I -B -m unittest discover -s CONTROL/tests` in the package folder. They do not show that Claude Code reloads the `CLAUDE.md` after compaction or applies the hook's rewrite. The review gates are tripwires until you wire them in and protect them. This version has had no independent review, and a reviewer key held in the lead account lets the lead forge a pass.

## Scripts that changed
Everything else that changed in the package is text, listed file by file in its `CHANGELOG.md`.
- `CONTROL/scripts/heavy_run.py`, SHA-256 `170d7113934da45e1dd33d9b455f097d3130ba0bd1e0969c875db59ca4ecb52c` (new options `--priority low` and `--max-hold-minutes`, exit code 77; replace it in every project that shares the heavy-job store before anyone uses `--priority low`)
- `CONTROL/scripts/risk_tier.py`, SHA-256 `b7a7f21824b91da105e6fd6c8b6170fa908ed9cc1ea4edfc03fb82847c853bec` (a fully valid new review record no longer raises the tier of the work it reviews)
- `CONTROL/scripts/watchdog_probe.py`, SHA-256 `27d5b0a05c41a82f6383f0dd59339ed567c5a4ff51b88754d712f1096c5e1885` (optional swap and process warnings, only when the disk policy asks for them; it only reads)
- `CONTROL/scripts/test_digest.py`, SHA-256 `6d6bcf921e2ebc96b9e8040b6666e993fd5e8dcc96f676f8252262b276d1a8f3` (new: runs a test command, keeps the full log and ends with the command's own exit code)
- `CONTROL/scripts/output_trim_hook.py`, SHA-256 `5582f8f784c415e144b37da63eac3509cf9b9c13186cdfb8a3ccd1041da8ab58` (new, optional hook: sends a plain test-runner command through `test_digest.py` instead of a `| tail` filter)
- `CONTROL/scripts/review_gate.py`, SHA-256 `bcfc0bc87cb7685ec2d0d2ecdf8300d1297641987def7617664aa0cf64839aac` (new: pre-builder gate, pre-merge gate and patrol check; they enforce only after you install and protect them)
- `CONTROL/scripts/ci_poll.py`, SHA-256 `d2379cdf72acafa2150cee1f7c4156dc341680e431465f4f007cb677d0fb22dc` (new: one poller per CI run)
- `CONTROL/scripts/copies_report.py`, SHA-256 `9c512d5264265cfa6e7c12d8f7dbf6bb50d0645f7e5d5d4c9c1673cf66fa59fa` (new: reports worktrees and scratch folders against a size budget; `--remove` removes one finished worktree and nothing else)
- `CONTROL/scripts/check_tests_ran.py`, SHA-256 `985616e082ab80d61773ba98f3368958165313db590f6e99d6674bdf6ad31799` (new: an example last job of a split test run; read-only)
- `CONTROL/tests/fakes.py`, SHA-256 `47426e50dbac01dc53c701f683bce2f2317e6f80401500ab515661bd77aee827` (a test)
- `CONTROL/tests/test_bootstrap_probe.py`, SHA-256 `ba7fb27361a7a73ed9719d594fe4db33fadf889af3795f5a6a92ce7b8361791c` (a test)
- `CONTROL/tests/test_check_tests_ran.py`, SHA-256 `e7399e6246d3fcc598fe3c0e0930080639756cd23f262e2564691c55893913e7` (a test)
- `CONTROL/tests/test_ci_poll.py`, SHA-256 `0cf0a958428504b85a732820bf2eed1d44dd0b4781980203d0c901f4b73d1bef` (a test)
- `CONTROL/tests/test_claude_md.py`, SHA-256 `4b824e9563fbc4814e929ef62ddc6f8cf5fa0f18ae2cede85463f786c6522b99` (a test)
- `CONTROL/tests/test_copies_report.py`, SHA-256 `7b306212c35089de651db9f5f8ef6dea47c1c868a91f59f3424177e23405a0b9` (a test)
- `CONTROL/tests/test_heavy_run.py`, SHA-256 `40ccd131fd7d5b4b7dc2fa5b26bd4e9580378810d3191820a8ee63dc676a9c75` (a test)
- `CONTROL/tests/test_heavy_run_priority.py`, SHA-256 `9e79484568aeb5e2e1c5fd0f8b2dd626cb0623c6d86841d76dcb503368dca396` (a test)
- `CONTROL/tests/test_heavy_run_queue.py`, SHA-256 `3c6c74c05d61e79c6553f750ccc5114835571871f46d7793b722a1c968deb910` (a test)
- `CONTROL/tests/test_output_trim_hook.py`, SHA-256 `aa5904e06c301ba2179b752e07aecfebe62ac5234191a2b819b9f932558cebcd` (a test)
- `CONTROL/tests/test_review_gate.py`, SHA-256 `0d5cee786521c6a9192d8ee881fd8256ad6250284e8addb84dbe94ed66c18458` (a test)
- `CONTROL/tests/test_risk_tier.py`, SHA-256 `86b5cb270ce80513b9ffc91e0e909a2b160625a120d195279696d9c4c80c879d` (a test)
- `CONTROL/tests/test_save_twice_example.py`, SHA-256 `4408758a238b7e2ef4931c29148d73e68bcb406c7d87cdb7afe6524185ca00eb` (a test)
- `CONTROL/tests/test_test_digest.py`, SHA-256 `05976ab95da13a8a77534bf2628adbb6bb22225b2833594de7fbb3e01031de75` (a test)
- `CONTROL/tests/test_v611_disk.py`, SHA-256 `4217369ee0c425ca13471c5042d5e76d5682fd09e69b102a2881cdbe7454506e` (a test)
- `CONTROL/tests/test_v69_consistency.py`, SHA-256 `ef84d3b11d9295572601fa0a02973f8ac3db6ca19fea108e6630cccea5b8d655` (a test)
- `CONTROL/tests/test_watchdog_probe.py`, SHA-256 `9970835a89f27216727766c24dfd0c9ef3fc673d28418119504a63252b3e6efc` (a test)
- `CONTROL/examples/claude_hook_fragment_copies.json`, SHA-256 `7e2adf4783ec4f8ecd1a45d9e029f23e95b6d81fd46f56344e619a64c4a0c6f0` (an example settings file: it changes what a hook does once you copy it)
- `CONTROL/examples/claude_hook_fragment_review_gate.json`, SHA-256 `44380ab36c33cde9564569850e2de6db28957c45f727f4d1965ef1667b3d1d52` (an example settings file: it changes what a hook does once you copy it)
- `CONTROL/examples/claude_hook_fragment_with_trim.json`, SHA-256 `3ea46ea3234ee05c9a66df95d4ade320dfafc3f4c6cae615d5840bf797aa8620` (an example settings file: it changes what a hook does once you copy it)
- `CONTROL/examples/output_trim_runners.json`, SHA-256 `eb25b1f11f2d23fa87ee140bddcd00bcf88350b5a90a88eaec80e90751e7d625` (an example settings file: it changes what a hook does once you copy it)
- `CONTROL/examples/review_gate_settings.json`, SHA-256 `86d6bddd0d0f299179b6fc26fc97bfa9ea4652046035ee8f4bc19a59370520da` (an example settings file: it changes what a hook does once you copy it)
- `CONTROL/examples/watchdog_inventory.json`, SHA-256 `80acfdb216053f167c807cccd171126b9092cec15ebca2e6c876edfc55e7e9e2` (an example settings file: it changes what a hook does once you copy it)
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `9a1d202921381d8fd527be15d8fedb90081d3a50bcb889c34ceca6b41c7b8f1e` (new in this ZIP: checks the weekly retro's register of changes, reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
- `RECIPES/agent-runtime-upgrade/upgrade_gate.py`, SHA-256 `70160513b7f931fa826347afcb9e0ab9399fa67d23bf24f34ac85fe192b61e5c` (changed: the readings that prove the new runtime is running can never be waived, and the expected runtime version must be the one the migration selected); a shared recipe copied unchanged into the ZIP
- `RECIPES/agent-teams/ingress_policy.py`, SHA-256 `08be56134cf3efef34cbd8be84b446ed3b368413b1b861b445c473947ead2d9c` (changed: an event that is not an object, or has a field of the wrong type, is ignored and never raises); a shared recipe copied unchanged into the ZIP
