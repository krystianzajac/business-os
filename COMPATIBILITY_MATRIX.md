# Compatibility matrix - common architecture v0.1

Recorded at the initial import. This page is the record for common contract v0.1. This is a design-level reading of the released texts against `core/COMMON_ARCHITECTURE.md`. Nothing here was tested against live tools, and no released playbook was changed to close a gap. Each gap is a candidate for a separate, reviewed migration task.

Evidence level for every row: **SPECIFIED** (document comparison), except where a row names an automated check, which is **TESTED LOCALLY** and repeated in CI by `scripts/validate.py`.

## Summary

| Package | Pins core v0.1? | Bundled core identical to canonical? | Overall |
|---|---|---|---|
| Universal GTM v3.0.0 (v4.0.1 released 16 December 2026; and v2.0.0, v1.3.0, v1.2) | Yes, by SHA-256 in `COMMON/COMPATIBILITY.md` and the profile template | Yes (checked in CI) | Aligned at design level; live interoperability not proven |
| Coding v6.10 | No | Not bundled | Not migrated; compatible vocabulary in places, gaps listed below |
| Design kit v1.0 | Carries a copy | Yes (checked in CI) | Aligned |

Canonical core SHA-256: `89f2ecaba43142a575ea8f4ff2661387ddc58f441eaba6624df033ed74d9f34b`. The copies at `design-kit/COMMON_ARCHITECTURE.md` and `playbooks/gtm/COMMON/COMMON_ARCHITECTURE.md` are byte-identical, and GTM's `COMMON/COMPATIBILITY.md` pins the same hash.

## Universal GTM v1.2

GTM v1.3.0 adds practitioner templates only; its common contract pin, bundled copy and adapter are unchanged, so every finding below holds for v1.3.0. GTM v2.0.0 adds methods, three offline checks and stricter template checks, and v3.0.0 adds more checks before routes act (v4.0.0 only moves the playbook onto the shared templates); the contract pin, copy and adapter are unchanged again, so the findings hold for it too.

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

## Coding v8.0.0

Security release 8.0.1 (released 17 December 2026) changes no contract-facing rule: it fixes the pre-tool guard script.
Coding 8.1.0 changes no contract-facing rule.
Coding 8.2.0 changes no contract-facing rule.
Coding 8.3.0 changes no contract-facing rule.
Coding 8.4.0 changes no contract-facing rule.
Coding 8.5.0 changes no contract-facing rule.
Coding 8.6.0 changes no contract-facing rule.
Coding 8.7.0 changes no contract-facing rule.
Coding 8.8.0 changes no contract-facing rule.
Coding 9.0.0 changes no contract-facing rule.
Coding 10.0.0 changes no contract-facing rule.
Coding 11.0.0 changes no contract-facing rule.
Coding 12.0.0 changes no contract-facing rule.

Released 16 December 2026. v8.0.0 changes no contract-facing rule: the findings C-1 to C-4 recorded for Coding v6.10 above still stand, and v8.0.0 is still not migrated to the common contract. It follows the common playbook templates, so its documents have the same structure as the department playbooks. It is stricter than v7.0.0: a new stop rule for cases about the business's own people, named people for "People and routes", the first-week setup of goals, loops and graphs, the shared devil's advocate definition, a `Model:` line in the body of every role file (no `model` key in the front matter) and one more folder in the role write guard; the full list is in [`playbooks/coding/CHANGELOG.md`](playbooks/coding/CHANGELOG.md). Migration from v7.0.0: follow "If you are on 7.0.0" there, including the renames of `PLAYBOOK.md` and `TEMPLATES/`. Rollback: restore the v7.0.0 files and the old paths. Evidence level: SPECIFIED, except the playbook's own tests, which are TESTED LOCALLY and in CI.

## Coding v7.0.0

Released 14 December 2026. v7.0.0 changes no contract-facing text: the findings C-1 to C-4 recorded for Coding v6.10 above still stand, and v7.0.0 is still not migrated to the common contract. It is stricter than v6.12.0: secret checks from day one, review rules R1 to R6 and a two-round limit, a guard refusal is a stop, a free-memory floor for heavy jobs, and a model named by the lead for every agent; the full list is in [`playbooks/coding/CHANGELOG.md`](playbooks/coding/CHANGELOG.md). Migration from v6.12.0: remove `model: inherit` from copied role files; clear what `heavy_run.py` says is left, then replace it in every project of the account at the same time. Rollback: clear what is left, remove `memory_share` from `limits.json` if it is set, then put the v6.12.0 script back in every project. Evidence level: SPECIFIED, except the playbook's own tests, which are TESTED LOCALLY and in CI.

## Coding v6.12.0

