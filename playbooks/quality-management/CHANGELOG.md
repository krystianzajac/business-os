# Changelog

## v1.0.0, 13 December 2026

First release. The folder moves from `candidates/quality-management` to `playbooks/quality-management`, and the candidate wording is replaced. No rule, route, gate or authority is removed or weakened. In templates/MANAGEMENT_REVIEW.md the agenda items are in our own words. Two ask a little more: what others who rely on us told us, and whether our actions on risks worked. The numbering stays. Rules are written out in plain words. One rule, on model choice, is added (below). No other control changed. Not tried in a business.

Added: "Weekly self-improvement retro" in MASTER_PLAYBOOK.md, with this department's failure signals and one metric. The duty starts only when the shared rule and recipe are approved.

The first page now states the four principles that apply to all work under this playbook. It also lists the shared recipes this playbook uses, with the version and status of each, and says that all of them are drafts. The release ZIP holds a copy of each one. Text that said a recipe or the common architecture came with the package now says where it really is.

Each copy of the release holds exactly the recipes in RECIPES.sha256, a new file that the manifest covers. The package check accepts exactly those recipes with those checksums, and refuses any other recipe file.

The lead now chooses a model for every agent it starts ("Model choice" in the lead's role file). Role files no longer say `model: inherit`, which put an agent on the lead's model unless another was named when it started. The Devil's Advocate and the verifier run on a model at least as capable as the one that did the work they check.

Released with conditions not met, by decision of the founder of AI Business OS on 13 December 2026. They are listed word for word on the first page under "Not met at 1.0.0". None was removed or weakened, and every one must be met before live use. Codex, an AI reviewer, reviewed the text while it was being prepared, but no qualified expert has checked the content.

## Review record moved, 13 December 2026

The author's review of the v1.0 candidate, REVIEW.md, is now kept in the repository at `docs/reviews/quality-management-v1.0-candidate.md`, because a package does not carry a review of an earlier version. VALIDATION.md now states the condition that only that record held, and check-package.js no longer requires the file. No rule, route or control changed.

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
Pin moved from revision 2026-11-28 to revision 2026-11-30 after reading what changed in the core: section 10 was added, 15 entries, and nothing else. Only that file was read: other core files that changed between the two commits (DECISIONS, SCHEDULER and more) were not. Author-led reading, not an independent review. No Quality rule, hold, gate or check changed. The 15 entries in order, each by its first words. Nothing is summarised here: the text in section 10 is what applies, and a named Quality rule applies as well.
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
Initial proposal against an earlier revision of the common candidate. Independent Quality under Ops, protected hold/disposition, full QMS routes, private inert configuration, shared handoffs, operational controls and metrics. Author-led adversarial findings resolved in design; synthetic predicate tests executed. No migration, release, live integration or operational authority. Central review, independent assurance, package/CI and deployment tests pending.
