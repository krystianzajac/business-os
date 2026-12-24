# Changelog

Template: CHANGELOG v1

## Changes

Version v1.2.0-rc.1, 16 December 2026 (candidate, open for field testing, not released). New capability, nothing removed, so a minor version. What is new: a capture step in the done step: before closing, the agent asks whether the work made something new and hard to copy, and if so drafts an entry for the private [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) for the owner to approve; the shared recipe `stay-current`, a scheduled update check (weekly by default) that reads the public release list, checks a download's SHA-256, and proposes an upgrade to the owner; it never installs one, and the first-hour checklist has a line to set it up; the shared recipe `copywriting`, which keeps any text another person will read short, true and with one action, and a line in the master playbook that points to it (the brand book wins where they differ); the retry line of the agents page follows template v4: a warning nobody confirms goes to the next eligible recipient, not to the deputy; the release ZIP names its shared recipes folder `RECIPES/`, in capitals like the rest of the package, and START_HERE says so; `RECIPES.sha256` is re-pinned for the corrected links of the recipe `brief-and-scope`, and the package check maps each pinned recipe to the `RECIPES/` folder of the ZIP; every duty in the urgent-warning sentence now has a named usual recipient in "People and routes": a new Finance owner row names the recipient of suspected fraud or theft and a payroll cut-off, with the accountable Quality human, then the deputy, then the independent escalation as its fallback. Naming a person for each new row is recommended, not required: if the business names nobody for it, the accountable owner of this team counts as the named person for that row and receives the warning, and the fallback row applies when that owner may be the person concerned, so an adopter of 1.1.1 who changes nothing keeps working and no warning is left without a person. This names who receives a warning; it gives nobody new authority and removes no recipient, gate or stop. It stays a candidate until a real business has run it.

Weekly retro: the retro section now says to hold one every week with the shared recipe `weekly-retro`, which has its own check, and the recipe is in the recipe tables and the ZIP. The references to a core rule and to "proposed separately" are removed.

If you are on 1.1.1: you may change nothing and keep working as before. To adopt it, keep the register in a private place with controlled access, name its owner, add the question to your close step and set up the update check. A candidate is for field testing: stay on 1.1.1 unless you want to test.

**What is risky in this upgrade.**

Text only (low risk): 8 documents and forms changed, which a person reads and judges: `AGENTS/README.md`, `BOOTSTRAP/FIRST_HOUR.md`, `CONFIG.template.json`, `COOKBOOK.md`, `MASTER_PLAYBOOK.md`, `NOTICE.md`, `RECIPES.sha256`, `START_HERE.md`. The checksum lists were rebuilt. The shared recipe `copywriting` is text only: a document, with a `SKILL.md` that holds the same text, and no script.
Scripts that changed (high risk, because a script runs): `check-package.js`, SHA-256 `00262153c5515ca85eac23de2e6a3fd08d199343e206d93668a3f7b061f84058`. Read each before you run it.

Version v1.1.1, 15 December 2026. A fix with no change of meaning. Role files no longer have a `model` line in their front matter: Claude Code reads that field as a model name (an alias, a full name or `inherit`), and the sentence that was there ("the lead names the model when it starts this agent") is not one, so an installed role file carried an invalid value. The same sentence is now a line in the body, under the role's first heading ("Model: the lead names the model when it starts this agent."). The devil's advocate's line adds that the model is at least as capable as the model that did the work it challenges. The role files follow the agent templates at version 4 (the devil's advocate file follows its own template at version 4). The model-choice rule in the Lead's file is unchanged, and no rule, route, gate, authority or check became stricter or looser. Nothing else changed except the version number; the links on the first page, which now open on the main branch and not on a tag that does not exist before the release; the wording of the status and evidence statements, which now credit each check and the comparison with 1.0.0 to the version they were made on; the new section of VALIDATION.md for the checks of 1.1.1; the manifest and the pins.

If you are on 1.1.0: remove the `model:` line from the front matter of any role file you copied, and do not add one; add the "Model:" line from the role file here under the first heading. The lead still names the model when it starts each agent.

Version v1.1.0, 14 December 2026. The playbook now follows the common playbook templates (`templates/playbook/`), so that every playbook has the same standing documents in the same order. No rule, gate, route, condition, authority or check was removed or weakened. Some controls are new or stricter, and some wording changed, as listed below. The 14 core rules, the 12 conditions of the first page ("Not met", now "Not met at 1.1.0") and the acceptance scenarios A01 to A34 are unchanged word for word. Every condition must still be met before live use. Not tried in a business, and no independent review of this version yet (see REVIEW.md).

Disclosure. The first page and the 1.0.0 entry state the status: released with conditions not met, each listed word for word, and every one to be met before live use. No condition was removed. One quoted condition (first page and VALIDATION.md) no longer says that it was set at a review; it now reads "No release or deployment is permitted until the conditions listed are met; the text is released as 1.0.0 with them unmet, and live use is not permitted until they are met."

