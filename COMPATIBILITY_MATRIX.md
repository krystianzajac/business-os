# Compatibility matrix - common architecture v0.1

Recorded at the initial import. This page is the record for common contract v0.1. This is a design-level reading of the released texts against `core/COMMON_ARCHITECTURE.md`. Nothing here was tested against live tools, and no released playbook was changed to close a gap. Each gap is a candidate for a separate, reviewed migration task.

Evidence level for every row: **SPECIFIED** (document comparison), except where a row names an automated check, which is **TESTED LOCALLY** and repeated in CI by `scripts/validate.py`.

## Summary

| Package | Pins core v0.1? | Bundled core identical to canonical? | Overall |
|---|---|---|---|
| Universal GTM v1.3.0 (and v1.2) | Yes, by SHA-256 in `COMMON/COMPATIBILITY.md` and the profile template | Yes (checked in CI) | Aligned at design level; live interoperability not proven |
| Coding v6.10 | No | Not bundled | Not migrated; compatible vocabulary in places, gaps listed below |
| Design kit v1.0 | Carries a copy | Yes (checked in CI) | Aligned |

Canonical core SHA-256: `89f2ecaba43142a575ea8f4ff2661387ddc58f441eaba6624df033ed74d9f34b`. The copies at `design-kit/COMMON_ARCHITECTURE.md` and `playbooks/gtm/COMMON/COMMON_ARCHITECTURE.md` are byte-identical, and GTM's `COMMON/COMPATIBILITY.md` pins the same hash.

## Universal GTM v1.2

GTM v1.3.0 adds practitioner templates only; its common contract pin, bundled copy and adapter are unchanged, so every finding below holds for v1.3.0.

| Core section | GTM v1.2 | Finding |
|---|---|---|
| §2 risk crosswalk | `COMMON/COMPATIBILITY.md` maps T0 to T4 onto INTERNAL_LOW to PROHIBITED, and states the mapping is not a grant of permission | Matches |
| §2 evidence levels | Uses the five labels exactly | Matches |
| §4 task states | Full mapping table from GTM states to the shared states; live-action states kept separate | Matches |
| §4 handover record | `TEMPLATES/CROSS_FUNCTIONAL_HANDOVER.md` | Present |
| §7 acceptance scenarios | 18 common-architecture cases are specified and not executed | Gap by design: no live run |
| Offline checks | `reference_checks.py` and `control_plane_checks.py` | TESTED LOCALLY: all pass here and in CI |

**G-1 (documentation, low).** The core v0.1 text names "Universal GTM v1.1" as its reference edition and heads its crosswalk column "GTM v1.1", while the imported release is v1.2. GTM's own `COMMON/COMPATIBILITY.md` says the snapshot "references the historical v1.1 baseline intentionally". No change made; a later core revision could name v1.2.

## Coding v6.10

Coding v6.10 does not reference the common contract, has no `COMMON/` folder and no compatibility document. That is consistent with the core's own rule to "preserve existing functioning controls until a separately reviewed migration proves equivalence or improvement"; the Coding migration is a separate task.

| Core section | Coding v6.10 | Finding |
|---|---|---|
| §2 evidence levels | `CONTROL/STATUS_GLOSSARY.json` lists the same five labels | Matches |
| §2 risk crosswalk | `CORE_RULES.md` rule 5: T1 security, tenancy, money, customer data, infrastructure, governance; T2 bounded work; T3 deterministic | Consistent with the core's Coding column |
| §2 semantic class on handover | Coding records local T-numbers only | **C-1:** no semantic class or rationale is emitted with a cross-function handover |
| §4 task states | `input_agent_states`: READY, RUNNING, BLOCKED, PAUSED, DONE, FAILED, IDLE; stop words VERIFIED, FAILED, LIMIT_REACHED and others | **C-2:** no mapping table to the shared states; IDLE and LIMIT_REACHED have no shared equivalent and there is no `cancelled` |
| §4 handover record | No cross-functional handover template | **C-3:** missing |
| §4 live-action states | Release statuses (for example RELEASE_ENFORCED, RELEASE_NOT_ENFORCED) | **C-4:** no mapping to prepared ... reconciled |
| §6 optional host restart | `OPERATIONS/HOST_REBOOT_AND_RESUME.md`: disabled by default, supervised outside the lead session, recovery proved first, single exact privileged command | Consistent |
| Offline tests | `python3 -I -m unittest discover -s CONTROL/tests` from the package root | TESTED LOCALLY: the suite passes here and in CI |

