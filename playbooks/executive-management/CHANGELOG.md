# Changelog

## v1.0.0, 13 December 2026

First release. The folder moves from `candidates/executive-management` to `playbooks/executive-management`, and the candidate wording is replaced. No rule, route, gate or authority is removed or weakened. Rules are written out in plain words, and some worked examples are new. One rule, on model choice, is added (below). No other control changed. Not tried in a business.

The first page now states the four principles that apply to all work under this playbook. It also lists the shared recipes this playbook uses, with the version and status of each, and says that all of them are drafts. The release ZIP holds a copy of each one. Text that said a recipe or the common architecture came with the package now says where it really is.

The lead now chooses a model for every agent it starts ("Model choice" in the lead's role file). Role files no longer say `model: inherit`, which put an agent on the lead's model unless another was named when it started. The Devil's Advocate and the verifier run on a model at least as capable as the one that did the work they check.

Released with conditions not met, by decision of the founder of AI Business OS on 13 December 2026. They are listed word for word on the first page under "Not met at 1.0.0". None was removed or weakened, and every one must be met before live use. Codex, an AI reviewer, reviewed the text while it was being prepared, but no qualified expert has checked the content.

Review record moved, 13 December 2026: the author's review of the v1.0 candidate, REVIEW.md, is now kept in the repository at `docs/reviews/executive-management-v1.0-candidate.md`, because a package does not carry a review of an earlier version. No rule, route or control changed.

Review correction, 13 December 2026: in the meetings template an agent only proposes to cancel or move a meeting. A named person decides, and a formal meeting also needs Legal's notice check and the person whom the articles allow. One agenda field and case X34 added.

Weekly retro section added, 13 December 2026: MASTER_PLAYBOOK.md names this function's failure signals and one metric for a weekly self-improvement retro. The duty starts only when the shared rule and recipe, proposed separately, are approved; their links and pin follow then. No route, gate, authority, template or check changed. Still a candidate.

Gaps filled, 13 December 2026. New route E11 (sustainability review). Four new templates: meetings and minutes, monthly function report, sustainability review, founder diary and brief. E05 links the shared recipe `kpi-dashboard-and-review` and E10 links `ai-opportunity-review`. One inert route in CONFIG.example.json, synthetic cases X30 to X33, acceptance cases A16 to A18 (not run). E06 now matches People: only a human appoints anyone, human or agent, to an accountable role, and an agent lead may only propose (X19 tests it). Owner choices are template fields, not policy. No existing rule, authority or gate was weakened. Still a candidate.

Version written in full, 9 December 2026: this candidate is 1.0.0-rc.1 under `core/VERSIONING.md` (it was "v1.0 candidate"). The entry file links the shared versioning recipe. No rule, route or control changed.

Shared recipe linked, 7 December 2026: START_HERE.md gains an optional reference to the shared recipe `brief-and-scope` (a one-page brief and, only where the work needs one, a functional spec). It is not required: no intake step or gate is added. One line added. No rule, route, gate, authority, template or check changed: only START_HERE.md, this change log and the manifest. Still a candidate.

Core pin moved, 7 December 2026: from revision 2026-11-28 to revision 2026-11-30 (SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`), after reading what changed in COMMON_ARCHITECTURE.md: section 10 (working with humans who are not at the agent's machine, 15 entries) was added and nothing else in that file changed. Other core files were not read. Author-led reading, not an independent review. The core rules here already cite section 10 (capture first; finish as soon as possible), which the pinned revision now holds. Each of the 15 entries applies to Executive management as written in section 10; nothing here restates them, and a stronger Executive management rule still applies. No rule, route, gate, authority, template or check changed: only the pin statements (START_HERE.md, the configuration example) and the manifest.

Published as a candidate in this repository on 5 December 2026. No rule, route, test case or control changed.

Ready means decided 2026-11-30: three sentences in CORE_RULES.md (the second: capture first takes precedence over every route, template, step and example; the third: faults, incidents and standing duties don't wait), finish as soon as possible: an idea is captured and waits for the owner (common v0.2 §10). Route E03 starts on an initiative only once the owner marked it do. No authority or gate changed. E02 and the strategy one-pager start on a pivot only once the owner marked it do.

Two-part checklists 2026-11-29: every template's quality checklist split into draft quality and adoption gates (approvals, independent review, acknowledgements, external actions and checks needing data not yet supplied moved to gates; no control removed), with the Unknown rule; an "If prerequisites are missing" step in every template; worked examples audited line by line against their own draft-quality checklists and corrected; templates/README.md gains a task-to-template table and the two-part checklist convention. No rule, authority or gate weakened.

Rhythm and review additions 2026-11-29: three points (judge process adoption from sampled transactions; audit findings stay open as evidence requests; a quarterly introduce, retain or retire decision per offering); changed templates/OPERATING_RHYTHM.md, templates/QUARTERLY_BUSINESS_REVIEW.md, CHANGELOG.md, MANIFEST.sha256. Checklist lines and agenda text only; no rule, authority or gate changed.

## 1.1 candidate, 2026-11-29
Practitioner layer added. New `templates/` (ten templates with index: governance charter, strategy one-pager, quarterly OKRs, operating rhythm, decision memo and log, corporate risk register, board and investor update, quarterly business review pack, owner-unavailability delegation card, agent role assignment record), each with quality checklist and a fictional Fernhill worked example. New `AGENTS/` role files (Executive Lead, analyst, Devil's Advocate, verifier) and `BOOTSTRAP/FIRST_HOUR.md` (ten questions with safe defaults). ROUTES.md gains a "Templates:" line per route; rules and authority text unchanged. START_HERE.md gains reading order and package contents. Policy model unchanged (29/29). No release, live enablement or independent review.

## 1.0 candidate, 2026-11-28
Initial Executive management design against Common Architecture v0.2 candidate revision 2026-11-28. Governance charter, ten routes, control boundary, conflict ladder, interfaces, disabled configuration, synthetic policy model (29/29), author-led review and open questions. No release, live enablement or independent review.
