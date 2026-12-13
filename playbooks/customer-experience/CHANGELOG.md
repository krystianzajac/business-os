# Changelog

## v1.0.0, 13 December 2026

First release. The folder moves from `candidates/customer-experience` to `playbooks/customer-experience`, and the candidate wording is replaced. No rule, route, gate or authority is removed or weakened. Rules are written out in plain words, and some wording in the worked examples has changed. Two rules are added, on model choice and on customers' personal data requests (below). No other control changed. Not tried in a business.

The customer survey template has a new name, templates/CUSTOMER_SURVEY_PROGRAMME.md, and its own wording. The measure is now called "recommendation score", and the answers are grouped as happy, neutral and unhappy. The arithmetic is unchanged, but the question is new, so scores from before and after the change cannot be compared.

The first page now states the four principles that apply to all work under this playbook. It also lists the shared recipes this playbook uses, with the version and status of each, and says that all of them are drafts. The release ZIP holds a copy of each one. Text that said a recipe or the common architecture came with the package now says where it really is.

Route R1 now says what to do when a customer asks to see, correct, delete, move or stop the use of their personal data. Legal's route L08 already named Customer experience as the owner, but this playbook had no step for it. Acceptance case A36 is new and not run, so the condition on the first page now covers A01 to A36.

Each copy of the release holds exactly the recipes in RECIPES.sha256, a new file that the manifest covers. The package check accepts exactly those recipes with those checksums, and refuses any other recipe file.