## Coding v6.12.0

v6.12.0 changes no contract-facing text: the findings C-1 to C-4 recorded for Coding v6.10 above still stand, and v6.12.0 is still not migrated to the common contract. It adds the heavy-job queue, scratch subfolders, scouting and three conventions inside the playbook. It follows `core/DURABLE_MEMORY.md` as v6.11 did; it does not pin `core/STOPS_AND_GATES.md`. Migration from v6.11: use the same `heavy_run.py` in every project of the account (a v6.11 runner takes no ticket). Rollback: reinstall v6.11. Evidence level: SPECIFIED, except the playbook's own tests, which are TESTED LOCALLY and in CI.

## Common architecture v0.1.3

v0.1.3 adds [`core/WEEKLY_RETRO.md`](core/WEEKLY_RETRO.md) beside the two earlier modules, pinned and required in the same way.

| Package | Effect of v0.1.3 | Migration |
|---|---|---|
| Coding v6.12.0, GTM v1.3.0, design kit v1.0 | Unaffected; released files unchanged and exempt from the section | The Coding section waits in `candidates/coding-6.13` and moves into the playbook at release; GTM 1.4 adds its own |
| The nine department candidates | Pin the module in `packages.json` (`core_modules`) and, in a section with their own failure signals and metric, in `MASTER_PLAYBOOK.md`; their v0.2 candidate pin is unchanged | Done in this change. A later change to the module fails `scripts/check_candidate.py` until each playbook re-pins it on purpose |

Rollback: set the core back to v0.1.2, remove the module and its entry, and remove each playbook's section, its `core_modules` entry and the section check. Evidence level: SPECIFIED, except the pin checks and the recipe's form checker, which are TESTED LOCALLY.

## Common architecture v0.1.2

v0.1.2 adds [`core/STOPS_AND_GATES.md`](core/STOPS_AND_GATES.md) beside the v0.1.1 module, pinned and required in the same way. Effect and migration are as for v0.1.1: no released package changes, and candidates keep their v0.2 pin and may add the module as a separate pin in their own reviewed change. Rollback: set the core back to v0.1.1 and remove the module and its entry.

## Common architecture v0.1.1

v0.1.1 adds one module, [`core/DURABLE_MEMORY.md`](core/DURABLE_MEMORY.md), pinned by its own SHA-256 in `releases.json` and checked in CI. `core/COMMON_ARCHITECTURE.md` is unchanged, so every v0.1 pin and bundled copy stays valid.

| Package | Effect of v0.1.1 | Migration |
|---|---|---|
| Coding v6.11 | Source of the rule (`OPERATIONS/DURABLE_MEMORY.md`); already consistent | None |
| GTM v1.2, design kit v1.0 | Pin v0.1; unaffected | None |
| Candidates | Keep their v0.2 candidate pin; unaffected unless they adopt the module | Optional, in their own reviewed change: add the module as a separate pin beside the unchanged v0.2 pin, read it at start, map their memory text to its five points, keep stricter local rules. Rollback removes only the module pin |

Rollback for this repository: set the core back to v0.1 in `releases.json` and remove the module and its entry. The validator requires exactly the modules its version names, so a v0.1.1 inventory without the module entry fails. Evidence level: SPECIFIED, except the pin check, which is TESTED LOCALLY.

## Not in scope of this matrix

Live transport, authentication between playbooks, shared budget enforcement and any runtime are not implemented anywhere in this repository. Compatibility here means the texts agree, not that two running teams interoperate.
