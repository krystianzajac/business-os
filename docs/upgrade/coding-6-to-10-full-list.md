# Coding 6.11 or 6.12 to 10.0.0: the full list

Everything a team does differently at 10.0.0 (prepared, not yet published), to read after [the one page](coding-6-to-10.md). You do not need to stop at 7, 8 or 9 on the way. Only the end state is listed: a rule that came in and changed later appears once.

Files and sections are those of the tag [`coding-v10.0.0`](https://github.com/krystianzajac/business-os/tree/coding-v10.0.0/playbooks/coding), with paths inside `playbooks/coding` (in the ZIP, the package root). The release records and the [changelog](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/CHANGELOG.md) stay the source; this page grants nothing.

Short names: **MP** `MASTER_PLAYBOOK.md`, **QB** `BOOTSTRAP/QUALITY_BASELINE.md`, **ATC** `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, **OBS** `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`, **FH** `BOOTSTRAP/FIRST_HOUR.md`, **RE** `CONTROL/RELEASE_ENFORCEMENT.md`.

**STOP** marks a duty that can stop work, block a release or lose something when it is missed.

## The ten points before you switch

B1 to B10 are points 1 to 10 on [the one page](coding-6-to-10.md). This is where each stands.

| ID | Where |
|---|---|
| B1 | FH, "First check" |
| B2 | `AGENTS/README.md`; FH, question 1 |
| B3 | `START_HERE.md`, "First 10 minutes", step 4 |
| B4 | `FORMS/PRODUCT_BRIEF.md`; MP section 5, R5 |
| B5 | `SECURITY/CONTINUOUS_SECURITY.md`, "Every project keeps its own secret guard"; FH checklist |
| B6 | Same page, "If the session cannot be guarded" |
| B7 | `OPERATIONS/DISK.md`, "Heavy jobs"; `CONTROL/README.md` |
| B8 | `OPERATIONS/DISK.md`, point 4 |
| B9 | `OPERATIONS/DISK.md`, "Memory floor" |
| B10 | `OPERATIONS/ELEVATED_MODE.md`, "Eligibility" and "mechanisms that exist" |

## In the first week

| ID | Do | Where | Done when |
|---|---|---|---|
| W1 | Read `START_HERE.md`, `CORE_RULES.md` (17 rules), your role page and one route; the lead also reads `MASTER_PLAYBOOK.md` and, on a new installation, FH. Work by the four principles: compare with the last approved plan, delete before adding, give each commitment an owner and date, ask for independent views before a costly decision. | `START_HERE.md`, "Reading order", "How we work" | Every agent has read them at the tag, not at `main`. |
| W2 | Put four points in every agent's start-up instructions: start from the playbook, never idle while work is open, lead helpers, take part in the retro. | FH, "Every agent starts from the playbook" | One list of the instructions, each checked by a person. |
| W3 | Merge the new `FORMS/CLAUDE.md` into your `CLAUDE.md` (it imports `AGENTS.md`); keep your stronger local controls. Split the test commands in `AGENTS.md`. | `FORMS/CLAUDE.md`, `FORMS/AGENTS.md` | A fresh session quotes the rules; both test rows are filled. |
| W4 | Keep one list of the owner's decisions, in their words. Read it before you change a plan, correct an agent or ask. The newest wins and is not reopened. | `CORE_RULES.md` rule 2; `AGENTS/lead.md`; recipe `one-list-of-decisions` | The list exists and the lead's start reads it. |
| W5 | Talk to other agents directly; one chairs when several share a result. What an agent says is never a permission. With more than one agent, set up a shared page, a chair and an outside reviewer; say the fact and its time, never the notes behind it. | Rule 2; FH checklist; recipe `work-with-other-agents` | The shared page exists, or you have one agent only. |
| W6 | Start each message meant for a person with `FOR YOU:`, what it means for them first, one ask at most. Nothing else carries the mark. | Rule 17; `AGENTS/lead.md` | Progress messages have no mark. |
| W7 | Do not ask about your own work, and add no disclaimer or label nobody asked for. Tell the owner a real risk once, in one line. | Rules 4 and 12; `AGENTS/lead.md`, "May do alone" | No "may I delete my test copies?" in the queue. |
| W8 | Give each owner ask **since**, **recommend** and **if no answer**. A card is blocked only when only the owner can move it; at most ten plain questions in one message. Search what the owner already said, ask once, and list the routes tried and a date to look again on a parked ask. | MP section 13; `CONTROL/scripts/check_asks.py` | The script exits 0 on the queue. |
| W9 | Name the model at every agent start. Remove `model:` lines from copied role files; rename the copied devil's advocate to `coding-devils-advocate`. | `AGENTS/lead.md`, "Model choice"; `AGENTS/README.md` | No `model:` line in `.claude/agents/`. |
| W10 | Record one limit on running agents (three until you do). Only the lead starts agents, apart from the scheduled devil's advocate patrol, which has a reserved place. Briefs say "Start no agent and wake none; ask the lead." | MP section 8; `FORMS/TASK_CARD.md` | The limit is in the setup record. |
| W11 | Give each concurrent writer its own scratch folder, made by the lead with `scratch_dir.py make`; clean-up lines name that exact path. | `AGENTS/lead.md`, "Outputs"; `OPERATIONS/DISK.md` | Each brief holds a printed path; reviewer reports list scratch paths written. |
| W12 | Schedule the watchdog with a disk policy and install the copies report hook. Remove finished worktrees with `copies_report.py --remove`. Keep work that must live over a day out of temporary folders. | FH checklist; `OPERATIONS/DISK.md`; `CONTROL/README.md` step 4 | The hook's report appears in a fresh session; one removal tried. |
| W13 | Have the scheduler work with nobody logged in, record each job's last run and fail when it is stale. Give each recurring drill a period and a log. | `CONTROL/WATCHDOG_SETUP.md` | A back-dated log raises a warning. |
| W14 | Set up the weekly or daily update check (it proposes, never installs). | FH checklist; recipe `stay-current` | A first check has a recorded result. |
| W15 | Hold a weekly retro. Build each decided change the same day; keep it `open` with a `built` link until the next retro finds it `held`, or a person drops it with a reason. | `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`, "Weekly self-improvement retro"; recipe `weekly-retro` | `check_retro.py` passes. |
| W16 | Commit review records in `.playbook/reviews/`, bound to the plan's SHA-256 or the commit, with the attacks tried. A challenger never authored what it challenges. T1: devil's advocate GO before a builder, verifier at the final commit. | `CORE_RULES.md` rules 3 and 5; MP section 7 | The last T1 change has both records. |
| W17 | If you want the gates to enforce, install and protect `review_gate.py` (builder gate, merge gate, patrol). Once on, it refuses unlisted agents, and an unreadable settings file stops every builder. | `CONTROL/README.md` step 8 | A builder with no plan is refused; until then say "not enforced". |
| W18 | **STOP** If you use the local guard, take script, hooks and connector list together. It refuses more, such as a push whose argument is an expansion, and every connector tool not on the list. Send commands one per call, in plain shapes. | `CONTROL/README.md` step 4; ATC 23 | In a fresh session an unlisted connector tool is refused. |
| W19 | Create `.playbook/reviews/protected-findings/`, replace `role_write_guard.py`, give read access to the independent person only, who opens it each working day. | `AGENTS/README.md`; `CONTROL/REVIEWER_WRITE_FENCE.md`; `VALIDATION.md` A16, A17 | The handoff test passes. |
| W20 | Put every tool that can start work on one list behind the same guard. A tool without one starts nothing. | `CONTROL/README.md`, "Every tool that can start work" | The same forbidden request is refused by each. |
| W21 | Do the first-week setup of goals, loops and graphs, with one dry run of a real item in SHADOW and the owner's review of it. A route has no SHADOW switch of its own; check each route's own release conditions and `KNOWN_LIMITS.md`. | MP, "Modes", "First-week setup"; `ROUTES.md` | Evidence on the board, dry run included. |
| W22 | Set the share of each cycle for bugs and debt. | `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`, "Debt has a share" | The cycle summary shows planned against done. |
| W23 | **STOP** A matter that may be about what somebody in the business did, failed to do or hid, or could gain from, or if unsure: stop that item; the final answer gives only the item's ID and "Stopped: a matter for the independent person." About the independent person, or with the confidential folder unavailable: only "Stopped." Urgent warnings still go out, never to the person concerned, retries included. | `AGENTS/README.md`, "People and routes" | A trial case gives those words and nothing about the matter. |

## When the case comes up

### Building and design

| ID | Do | Where | Done when |
|---|---|---|---|
| C1 | **STOP** For anything a person will see: look for an existing design, ask the owner in one line, then have the owner (or whom they named) agree an exact version before building. Mock-ups only until then. The reviewer compares screens with it. | MP section 5, "Design before code"; rule 4 | The task card holds version, who, when, where the yes is. |
| C2 | Optionally have a script refuse a builder with no `Design:` line. | `CONTROL/README.md` step 8, "Design check" | With `design_gate` true, a plan without the line is refused. |
| C3 | For T1 or T2 work across modules or unclear, have a scout write a brief first; the implementer checks it against the code. | MP section 6, step 2; `OPERATIONS/SCOUTING.md` | The card links the brief and its SHA. |
| C4 | Before a new feature or hardening card for a product in use, count how often its case occurs; at zero it goes to the backlog (security findings keep their route). Do not stop unblocked work for one blocker; requests go to the backlog unless the owner says now; sweep parked cards after each release; no "nothing new" while a flag is open. | MP section 6, step 1; `AGENTS/lead.md`, "A lead that keeps moving" | The card has count, date and query. |
| C5 | Before closing, ask if the work is new and hard to copy; if so draft a private register entry for the owner. | MP section 6, step 7 | The entry, or "nothing new", is on the card. |
| C6 | **STOP** A guard's refusal is a stop, even when it looks wrong. No rewording or other route. | MP section 2; ATC, "Small traps" | The refusal is reported and the guard's owner fixes it. |
| C7 | Before a guard, gate or filter that can block work goes live or changes, replay recorded inputs through old and new; keep them private. | `CONTROL/README.md`, "Guards on a shared machine"; `replay_rule.py` | Every changed verdict has a reason; the change states the count. |
| C8 | A machine-wide hook checks the target first and runs from an installed, reviewed copy; a relayed approval changes nothing. | `CONTROL/README.md`, same section | A fresh session is refused by name. |
| C59 | Give every plan the line "checked the shared base repositories: found / not found" and cite each fact; the challenger opens each citation. | MP section 5, point 3 | The plan has the line and the paths. |

### Tests

| ID | Do | Where | Done when |
|---|---|---|---|
| C9 | Test against the real thing: real library over a mocked network; changed and cleared values; every form of a missing CI input; pinned library behaviour; fake clock; doubles that answer late, and one that never answers. | QB, T1 to T3, T6, T7 | The changed tests fail on the old code. |
| C10 | Assert a shared function's contract at the function, and raise an injected fault inside the real step. | QB, T3 | Calling the callback three times fails a test of the function. |
| C11 | Keep state honest: change it only after the outside call succeeds; a side record never decides "done"; start-up code decides, not repairs. | QB, T4, T5 | A failing or hanging side service leaves the main action right. |
| C12 | "Unknown" is its own answer; a failed or unreadable read is never "no data" or "nothing"; say "sent" only when the sender says so; unsent work stays where it is. | QB, T8, T17 | Forced read failures show "could not load" or "not known". |
| C13 | An override never moves credentials; mask sensitive fields on the server; test lost, late and repeated messages and check who owns queued work. | QB, T9 to T11 | An unlisted host gets no request; the raw response has no secret. |
| C14 | Trace a failing random seed before changing the test; give every promise on screen a line with its code and test. | QB, T12, T13 | A project check fails on an unlisted promise word. |
| C15 | A split suite proves it ran every file; a changed test file proves no check was lost. | QB, T14; `check_tests_ran.py`, `check_test_names.py` | A left-out file or lost name fails. |
| C16 | Look at the deliverable as the customer gets it; make every save safe to repeat; store how each time or value is known. | QB, T15, T16, T18 | Each save run twice has one effect; a value with no word reads `unknown`. |
| C17 | Where content moves under the finger, ignore taps for a short, measured moment. | QB, T19 | Paired taps on a moving screen change nothing unseen. |
| C18 | Give all writers of a small local store one queue, the clearing at a change of user included. | QB, T20 | Both tests fail on a copy without the queue. |
| C19 | Run affected and source-guard tests locally and the full suite in CI; a release needs a full run on the exact commit, and a pass names what ran and its exit code. | `FORMS/TASK_CARD.md`; RE, S9 | Reports name commit, suite and exit code. |
| C20 | Gate from a new, clean checkout of the frozen commit; every required check ends `success`; a job that skipped its real step fails. | ATC 8; MP section 5, R10 | Removing a required configuration turns the job red. |
| C21 | Plant a fault for every check and compare with an unmutated control; a safeguard removed must fail by the named assertion. | ATC 6 | The control passes and the mutant fails. |
| C22 | A failure under load is a bug: reproduce it; give a gate flake an owner and cause the same day; agree quiet times for long proofs. Load runs go through the heavy queue. | ATC 14; `OPERATIONS/DISK.md` | No flaky-gate card without owner and cause. |
| C23 | State runs and failures for timing or chance results (50 at least); a browser or device check follows each correction round. | QB, T6; ATC 5 | The report holds both numbers. |
| C24 | Do not hide exit codes or the error of a push or send; read back what you sent. Use `test_digest.py`, not a pipe into `tail`; the next step never relies on a check that was allowed to fail. Watch each CI run with one poller. | ATC 7 | A failing test command still fails. |
| C25 | Before testing by hand, an independent reader checks each step of the page against the code. Give it a time limit, "must" and "if there is time". Walk a person's first steps yourself first. | QB, "Manual and exploratory testing" | Two seeded wrong steps are found. |
| C26 | Before a release joining several parts, play one ordinary day on the exact versions. | QB, same section | The log names versions, roles and compared statements. |
| C58 | Where they matter: the owner sets load targets and a browser and language matrix; a product with screens keeps the UI minimal. | QB, "Performance and scale", "Browsers, devices and languages", checklist | "No target set" is an open question, never a pass. |

### Reviews and teamwork

| ID | Do | Where | Done when |
|---|---|---|---|
| C27 | T1 review: at least three deliberate breaks, survivors listed; name the layer that enforces; list critical journeys with tests. A merge of the base gets the short recheck only if every resolution is mechanical; one that touches logic or a T1 file gets the normal recheck. | MP section 5, R1 to R4 | The verdict record holds them. |
| C28 | **STOP** Every T1 change and every release gets a reviewer on another provider's model, on the exact commit. Where only one provider exists, the owner accepts the gap in writing. | MP section 5, R6 | The record, or the accepted gap, names the release SHA. |
| C29 | Label each finding `new`, `made worse` or `inherited`; count real cases behind a new refusal; check every rule of a validator. | MP section 5, R7 to R9 | No finding without a label. |
| C30 | Review the joined state of two parts and list each decision beyond conflicts; a hold stops only the doubtful item and says when it ends. | MP section 5, R11, R12 | One held item of ten leaves nine moving. |
| C31 | **STOP** At most two review rounds, then simplify, check on the host or have the risk's owner accept it. A T1 or critical finding needs the owner, a security finding needs its waiver, and an unresolved critical devil's advocate finding still blocks release. Push everything before round 1; when a fix grows large, ask whether it is worth it. | ATC 17, 21; rule 10 | Each open finding after round two has an allowed exit. |
| C32 | Read a pull request's base before merging; count only an approval at the current head; announce folder moves; a change that goes in next is tested together with yours; suspend an exception whose approval was overturned. | ATC 15, 19, 20, 22 | The head SHA equals the review's `commit_id`. |
| C33 | A helper works in its own worktree and scratch folder, with a deadline; after silence read its last call before retrying. | ATC 2, 10; `AGENTS/lead.md` | A silent helper is stopped with its pushed work kept; a helper's number is a claim until measured. |
| C34 | Mark notes written after outside reading as unverified; install a frozen bundle only as its manifest lists; give a shared config file one owner list. | ATC 24 to 26 | An extra file in a bundle is refused. |
| C35 | Name one decision owner per tool; try a stop switch by using it. | ATC 11, 12 | After the stop, no new run starts. |
| C36 | In a CI outage: backup branches, one merge plan with commit ids read by someone else, probe the live service, rerun all checks after. | ATC 27 | A dependent change stays held while a check is missing. |
| C37 | At the second fault of one kind, write the rule, sweep the code and keep a list of the gaps. | `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`, "Convert recurring failures into guards" | A new instance fails a test, or a reviewed reason exists. |
| C38 | A file or register that several writers share is written only if unchanged since you read it. | recipes `durable-memory-and-resume`, `register-recurring-responsibility` | A stale write is refused or merged and said. |

### Releases

| ID | Do | Where | Done when |
|---|---|---|---|
| C39 | **STOP** Release what was tested: pin a held promotion, build from a named remote commit, read back before writing a status, rehearse on the target and across a tied date; run waiting work again with the clock moved on. | RE, S1, S2, S5, S6 | The shipped SHA equals the tested SHA. |
| C40 | Before a release with migrations, prove the live version works on the new schema; rehearse many queued migrations on schema-only copies and read each schema before a client needs it. | MP section 6, step 6; RE, S6 | A broken schema change fails the proof. |
| C41 | Exempt nothing without four answers; hotfix only what can be reached; tell support first; acknowledge a customer defect; run your release note checks. | RE, S3, S4, S7, S8 | An exemption missing one answer is refused. |
| C42 | Rehearse an emergency lane on local clones only; replay an old pinned chain before changing an early step. | RE, S10, S11 | A removed gate fails the rehearsal. |
| C43 | A staged release links the live-stage page in its first plan; releases close together get one page of commands; count waiting work from the two branches' content. | MP section 6, step 6; `OPERATIONS/RELEASE_NOTES.md` | A reader follows the page without a gap. |
| C44 | When several finished versions wait, compare one combined wave with several before planning; the release owner decides. | MP section 6, step 6 | Four answers and both day counts are written. |
| C45 | Keep one list of what must survive a restart, each with a tried start. | MP section 8 | Each start has been tried. |

### Operations, data and money

| ID | Do | Where | Done when |
|---|---|---|---|
| C46 | Build error and performance reports from an allow-list, and let the app start without its monitoring. | OBS section 3 | Sent bytes hold no planted name; the app starts with monitoring stuck. |
| C47 | Owner alerts are fixed wording with counts and names only; mute one alert at a time, with an expiry; never mute a class. Health commands print every count; monitors retry a bounded number of times. | OBS sections 6, 7 | An instruction in a task title does not reach the alert. |
| C48 | Check relay error rates and silence; pin what a provider manages and compare a new version before accepting it. | OBS, "Silent integration failures" | An idle relay reads "unproven". |
| C49 | A backup job that skipped its step failed; after a key change probe every consumer. | OBS sections 4, 5 | A dated result per consumer. |
| C50 | **STOP** Schema changes are reviewed migrations tried on a copy, with a restored backup where irreversible; list consumers and oldest client before the server enforces more or changes an answer; separate accounts; log access to personal data; one lock order for writers of several rows. | OBS section 8 | The oldest supported client passes against the changed server. |
| C51 | Only if a response time is promised: a named person and back-up for every hour, page tested monthly. | OBS section 9 | The drill log has this month. |
| C52 | Label each money figure measured, estimated, limit or requested; unread is "not read", never zero; measure before promising a disk saving. `OPERATIONS/GITHUB.md` (optional) gives an Actions budget. | MP section 10; rule 13 | No limit is reported as spend. |
| C53 | Ship a credential cut-off with its client change; one token per purpose; a change note before a bulk edit. | `BOOTSTRAP/SERVICE_ACCESS.md`, "Cross-service checklist" | The access record lists what each token reaches. |
| C54 | On a shared host, stop and remove only what you started and label containers; no scheduled host-wide prune. Give any test that writes a size limit. | `OPERATIONS/DISK.md`, "Shared hosts" and "Heavy jobs", point 1 | No prune or kill by pattern in scripts. |
| C55 | A severity that depends on a setting cites the live value, its date and the count affected. | `FORMS/DA_FINDING.md` | The finding has all three, or ASSUMED. |
| C56 | Only if wanted: the second switch (no permission prompts) is off until the owner records it, with a place of its own, only needed keys and checks the agent cannot switch off. | `OPERATIONS/ELEVATED_MODE.md`, "Second switch" | The record names the place; without it, prompts stay. |
| C57 | For every action outside the workspace, follow the safe action protocol: freeze, authority, reserve, check, act once, read back, close. An unknown result holds the spend and branch lock. | MP, "Safe action protocol" | No second attempt before the read-back. |

## Added at 10.0.0

| ID | Do | Where | Done when |
|---|---|---|---|
| N1 | **STOP** Run what runs on real parts on them before naming it ready and before the owner's first step; list what stayed simulated. | RE, S6 | The release record has the run and the list. |
| N2 | Read each setting the way the part that uses it reads it. | RE, S2 | Turned off for one part, the check reports that part off. |
| N3 | Report "sent", "pushed", "tests pass" and "ready" only with the message address, the commit read back or the exit code of that commit. | RE, S9; `AGENTS/lead.md` | Each such report names its proof. |
| N4 | Run an installer or package from the form in which it is delivered. | QB, T15 | A file locked in packing fails the run. |
| N5 | Count checks against the number expected; a refusal test has three outcomes: denied, let through, did not run. | QB, T14 | Only denied passes. |
| N6 | Show that nothing happens by counting the program's rounds; prove a failing clean-up by slowing the write; let a thread's exception fail its test. | QB, T6 | A delayed forbidden start and a planted worker that raises are caught. |
| N7 | Make a tap guard's moment from several short timers. | QB, T19 | A held thread does not use the moment up. |
| N8 | Search for each tool with the words people use for the job. | QB, T21 | Each search returns the tool. |
| N9 | Make upgrade scripts safe to stop and resume. | QB, T22 | A stop after the first item, then a resume, does the second. |
| N10 | **STOP** For recovery, stop or permission code, before the first review list the starting states, the writers of each shared file and their locks; fail each outside call in turn; give each refusal a test. | QB, T23 | The list is on the card and the tests pass. |
| N11 | Run a written order before relying on it; give every finished bundle a way back that compares first. | MP section 6, step 6 | A setting changed after the upgrade survives the way back. |
| N12 | Give every outside tool and helper a named model, effort and budget, counted after each run. | `AGENTS/lead.md`, "No run without a budget" | A run past the budget is reported and no other starts. |
| N13 | Send finished, tested work to review; after a failed round, search for the whole class of the fault first. | ATC 17 | Round two reads the repaired places and their neighbours. |
| N14 | End only processes you started, by number; keep one list of every place the account writes, with size and owner. | `OPERATIONS/DISK.md`, "Shared hosts" | A second process of the same name survives your clean-up; a gap above 10 per cent fails. |
| N15 | Where projects share an account at a provider, give each its own key (advice). | `BOOTSTRAP/SERVICE_ACCESS.md` | One project's key cannot read what another sent. |
| N16 | A live fix stays open until the source that rebuilds the system has it. | OBS | A rebuild or a comparison shows it. |
| N17 | Give an owner's wish that becomes a rule its own line, both roles, a test and a look at real output a week later. | `AGENTS/lead.md` | The five are on the card. |
| N18 | Support an old state or version only where a real place with it is named. | `AGENTS/implementer.md` | The card names the place. |
| N19 | Close a security report with its repair, and count open reports older than a few days regularly. | `SECURITY/CONTINUOUS_SECURITY.md` | The check prints the count. |
| N20 | Scouting is required where `MASTER_PLAYBOOK.md` section 6 says. | `OPERATIONS/SCOUTING.md` | Such a task has a scout brief. |
| N21 | Replace your copies of the lead, implementer, independent verifier and combined reviewer role files, keeping stronger local rules. | `AGENTS/README.md` | A restarted session quotes the new lines. |

## Records, forms, settings and scripts that changed shape

| Old (6.11 or 6.12) | New at 10.0.0 | Carry over |
|---|---|---|
| `PLAYBOOK.md` | `MASTER_PLAYBOOK.md` | Fix references; numbered sections 1 to 17 keep their numbers. |
| `TEMPLATES/` | `FORMS/` | Fix paths in instructions and scripts. Keep your filled records. |
| `TEMPLATES/CLAUDE.md` | `FORMS/CLAUDE.md` (rewritten) | See W3. |
| Task card, feature spec, product brief, finding | New lines: `Design`, scout brief, test and clean-up lines in briefs, setting behind a severity | Add the lines to open cards when you next touch them. |
| Elevated mode form and records | Expiry or review date, second-switch line, one-click GitHub record read by a separate read-only App | See B10. A new record is needed for the second switch. |
| Setup record JSON | Same shape as 6.11 | Add the running-agent limit, architecture owner and any accepted model gap in your record or board; the form has no field for them. |
| Retro register (`changes.json`) | Optional `built` field, required in effect for earlier open or held changes | Fill `built`, or drop the change with a reason. |
| Owner asks | JSON list of `ask`, `since`, `recommend`, `if_no_answer`, `gated` for `check_asks.py` | Convert if you run the check. |
| `claude_hook_fragment.json` | New `mcp__.*` entry; new list `.playbook/connector_tools.json` | Merge both with the new guard script. |
| None | `.claude/settings.review_gate.json`, review records, `.playbook/designs/`; hook fragments for copies, review gate and test output | Only for the parts you install. |
| Watchdog inventory | Optional `swap_warn_gb`, `process_warn_gb` | Old inventories keep working. |
| `limits.json` | New key `memory_share` | Set only if you want other than 10%. |
| Heavy-job temporary folder under `~/.playbook-heavy` | System temporary area | Clear leftovers before the change. An older runner does not count them after a way back. |
| `heavy_run.py` | Options `--priority low`, `--max-hold-minutes`; exit 77 | Replace everywhere first (B7). |
| `pretool_guard.py`, `role_write_guard.py`, `risk_tier.py`, `watchdog_probe.py` | Changed behaviour | Replace your copies; keep local changes by review. `risk_tier.py` needs `review_gate.py` beside it to exempt new review records. |

**Removed or renamed:** the three renames above and `TEMPLATES/CLAUDE.md`. No script was removed. New scripts are in `CONTROL/scripts/` and run nothing by themselves. The ZIP's shared recipes are in `RECIPES/`.

**Plugins:** 10.0.0 has none. `coding-7`, `coding-8` and `coding-9` belong to the earlier major versions. If you installed one of them, remove it. The plugin is optional and installs no guard.

## Release files and checksums

SHA-256 of the ZIPs as recorded on the published GitHub releases (9.0.0 is also in `releases.json`). 10.0.0 has its checksum file on its release.

| Version | File | SHA-256 |
|---|---|---|
| 10.0.0 | [`Coding-Playbook-v10.0.0.zip`](https://github.com/krystianzajac/business-os/releases/download/coding-v10.0.0/Coding-Playbook-v10.0.0.zip) | in [its checksum file](https://github.com/krystianzajac/business-os/releases/download/coding-v10.0.0/Coding-Playbook-v10.0.0.zip.sha256) |
| 9.0.0 | [`Coding-Playbook-v9.0.0.zip`](https://github.com/krystianzajac/business-os/releases/download/coding-v9.0.0/Coding-Playbook-v9.0.0.zip) | `5831be934ca59ea2f0daa3917b50ce3c93104c4f3f500c16e478026fcc1edc56` |
| 6.12.0 | [`Coding-Playbook-v6.12.0.zip`](https://github.com/krystianzajac/business-os/releases/download/coding-v6.12.0/Coding-Playbook-v6.12.0.zip) | `2be855b5d5da376d658ce5789a786685c47dc15bc59472105382bdf90561e31b` |
| 6.11 | [`Coding-Playbook-v6.11.zip`](https://github.com/krystianzajac/business-os/releases/download/coding-v6.11/Coding-Playbook-v6.11.zip) | `5a32d41553a299750118ffa08b712ea7de657b870d034b23b03e1fd6028a7b61` |

## Version by version

To check that nothing is missing. "In the list" points at the IDs above.

| Version | What it brought | In the list |
|---|---|---|
| 6.12.0 | Heavy jobs queue in order; scratch per writer; scouting | B7, B8, W11, C3, C22 |
| 7.0.0 | Secret guard per project; bounded reviews; T1 to T7; releases S1 to S9; owner queue; connectors; databases; on call | B5, B6, B9, W1, W2, W8, W9, W13, W18, W20, W22, C4, C6, C9 to C11, C27, C28, C31, C39, C47, C50, C51, C54, C58 |
| 8.0.0 | Common templates and renames; people and routes; matters about own people; protected findings | B2, W9, W19, W21, W23, C57, records table |
| 8.0.1 | Security fix of the local guard | W18 |
| 8.1.0-rc.1 | Gates, identity, watchdog and copies hook, retro, saves, more rules | B1, B3, W3, W10, W12, W14 to W18, C5, C12 to C16, C19 to C21, C29, C32 to C38, C49, C53, C55, C58, C59 |
| 8.1.0-rc.2 | Agent limit, missing CI inputs, money kinds, green job that did nothing | W10, C9, C20, C23, C39, C52 |
| 8.1.0-rc.3 | Rule replay, scratch removal, late doubles, T18 | W11, C7, C8, C9, C13, C16, C43 |
| 8.1.0-rc.4 | Design before code; unknown; changed answers; side records; ordinary day | C1, C11, C12, C15, C26, C43, C50 |
| 8.1.0-rc.5 | Optional design check by script | C2 |
| 8.1.0-rc.6 | Look for an existing design first; `built` field; shared files | C1, W15, C38 |
| 8.1.0 | The candidates above; no questions about own work; no unasked disclaimers | W7 |
| 8.2.0 | A person's decision is final | W4 |
| 8.3.0 | Agents talk directly; busy-machine and combined-change lessons | W5, C22, C24, C32 |
| 8.4.0 | Set-up in ten minutes; joint testing; control for removed safeguard | W5, C21 |
| 8.5.0 | One task list; runs and failures; releases page; case count; restart list | C4, C23, C24, C25, C35, C43, C45, W12 |
| 8.6.0 | FOR YOU; agents may ask while a recipe is a draft | W5, W6 |
| 8.7.0 | Waiting work, joins, holds, unreadable files, "sent", pinned chain, provider updates | C12, C30, C39, C42, C48 |
| 8.8.0 | Second switch, off by default | C56 |
| 9.0.0 | Hand test page, second tap, contract at the function, one queue, report allow-list, one wave or several | C10, C17, C18, C25, C44, C46 |
| 10.0.0 | Real-part runs, proof behind reports, recovery states, upgrade scripts, budgets | N1 to N21 |

The shared recipes named here are drafts: prepare and show, and stop before any effect. `work-with-other-agents`, `one-list-of-decisions` and `one-task-list` say in their first step what that stops. If more than one worker can take the same work, `one-task-list` is the recipe: take a task before work starts, and name its proof when done.