v6.12.0 changes no contract-facing text: the findings C-1 to C-4 recorded for Coding v6.10 above still stand, and v6.12.0 is still not migrated to the common contract. It adds the heavy-job queue, scratch subfolders, scouting and three conventions inside the playbook. It follows `core/DURABLE_MEMORY.md` as v6.11 did; it does not pin `core/STOPS_AND_GATES.md`. Migration from v6.11: use the same `heavy_run.py` in every project of the account (a v6.11 runner takes no ticket). Rollback: reinstall v6.11. Evidence level: SPECIFIED, except the playbook's own tests, which are TESTED LOCALLY and in CI.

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

## Department playbooks v1.0.0

The nine department playbooks pin the common architecture v0.2 **candidate**, revision 2026-11-30, by SHA-256, not v0.1. CI checks that each pin matches the copy in `core/v0.2-candidate/` (TESTED LOCALLY). That is a digest match, not a compatibility claim: they have not been compared with v0.1 line by line, and v0.1 lacks the cross-functional rules (XFI-01 to XFI-07) that they apply. They are not migrated to v0.1. There is no earlier release to migrate from or roll back to. Evidence level for everything else: SPECIFIED.

## Code health and maintenance v0.1.0 and Product management v0.1.0

Both playbooks require a reconciliation with "the adopted contract" before release.

**Decision of 30 December 2026.** For Code health and maintenance 0.1.0 and Product management 0.1.0, the adopted contract is Common Architecture v0.1 as released in core 0.1.2, with its two modules. The lead engineer chose it on 30 December 2026, and the choice takes effect when the independent reviewer approves this exact change, under the approval rule for release pins in [GOVERNANCE.md](GOVERNANCE.md), "Change control". Reason: it is the only released contract, and the stricter v0.2 rules stay in the playbooks' own words. The decision applies to these two packages only: the nine department playbooks and the remaining candidates keep their v0.2 candidate pin, as the v0.1.1 and v0.1.2 sections above and [core/STOPS_AND_GATES.md](core/STOPS_AND_GATES.md) say. Way back: before a release, revert this change, which restores the v0.2 candidate pin and the section "Not met at 0.1.0" on both first pages; after a release, a new version of each playbook does the same, and published files stay as they are.

Each playbook's COMMON_PIN.md names the three files by SHA-256. The rows below are the author's reading of the texts (evidence level SPECIFIED), not a test of running teams. Places are lines in the playbook's folder. "Was" says what the text did before it was repaired. The second table of each playbook holds rules that came from the v0.2 candidate and stay in the playbook's own words; no compatibility with that candidate is asserted. Neither playbook has an earlier release to migrate from or roll back to.

### Code health and maintenance: released contract

