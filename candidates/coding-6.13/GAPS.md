# Gap list for Coding v6.13.0-rc.1

**A map, not a procedure.** One line per gap: where it now lives in this candidate, and how it is checked. P is partly covered, M is missing. Numbers are rows of a scope analysis and IT, PRD and CX numbers are rows of an audit analysis; both are private, and each gap is restated here in general terms. FB rows come from adopter and maintainer feedback.

A check that starts with "Test" runs in this repository's CI. Every other check is for a reviewer in a project that adopted the page; nothing here claims a project has done it.

## Engineering gaps filled here

| ID | State | Gap | Where | Check |
|---|---|---|---|---|
| 311, 312 | P | No manual test plan with objectives | TESTING_AND_REVIEW.md, Manual and exploratory testing | Every row of the plan names its objective and source criterion |
| 314, 317 | P | No manual or exploratory procedure | TESTING_AND_REVIEW.md, Manual and exploratory testing | Each session has a question, a time limit and the exact revision |
| 320, 322 | P | No rule for test records and where they stay | TESTING_AND_REVIEW.md, Manual and exploratory testing | Every row ends pass, fail or not run with a reason; evidence is linked from the task |
| 342, 377, 381, IT-60 | P, M | No performance budget or regression check | TESTING_AND_REVIEW.md, Performance and scale | A slowed candidate fails against the base in the same run |
| 346, 362 | M | No scale plan or load test | TESTING_AND_REVIEW.md, Performance and scale | The record names what gave first and at what load |
| 363 | P | No availability target or failover test | TESTING_AND_REVIEW.md, Performance and scale | Measured recovery time beside the owner's target |
| 375 | P | No browser matrix | TESTING_AND_REVIEW.md, Browsers, devices and languages | Main journeys have a result for every supported row |
| 378 | M | No localisation procedure | TESTING_AND_REVIEW.md, Browsers, devices and languages | Removing one translation fails the test |
| 348, IT-17 | P | No database operations; no log of who read personal data | OPERATIONS_ADDITIONS.md, Databases | A read you make yourself is found in the log; a migration has a tried way back |
| 360 | P | No container standard | OPERATIONS_ADDITIONS.md, Containers | Running digest equals the scanned digest |
| 371 | P | No on-call rota or paging | OPERATIONS_ADDITIONS.md, On call | A monthly test page is answered, and logged as a drill |
| 111, 340 | P | No technology evaluation | OPERATIONS_ADDITIONS.md, Choosing a technology | A completed table, a decision and a look-back date |
| PRD-16 | P | No protected share for bugs and debt | OPERATIONS_ADDITIONS.md, Debt has a share | Planned against done in the cycle summary |
| IT-52 | P | Critical paths not listed with their tests; no look ahead at failure | TESTING_AND_REVIEW.md, R4 | Each listed path names its test; three ways to fail are on record |
| IT-56, IT-59 | P | No named architecture owner; sector rules not named | TESTING_AND_REVIEW.md, R5 | The setup record names the person; boundary changes have a decision record |
| CX-17 | P | Support is not told before a visible change | TESTING_AND_REVIEW.md, S7 | The release record shows who was told and when |

## Gaps that belong elsewhere

This candidate does not fill these. Unless a line says "Covered by", it makes no claim that the gap is closed.

| ID | State | Gap | Belongs to |
|---|---|---|---|
| 397, 398, 408, 409, 417, 422, 423, 424, 425, 427, 428, 429, 432, IT-15, IT-51, IT-57 | M, P | Hardware, firmware, test rigs and specification control | Hardware and firmware |
| 414, 415 | P | Product certification | Hardware and firmware, with Quality management |
| 410, 411 | P | Tool register and maintenance | Operations |
| 383 | P | Interface design procedure | Product management |
| 339, 431 | P | Mentoring | [People and culture](../people-culture/START_HERE.md) |
| 387 | P | Security awareness training | [IT and cybersecurity](../it-cybersecurity/START_HERE.md) |
| 353, 356 | P | Collaboration tools for human teams | IT and cybersecurity |
| 392, 394, 395, 434 | P | Team meetings and planning rhythm | [Project management](../project-management/START_HERE.md) |
| 433 | P | Scoping sessions | Covered by the recipe [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) |
| 396, 436 | P | Retro and team measures | Covered by the released Coding playbook: [LESSONS_AND_IMPROVEMENT.md](../../playbooks/coding/OPERATIONS/LESSONS_AND_IMPROVEMENT.md) and [PLAYBOOK.md](../../playbooks/coding/PLAYBOOK.md) section 9 |
| 1, 14 | P | AI opportunity review; trade secret capture | Executive management; Legal and compliance |
| IT-13 | P | Regular penetration tests or a disclosure programme | IT and cybersecurity |

## Feedback items

