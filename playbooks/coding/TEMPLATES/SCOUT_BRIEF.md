# Scout brief - [task ID and short outcome]

Written by the Scout (`AGENTS/scout.md`) before implementation, when scouting is required. One page. It is a map for the implementer, not the task: the task card stays the source of the accepted outcome. It grants no authority and is not evidence of a PASS.

**Task card:** [link to the existing task card]
**Built at SHA:** [full 40-character commit the scout read; the scout brief is valid only for this commit]
**Built by / date:** [Scout agent name, model, YYYY-MM-DD]

**Change sites:** [module and files where the change will land, with the function or symbol where known]

**Bounded context and neighbours:** one line each, with the reason it is included.

| Module or file | In because |
|---|---|
| [path] | change site |
| [path] | dependency: [imports or calls what, or is imported or called by what] |
| [path] | test collaborator: [which test pulls it in beside the code under test] |

**Functional description:** [a few sentences: what the logical functions in this context do, in what order, and with what data]

**Invariants and contracts:** [what must stay true; public interfaces, schemas, events and callers that depend on them]

**Blast radius:** [sensitive areas the change sites or neighbours touch: auth, sessions, permissions, tenancy, money, customer data, migrations, secrets, CI, infrastructure, or "none found". Proposed tier: T1 / T2. The lead decides the tier; the scout brief can raise it, never lower it]

**Files in scope:** [the files the implementer may expect to change or read closely]

**Files explicitly out of scope:** [files that look related but must not change, and why]

**Tests to run:** [exact commands, and the test files that cover the change sites]

**Open questions:** [anything the Scout could not settle from the code; "none" if none]

**Stale when:** the implementation base SHA differs from the SHA above. Then the Scout rebuilds the scout brief; do not patch it. A changed base can add a caller or a test without changing any file named here, so a diff of the named files is not enough. Optional shortcut: the Scout reruns caller and test discovery on the new base and rebuilds if any membership (change sites, neighbours, callers, test collaborators) or contract changed; if nothing changed, it records the new SHA and both discovery results on the task card.

---

**Implementer check (filled by the implementer before code):** [scout brief matches the code at SHA: yes / no. Each error found, with the file and what is actually there]
