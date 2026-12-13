# Changelog

## v1.0.0, 13 December 2026

First release. The folder moves from `candidates/it-cybersecurity` to `playbooks/it-cybersecurity`, and the candidate wording is replaced. No rule, route, gate or authority is removed or weakened. WHY_THIS_PLAYBOOK_EXISTS.md now states its lessons as general advice. Every rule in them stands as before. Rules are written out in plain words, and some wording in the worked examples has changed. One rule, on model choice, is added (below). No other control changed. Not tried in a business.

Added: "Weekly self-improvement retro" in MASTER_PLAYBOOK.md, with this department's failure signals and one metric. The duty starts only when the shared rule and recipe are approved.

The first page now states the four principles that apply to all work under this playbook. It also lists the shared recipes this playbook uses, with the version and status of each, and says that all of them are drafts. The release ZIP holds a copy of each one. Text that said a recipe or the common architecture came with the package now says where it really is. The credential tests CI-01 to CI-10 now state their full expected results in the agent credential issuance record, section 5, and every mention of them points there. The worked example lists what it does not record.

The credential isolation tests, CI-01 to CI-10, are named by what they are. Their full expected results stay in the agent credential issuance record, section 5.

The lead now chooses a model for every agent it starts ("Model choice" in the lead's role file). Role files no longer say `model: inherit`, which put an agent on the lead's model unless another was named when it started. The Devil's Advocate and the verifier run on a model at least as capable as the one that did the work they check.

Released with conditions not met, by decision of the founder of AI Business OS on 13 December 2026. They are listed word for word on the first page under "Not met at 1.0.0". None was removed or weakened, and every one must be met before live use. Codex, an AI reviewer, reviewed the text while it was being prepared, but no qualified expert has checked the content.

Review record moved, 13 December 2026: the author's review of the v1.0 candidate, REVIEW.md, is now kept in the repository at `docs/reviews/it-cybersecurity-v1.0-candidate.md`, because a package does not carry a review of an earlier version. No rule, route or control changed.

Handover alignment, 13 December 2026: a Hardware and firmware interface; People receives the closed access record with denial evidence; an agent role change or retirement cites the role assignment record; the incident runbook says how priorities from other functions are received; the tool record asks each site to agree before one tool is chosen. No route, gate or authority changes.

Review round 1 fixes, 13 December 2026: in the five new templates an agent now only drafts acknowledgements, answers, questions and reminders, and a person or a qualified executor sends them. The asset register gains column Z (insurance reference per device) and a two-way check. The card data example is marked unknown until the provider confirms. No rule, gate or route changed.

Gap fill, 13 December 2026: five templates (office and endpoint baseline, tool lifecycle record, service desk and awareness programme, security test and vulnerability disclosure, system assurance review and IT plan) and two routes, IT11 and IT12, both disabled by default. IT01, IT05 and IT09 gain short sections; the register's support column also holds the warranty end; cadence, configuration, specialist role, template index and acceptance scenarios (A16 to A18) follow. No existing rule, gate or authority changed, and the policy model is unchanged. Not tried in a business. Still a candidate.

Version written in full, 9 December 2026: this candidate is 1.0.0-rc.1 under `core/VERSIONING.md` (it was "v1.0 candidate"). The entry file links the shared versioning recipe. No rule, route or control changed.

Shared recipes linked, 7 December 2026: ROUTES.md IT06 links the new shared recipe `agent-runtime-upgrade` (topology discovery, an external restart hand-off, a migration gate, recovery material outside the installation, a verifier scheduled before the stop, completion on a live read-back). The security incident runbook's recovery and closure table gains one optional row linking the Agent Experience Report template of the shared recipe `durable-memory-and-resume` (first-person, not verified fact by default). Both recipes are draft-only. No authority, gate or check changed: only ROUTES.md, the runbook, this change log and the manifest. Still a candidate.

Shared recipe linked, 7 December 2026: START_HERE.md gains an optional reference to the shared recipe `brief-and-scope` (a one-page brief and, only where the work needs one, a functional spec). It is not required: no intake step or gate is added. One line added. No rule, route, gate, authority, template or check changed: only START_HERE.md, this change log and the manifest. Still a candidate.

Core pin moved, 7 December 2026: from revision 2026-11-28 to revision 2026-11-30 (SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`), after reading what changed in COMMON_ARCHITECTURE.md: section 10 (working with humans who are not at the agent's machine, 15 entries) was added and nothing else in that file changed. Other core files were not read. Author-led reading, not an independent review. The core rules here already cite section 10 (capture first; finish as soon as possible), which the pinned revision now holds. Each of the 15 entries applies to IT and cybersecurity as written in section 10; nothing here restates them, and a stronger IT and cybersecurity rule still applies. No rule, route, gate, authority, template or check changed: only the pin statements (START_HERE.md, the configuration example) and the manifest.

Published as a candidate in this repository on 5 December 2026. No rule, route, test case or control changed.

Ready means decided 2026-11-30: three sentences in CORE_RULES.md (the second: capture first takes precedence over every route, template, step and example; the third: faults, incidents and standing duties don't wait), finish as soon as possible: an idea is captured and waits for the owner (common v0.2 §10). No authority or gate changed.

## 1.0 candidate machine health (30 November 2026)
- IT06 gains a machine health rule: disk and memory of every machine agents run on reported to a named owner, low floor and fast fall alert, unknown is never fine, heavy work stops itself, `NOT_AUTOMATED` shown as a gap. FIRST_HOUR.md (two lines), the asset register (column S) and VALIDATION.md (A15) ask for it. No control weakened; policy model unchanged. SPECIFIED; nothing installed. Still a candidate.

## 1.0 candidate, two-part checklists (29 November 2026)
- In every template, the quality checklist is split into draft quality and adoption gates (approvals, verifier read-backs and denials, restores and exercises actually run, external actions and sign-offs moved to gates; no control removed), with the Unknown rule; an "If prerequisites are missing" step in every template, treating an Unknown access, credential, backup or control state as the unsafe one; an "Open decisions and next actions" list in every template; worked examples audited line by line against their draft-quality lists and corrected; templates/README.md gains a task-to-template table. Policy model unchanged (43/43). Still a candidate.

## 1.0 candidate, register and recovery fields (29 November 2026)
- Adds fields (purpose, criticality and review dates in the asset register; incident ownership and recovery objectives; approved AI tools and use cases); changed templates/SECURITY_INCIDENT_RUNBOOK.md, templates/BACKUP_RESTORE_TEST_RECORD.md and templates/ASSET_AND_SAAS_REGISTER.md (fields, checklist lines and an approved AI use-case table only); no control weakened.

## 1.0 candidate practitioner layer (29 November 2026)
- Adds the practitioner layer. New templates/ (nine templates plus README index: asset and SaaS register including model providers and agent runtimes, joiner, mover, leaver checklist for humans and agents, agent credential issuance record wrapping recipes/onboard-agent-identity/, quarterly access review with provider read-back, security incident runbook with severity table and allowlist containment, backup and restore test record, supplier and model-provider questionnaire including training and automation terms, UK Cyber Essentials readiness stated generically with a pointer to the official scheme, tabletop exercise script including prompt injection via installed playbook content), each with authority boundaries, quality checklist and a worked example for fictional Fernhill.
- New AGENTS/ (lead, pooled specialist, containment executor, DA, verifier, human role cards, README) and BOOTSTRAP/FIRST_HOUR.md (twelve questions with safe defaults).
- ROUTES.md gains a Templates line per route; START_HERE.md gains package contents and reading order. No rule or authority text changed; no control weakened; policy model unchanged (43/43). Still a candidate.

## 1.0 candidate (28 November 2026)
- First candidate against common v0.2 at revision 2026-11-28, applying XFI-02.
- Ten routes (IT01 to IT10), four optional modules, all disabled by default.
- Synthetic policy model with 43 cases covering credential isolation, least privilege, revocation, injection and drift, containment boundaries, scenario 31 and host reboot.
- Author-led review; no independent review, agent acceptance or live integration.
