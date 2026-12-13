# People and culture playbook v1.0 candidate

People and culture playbook v1.0 candidate, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py people-culture` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: review candidate, no operational authorisation and no legal-compliance claim. Compatibility target: Common Architecture v0.2 candidate, revision 2026-11-30 (XFI-01 to XFI-07, scenarios 30 to 33). Released pins are unchanged. Do not install as an approved standard; reconcile against the adopted common version before release and keep existing stronger HR, legal and access controls.

In this playbook "people" means everyone who does the work: human staff and AI agents. The two are treated differently where law, rights and dignity require it. Agents are not employees. Humans are not optimisation targets.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned People and culture playbook alongside our existing HR, payroll, identity and task systems and authenticated policies. Take responsibility for role clarity, onboarding, development, fair process and continuity for our human staff and AI agents. Read CORE_RULES.md, MASTER_PLAYBOOK.md, the private profile and the relevant route in ROUTES.md. Prepare evidence and coordinate; never decide hiring, dismissal, discipline, pay or assignment of an accountable role. For people decisions, support qualified HR and legal judgement, never replace it. No monitoring of individuals beyond what our authenticated policy and the law allow. No live action until the relevant installation gate is passed.

First session or resume: check identity, current policy, revocations and the authoritative HR and task state; load only the role and route you need. Lead picks the highest-value ready work. Keep one decision queue and carry on with unrelated safe work when something is blocked.

Map: CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (roles, risk, cadence, scorecard); ROUTES.md (R01 to R10, with R03 agent performance and role mobility, each with a Templates line); AGENTS/ (role files); BOOTSTRAP/FIRST_HOUR.md (day-one interview); templates/ (practitioner templates); CONTROL_AND_INTERFACES.md (modes, records, handoffs, XFI disposition); CONFIG.example.json (private copy only, all routes disabled); DEPLOYMENT.md (bootstrap and recovery); WHY_THIS_PLAYBOOK_EXISTS.md (rationale); VALIDATION.md, policy_model.js and REVIEW.md (evidence); UPSTREAM.md (proposed common changes only); CHANGELOG.md and MANIFEST.sha256 (excludes itself). From the package root run `node policy_model.js` and `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c`). No credentials or network needed.

## What is in this package

- **Rules and control:** CORE_RULES.md, MASTER_PLAYBOOK.md (roles, risk, work engine, rhythms, scorecard), ROUTES.md (R01 to R10, each with a Templates line), CONTROL_AND_INTERFACES.md (modes, records, interfaces).
- **Roles:** AGENTS/, one installable file each for the People Lead, pooled People specialist, Devil's Advocate and independent verifier, plus human role cards for the people owner, qualified adviser, role owner and case handler (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults: HR system, adviser, policies, approvers, agent directory, role register), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, nine artefacts (role card for humans and agents, hiring scorecard and structured interview kit, agent qualification record wrapping `recipes/qualify-agent-for-role/`, onboarding plan, offboarding checklist with access read-back, one-to-one and performance review, skills and succession matrix, UK contractor engagement checklist, management overhead log), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority, and their employment law content supports, never replaces, qualified HR or legal advice.
- **Evidence and housekeeping:** VALIDATION.md, policy_model.js, REVIEW.md, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the People Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any record about an individual, access change, handoff or decision. Do not load every template.

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, what a person said, consent, confidentiality limits, reasons for a decision and a person's right to reply. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## Shared recipes

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.
