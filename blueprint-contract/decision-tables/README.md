# Decision tables (draft)

For each workflow of a department, one file says what an agent does alone, what it asks, whom, what happens without an answer, what lowers its level by itself, and what evidence must exist before anyone recommends a higher one. People read it as a table (`show`); a program reads the same file. **The file states a rule and proposes. It grants nothing.** Whether a tool enforces the rule, only checks it when data is handed over, or only records what was declared depends on the tool, and the tool says which.

```sh
python3 -I blueprint-contract/tools/decision_table/decision_table.py check TABLE [--previous OLDER] [--people FILE]
python3 -I blueprint-contract/tools/decision_table/decision_table.py show  TABLE [--lang pl]
python3 -I blueprint-contract/tools/decision_table/decision_table.py case  TABLE CASE     # one case, compared with its own "expect"
python3 -I blueprint-contract/tools/decision_table/decision_table.py cases TABLE FOLDER   # every case of a folder
```

The commands live in one folder (`tools/decision_table/`: the command, the format check, the comparison of revisions and the judging of cases), which can be copied and run where it is. The commands send nothing, write nothing and need Python 3.9 or later with no other package. Exit 0 is a pass, 1 a refusal with its message. A case that differs from its `expect`, or has none, exits 1. A case has a `kind`: `decision`, `lowering`, `use`, `level`, or `situation` (what the agent does in a situation at a level: its outcome, or only `prepare` where the level is below what the outcome needs).

## What the file holds