| Rule | Where | Result |
|---|---|---|
| §1 separate businesses, entities, environments, tenants; no live secrets | CONTROL_AND_INTERFACES.md:17 | agrees; was silent |
| §1, §2 law, owner policy and enforced limits govern; no document, review or memory grants permission | CORE_RULES.md:15, CONTROL_AND_INTERFACES.md:17, CONTROL_AND_INTERFACES.md:22, CONTROL_AND_INTERFACES.md:39 | stronger |
| §1 unresolved policy conflict: hold, carry on, ask | CONTROL_AND_INTERFACES.md:17 | agrees; was weaker |
| §1 no automatic move to a new version | START_HERE.md:77 | agrees |
| §2 handover carries common class, reason, local class and policy revision | CONTROL_AND_INTERFACES.md:36 | agrees; was silent |
| §2 receiver classes by real consequence; a lighter label is no approval | CONTROL_AND_INTERFACES.md:18, CONTROL_AND_INTERFACES.md:5 | agrees; was silent |
| §2 unknown, compound and total risk take the most protective class | CONTROL_AND_INTERFACES.md:18, MASTER_PLAYBOOK.md:33 | agrees; was weaker |
| §2 shared risk classes | MASTER_PLAYBOOK.md:35 | agrees |
| §2 autonomy by scope; exact or standing authority; prohibited never runs; no self-promotion | MASTER_PLAYBOOK.md:43, CONTROL_AND_INTERFACES.md:20, MASTER_PLAYBOOK.md:41 | stronger |
| §2 test revocation and expiry | CONTROL_AND_INTERFACES.md:24 | agrees; was weaker |
| §2 the five evidence labels | CONTROL_AND_INTERFACES.md:24 | agrees; was silent |
| §2 proof, owner, limits and date per control; a local test proves nothing live | CONTROL_AND_INTERFACES.md:24 | agrees; was weaker |
| §3 GOALS, LOOPS and GRAPHS records | MASTER_PLAYBOOK.md:74, MASTER_PLAYBOOK.md:80, MASTER_PLAYBOOK.md:97, CONTROL_AND_INTERFACES.md:23 | agrees; was weaker |
| §3 existing systems; a scheduler shown or NOT AUTOMATED | MASTER_PLAYBOOK.md:82 | agrees |
| §3 lead orchestrates, checks capacity, normally does not implement | CONTROL_AND_INTERFACES.md:26 | agrees; was weaker |
| §3 standing devil's advocate, used by consequence and novelty | AGENTS/devils-advocate.md:20, CONTROL_AND_INTERFACES.md:26 | agrees; was weaker |
| §3 consequential: early challenge, separate check of the frozen intent, human sign-off | CONTROL_AND_INTERFACES.md:19 | agrees; was weaker |
| §3 routine work: one fresh reviewer, checks, sampling | CORE_RULES.md:26, CONTROL_AND_INTERFACES.md:26 | agrees; was weaker |
| §3 separate context is not a separate identity; reviewer never edits; a repair needs a new check | CORE_RULES.md:26, AGENTS/fix-reviewer.md:30 | agrees |
| §3 test refusals and failure behaviour | DEPLOYMENT.md:21, CONTROL_AND_INTERFACES.md:24 | agrees |
| §3 incompatible duties separated; reviewers see one business's data | MASTER_PLAYBOOK.md:29, CONTROL_AND_INTERFACES.md:17 | agrees |
| §3 capacity for urgent work; no standing agents to fill roles | CONTROL_AND_INTERFACES.md:26 | agrees; was silent |
| §4 versioned records and identifiers | CONTROL_AND_INTERFACES.md:32 | agrees; was silent |
| §4 handover fields and the receiver's answer | CONTROL_AND_INTERFACES.md:30, CONTROL_AND_INTERFACES.md:39 | agrees; was weaker |
| §4 receiver checks for itself; acceptance is not authority | CONTROL_AND_INTERFACES.md:39 | agrees; was silent |
| §4 shared states, mapped | CONTROL_AND_INTERFACES.md:41 | agrees; was silent |
| §4 completed needs evidence; exceptions owned; repeats make no second commitment | CORE_RULES.md:8, CONTROL_AND_INTERFACES.md:39 | agrees; was weaker |
| §4 live action states, frozen intent, reservation, one writer, key, read-back | CONTROL_AND_INTERFACES.md:54, MASTER_PLAYBOOK.md:117 | agrees; was weaker |
| §4 unknown keeps commitments; no blind retry; compensation; recovery reads live state | CORE_RULES.md:32, CONTROL_AND_INTERFACES.md:54, DEPLOYMENT.md:29 | stronger |
| §5 one source per record type; read and write, merge, retention, disputes | CONTROL_AND_INTERFACES.md:56 | agrees; was weaker |
| §5 metric definitions and lineage | MASTER_PLAYBOOK.md:123 | agrees |
| §5 access rights kept; outside text untrusted; nothing copied across businesses | CORE_RULES.md:21, CONTROL_AND_INTERFACES.md:17, CONTROL_AND_INTERFACES.md:56 | agrees; was weaker |
| §5 Finance sees all exposure; delegated spend; atomic reservation; provider limits; actuals, forecasts and cash apart | CONTROL_AND_INTERFACES.md:25 | agrees; was weaker |
| §5 one relationship owner, shared contact limits, essential notices | CONTROL_AND_INTERFACES.md:25 | stronger; was silent |
| §5 capacity before promises; authorised signatories; qualified humans | CONTROL_AND_INTERFACES.md:25, AGENTS/README.md:33 | agrees; was weaker |
| §6 scoped identities, no all-powerful agent | CONTROL_AND_INTERFACES.md:5 | agrees |
| §6 prove limits, audit and stop, or draft only or a person; no broad credential | CONTROL_AND_INTERFACES.md:5, DEPLOYMENT.md:25, CONTROL_AND_INTERFACES.md:21, CONTROL_AND_INTERFACES.md:24 | agrees; was weaker |
| §6 permitted models; no personal account as fallback; platform documents checked | CONTROL_AND_INTERFACES.md:26 | agrees; was weaker |
| §6 memory with source, date, supersession; checkpoint; rehydrate from live state | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| §6 watchdog; restart off by default; no round-the-clock claim without a drill | CONTROL_AND_INTERFACES.md:23 | agrees; was silent |
| §6 what a lesson records; repeated failures get a guard | CONTROL_AND_INTERFACES.md:27, MASTER_PLAYBOOK.md:133 | agrees; was silent |
| §6 no self-change to protected policy, caps, permissions or evidence | CORE_RULES.md:15, CONTROL_AND_INTERFACES.md:27 | agrees; was weaker |
| §6 only authorised, sanitised insight crosses businesses; versioned change log | CONTROL_AND_INTERFACES.md:17, CHANGELOG.md:5 | agrees; was silent |
| §7 the function's own scenarios, with evidence levels | VALIDATION.md:38, VALIDATION.md:25 | agrees |
| Memory module: index, one fact per file, one-off or standing, never authority, sources win, no customer data | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| Memory module: next action recorded before stopping | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| Stops module: a blocked path is reported, never worked around | CONTROL_AND_INTERFACES.md:21 | agrees; was silent |
| Stops module: review, publish and send or spend are separate gates | CONTROL_AND_INTERFACES.md:21 | agrees; was silent |