Moved or renamed. The core rules are grouped under eight headings, and every number is unchanged. The master playbook keeps its text under the template headings: "Logical role contracts" is Roles, "Risk, autonomy, execution" is "Risk, authority and modes", the work engine is split into GOALS, LOOPS and GRAPHS and "Priorities and decision queue" (two priority sentences moved from the graph text), and "Measures and management review" is split between "Measures" and "Measurement and management review". "Architecture and ownership" and "Learning and adaptation" stay as headings of their own. The routes are ten route entries (R01 to R10) with an index, and the "Templates:" line of each route is now a "Forms:" line. The `templates/` folder is now `FORMS/`, and every reference in this playbook follows. The deployment page is regrouped under the template headings. The validation scenarios gain a State column, all NOT RUN. The twelve first-hour questions became thirteen, because the first is now the shared question about the people in AGENTS/README.md. Old questions 1 to 12 are now 2 to 13. The package check, check-package.js, now reads `FORMS/`, the Forms lines and the route headings, and requires the new files.

Added. COOKBOOK.md, CONTROL_AND_INTERFACES.md, KNOWN_LIMITS.md and REVIEW.md. A "Spend fewer tokens" section (nothing measured: NOT CHECKED). The first-week setup of goals, loops and graphs, with a loop table in which every loop is NOT AUTOMATED and a fictional goal. A safe action protocol written from the action envelope in RECORDS.md. "People and routes" in AGENTS/README.md, which names the carrier, the business owner and the independent person, and stops the agents on cases about the business's own people; this is a new, stricter control. Its stop rule is the common one: it never holds back an urgent warning (danger to a person, a statutory or legal deadline, a security or cyber exposure, a legal hold or a payroll cut-off), and it lets an agent keep a case record that a route assigns, and nothing more. The stop rule may also be triggered by a case of falsified training or fabricated evidence (MASTER_PLAYBOOK Q4); that is said in KNOWN_LIMITS.md, and it is a new, stricter control. The devil's advocate file is the shared one, with this playbook's reading list, examples and contacts. Its older wording moved into those fields: the questions it asks every time, the severity scale, the finding record, and what it may and must not do. The role files gained a `model` line ("the lead names the model when it starts this agent"), which keeps the model-choice rule. The QMS steward, the executor and the verifier had no escalation section, and now have one, written from their existing handover wording; the executor also gained an Outputs sentence. The emergency stop says that the owner names who may stop each route, and that no stop has been tested. A change of role, system or provider now means qualifying the route again; this is stricter.

Changed wording. The wording changed in these places only. MASTER_PLAYBOOK.md no longer gives version numbers of the Coding and GTM playbooks. UPSTREAM.md gives them again (Coding v6.10, GTM v1.2), as in 1.0.0. In the master playbook, "Suggested metrics:" became "Suggested metrics are in the Measures table above." and "Recovery: emergency stop" became "Emergency stop". START_HERE.md no longer says that the package has no separate CONTROL_AND_INTERFACES.md, and says "forms" where it said "templates" for the folder `FORMS/`. The titles of the core rules and of the validation page lost their version number. Where a role file, the routes or the devil's advocate said "template" for a form, they now say "form" ("the R01 to R09 forms", "the form's quality checklist", "(forms in `../FORMS/`)"). The reading order in START_HERE.md is the template's, so "the template its Templates line names" now reads "the recipes and forms it links". The devil's advocate description line is the template's (its fixed text cannot hold "releases"; "release" is restored as a prohibition under "Also must not do here"). The first-page sentence on Codex now says that it reviewed the text of 1.0.0, and names the checks of this restructuring. In AGENTS/README.md, "Logical role contracts" is now "Roles", and the stop rule's last three items are the common text (the item on danger to a person now covers all urgent warnings). In FORMS/MANAGEMENT_REVIEW.md, "Measures and management review" is now "Measures" and "Measurement and management review". RECORDS.md is unchanged. The links to the repository at this release name the tag of 1.1.0. The forms are unchanged apart from the folder name.

Restored after a comparison with the 1.0.0 text (REVIEW.md). In the devil's advocate file: a section "Always challenge" with the questions asked every time and the rules that require an independent challenge (rule 7, Q2, Q3); the prohibitions "edit the artefact, evidence or record you challenge", "approve, release, lift or disposition", "verify the same item later", "withdraw a finding without the owner's recorded answer" and "a repair invalidates the prior review", under "Also must not do here"; "blocking findings also to the decision owner" in Handover; the escalation to the Quality human, the deputy or independent escalation when a finding is ignored or the reviewer is pressed to pass; and "with what was checked" for a finding of nothing. The garbled Escalation paragraph is now a list. The lead's "Read at start or resume" is restored. The role files and the stop rule follow the newer template versions (agent files 3, AGENTS/README 2, KNOWN_LIMITS 2, devil's advocate 3).