| Part | Words |
|---|---|
| Identity | `schema_version`, a permanent `workflow_id` whose part before the first dot is a department (one of the eleven playbook folders), a `revision`, and a `title` by language: `{"en": "...", "pl": "..."}` (`en` is required, other two-letter codes are optional, all in plain words). Unknown fields are refused, at every depth. |
| Level | `level` is always `off`. `max_level` is the highest level a business may ever set: `off`, `prepare`, `ask`, `act_and_tell`, `act`. A level above `prepare` needs `level_days_max`, whole days from 1 to 366. `level_owner` is the person role that alone sets a level. |
| Situation to outcome | `normal`, `evidence_missing`, `evidence_contradictory`, `evidence_old`, `first_time_or_changed`, each with an outcome: act, act and tell, ask (naming the decision), or recover first. Missing, contradictory or old evidence is always recover first. |
| Decisions | Per type: `record_kind` (`area.thing`, such as `finance.payment-run`, so that a system knows which record and whose access it is about), `decision_about` (a list from `money`, `access`, `contract`, `irreversible`, `ordinary`; `ordinary` stands alone; `irreversible` is there exactly when `reversible` is false; whoever writes the table sets it, never derived from a title), deciders (roles, never names), `approvals_required`, `excluded` (relations from `preparer`, `requester`, `subject`, `earlier_decider`, `agent_side`; may be empty), `no_answer_after_minutes`, `on_no_answer` (`stay_open`, `deputy`, `decline`, `stop`; no word means yes), `clock` (`working` or `calendar`), `if_nobody_acts` (`harm`, `money`, `delay`, `none`; it sorts the open questions, worst first), `risk` (the core's semantic classes), `reversible`. |
| Deputy | An optional `deputy_role` comes with `deputy_may` (`decide` or `investigate`). A deputy who may only investigate never counts as an approval, and the table then also names `then_decides`, a person role that is not the deputy or a decider, and `then_after_minutes`, later than the first wait: that role is asked when the decider still has not answered, and without their answer the item stays open. A deputy who may decide is refused where 2 or more approvals are needed. |
| Limits | `number`, `unit` (`count` or `amount`), `period` (`each`, `day`, `week`, `month`). An amount needs a `currency` of three capital letters; a count has none. A count counts the cases of this workflow that were started in the period. |
| Lowering | `lower_when`: conditions a machine can count or read, from a closed list, each with a level it falls to (always below `max_level`) and `if_not_known` (`lower` or `keep_and_show`; never fine). `on_lowered`: the person role that carries on by hand, and what happens to work under way (`finish`, `hold`, `hand_over`). |
| Evidence | `raise_needs`: cases checked afterwards, over what period, most corrections, difficult cases included, no serious error open. A person's approval of a case does not count as a case checked afterwards. The result is only a recommendation to the owner. |
| Data | `data.class`, the classes of its parts, and the widest processing place. The class is the most sensitive part's. See [data classes](../building-blocks/DATA_CLASSES.md). |

**Approvals.** With one approval, any one of the listed roles may give it. With 2 or more, the table lists exactly as many roles as approvals and each approval comes from another person in another role: two people of one role are one approval, and so is one person in two roles. Where 2 or more approvals are needed `agent_side` must be excluded; with one it may be. What is not in `excluded` does not exclude, and `preparer` must be excluded where the decision is about money or access or needs 2 or more approvals; for contract, irreversible or ordinary with one approval it is the business's choice.

**Who is who in a case.** A case names, for every relation in `excluded`, who it is: `prepared_by`, `requested_by`, `subject` (a person, or the word `nobody`), `earlier_deciders` (a list, may be empty), `agent_side`. `preparer` is a person who prepared or changed the content themselves. When an agent prepared it, `prepared_by` is an empty list, the case says `prepared_by_agent: true`, and `agent_side` lists the people who own the agent or set it to work. A missing, null or empty entry, or the id of an agent role, is not known: the verdict is `waiting` with the reason, never `met`. A valid no still ends it.

**One form for an id.** A person's id is lower-case letters, digits and hyphens, starting with a letter, at most 40 characters. Any other form (a capital, a space, a letter of another alphabet) is refused with its own message and never tidied up, in a case and in the people mapping. Empty or blank text in a case is not known: it waits or is refused, never met. A decision whose risk is CONSEQUENTIAL is never `ordinary`.

**Answered in one place.** Every decision is answered in exactly one place, which the owner of the record names; there is no other value, and every other place shows a link, never a button. Every answer in a case says `given_at: record_owner`, the table revision it was given for and the content it was given for, and counts only for exactly those. Anything but `ordinary` in `decision_about` is answered one at a time, never together with others in one go. One valid no closes that version for everybody; changed content is a new version and starts again. The answer is the decision, not the act: the act is done only when the system that carries it out has proved it.

**Time.** Both waiting times count minutes from the opening of the decision, on the decision's `clock`. `working` means the business's own working hours, which the system that counts knows; where it does not know them it counts calendar minutes. The system that owns the record works out the due time and sends it as a point in time; every other system shows it and never works it out itself. A level case gives `level_set_on`, `level_until` and `today` as days in the business's own time zone; the end day itself still counts. No other time zone appears in the file. A level lasts to the earlier of `level_until` and `level_set_on` plus `level_days_max` days, and that last day still counts. One that is missing, unreadable, past, not yet started or ending before it was set is `prepare`, and a level above `max_level` is cut to it and the answer says so. One function decides the start, the end and the ceiling.

**People.** `check TABLE --people FILE` reads the business's own private mapping of role id to person ids, `{"roles": {"finance-owner": ["person-a"]}, "agent_side": ["person-e"]}`. This file is never put in a repository; the examples here use invented `person-a` to `person-e`. The ids in this file are the business's own short ones, such as `person-a`. An account id of another system is mapped to one of them, not used here. It refuses a person role with nobody, an id mapped to an agent role, and a decision that cannot get its approvals from different people in different roles after the exclusions that are certain from the mapping (the agent side, where it is excluded). It tells two things apart. Where the first deciders cannot decide but the deputy or the role asked next can, it warns and names who is asked next and after how many minutes; where nobody can ever decide, it refuses. A warning, by name of the decision and with exit 0, also comes when one person excluded would leave only a later path or none: `with person person-a excluded, the first decider of review-payee-change isn't available; exception-reviewer is asked next, after 720 minutes`. The path is the one the case judge accepts, read from the same function.

**An agent as preparer.** When an agent prepared something, the people who own it or set it to work are the agent side, and `agent_side` in `excluded` keeps them from being counted twice where more than one approval is needed. Where one approval is enough and `agent_side` is not excluded, a sole owner who owns the agent may give it.

No field holds a condition as text or code. The only free text is a title of up to 80 plain words in each language. No field and no word lets an agent, a program or a new revision raise a level: a level goes up only when the owner sets it, outside this file, and `--previous` refuses a revision that raises `max_level`, makes an outcome more autonomous or drops a condition that lowers a level (exit 1).

**A new revision.** Every field of the format is compared or listed: a field that is not ordered below, and any field added later, is listed when it changes. It may be stricter or equal in `max_level`, `level_days_max`, the situations, every lowering condition (level it falls to, `if_not_known`, number and period), the limits (number, unit, currency, period), each decision (approvals, exclusions, deciders, deputy, waiting times, clock, `on_no_answer`, `decision_about`, `reversible`), every number of `raise_needs`, the data class and place, and `on_lowered`. Everything looser, and everything that cannot be ordered (another period, unit, currency, clock, role, or a waiting time changed either way), is listed one line per field as `needs a review by the level owner`, with exit 3. The tool does not record that a review took place.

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

## Examples

**Finance, `finance/payment-release.table.json`.** Agrees with Finance core rules 6, 8 and 17: agents prepare and people release. `max_level` is `ask`: a payment cannot be undone, so no level above ask is allowed (the checker refuses it), and the routes sheet keeps payments human executed. `approve-payment` needs two approvals from two roles, excludes the preparer, the requester, the subject, an earlier decider and the agent side, and without an answer stays open (the money stays on hold). `review-payee-change` has one approval, excludes the preparer, the requester and the subject; its deputy may only investigate. Cases in `finance/cases/` (the preparer tries to release, one of two approvals, no answer in time, approvals for other content or an older table, an answer given in a message, a source that cannot be read, a replacement model not approved for the class, a level past its end, and what is not known). Two invented people mappings in `finance/people/`.

**GTM, `gtm/quote-send.table.json`.** An ordinary case: an agent drafts a quote and one person who sells sends it. One decision, about a contract and irreversible, one approval, `excluded` empty, so the person who asked the agent for the draft may send it. No approval step for the quote itself exists in the table. The agent prepares; the seller who checks this exact version and sends it is the approval, and no further step is asked for. A price or term outside the business's own list is another decision, with its own table.

## One table for each department

Each table covers one workflow that the department's playbook gives to an agent, with at most two decisions and no approval step that the playbook does not ask for. Where the agent may work on its own (`act_and_tell`), a `situation` case shows it. Each table follows the core rules named in its row, and a test reads those numbers from the playbook.

| Table | Workflow (route) | Best level | Core rules it follows |
|---|---|---|---|
| `customer-experience/reply-to-customer` | Reply to a customer (R1): one person checks and sends, nobody is excluded; a promise, refund or remedy is another table | ask | Core rules 2, 4, 7, 9 |
| `operations/purchase-request` | Purchase request (O03): one person approves. Core rule 5 asks for a current reservation, which is a document the agent must have, not a second yes: without one the outcome is `recover_first` | ask | Core rules 3, 5 |
| `people-culture/training-due-list` | Training due list (R05): the agent keeps it and tells the people owner; a changed plan is asked | act_and_tell | Core rules 3, 14 |
| `it-cybersecurity/unusual-use-review` | Unusual use of a tool or account (IT06): the agent reports alone, a person decides what to do | act_and_tell | Core rules 7, 9, 14 |
| `legal-compliance/law-change-watch` | Changes in the law (L07): the agent records them as unverified; the qualified owner confirms | act_and_tell | Core rules 3, 4, 5 |
| `quality-management/hold-request` | Hold request (R05): the agent prepares it, the quality owner decides | ask | Core rules 3, 4, 5 |
| `project-management/weekly-status` | Weekly status (PM04): the agent publishes it alone; the order of dependent work is asked | act_and_tell | Core rules 2, 3, 6 |
| `executive-management/capacity-gate` | Capacity gate (E03): an item that fits goes ahead without approval, otherwise one decision | act_and_tell | Core rules 3, 5, 6 |
| `coding/merge-reviewed-change` | Merge of a reviewed change inside the mandate: the lead merges only when checks are green, the reviewer is from another vendor or person, and the change is inside the mandate; without one of them the outcome is `recover_first`; a change outside the mandate is asked | act_and_tell | Core rules 2, 3, 5, 7, 10, 12 |

A table says what a business may allow. The agent can do it only when its own Blueprint gives it that access, and today's Blueprints give none: all of them are draft only.

What a table cannot say as a condition (checks are green, the reviewer comes from outside, the quantity matches the order) is in the evidence: without it the outcome is `recover_first`, and the system that hands over the evidence is the one that decides whether it is there.
