# Quarterly access review

Executes the periodic review in routes IT02 (humans) and IT03 (agents), and the access rules of IT10 for knowledge search. Scope comes from [ASSET_AND_SAAS_REGISTER.md](ASSET_AND_SAAS_REGISTER.md); approved baselines come from role profiles and [AGENT_CREDENTIAL_ISSUANCE_RECORD.md](AGENT_CREDENTIAL_ISSUANCE_RECORD.md); removals run through [JOINER_MOVER_LEAVER_CHECKLIST.md](JOINER_MOVER_LEAVER_CHECKLIST.md).

## Purpose

Show, from the providers themselves, who and what can actually reach each important system, and compare that with the last approved baseline. The output is a list of confirmed access, access to remove, and decisions for owners, with evidence a second reviewer can repeat.

The review compares against the last approved baseline, not against last quarter's actual access (Boiling Frog Protocol, CORE_RULES rule 9). Small additions that each looked reasonable are how a narrow agent becomes an administrator. Every permission is read back from the provider at the time of the review, never taken from memory, a previous report, an agent's own description of its scope, or the issuance record alone (ADR-034).

## When to use (and when not)

Use it:

- quarterly for tier-one systems (identity provider, code host, cloud, production data, finance and payroll systems, backup store) and every agent identity;
- after an incident that involved access, a restore, a provider change or a reorganisation;
- monthly as a smaller sample for the highest-risk grants (admins, agents with write, break-glass accounts).

Do not use it:

- as the leaver process. A missed leaver found in review is a finding, and the fix runs through IT02 at once;
- to grant access. Reviews only confirm or remove; any addition is a separate request;
- to have an identity review itself. The reviewer is never the grantee, and an agent never reviews its own runtime's access.

## Inputs and evidence

| Input | Source | Read-back rule |
|---|---|---|
| Human accounts, groups, admin roles | Identity provider export | Exported during the review window, with as-of time |
| App and service identities, installations, scopes | Code host installation settings, cloud IAM, issuer audit log | Exported during the review window |
| SaaS roles | Each SaaS admin console | Exported or screenshotted by the reviewer, not by the grantee |
| Agent scopes | Issuer audit log and provider installation settings | Compared with the issuance record's approved scope |
| Knowledge search sources and access mode | Search tool configuration | Confirm source-system access is enforced at query time |
| Approved baselines | Role profiles, issuance records, approved exceptions | Last approved version, with approval reference |
| Activity | Sign-in and token use logs | Last use date per grant |

## Template

### 1. Review header

| Field | Entry |
|---|---|
| Quarter and entity | |
| Systems in scope (asset IDs) | |
| Exports taken (system, time, by whom) | |
| Preparer (agent identity) | |
| Independent reviewer (not a grantee of the access under review) | |
| Decision owners per system | |

### 2. Access lines (spreadsheet columns)

| Column | Heading | Rule |
|---|---|---|
| A | System (asset ID) | |
| B | Identity | Role for humans; identity reference for agents |
| C | Identity type | Human, contractor, agent, service, break-glass |
| D | Actual permission (from export) | Exactly as the provider shows it |
| E | Approved baseline permission | From role profile or issuance record, with reference |
| F | Difference | `=IF(D2=E2,"MATCH","DRIFT")`, then describe |
| G | Last used | From log; "never" is allowed |
| H | Owner decision | Keep, remove, narrow, approve as new baseline (I3 for widening) |
| I | Decided by and date | Owner, not the grantee |
| J | Action reference | JML or IT03 change ticket |
| K | Removal verified | Read-back or denial reference |

### 3. Agent-specific checks

| # | Check | Result |
|---|---|---|
| A1 | Every agent identity maps to exactly one runtime in the register | |
| A2 | No agent runtime uses a human account, shared credential or shared commit identity | |
| A3 | Actual scope is equal to or narrower than the issuance record | |
| A4 | Token lifetime and issuer match the issuance policy | |
| A5 | Isolation profile in the record was proven and is still true (host, OS user, container unchanged) | |
| A6 | Revocation drill evidence is less than one quarter old | |
| A7 | Unused agent grants (no use this quarter) listed for removal | |

### 4. Cumulative drift

| Identity | Approved baseline date | Grants added since | Each approved? | Total now vs baseline |
|---|---|---|---|---|

### 5. Outcome

| Field | Entry |
|---|---|
| Lines reviewed; matches; drift; removed; awaiting decision | |
| Access drift measure (effective grants beyond baseline / total grants) | |
| Findings for IT07 (unexplained access, unknown identities) | |
| Signed off by security owner and date | |

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Scope.** Take the system list from the asset register; add every agent identity from the issuer log.
2. **Export.** Pull current permission exports during the review window. If the agent's own scope cannot read a system's permissions, ask the system owner to export it; never borrow an admin session.
3. **If prerequisites are missing.** If any of these is missing (an export a system owner has not yet supplied, an approved baseline or issuance record, the issuer audit log, a decision owner for a system, or an independent reviewer), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. A line whose actual permission is Unknown is treated as drift, never as a match, and a grant with no approved baseline is drift until its owner decides.
4. **Compare.** Match each line against the last approved baseline. Mark drift, never-used grants and unknown identities.
5. **Cumulative check.** For each agent identity, list every grant added since its baseline approval and whether each had its own approval.
6. **Owner decisions.** Send each owner only their lines, with a recommended decision and the cost of keeping access.
7. **Removal.** Removals run through IT02 or IT03. The independent reviewer verifies each by read-back or denial.
8. **Close.** The security owner signs off the outcome; findings that suggest misuse go to IT07.