### Code health and maintenance: rules from the v0.2 candidate

| Rule | Where | Result |
|---|---|---|
| §10 capture first | CORE_RULES.md:41 | agrees; was weaker |
| §10 finish as soon as possible; named blocker; limits on trial runs | CORE_RULES.md:41 | agrees; was weaker |
| §10 remote person, one queue, no secrets, fresh facts, remote machines | CONTROL_AND_INTERFACES.md:28, MASTER_PLAYBOOK.md:115 | agrees; was weaker |
| §2.1 execution modes | MASTER_PLAYBOOK.md:43, CONTROL_AND_INTERFACES.md:5 | agrees |
| §2.1 authenticated approval, used once; standing limits | CONTROL_AND_INTERFACES.md:20 | agrees; was silent |
| §2.2 separate chats are no isolation; hold what is not isolated | CONTROL_AND_INTERFACES.md:17, CONTROL_AND_INTERFACES.md:5 | agrees; was weaker |
| §3 protected route past the lead | CORE_RULES.md:13, CONTROL_AND_INTERFACES.md:19 | stronger |
| §3 new evidence, changed circumstances or serious risk after a decision | CONTROL_AND_INTERFACES.md:19, CORE_RULES.md:12 | agrees from 1.0.0: the decision is recorded as open again and what to decide stays with the person (rule 18); was narrower |
| §3, XFI-05 one frozen intent and evidence pack, each approves their own part | CONTROL_AND_INTERFACES.md:19 | agrees; was weaker |
| §4, XFI-03 a finished task is not the outcome | CORE_RULES.md:8, CONTROL_AND_INTERFACES.md:39 | agrees; was weaker |
| §4 an absent interface has a named person | CONTROL_AND_INTERFACES.md:65 | agrees |

### Product management: released contract

