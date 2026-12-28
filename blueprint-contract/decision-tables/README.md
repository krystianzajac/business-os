# Decision tables (draft)

For each workflow of a department, one file says what an agent does alone, what it asks, whom, what happens without an answer, what lowers its level by itself, and what evidence must exist before anyone recommends a higher one. People read it as a table (`show`); a program reads the same file. **The file states a rule and proposes. It grants nothing.** Whether a tool enforces the rule, only checks it when data is handed over, or only records what was declared depends on the tool, and the tool says which.

```sh
python3 -I blueprint-contract/tools/decision_table.py check blueprint-contract/decision-tables/finance/payment-release.table.json [--previous OLDER.json]
python3 -I blueprint-contract/tools/decision_table.py show  blueprint-contract/decision-tables/finance/payment-release.table.json
python3 -I blueprint-contract/tools/decision_table.py case  blueprint-contract/decision-tables/finance/payment-release.table.json blueprint-contract/decision-tables/finance/cases/one-of-two.json
```

`check` and `case` send nothing, write nothing and need Python 3.9 or later with no other package. Exit 0 is a pass (or an answer), 1 a refusal with its message.

## What the file holds

| Part | Words |
|---|---|
| Identity | `schema_version`, a permanent `workflow_id`, a `revision`. Unknown fields are refused, at every depth. |
| Level | `level` is always `off`. `max_level` is the highest level a business may ever set: `off`, `prepare`, `ask`, `act_and_tell`, `act`. A level above `prepare` has an end date, `level_until` (YYYY-MM-DD): after it, or when it cannot be read, the level falls to `prepare` and is never continued silently. `level_owner` is the person role that alone sets a level. |
| Situation to outcome | `normal`, `evidence_missing`, `evidence_contradictory`, `evidence_old`, `first_time_or_changed`, each with an outcome: act, act and tell, ask (naming the decision), or recover first. Missing, contradictory or old evidence is always recover first. |
| Decisions | Per type: what it is about, `decision_about`, a list from `money`, `access`, `contract`, `irreversible` and `ordinary` (`ordinary` stands alone; `irreversible` is there exactly when `reversible` is false; whoever writes the table sets it, and the checker never derives it from a title), deciders (roles, never names), `approvals_required` (each from another person in another role), `excluded` relations (`preparer`, `requester`, `subject`, `earlier_decider`), `no_answer_after_minutes`, `on_no_answer` (`stay_open`, `deputy`, `decline`, `stop`; no word means yes), `if_nobody_acts` (`harm`, `money`, `delay`, `none`; it sorts the open questions, worst first), `answer_at` (`record_owner` or `anywhere`; any word of `decision_about` but `ordinary` forces `record_owner`: such decisions are answered one at a time, never together with others in one go), `risk` (the core's semantic classes), `reversible`. An optional `deputy_role` comes with `deputy_may` (`decide` or `investigate`). A deputy who may only investigate never counts as an approval, and the table then also names `then_decides`, a person role that is not the deputy or a decider, and `then_after_minutes`, later than the first wait: that role is asked when the decider still has not answered, and without their answer the item stays open. Every exclusion that applies to a decider applies to a deputy and to that role. |
| Limits | `number`, `unit` (`count` or `amount`), `period` (`each`, `day`, `week`, `month`). |
| Lowering | `lower_when`: conditions a machine can count or read, from a closed list, each with a level it falls to (always below `max_level`) and `if_not_known` (`lower` or `keep_and_show`; never fine). `on_lowered`: the person role that carries on by hand, and what happens to work under way (`finish`, `hold`, `hand_over`). |
| Evidence | `raise_needs`: cases checked afterwards, over what period, most corrections, difficult cases included, no serious error open. A person's approval of a case does not count as a case checked afterwards. The result is only a recommendation to the owner. |
| Data | `data.class`, the classes of its parts, and the widest processing place. The class is the most sensitive part's. See [data classes](../building-blocks/DATA_CLASSES.md). |

**`answer_at: record_owner`.** Whoever owns the record names exactly one place where it is answered. Every other place shows a link, never a button. One valid no closes that version for everybody; changed content is a new version and starts again. The answer is the decision, not the act: the act is done only when the system that carries it out has proved it.

No field holds a condition as text or code. The only free text is a title of up to 80 plain words. No field and no word lets an agent, a program or a new revision raise a level: a level goes up only when the owner sets it, outside this file, and `--previous` refuses a revision that raises `max_level`, makes an outcome more autonomous or lowers less than before.

It fits one page when shown, so it is one file. A table that outgrows that is split by the same parts: what people decide (situations, decisions, limits) and what a program watches (lowering, evidence, data).

## What existed, and what is new

| Fact | Where it exists | In this file |
|---|---|---|
| Roles of agents | Blueprint `roles` | Declared again as `agent` roles, by name only |
| People by duty | Overlay `accountable` duties, the department sheet "Who approves" | `person` roles; the business maps each to a person |
| Several approvals, one from each duty, different people; the preparer never approves | [Checked actions](../building-blocks/CHECKED_ACTIONS.md) rule 2, the department sheet | `approvals_required`, `excluded` (a stated, closed list) |
| Deputy, no stand-in approver | Department sheet "People and routes" and "Who approves" | `deputy_role`; the Finance example gives none to a payment |
| Limits: amount or count, per item, day or month | Checked actions `limits` and `total` | `limits` with the same words; the table proposes, the control record holds the real cap |
| Execution modes, autonomy, risk classes, reserved decisions | Core v0.2 sections 2 to 2.1 | `risk` uses the classes; reserved decisions stay people's (`deciders` are never agents) |
| Data classes | The council recipe's table | One shared definition, which the recipe now points to |
| Levels, outcomes, `on_no_answer`, exclusions, lowering, evidence to recommend | Nowhere | New |

**Why a new file.** No existing file can carry this with a few fields. A Blueprint is one agent's permissions and is validated against a fixed schema; adding levels and decisions there would change the contract for every department and would mix what an agent may touch with who decides. The checked-actions route configuration is private to a business and in `test` mode only. A new, closed, per-workflow file has no second source: the Blueprint keeps permissions, the overlay keeps people, the control record keeps the real limits, and this file only proposes the decision rules that the three must agree with.

## Finance: pay approved supplier invoices

`finance/payment-release.table.json` agrees with Finance core rules 6, 8 and 17: agents prepare and people release. `max_level` is `ask`: a payment cannot be undone, so no level above ask is allowed (the checker refuses it), and the routes sheet keeps payments human executed. Cases in `finance/cases/`: the preparer tries to release (refused), one of two approvals (waiting), no answer in time (the item stays open and the money stays on hold, never yes), a source that cannot be read (the level falls to `prepare`, the finance owner carries on by hand and work under way is held), and a replacement model whose provider is not approved for the class (the work waits).

An answer in a case names the table revision and the content it was given for, and where it was given. It counts only for exactly that revision and content, and, for a decision answered at the record owner, only there: two approvals for one amount do not release another amount (`approvals-for-other-content.json`), and approvals given before the table's own revision changed do not count. A deputy who may only investigate is no approval (`deputy-only-investigates.json`), and a level past its end date falls to `prepare` (`level-expired.json`).