| ID | Lesson | Where | Check |
|---|---|---|---|
| FB-01 | Free-memory floor | `CONTROL/scripts/heavy_run.py` | Test: under the floor, or unreadable, nothing starts |
| FB-02 | The owner's asks are complete and say when an approval follows | `CONTROL/scripts/check_asks.py` | Test: each missing field is refused |
| FB-03 | Forgotten copies are found | `CONTROL/scripts/housekeeping_probe.py` | Test: old is flagged; fresh, allowed and another project's are not; a FIFO is NOT_CHECKED |
| FB-04 | A recurring drill cannot lapse unseen | `CONTROL/scripts/housekeeping_probe.py` | Test: an overdue, failed or empty log warns |
| FB-05 | Stop only daemons you own; no command file left behind | OPERATIONS_ADDITIONS.md, Shared hosts | Another session's daemon started during the run survives; the temporary folder is empty after each signal |
| FB-06 | Waiting is reported; CI may stand in, as CI evidence | OPERATIONS_ADDITIONS.md, Shared hosts | The report names the holder; the CI record names the same revision |
| FB-07 | No wait loops left behind; no Git identity in shared configuration | OPERATIONS_ADDITIONS.md, Shared hosts | The command given prints nothing |
| FB-08 | The real client, cleared values, pinned behaviour, state after the side effect, decide over repair, controlled time | TESTING_AND_REVIEW.md, T1 to T6 | The review record names each test that applies |
| FB-09 | Performance guards use a control | TESTING_AND_REVIEW.md, T7 | Passes on a slow runner; fails with the slow version restored |
| FB-10 | At least three mutations; survivors are findings | TESTING_AND_REVIEW.md, R1 | A review with no mutation table is sent back |
| FB-11 | Name the enforcing layer | TESTING_AND_REVIEW.md, R2 | The review names the layer and file |
| FB-12 | Short recheck for a pure merge | TESTING_AND_REVIEW.md, R3 | A resolution that touches logic is refused the short route |
| FB-13 | Held promotions are pinned | TESTING_AND_REVIEW.md, S1 | The held head does not move when the integration branch does |
| FB-14 | Status follows a read-back | TESTING_AND_REVIEW.md, S2 | A failed read leaves the status unchanged |
| FB-15 | Reachability before an exemption | TESTING_AND_REVIEW.md, S3 | An exemption without the four answers is refused |
| FB-16 | Release-note checkers fail on nothing | TESTING_AND_REVIEW.md, S4 | An empty folder fails |
| FB-17 | Elevated mode names only mechanisms that exist | OPERATIONS_ADDITIONS.md, Elevated mode: mechanisms that exist | Each mechanism links the provider's page; with none, the mode is refused for that scope |
| FB-18 | Small shell and platform traps | OPERATIONS_ADDITIONS.md, Small traps | Test: the time limit example ends a long command |
| FB-19 | The lead never idles; feedback is work; reviews are asked for; claims cite a row; a question to many reaches each | OPERATIONS_ADDITIONS.md, A lead that keeps moving | The six checklist lines at each routine check |
| FB-20 | Filters do not hide a new alert | OPERATIONS_ADDITIONS.md, Watchers that do not hide alerts | Test: a new alert on the same line arrives at once |
| FB-21 | At the review cap, remove or shrink first | README.md, two review rounds, then an exit | The round 2 record says whether removal was possible |
| FB-23 | A second model family reviews the riskiest changes | TESTING_AND_REVIEW.md, R6 | The review record names both, or the accepted gap |
| FB-24 | Artefacts are built from a named remote commit | TESTING_AND_REVIEW.md, S5 | The artefact's commit equals the remote's |
| FB-25 | Ready means run on the target | TESTING_AND_REVIEW.md, S6 | Each step has a result or NOT CHECKED |
| FB-26 | Read a destructive command before running it | OPERATIONS_ADDITIONS.md, Small traps | The record says what the command deletes |
| FB-27 | A machine-wide hook protects its live assets from every session and otherwise acts on its own project; others are told before it changes | OPERATIONS_ADDITIONS.md, Guards on a shared machine | Each call in its table gives the listed result |
| FB-28 | A relayed approval is not the owner's | OPERATIONS_ADDITIONS.md, Guards on a shared machine | A made-up relayed yes leaves the rule unchanged and an ask on record |
| FB-29 | Rename test fields rather than ignore findings | OPERATIONS_ADDITIONS.md, Guards on a shared machine | The ignore list does not grow for test values |
| FB-30 | Every agent, another vendor's too, starts from the playbook | OPERATIONS_ADDITIONS.md, Every agent starts from the playbook | Test, with `CONTROL/scripts/check_startup.py`: instructions with any of the four lines missing are refused |
| FB-31 | One list of every tool that can start or reroute work, with the same guard on each | OPERATIONS_ADDITIONS.md, Every tool that can start work | The same forbidden request is refused by every tool on the list |
| FB-32 | Owner alerts use fixed wording and counts; no agent-chosen text | OPERATIONS_ADDITIONS.md, Owner alerts use fixed wording | A planted task title does not reach the alert |
| FB-33 | Defects from customer experience have an intake and an acknowledgement | TESTING_AND_REVIEW.md, S8 | A defect sent with no acceptance test comes back naming that; a complete one gets a card link |
| FB-34 | A heavy job runs outside the home folder | `CONTROL/scripts/heavy_run.py` | Test: its folder is elsewhere, private and gone at the end; a crash is still found |
| FB-35 | Space inside a container VM is watched, cleaned up by whoever used it and given back to the host | OPERATIONS_ADDITIONS.md, Shared hosts | Test: the released disk watch reports the space a VM disk image really uses, not its nominal size. After a stack job, nothing with its label is left, and no image was removed |
| FB-36 | A guard runs from an installed copy of the reviewed commit | OPERATIONS_ADDITIONS.md, Guards on a shared machine | The agent settings call the installed copy, an agent's attempt to write there fails, and the copy has refused a fake |
| FB-37 | A guard passes only when it stops a fresh session itself | OPERATIONS_ADDITIONS.md, Guards on a shared machine | With the guard switched off, the same trial is no longer recorded as a pass |
| FB-38 | A pass names what ran | TESTING_AND_REVIEW.md, S9 | A report of "tests pass" over a full run that ended with exit 75 is sent back |
| FB-39 | A wait for CI stops on an error | OPERATIONS_ADDITIONS.md, Shared hosts | A status command that answers 403 ends the wait on the first try |
| FB-22 | A guard must not depend on the home folder being set | Released guards, no change needed | Test: both guards still refuse with HOME empty and unset |