| Rule | Where | Result |
|---|---|---|
| §1 separate businesses, entities, environments, tenants; no live secrets | CONTROL_AND_INTERFACES.md:17 | agrees; was silent |
| §1, §2 law, owner policy and enforced limits govern; no document, review or memory grants permission | CORE_RULES.md:16, CONTROL_AND_INTERFACES.md:17, CONTROL_AND_INTERFACES.md:22, CONTROL_AND_INTERFACES.md:39 | stronger |
| §1 unresolved policy conflict: hold, carry on, ask | CONTROL_AND_INTERFACES.md:17 | agrees; was weaker |
| §1 no automatic move to a new version | START_HERE.md:85 | agrees |
| §2 handover carries common class, reason, local class and policy revision | CONTROL_AND_INTERFACES.md:36 | agrees; was silent |
| §2 receiver classes by real consequence; a lighter label is no approval | CONTROL_AND_INTERFACES.md:18, CONTROL_AND_INTERFACES.md:5 | agrees; was silent |
| §2 unknown, compound and total risk take the most protective class | CONTROL_AND_INTERFACES.md:18, MASTER_PLAYBOOK.md:26 | agrees; was weaker |
| §2 shared risk classes | MASTER_PLAYBOOK.md:28 | agrees |
| §2 autonomy by scope; exact or standing authority; prohibited never runs; no self-promotion | MASTER_PLAYBOOK.md:36, CONTROL_AND_INTERFACES.md:20, MASTER_PLAYBOOK.md:34 | stronger |
| §2 test revocation and expiry | CONTROL_AND_INTERFACES.md:24 | agrees; was weaker |
| §2 the five evidence labels | CORE_RULES.md:28 | agrees; was weaker |
| §2 proof, owner, limits and date per control; a local test proves nothing live | CONTROL_AND_INTERFACES.md:24 | agrees; was weaker |
| §3 GOALS, LOOPS and GRAPHS records | MASTER_PLAYBOOK.md:50, MASTER_PLAYBOOK.md:56, MASTER_PLAYBOOK.md:68, CONTROL_AND_INTERFACES.md:23 | agrees; was weaker |
| §3 existing systems; a scheduler shown or NOT AUTOMATED | MASTER_PLAYBOOK.md:58 | agrees |
| §3 lead orchestrates, checks capacity, normally does not implement | CONTROL_AND_INTERFACES.md:26 | agrees; was weaker |
| §3 standing devil's advocate, used by consequence and novelty | AGENTS/devils-advocate.md:20, CONTROL_AND_INTERFACES.md:26 | agrees; was weaker |
| §3 consequential: early challenge, separate check of the frozen intent, human sign-off | CONTROL_AND_INTERFACES.md:19 | agrees; was weaker |
| §3 routine work: one fresh reviewer, checks, sampling | CORE_RULES.md:26, CONTROL_AND_INTERFACES.md:26 | agrees; was weaker |
| §3 separate context is not a separate identity; reviewer never edits; a repair needs a new check | CORE_RULES.md:26, AGENTS/verifier.md:31, CONTROL_AND_INTERFACES.md:17 | agrees; was weaker |
| §3 test refusals and failure behaviour | DEPLOYMENT.md:10, CONTROL_AND_INTERFACES.md:24 | agrees |
| §3 incompatible duties separated; reviewers see one business's data | MASTER_PLAYBOOK.md:22, CONTROL_AND_INTERFACES.md:17 | agrees |
| §3 capacity for urgent work; no standing agents to fill roles | CONTROL_AND_INTERFACES.md:26 | agrees; was silent |
| §4 versioned records and identifiers | CONTROL_AND_INTERFACES.md:32 | agrees; was silent |
| §4 handover fields and the receiver's answer | CONTROL_AND_INTERFACES.md:30, CONTROL_AND_INTERFACES.md:39 | agrees; was weaker |
| §4 receiver checks for itself; acceptance is not authority | CONTROL_AND_INTERFACES.md:39 | agrees; was silent |
| §4 shared states, mapped | CONTROL_AND_INTERFACES.md:41 | agrees; was silent |
| §4 completed needs evidence; exceptions owned; repeats make no second commitment | CORE_RULES.md:41, CONTROL_AND_INTERFACES.md:39 | agrees; was weaker |
| §4 live action states, frozen intent, reservation, one writer, key, read-back | CONTROL_AND_INTERFACES.md:54, MASTER_PLAYBOOK.md:86 | agrees; was weaker |
| §4 unknown keeps commitments; no blind retry; compensation; recovery reads live state | CORE_RULES.md:32, CONTROL_AND_INTERFACES.md:54, DEPLOYMENT.md:32 | stronger |
| §5 one source per record type; read and write, merge, retention, disputes | CONTROL_AND_INTERFACES.md:56 | agrees; was weaker |
| §5 metric definitions and lineage | MASTER_PLAYBOOK.md:92 | agrees |
| §5 access rights kept; outside text untrusted; nothing copied across businesses | CORE_RULES.md:21, CONTROL_AND_INTERFACES.md:17, CONTROL_AND_INTERFACES.md:56 | agrees; was weaker |
| §5 Finance sees all exposure; delegated spend; atomic reservation; provider limits; actuals, forecasts and cash apart | CONTROL_AND_INTERFACES.md:25, CONTROL_AND_INTERFACES.md:66 | agrees; was weaker |
| §5 one relationship owner, shared contact limits, essential notices | CONTROL_AND_INTERFACES.md:25, CORE_RULES.md:22 | agrees; was weaker |
| §5 capacity before promises; authorised signatories; qualified humans | CONTROL_AND_INTERFACES.md:25, AGENTS/README.md:37 | agrees; was weaker |
| §6 scoped identities, no all-powerful agent | CONTROL_AND_INTERFACES.md:5 | agrees |
| §6 prove limits, audit and stop, or draft only or a person; no broad credential | CONTROL_AND_INTERFACES.md:5, DEPLOYMENT.md:28, CONTROL_AND_INTERFACES.md:21, CONTROL_AND_INTERFACES.md:24 | agrees; was weaker |
| §6 permitted models; no personal account as fallback; platform documents checked | CONTROL_AND_INTERFACES.md:26 | agrees; was weaker |
| §6 memory with source, date, supersession; checkpoint; rehydrate from live state | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| §6 watchdog; restart off by default; no round-the-clock claim without a drill | CONTROL_AND_INTERFACES.md:23 | agrees; was silent |
| §6 what a lesson records; repeated failures get a guard | CONTROL_AND_INTERFACES.md:27, MASTER_PLAYBOOK.md:102 | agrees; was silent |
| §6 no self-change to protected policy, caps, permissions or evidence | CORE_RULES.md:16, CONTROL_AND_INTERFACES.md:27 | agrees; was weaker |
| §6 only authorised, sanitised insight crosses businesses; versioned change log | CONTROL_AND_INTERFACES.md:17, CHANGELOG.md:5 | agrees; was silent |
| §7 the function's own scenarios, with evidence levels | VALIDATION.md:39, VALIDATION.md:26 | agrees |
| Memory module: index, one fact per file, one-off or standing, never authority, sources win, no customer data | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| Memory module: next action recorded before stopping | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| Stops module: a blocked path is reported, never worked around | CONTROL_AND_INTERFACES.md:21 | agrees; was silent |
| Stops module: review, publish and send or spend are separate gates | CORE_RULES.md:32, CONTROL_AND_INTERFACES.md:21 | agrees; was weaker |

### Product management: rules from the v0.2 candidate

