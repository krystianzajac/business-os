# Changelog

## v1.0.0, 13 December 2026

First release. The folder moves from `candidates/legal-compliance` to `playbooks/legal-compliance`, and the candidate wording is replaced. No rule, route, gate or authority is removed or weakened. In templates/PRIVACY_NOTICE_AND_DPA_CHECKLIST.md, A1, B1 and B2 are in our own words and name their article. B1 also asks for the controller's rights and duties, and B2 covers transfers abroad, accepts only an exception that UK law requires, and sends a wider one to the qualified reviewer. In templates/ROPA_AND_DPIA.md, P3 is in our own words and names its article. Rules are written out in plain words. One rule, on model choice, is added (below). No other control changed. Not tried in a business.

Added: "Weekly self-improvement retro" in MASTER_PLAYBOOK.md, with this department's failure signals and one metric. The duty starts only when the shared rule and recipe are approved.

The first page now states the four principles that apply to all work under this playbook. It also lists the shared recipes this playbook uses, with the version and status of each, and says that all of them are drafts. The release ZIP holds a copy of each one. Text that said a recipe or the common architecture came with the package now says where it really is.

The lead now chooses a model for every agent it starts ("Model choice" in the lead's role file). Role files no longer say `model: inherit`, which put an agent on the lead's model unless another was named when it started. The Devil's Advocate and the verifier run on a model at least as capable as the one that did the work they check.

Released with conditions not met, by decision of the founder of AI Business OS on 13 December 2026. They are listed word for word on the first page under "Not met at 1.0.0". None was removed or weakened, and every one must be met before live use. Codex, an AI reviewer, reviewed the text while it was being prepared, but no qualified expert has checked the content.

Review record moved, 13 December 2026: the author's review of the v1.0 candidate, REVIEW.md, is now kept in the repository at `docs/reviews/legal-compliance-v1.0-candidate.md`, because a package does not carry a review of an earlier version. VALIDATION.md now states the condition that only that record held. No rule, route or control changed.

Review round 1 fix, 13 December 2026: three templates asked for proof that exists only after publishing, sending or filing as a condition for doing it. Approval and proof are now separate lists, and proposed customer terms are tested before they are published. No route, gate owner or authority changes.

Handover alignment, 13 December 2026: interfaces for Hardware and firmware and for Research and development; contract requests are acknowledged with a reviewer and date; one terms register; a Research disclosure is accepted as it is; health and safety incidents and property damage claims are named as triggers. No route, gate or authority changes.

Gap fill, 13 December 2026: three templates (customer terms lifecycle record; invention and know-how record; regulator and authority correspondence log). L01, L05 and L09 gain a short paragraph; L03 and L07 gain a template link; START_HERE.md, templates/README.md and VALIDATION.md (A17 to A20) follow. packages.json in the repository declares the shared recipe `trade-secret-capture`. No route added. No rule, gate, authority or policy model case changed. Still a candidate.

Version written in full, 9 December 2026: this candidate is 1.0.0-rc.1 under `core/VERSIONING.md` (it was "v1.0 candidate"). The entry file links the shared versioning recipe. No rule, route or control changed.

Shared recipe linked, 7 December 2026: START_HERE.md gains an optional reference to the shared recipe `brief-and-scope` (a one-page brief and, only where the work needs one, a functional spec). It is not required: no intake step or gate is added. One line added. No rule, route, gate, authority, template or check changed: only START_HERE.md, this change log and the manifest. Still a candidate.

Core pin moved, 7 December 2026: from revision 2026-11-28 to revision 2026-11-30 (SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`), after reading what changed in COMMON_ARCHITECTURE.md: section 10 (working with humans who are not at the agent's machine, 15 entries) was added and nothing else in that file changed. Other core files were not read. Author-led reading, not an independent review. The core rules here already cite section 10 (capture first; finish as soon as possible), which the pinned revision now holds. Each of the 15 entries applies to Legal and compliance as written in section 10; nothing here restates them, and a stronger Legal and compliance rule still applies. No rule, route, gate, authority, template or check changed: only the pin statements (START_HERE.md, the configuration example) and the manifest.

Published as a candidate in this repository on 5 December 2026. No rule, route, test case or control changed.

Ready means decided 2026-11-30: three sentences in CORE_RULES.md (the second: capture first takes precedence over every route, template, step and example; the third: faults, incidents and standing duties don't wait), finish as soon as possible: an idea is captured and waits for the owner (common v0.2 §10). No authority or gate changed.

## 1.0 candidate, two-part checklists, 2026-11-29
Every template's quality checklist split into draft quality and adoption gates (approvals, independent review, acknowledgements, external actions and checks needing data not yet supplied moved to gates; no control removed), with the Unknown rule; an "If prerequisites are missing" step in every template; worked examples audited line by line against their own draft-quality checklists and corrected; templates/README.md gains a task-to-template table and the two-part checklist convention. No rule, authority or gate weakened.

## 1.0 candidate, policy register fields, 2026-11-29
Adds fields (jurisdiction, review trigger and current version for internal policies; internal access read back); changed ROUTES.md (L07 policy register fields) and templates/ROPA_AND_DPIA.md (A8 wording, one quality checklist line); no control weakened.

## 1.0 candidate practitioner layer, 2026-11-29
Adds the practitioner layer. New templates/ (ten templates plus README index: contract request intake, contract review checklist with hidden-terms list, NDA playbook with positions, fallbacks and walk-aways, clause positions record for MSA and customer terms, signature authority matrix, obligations and renewals register, IP and licence register with ownership review and publication gate, regulatory horizon log, UK GDPR record of processing and DPIA, privacy notice and DPA checklist), each with the agent's research and administration limits, quality checklist and a worked example for fictional Fernhill. Templates support qualified advice, never replace it, and assert no current UK threshold or deadline as fact. New AGENTS/ (Legal Lead, pooled specialist, Devil's Advocate, verifier, human role cards, README) and BOOTSTRAP/FIRST_HOUR.md (twelve questions with safe defaults). ROUTES.md gains a Templates line per route; no rule or authority text changed. START_HERE.md gains reading order and package contents. No control weakened; policy model unchanged (30/30). Still a candidate: no release, live enablement, independent review or legal advice.

## 1.0 candidate, 2026-11-28
Initial Legal and compliance design against Common Architecture v0.2 candidate revision 2026-11-28. Legal or the qualified owner decides essential-notice eligibility, and CX owns the contact policy by default. Six activity types, five registers in existing systems, twelve routes, control boundary, interfaces, XFI and scenario 32 disposition, disabled configuration, bootstrap and recovery, scorecard, synthetic policy model (30/30, 12/12 mutations caught), author-led review and open questions. No release, live enablement, independent review or legal advice.