The lead now chooses a model for every agent it starts ("Model choice" in the lead's role file). Role files no longer say `model: inherit`, which put an agent on the lead's model unless another was named when it started. The Devil's Advocate and the verifier run on a model at least as capable as the one that did the work they check.

Released with conditions not met, by decision of the founder of AI Business OS on 13 December 2026. They are listed word for word on the first page under "Not met at 1.0.0". None was removed or weakened, and every one must be met before live use. Codex, an AI reviewer, reviewed the text while it was being prepared, but no qualified expert has checked the content.

Review record moved, 13 December 2026: the author's review of the v1.0 candidate, REVIEW.md, is now kept in the repository at `docs/reviews/customer-experience-v1.0-candidate.md`, because a package does not carry a review of an earlier version. VALIDATION.md now states the two conditions that only that record held. No rule, route or control changed.

Ready to package, 13 December 2026: the manifest is now MANIFEST.sha256, in the same format as the other departments; MANIFEST.json is removed. The package check also passes in an unpacked release ZIP, where the licence files sit beside the package and the folder name has spaces. No rule, route or control changed.

Weekly retro section added, 13 December 2026: MASTER_PLAYBOOK.md names this function's failure signals and one metric for a weekly self-improvement retro. The duty starts only when the shared rule and recipe, proposed separately, are approved; their links and pin follow then. No route, gate, authority, template or check changed. Still a candidate.

Gaps filled, 13 December 2026. New routes R10 (service management, quality and launch readiness) and R11 (customer terms, renewals and claims). Four new templates: support channel set-up and review, service quality and reporting, launch and release readiness, customer terms and changes. The customer health score gains a loyalty proposal to GTM. R8 links the public review recipe. Two inert routes in PROFILE.template.json, synthetic cases M56 to M60, acceptance cases A33 to A35 (not run); the package check now expects eleven routes. Handovers matched with Legal, Finance and Product: Legal keeps the one terms register, the person named in the authority matrix decides trade accounts, and the release owner is the person who records go or no-go in Product's launch readiness record. Owner choices are template fields, not policy. No existing rule, authority or gate was weakened. Still a candidate.

Version written in full, 9 December 2026: this candidate is 1.0.0-rc.1 under `core/VERSIONING.md` (it was "v1.0 candidate"). The entry file links the shared versioning recipe. No rule, route or control changed.

Shared recipe linked, 7 December 2026: START_HERE.md gains an optional reference to the shared recipe `brief-and-scope` (a one-page brief and, only where the work needs one, a functional spec). It is not required: no intake step or gate is added. One line added. No rule, route, gate, authority, template or check changed: only START_HERE.md, this change log and the manifest. Still a candidate.

Core pin moved, 7 December 2026: from revision 2026-11-28 to revision 2026-11-30 (SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`), after reading what changed in COMMON_ARCHITECTURE.md: section 10 (working with humans who are not at the agent's machine, 15 entries) was added and nothing else in that file changed. Other core files were not read. Author-led reading, not an independent review. The core rules here already cite section 10 (capture first; finish as soon as possible), which the pinned revision now holds. Each of the 15 entries applies to Customer experience as written in section 10; nothing here restates them, and a stronger Customer experience rule still applies. No rule, route, gate, authority, template or check changed: only the pin statements (START_HERE.md, PROFILE.template.json) and the manifest, including its baseline field.

Published as a candidate in this repository on 5 December 2026. No rule, route, test case or control changed.

Ready means decided 2026-11-30: three sentences in CORE_RULES.md (the second: capture first takes precedence over every route, template, step and example; the third: faults, incidents and standing duties don't wait), finish as soon as possible: an idea is captured and waits for the owner (common v0.2 §10). No authority or gate changed. R8, the quality analyst card and the customer survey programme send ideas to the backlog.

## v1.0 candidate, two-part checklists, 29 November 2026
Every template's quality checklist split into draft quality and adoption gates (approvals, independent review, acknowledgements, external actions and checks needing data not yet supplied moved to gates; no control removed), with the Unknown rule; an "If prerequisites are missing" step in every template; worked examples audited line by line against their own draft-quality checklists and corrected; templates/README.md gains a task-to-template table and the two-part checklist convention. No rule, authority or gate weakened.

## v1.0 candidate, case fields and article updates, 29 November 2026
Adds two requirements (every case records its type, owner and actual response and resolution times; knowledge articles follow specification, contract and incident changes); changed templates/SEVERITY_AND_ESCALATION_MATRIX.md and templates/KNOWLEDGE_BASE_ARTICLE.md (case fields, an input row, two steps and quality checklist lines only); no control weakened.

## v1.0 candidate, practitioner layer, 29 November 2026
Adds the practitioner layer. New templates/ (nine templates plus README index: support macro library with tone rules, severity and escalation matrix, 30-day onboarding plan, customer health score with retention handover to GTM, complaint and service recovery with response letters, refund, credit and replacement decision table, incident customer communications under XFI-02, customer survey programme with close-the-loop, knowledge base article), each with may and may-not, approvals, quality checklist and a worked example for fictional Fernhill consistent with the GTM and Finance examples. New AGENTS/ (one file per MASTER_PLAYBOOK role, small-team pooled specialist, human role cards, README with XFI-06 contact arbitration) and BOOTSTRAP/FIRST_HOUR.md (twelve questions with safe defaults). ROUTES.md gains a Templates line per route; no rule or authority text changed. START_HERE.md gains package contents and reading order. reference_checks.mjs --package now walks subdirectories and also checks that every route has a Templates line, every template link resolves, every template is linked and has the eight sections and a fictional label, and no file contains en or em dashes; existing checks unchanged. Policy model unchanged (77/77). Author-led; no live deployment or release pin change.

## v1.0 candidate, XFI reconciliation, 28 November 2026
Repinned to common architecture candidate revision 2026-11-28. Applied XFI-01..07 with minimal edits to R4-R7, contact arbitration, sources and PM interface; added relationship deputy profile field; CX-UP-01 and CX-UP-02 resolved; 36 policy-model cases for XFI and scenarios 30-33. Author-led; no live deployment or release pin change.

## v1.0 candidate, 27 November 2026
Initial CX, customer success and advanced technical support design. Frozen Common Architecture v0.2 candidate dependency. Nine routes; conservative remote-command boundary; handoff and authority model; disabled profile; acceptance scenarios and author-led adversarial review. No live deployment, permissions or release pin changes.