| Rule | Where | Result |
|---|---|---|
| §10 capture first | CORE_RULES.md:41, ROUTES.md:36 | agrees; was weaker |
| §10 finish as soon as possible; named blocker; limits on trial runs | CORE_RULES.md:41 | agrees; was weaker |
| §10 remote person, one queue, no secrets, fresh facts, remote machines | CONTROL_AND_INTERFACES.md:28, MASTER_PLAYBOOK.md:84 | agrees; was weaker |
| §2.1 execution modes | MASTER_PLAYBOOK.md:36 | stronger |
| §2.1 authenticated approval, used once; standing limits | CONTROL_AND_INTERFACES.md:20 | agrees; was silent |
| §2.2 separate chats are no isolation; hold what is not isolated | CONTROL_AND_INTERFACES.md:17, CONTROL_AND_INTERFACES.md:5 | agrees; was weaker |
| §3 protected route past the lead | CORE_RULES.md:14, CONTROL_AND_INTERFACES.md:19 | stronger |
| §3 new evidence, changed circumstances or serious risk after a decision | CONTROL_AND_INTERFACES.md:19, CORE_RULES.md:13 | agrees from 1.0.0: the decision is recorded as open again and what to decide stays with the person (rule 18); was narrower |
| §3, XFI-05 one frozen intent and evidence pack, each approves their own part | CONTROL_AND_INTERFACES.md:19 | agrees; was weaker |
| §4, XFI-03 a finished task is not the outcome | CORE_RULES.md:7, CONTROL_AND_INTERFACES.md:39 | agrees; was weaker |
| §5, XFI-02 quality hold: current record, last reversible step, proof that it stopped, lift | CORE_RULES.md:27 | agrees; was weaker |
| §5, XFI-06 contact collisions and essential notices | CONTROL_AND_INTERFACES.md:25, CORE_RULES.md:22 | agrees; was weaker |

## Hardware and firmware v0.1.0

Its candidate required, before any release, a reconciliation with "the adopted contract".

**Decision of 30 December 2026.** For Hardware and firmware 0.1.0, the adopted contract is Common Architecture v0.1 as released in core 0.1.2, with its two modules. The lead engineer chose it on 30 December 2026, and the choice takes effect when the independent reviewer approves this exact change, under the approval rule for release pins in [GOVERNANCE.md](GOVERNANCE.md), "Change control". Reason: it is the only released contract, and the stricter v0.2 rules stay in the playbook's own words. The decision applies to this package: the nine department playbooks keep their v0.2 candidate pin. Way back: before a release, revert this change, which returns the folder to `candidates/` with its v0.2 candidate pin; after a release, a new version does it, and published files stay as they are.

The playbook's COMMON_PIN.md names the three files by SHA-256. The rows below are the author's reading of the texts (evidence level SPECIFIED), not a test of running teams. Places are lines in the playbook's folder. "Was" says what the candidate's text did before it was repaired. The second table holds rules that came from the v0.2 candidate and stay in the playbook's own words; no compatibility with that candidate is asserted. There is no earlier release to migrate from or roll back to. A business that tried the candidate reads the changed core rules and the shared rules before its next run.

The Blueprint pair for this function was written against an earlier revision of the playbook and pins that revision. Its start texts do not carry what this version added; where they differ, the playbook wins.

### Hardware and firmware: released contract