What an adopter must do: nothing, unless they have copied the old `templates/` folder, the old question numbers or the old route headings; then use `FORMS/` and the new numbers. Name a person for every row of "People and routes". Nothing became looser. The stricter controls are the stop rule for cases about the business's own people (with the urgent-warning and case-record text, and the falsified-training and fabrication case), "People and routes", and requalifying a route after a change of role, system or provider.

## v1.0.0, 13 December 2026

First release. The folder moves from `candidates/quality-management` to `playbooks/quality-management`, and the candidate wording is replaced. No rule, route, gate or authority is removed or weakened. In templates/MANAGEMENT_REVIEW.md the agenda items are in our own words. Two ask a little more: what others who rely on us told us, and whether our actions on risks worked. The numbering stays. Rules are written out in plain words. One rule, on model choice, is added (below). No other control changed. Not tried in a business.

Added: "Weekly self-improvement retro" in MASTER_PLAYBOOK.md, with this department's failure signals and one metric. The duty starts only when the shared rule and recipe are approved.

The first page now states the four principles that apply to all work under this playbook. It also lists the shared recipes this playbook uses, with the version and status of each, and says that all of them are drafts. The release ZIP holds a copy of each one. Text that said a recipe or the common architecture came with the package now says where it really is.

Each copy of the release holds exactly the recipes in RECIPES.sha256, a new file that the manifest covers. The package check accepts exactly those recipes with those checksums, and refuses any other recipe file.