**What the agent may do alone.** Read exports within its scope, compare, draft findings and recommendations, chase owners, record decisions, and verify removals it did not prepare.

**What the agent may not do alone.** Grant, widen or re-approve any access, including approving drift as a new baseline; remove a human's access (HUMAN_EXECUTED or SUPERVISED exact); change issuance policy; review its own runtime's access; accept a self-description ("my token only has read") instead of a provider export; decide that a finding is or is not reportable.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every export was taken during this review window and has an as-of time and the identity that took it; a system not yet exported is marked unknown, with the system owner asked.
- [ ] Baseline is the last approved one, with reference, not last quarter's actual access.
- [ ] Every agent identity is listed, and A1 to A7 have results or are marked unknown.
- [ ] Every line shows actual against baseline, the difference and last use; drift is never approved by the preparer.
- [ ] No grantee is proposed as decision owner for their own access; no agent reviewed its own runtime.
- [ ] Unknown identities and unexplained access are flagged for IT07.
- [ ] Missing exports, pending decisions and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Each owner decision is recorded by the owner, with date, never by the grantee.
- [ ] Each removal has read-back or denial evidence from the independent reviewer.
- [ ] Unknown identities and unexplained access were sent to IT07.
- [ ] A second reviewer applying this checklist to the same exports reached the same verdict.
- [ ] The security owner signed off the outcome, with date.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**QAR-2026-Q4, 23 to 25 November 2026.** Scope: identity provider, code host, cloud account, production database, accounting system, backup account and all seven agent identities. Exports taken 23 November 10:00 to 11:30 by the IT pooled specialist (read scopes) and, for the accounting system, by the finance and operations manager. Independent reviewer: the shared reviewer agent, plus the CTO for lines touching the IT agents themselves.

Extract of 61 lines; the fourth drift line (a stale SaaS admin role) is in the private record.

| System | Identity | Actual | Baseline | Difference | Last used | Decision; decided by and date | Removal verified |
|---|---|---|---|---|---|---|---|
| Code host | `fh-coding-impl` | Contents write on 4 repositories | 3 repositories (AIR-007) | DRIFT: data-scripts repository added 2 Oct, no approval found | 20 Nov | Remove; CTO 24 Nov; CTO to raise I3 if the access is needed | Read-back and denied push, 25 Nov 15:20 |
| Code host | `fh-gtm-content` | Contents write, marketing site | Same (AIR-009) | MATCH | 24 Nov | Keep; head of growth 24 Nov | n/a |
| Code host | Engineer 3 (leaving 27 Nov) | Contents write, 3 repositories | Engineer role profile | MATCH | 23 Nov | Keep until the leaver event; removal by JML-2026-031 | Verified under JML-2026-031, 28 Nov |
| Cloud | Former agency contractor | Read-only billing | None | DRIFT | 14 Apr | Remove; CTO 24 Nov | Read-back, 25 Nov |
| Cloud | Break-glass account | Owner | Owner, approved (APR-2026-040) | MATCH | Never | Keep; CEO 24 Nov; recovery details held by the CEO | n/a |
| Accounting | Finance Lead agent | Read-only reports | Same (AIR-006) | MATCH | 25 Nov | Keep; finance and operations manager 25 Nov | n/a |
| Knowledge search | Support desk index | Indexes all tickets for all staff | Per-ticket access enforced | DRIFT: index ignores restricted tickets | n/a | Pause index; CX lead 24 Nov; fix through IT10 | Index paused, read back 24 Nov |

**Cumulative drift.** `fh-coding-impl`: baseline 18 November names three repositories, but the provider showed a fourth granted on 2 October to a previous installation of the same app identity, which was never removed when AIR-007 was issued and which AIR-007's read-back of the new installation did not cover. Each single step looked small; the total was outside the approved baseline. Removed by the IT partner on 25 November; reviewer read back three repositories at 15:20 and saw a denied push test to the fourth.

**Outcome.** 61 lines; 56 match; 4 drift; 3 removed and verified; 1 paused (knowledge search). Drift measure 4 / 61. A second reviewer (the CTO) reran the checklist on the same exports and reached the same verdict. Security owner signed off 26 November. Finding to IT07: none suggesting misuse; the contractor line had no use since April.

**Honest gap.** The support desk exports roles but not per-view restrictions, so the knowledge search drift was found by the CX lead noticing a restricted complaint in a search result, not by the review itself. Next quarter the reviewer runs a test query per restricted source to prove the inputs table's query-time access check, rather than relying on the role export.


**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Fix per-ticket access in the support desk index (IT10) before it is resumed | CX lead, with the CTO | Knowledge search | OPEN |
| 2 | Decide whether `fh-coding-impl` needs the data-scripts repository; if so, raise an I3 request | CTO | Coding work on data scripts | OPEN |
| 3 | Add a test query per restricted source to the Q1 2027 review | IT pooled specialist | Knowledge search check | OPEN |

## Common mistakes

- **Reviewing from memory or the last report.** Settings change; read back from the provider.
- **Comparing with last quarter's actual access.** That legitimises every quiet addition. Compare with the approved baseline.
- **Letting agents describe their own scope.** Use the provider's export.
- **Rubber-stamping by grantees.** The owner decides, not the person or agent holding the access.
- **Forgetting break-glass and contractor accounts.** They are rarely used and rarely reviewed.
- **Treating knowledge search as read-only and safe.** An index that ignores source permissions is an access grant to everyone.