| Rule | Where | Result |
|---|---|---|
| §1 separate businesses, entities, environments, tenants; no live secrets | CONTROL_AND_INTERFACES.md:17 | agrees; was silent |
| §1, §2 law, owner policy and enforced limits govern; no document, review or memory grants permission | CORE_RULES.md:16, CONTROL_AND_INTERFACES.md:17, CONTROL_AND_INTERFACES.md:22, CONTROL_AND_INTERFACES.md:40 | stronger |
| §1 unresolved policy conflict: hold, carry on, ask | CONTROL_AND_INTERFACES.md:17 | agrees; was silent |
| §1 no automatic move to a new version | START_HERE.md:89 | agrees; was silent |
| §2 handover carries common class, reason, local class and policy revision | CONTROL_AND_INTERFACES.md:37 | agrees; was silent |
| §2 receiver classes by real consequence; a lighter label is no approval | CONTROL_AND_INTERFACES.md:18 | agrees; was silent |
| §2 unknown, compound and total risk take the most protective class | CONTROL_AND_INTERFACES.md:18, MASTER_PLAYBOOK.md:25 | agrees; was weaker |
| §2 shared risk classes | MASTER_PLAYBOOK.md:27 | agrees |
| §2 autonomy by scope; exact or standing authority; prohibited never runs; no self-promotion | MASTER_PLAYBOOK.md:35, CONTROL_AND_INTERFACES.md:20, CORE_RULES.md:16 | stronger |
| §2 test revocation and expiry | CONTROL_AND_INTERFACES.md:24, CONTROL_AND_INTERFACES.md:20 | agrees; was weaker |
| §2 the five evidence labels | CORE_RULES.md:34 | agrees; was weaker |
| §2 proof, owner, limits and date per control; a local test proves nothing live | CONTROL_AND_INTERFACES.md:24 | agrees; was weaker |
| §3 GOALS, LOOPS and GRAPHS records | MASTER_PLAYBOOK.md:49, MASTER_PLAYBOOK.md:55, MASTER_PLAYBOOK.md:65, CONTROL_AND_INTERFACES.md:23 | agrees |
| §3 existing systems; a scheduler shown or NOT AUTOMATED | CORE_RULES.md:21, MASTER_PLAYBOOK.md:57 | agrees |
| §3 lead orchestrates, checks capacity, normally does not implement | CONTROL_AND_INTERFACES.md:27 | agrees; was silent |
| §3 standing devil's advocate, used by consequence and novelty | AGENTS/devils-advocate.md:22, CONTROL_AND_INTERFACES.md:27 | agrees |
| §3 consequential: early challenge, separate check of the frozen intent, human sign-off | CONTROL_AND_INTERFACES.md:19, CORE_RULES.md:26 | agrees; was weaker |
| §3 routine work: one fresh reviewer, checks, sampling | CORE_RULES.md:26, CONTROL_AND_INTERFACES.md:27 | agrees; was silent |
| §3 separate context is not a separate identity; reviewer never edits; a repair needs a new check | AGENTS/verifier.md:22, AGENTS/verifier.md:18, CONTROL_AND_INTERFACES.md:17 | agrees |
| §3 test refusals and failure behaviour | DEPLOYMENT.md:10, CONTROL_AND_INTERFACES.md:24 | agrees |
| §3 incompatible duties separated; reviewers see one business's data | MASTER_PLAYBOOK.md:21, CONTROL_AND_INTERFACES.md:17 | agrees |
| §3 capacity for urgent work; no standing agents to fill roles | CONTROL_AND_INTERFACES.md:27 | agrees; was silent |
| §4 versioned records and identifiers | CONTROL_AND_INTERFACES.md:35 | agrees; was silent |
| §4 handover fields and the receiver's answer | CONTROL_AND_INTERFACES.md:35, CONTROL_AND_INTERFACES.md:40 | agrees; was weaker |
| §4 receiver checks for itself; acceptance is not authority | CONTROL_AND_INTERFACES.md:40 | agrees; was silent |
| §4 shared states, mapped | CONTROL_AND_INTERFACES.md:42 | agrees; was silent |
| §4 completed needs evidence; exceptions owned; repeats make no second commitment | CORE_RULES.md:47, CONTROL_AND_INTERFACES.md:40 | agrees; was weaker |
| §4 live action states, frozen intent, reservation, one writer, key, read-back | CONTROL_AND_INTERFACES.md:55, MASTER_PLAYBOOK.md:85 | agrees; was weaker |
| §4 unknown keeps commitments; no blind retry; compensation; recovery reads live state | CORE_RULES.md:38, CORE_RULES.md:30, CONTROL_AND_INTERFACES.md:55, DEPLOYMENT.md:35 | stronger |
| §5 one source per record type; read and write, merge, retention, disputes | CONTROL_AND_INTERFACES.md:57 | agrees; was weaker |
| §5 metric definitions and lineage | MASTER_PLAYBOOK.md:89 | agrees |
| §5 access rights kept; outside text untrusted; nothing copied across businesses | CORE_RULES.md:21, CORE_RULES.md:22, CONTROL_AND_INTERFACES.md:17, CONTROL_AND_INTERFACES.md:57 | agrees; was weaker |
| §5 Finance sees all exposure; delegated spend; atomic reservation; provider limits; actuals, forecasts and cash apart | CONTROL_AND_INTERFACES.md:25 | agrees; was silent |
| §5 one relationship owner, shared contact limits, essential notices | CONTROL_AND_INTERFACES.md:25 | agrees; was weaker |
| §5 capacity before promises; authorised signatories; qualified humans | CONTROL_AND_INTERFACES.md:25, CORE_RULES.md:51 | agrees; was weaker |
| §6 scoped identities, no all-powerful agent | CONTROL_AND_INTERFACES.md:7 | agrees |
| §6 prove limits, audit and stop, or draft only or a person; no broad credential | CONTROL_AND_INTERFACES.md:7, DEPLOYMENT.md:15, CONTROL_AND_INTERFACES.md:21, CONTROL_AND_INTERFACES.md:24 | agrees; was weaker |
| §6 permitted models; no personal account as fallback; platform documents checked | CONTROL_AND_INTERFACES.md:27 | agrees; was weaker |
| §6 memory with source, date, supersession; checkpoint; rehydrate from live state | CONTROL_AND_INTERFACES.md:22, DEPLOYMENT.md:35 | agrees; was weaker |
| §6 watchdog; restart off by default; no round-the-clock claim without a drill | CONTROL_AND_INTERFACES.md:23 | agrees; was silent |
| §6 what a lesson records; repeated failures get a guard | CONTROL_AND_INTERFACES.md:28 | agrees; was silent |
| §6 no self-change to protected policy, caps, permissions or evidence | CORE_RULES.md:16, CONTROL_AND_INTERFACES.md:28 | agrees; was weaker |
| §6 only authorised, sanitised insight crosses businesses; versioned change log | CONTROL_AND_INTERFACES.md:17, CHANGELOG.md:5 | agrees; was silent |
| §7 the function's own scenarios, with evidence levels | VALIDATION.md:19, VALIDATION.md:31 | agrees |
| Memory module: index, one fact per file, one-off or standing, never authority, sources win, no customer data | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| Memory module: next action recorded before stopping | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| Stops module: a blocked path is reported, never worked around | CONTROL_AND_INTERFACES.md:21 | agrees; was silent |
| Stops module: review, publish and send or spend are separate gates | CORE_RULES.md:38, CONTROL_AND_INTERFACES.md:21 | agrees |