The lead now chooses a model for every agent it starts ("Model choice" in the lead's role file). Role files no longer say `model: inherit`, which put an agent on the lead's model unless another was named when it started. The Devil's Advocate and the verifier run on a model at least as capable as the one that did the work they check.

Released with conditions not met. They are listed word for word on the first page under "Not met at 1.0.0". None was removed or weakened, and every one must be met before live use. The text was reviewed for content, disclosure and licensing, but no qualified expert has checked the content.

## Review record moved, 13 December 2026

The review of the v1.0 candidate, REVIEW.md, is now kept in the repository at `docs/reviews/quality-management-v1.0-candidate.md`, because a package does not carry a review of an earlier version. VALIDATION.md now states the condition that only that record held, and check-package.js no longer requires the file. No rule, route or control changed.

## Ready to package, 13 December 2026

check-package.js also passes in an unpacked release ZIP, where the licence files sit beside the package. Any other extra file is still refused. No rule, route or control changed.

## Review round 1 fix, 13 December 2026

An audit action that its new owner has not accepted stays open with Quality. RECORDS.md already said so; scenario A32 and the functional audit pack now say the same. No route, gate or authority changes.

## Handover alignment, 13 December 2026

Handover rows for Hardware and firmware and for CAPA or audit action owners; a CAPA action is assigned only when its owner accepts it; one technical file and certificate list per product. No route, gate or authority changes.

## Gap fill, 13 December 2026

Three templates: functional audit pack, product compliance and certification file, information security management readiness. R09 and R10 gain short sections and links; START_HERE.md, templates/README.md and VALIDATION.md (A31 to A34) follow. No route added. No rule, gate, authority or policy model case changed. Standards are cited by name; no text is reproduced. Still a candidate.

## Version written in full, 9 December 2026

this candidate is 1.0.0-rc.1 under `core/VERSIONING.md` (it was "v1.0 candidate"). The entry file links the shared versioning recipe. No rule, route or control changed.

## Shared recipe linked, 7 December 2026

START_HERE.md gains an optional reference to the shared recipe `brief-and-scope` (a one-page brief and, only where the work needs one, a functional spec). It is not required: no intake step or gate is added. One line added. No rule, route, gate, authority, template or check changed: only START_HERE.md, this change log and the manifest. Still a candidate.

## Published as a candidate, 5 December 2026

Published as a candidate in this repository on 5 December 2026. No rule, route, test case or control changed.

## v1.0 candidate, core pin moved, 30 November 2026
Pin moved from revision 2026-11-28 to revision 2026-11-30 after reading what changed in the core: section 10 was added, 15 entries, and nothing else. Only that file was read: other core files that changed between the two commits (DECISIONS, SCHEDULER and more) were not. Not an independent review. No Quality rule, hold, gate or check changed. The 15 entries in order, each by its first words. Nothing is summarised here: the text in section 10 is what applies, and a named Quality rule applies as well.
- 1, "Assume the human is remote": applies to Quality as written in section 10.
- 2, "Never give a human a": applies to Quality as written in section 10.
- 3, "If no verified route exists": applies to Quality as written in section 10; Quality adds rule 4.
- 4, "Put every question or action": applies to Quality as written in section 10; Quality adds rule 3.
- 5, "Never show secrets in a": applies to Quality as written in section 10.
- 6, "Lead with the answer or": applies to Quality as written in section 10.
- 7, "Lead with a standing team": applies to Quality as written in section 10; Quality adds rule 7.
- 8, "Conversation never pauses delivery. A": applies to Quality as written in section 10.
- 9, "A human asks because they": applies to Quality as written in section 10.
- 10, "Answer shape: the answer first": applies to Quality as written in section 10; Quality adds rule 6.
- 11, "Lazy-answer defect: a reviewer or": applies to Quality as written in section 10; Quality adds rule 6, R05.
- 12, "Capture first, decide later. Every": applies to Quality as written in section 10; Quality adds rules 3 and 14.
- 13, "Finish as soon as possible": applies to Quality as written in section 10; Quality adds rules 5, 11 and 14.
- 14, "Every open human ask names": applies to Quality as written in section 10; Quality adds rule 5.
- 15, "Remote applies to machines too": applies to Quality as written in section 10; Quality adds rule 4.

Ready means decided 2026-11-30: three sentences in CORE_RULES.md (the second: capture first takes precedence over every route, template, step and example; the third: faults, incidents and standing duties don't wait), finish as soon as possible: an idea is captured and waits for the owner (common v0.2 §10). No authority or gate changed. NCR form: an improvement idea goes to the backlog.

Checklist additions 2026-11-29: five points (process adoption from sampled transactions; unanswered audit evidence stays open; test faults kept apart from product defects; observed condition kept apart from suspected cause; an effectiveness criterion for every review action); changed templates/INTERNAL_AUDIT_CHECKLIST.md, templates/MANAGEMENT_REVIEW.md, templates/NCR_FORM.md, CHANGELOG.md, SHA256SUMS.txt. Fields, checklist lines and one audit row only; no rule, authority, hold or gate changed.

## v1.0 candidate, common pin, 29 November 2026
Removed the bundled copy of the common architecture (about 4,460 words) and added COMMON_PIN.md recording the pinned revision and SHA-256 of the canonical file. No rule or authority text changed. check-package.js now verifies the recorded SHA-256 against the canonical file.

## v1.0 candidate, practitioner layer, 29 November 2026
Adds the practitioner layer. New templates/ (nine templates plus README index: NCR form; hold and release record implementing XFI-02 with hold epoch, scope, last reversible step per route, prevention versus transfer evidence, contained, not_confirmed_contained or unknown status and qualified lift with fresh checks and no replay; CAPA form with 5 whys and fishbone root cause worksheet; internal audit checklist mapped to ISO 9001 clauses; management review agenda and minutes; controlled document register and document header wrapping the Operations SOP meta-template; risk register and FMEA worksheet; supplier quality questionnaire feeding Operations supplier onboarding; training and competence matrix with measuring equipment status), each with may and may-not, qualified human approvals, quality checklist and a worked example for fictional Fernhill that reuses the Operations lot and record IDs (FK-ACC lot A-2611, hold QH-2026-03, ORD-2026-1184, QUAR-01). ISO 9001 references are a generic map, not a claim of conformity; certification is a separate external process. New AGENTS/ (Quality Lead, QMS steward, Devil's Advocate, verifier and audit support, executor, human and other-function cards, README) and BOOTSTRAP/FIRST_HOUR.md (twelve questions with safe defaults). ROUTES.md gains a Templates line per route; no rule or authority text changed. START_HERE.md gains package contents and reading order. check-package.js now walks subfolders (manifest paths may include folders, no traversal, no non-regular files) and also checks that every route has a Templates line whose links resolve, every template is linked from a route and the index with the eight sections in order, a fictional label and a may-not boundary, every role file is listed, and no file contains en or em dashes; existing checks unchanged. Policy model unchanged (S31a to S31p). Author-led; no live deployment or release pin change.

## v1.0 candidate, reconciliation, 28 November 2026
Re-pinned to common candidate revision 2026-11-28 and replaced the snapshot. Aligned hold boundary, containment, stale hold source, no-replay lift and incident ownership with XFI-02; Manufacturing ownership with XFI-07; Quality capacity with XFI-04. UQ-01/UQ-02 resolved, UQ-03 partly, UQ-04 open. Added 18 synthetic predicate cases (P41-P42, S31a-S31p). Still a candidate: no release, live enforcement or independent review.

## v1.0 candidate, 27 November 2026
Initial proposal against an earlier revision of the common candidate. Independent Quality under Ops, protected hold/disposition, full QMS routes, private inert configuration, shared handoffs, operational controls and metrics. Adversarial findings resolved in design; synthetic predicate tests executed. No migration, release, live integration or operational authority. Central review, independent assurance, package/CI and deployment tests pending.
