# Changelog

## v1.0.0, 13 December 2026

First release. The folder moves from `candidates/people-culture` to `playbooks/people-culture`, and the candidate wording is replaced. No rule, route, gate or authority is removed or weakened. Rules are written out in plain words, and some worked examples are new. One rule, on model choice, is added (below). No other control changed. Not tried in a business.

One measure changed: the metric in "Weekly self-improvement retro" in MASTER_PLAYBOOK.md. It now says exactly what is counted: steps due that week that were not done by their due date, out of all joiner and leaver steps due that week. The retro duty itself still starts only when the shared rule and recipe are approved.

A few labels and sentences that stood close to a standard, official guidance or a survey method are now in our own words: templates/CONTRACTOR_ENGAGEMENT_CHECKLIST.md. Their meaning is unchanged.

The first page now states the four principles that apply to all work under this playbook. It also lists the shared recipes this playbook uses, with the version and status of each, and says that all of them are drafts. The release ZIP holds a copy of each one. Text that said a recipe or the common architecture came with the package now says where it really is.

The lead now chooses a model for every agent it starts ("Model choice" in the lead's role file). Role files no longer say `model: inherit`, which put an agent on the lead's model unless another was named when it started. The Devil's Advocate and the verifier run on a model at least as capable as the one that did the work they check.

Released with conditions not met, by decision of the founder of AI Business OS on 13 December 2026. They are listed word for word on the first page under "Not met at 1.0.0". None was removed or weakened, and every one must be met before live use. Codex, an AI reviewer, reviewed the text while it was being prepared, but no qualified expert has checked the content.

Review record moved, 13 December 2026: the author's review of the v1.0 candidate, REVIEW.md, is now kept in the repository at `docs/reviews/people-culture-v1.0-candidate.md`, because a package does not carry a review of an earlier version. No rule, route or control changed.

Review correction, 13 December 2026: an acceptance counts only when the policy's current version is recorded and the person accepted that version. Stated in the policy pack and checked in case T03.

Weekly retro section added, 13 December 2026: MASTER_PLAYBOOK.md names this function's failure signals and one metric for a weekly self-improvement retro. The duty starts only when the shared rule and recipe, proposed separately, are approved; their links and pin follow then. No route, gate, authority, template or check changed. Still a candidate.

Gaps filled, 13 December 2026. New route R11 (team experience and culture). Four new templates: team experience programme, company policy pack, pay, benefits and promises review, training and product knowledge plan; R05, R08 and R09 now name their templates. Additions to five existing templates: knowledge capture and promise check (offboarding), follow-through, conversation with People and support plan (one-to-one), agency terms and candidate paper sharing (hiring), what may be offered (contractor), product pack and next-step running (onboarding). One inert route in CONFIG.example.json, synthetic cases T01 to T05, acceptance cases A17 to A19 (not run). R07 gains a trigger for staff personal data requests. Handovers matched with IT and Legal: a leaver's access closes on IT's record of a refused sign-in, and contracts go on Legal's request form. Owner choices are template fields, not policy. No existing rule, reserved decision or gate was weakened. Still a candidate.

Version written in full, 9 December 2026: this candidate is 1.0.0-rc.1 under `core/VERSIONING.md` (it was "v1.0 candidate"). The entry file links the shared versioning recipe. No rule, route or control changed.

Shared recipe linked, 7 December 2026: START_HERE.md gains an optional reference to the shared recipe `brief-and-scope` (a one-page brief and, only where the work needs one, a functional spec). It is not required: no intake step or gate is added. One line added. No rule, route, gate, authority, template or check changed: only START_HERE.md, this change log and the manifest. Still a candidate.

Core pin moved, 7 December 2026: from revision 2026-11-28 to revision 2026-11-30 (SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`), after reading what changed in COMMON_ARCHITECTURE.md: section 10 (working with humans who are not at the agent's machine, 15 entries) was added and nothing else in that file changed. Other core files were not read. Author-led reading, not an independent review. The core rules here already cite section 10 (capture first; finish as soon as possible), which the pinned revision now holds. Each of the 15 entries applies to People and culture as written in section 10; nothing here restates them, and a stronger People and culture rule still applies. No rule, route, gate, authority, template or check changed: only the pin statements (START_HERE.md, the configuration example) and the manifest.

Published as a candidate in this repository on 5 December 2026. No rule, route, test case or control changed.

Ready means decided 2026-11-30: three sentences in CORE_RULES.md (the second: capture first takes precedence over every route, template, step and example; the third: faults, incidents and standing duties don't wait), finish as soon as possible: an idea is captured and waits for the owner (common v0.2 §10). No authority or gate changed.

## 1.0 candidate, onboarding additions, 2026-11-29
Adds two sets of checks (policy, equipment and emergency contact rows at onboarding; a competence check per stage and day-90 starter feedback); changed templates/ONBOARDING_PLAN.md (checklist rows, competence check, starter feedback and quality checklist lines only); no control weakened.

## 1.0 candidate practitioner layer, 2026-11-29
Adds the practitioner layer. New templates/ (nine templates plus README index: role card in one format for humans and agents, hiring scorecard and structured interview kit, agent qualification record wrapping recipes/qualify-agent-for-role, onboarding plan with 30/60/90 and agent first-week checklist, offboarding checklist with access read-back, one-to-one and performance review, skills and succession matrix, UK contractor engagement checklist with generic IR35 considerations and a pointer to HMRC guidance and qualified advice, management overhead log), each with may and may-not boundaries, quality checklist and a worked example for fictional Fernhill linked to Executive's role assignment record RAR-2026-007. New AGENTS/ (People Lead, pooled specialist, DA, verifier, human role cards, README) and BOOTSTRAP/FIRST_HOUR.md (twelve questions with safe defaults). ROUTES.md gains a Templates line per route; no rule or authority text changed. START_HERE.md gains package contents and reading order. No control weakened; policy model unchanged (25/25). Still a candidate.

## 1.0 candidate, 2026-11-28
Initial People and culture design against Common Architecture v0.2 candidate revision 2026-11-28. Core rules, roles, risk mapping, ten routes including R03 agent performance management and role mobility, control boundary, records, interfaces, XFI and scenario 33 disposition, disabled configuration, bootstrap and recovery, scorecard, synthetic policy model (25 cases), author-led adversarial review and upstream proposals. No release, live installation, independent review or legal-compliance claim. Manifest excludes itself.