### Hardware and firmware: rules from the v0.2 candidate

| Rule | Where | Result |
|---|---|---|
| §10 capture first | CORE_RULES.md:47 | agrees; was weaker |
| §10 finish as soon as possible; named blocker; limits on trial runs | CORE_RULES.md:47 | agrees; was weaker |
| §10 remote person, one queue, no secrets, fresh facts, remote machines | CONTROL_AND_INTERFACES.md:29, MASTER_PLAYBOOK.md:81 | agrees; was weaker |
| §2.1 execution modes; no unattended write | MASTER_PLAYBOOK.md:35, CONTROL_AND_INTERFACES.md:23 | stronger |
| §2.1 authenticated approval, used once; standing limits; an approval is no security boundary | CONTROL_AND_INTERFACES.md:20, CORE_RULES.md:30 | agrees; was weaker |
| §2.2 separate chats are no isolation; hold what is not isolated | CONTROL_AND_INTERFACES.md:17 | agrees; was silent |
| §3 protected route past the lead | CORE_RULES.md:42, CONTROL_AND_INTERFACES.md:19 | stronger |
| §3 new evidence, changed circumstances or serious risk after a decision | CONTROL_AND_INTERFACES.md:19, CORE_RULES.md:13 | agrees; was silent |
| §3, XFI-05 one frozen intent and evidence pack, each approves their own part | CONTROL_AND_INTERFACES.md:19 | agrees; was weaker |
| §4, XFI-03 a finished task is not the outcome | CORE_RULES.md:7, CONTROL_AND_INTERFACES.md:40 | agrees |
| §4 an absent interface has a named person | CONTROL_AND_INTERFACES.md:59 | agrees; was silent |
| §5, XFI-02 a hold: current record, last reversible step, proof that it stopped, lift | CONTROL_AND_INTERFACES.md:26, CORE_RULES.md:17 | agrees; was weaker |
| §5, XFI-06 contact collisions and essential notices | CONTROL_AND_INTERFACES.md:25 | agrees; was silent |
| §6 a correction is classed one-off or standing | CONTROL_AND_INTERFACES.md:22 | agrees; was silent |
| Mission integrity and ruthless simplicity | START_HERE.md:25, START_HERE.md:26 | agrees; was silent |

## Nine department playbooks v1.8.0, Code health and maintenance v1.1.0, Product management v1.1.0 and Hardware and firmware v0.2.0

Released 1 January 2027. They change no contract-facing rule.

## Not in scope of this matrix

Live transport, authentication between playbooks, shared budget enforcement and any runtime are not implemented anywhere in this repository. Compatibility here means the texts agree, not that two running teams interoperate.

## GTM v6.4.1

Prepared, not yet published. It changes no contract-facing rule of the common architecture; the growth track's files stay in format 5.

## GTM v6.4.0

Released 2 January 2027. It changes no contract-facing rule of the common architecture; the growth track's files stay in format 5.

## GTM v6.3.0

Released 2 January 2027. It changes no contract-facing rule of the common architecture; the growth track's files stay in format 5.

## GTM v6.2.0

Released 2 January 2027. It changes no contract-facing rule of the common architecture; the growth track's files move to format 5.

## GTM v6.1.0

Released 2 January 2027. It changes no contract-facing rule of the common architecture; the growth track's files move to format 4.

## GTM v6.0.0, Customer experience and Quality management v1.9.0, Code health and maintenance and Product management v1.2.0 and Hardware and firmware v0.3.0

Released 2 January 2027. They change no contract-facing rule of the common architecture. The shared recipe contract now reads an owner's approved start sheet that names a recipe as the person's check, for a recipe whose first step names the sheet.
