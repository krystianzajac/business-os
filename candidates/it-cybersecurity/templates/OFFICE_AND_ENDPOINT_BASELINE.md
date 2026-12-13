# Office and endpoint baseline

Executes route IT05 (office and endpoint baseline). Rows come from [ASSET_AND_SAAS_REGISTER.md](ASSET_AND_SAAS_REGISTER.md); patching, malware and firewall themes are checked in [CYBER_ESSENTIALS_READINESS.md](CYBER_ESSENTIALS_READINESS.md); money for the refresh plan goes into the IT plan in [SYSTEM_ASSURANCE_AND_IT_PLAN.md](SYSTEM_ASSURANCE_AND_IT_PLAN.md).

## Purpose

One page that says how this business sets up and looks after its computers, networks, phone numbers and equipment at other people's sites, and shows which of those standards are really in place. It covers the everyday items that security schemes assume and nobody owns: the equipment list people choose from, the set-up of a new device, who has admin rights, where spares are kept, guest Wi-Fi, a second internet line and who owns the phone numbers.

## When to use (and when not)

Use it:

- once, to set the standards (the owner decides each one);
- monthly for the network and admin rights rows, quarterly for the rest, and yearly for the refresh plan;
- when an office opens, moves or closes, a lab or production area is connected, or a phone or internet provider changes.

Do not use it:

- as a second asset register. Devices stay in the register; this page holds the standard and the result of the check;
- to approve spend, change a network or record calls. Each needs its own approval;
- in full for a business with no office. Mark rows "does not apply", with the reason.

## Inputs and evidence

| Input | Source |
|---|---|
| Devices, age, warranty, support end date | Asset register; device management export |
| Local admin accounts | Device management or operating system read-back |
| Network settings, addresses, administrators | Router, firewall, switch and wireless consoles (read-only) |
| Internet and telephony contracts, number ownership | Contract record; provider portal |
| Electrical safety and call recording rules | Operations (health and safety) and Legal, per country |
| Budget | Finance budget calendar |

## Template

### 1. Header

| Field | Entry |
|---|---|
| Entity and sites covered | |
| Standards approved by (security owner), date | |
| Check date; prepared by; verified by | |

### 2. Baseline checks

State is in place, partly, not in place, unknown or does not apply (with reason). "In place" needs evidence read back on the check date.

| ID | Standard | What the owner decides | Evidence to read back | State | Owner and due |
|---|---|---|---|---|---|
| E1 | A short catalogue of standard equipment that staff choose from, per role | Models, accessories, exceptions route | Catalogue version; purchases outside it | | |
| E2 | Every device is set up from a documented image or enrolment profile, not by hand | Build contents; who maintains it | Section 3 record for the last device issued | | |
| E3 | No local admin rights by default; a request route exists (section 4) | Who approves; longest grant | Count of local admins, each with a live grant | | |
| E4 | Nothing important is kept only on a laptop; work folders sync to the approved store | Which folders; which roles need endpoint backup | Sync status; one file restored per quarter | | |
| E5 | Spare and returned devices are in locked storage, counted | Location; key holders | Count against the register | | |
| E6 | One approved browser set and one malware protection product, reviewed yearly, including protection while browsing | Products; exceptions | Device management report; review date | | |
| E7 | Warranty, service contract and insurance status recorded for each device | Which devices are insured | Register column N (warranty or service contract end) and column Z (insurance), each matched to the insurance register | | |
| E8 | Yearly refresh plan with a budget (section 5) | Replacement age; budget | Plan approved; devices past the date | | |
| E9 | Electrical equipment is safety-checked where the law or insurer requires it | Interval per country, from Operations (health and safety) | Last check record | | |
| E10 | Hardware is bought from suppliers chosen by a written comparison: price, warranty, delivery, support, security updates | Shortlist; when to compare again | Comparison record; Operations supplier record | | |
| H1 | Home working: what equipment the business provides, the budget per person and who owns it on leaving | Amounts and items, in the People policy | Policy reference; items in the register | | |
| H2 | Remote access goes through a managed route that is logged and needs multi-factor authentication; none bypasses it | The route; who may use it | Access list; log sample; exposed services list | | |
| N1 | A current network diagram and data-flow diagram per site and cloud account | Who keeps them | Diagram date against last change | | |
| N2 | A register of addresses, network settings and network administrators (section 6) | Who may change settings | Console read-back against section 6 | | |
| N3 | Guest Wi-Fi is separate from the business network | Guest terms; password change interval | Test: a guest device cannot reach an internal address | | |
| N4 | Labs, test rigs, production equipment and unmanaged devices sit on their own network segment | Which segments are needed | Firewall rules between segments | | |
| N5 | Each office that cannot work offline has a second, independent internet route | Which sites; acceptable outage | Last failover test and its result | | |
| N6 | Network health is checked on a schedule: links, firmware version, new unknown devices, configuration backup | Interval | Last check; exceptions raised | | |
| N7 | Virtual desktops, where used, are built from one image, patched with it, and removed when unused | Who gets one; idle limit | Image version; unused desktops | | |
| T1 | The business holds its telephone numbers in its own name and can move them between providers (section 7) | Who may move a number | Provider record of the holder | | |
| T2 | Calls are recorded or kept only as Legal has approved: purpose, notice to callers, retention, access | Legal decides, per country | Legal reference; a deletion sample | | |
| C1 | One company email signature with the legal details and any compliance statement, applied centrally | Wording, from Legal and GTM | Sample message per entity | | |
| P1 | Equipment we own at a third party's site (for example a contract manufacturer) has a named owner here and a named contact there | Both names; remote access rules | Register row; contact confirmed this quarter | | |
| P2 | That equipment is updated and checked before each production run, from written instructions | The instruction; who releases the run if it fails | Pre-run confirmation for the last run | | |

### 3. New device set-up record

| Step | Done by | Evidence |
|---|---|---|
| Asset ID and label; register row created, with warranty end | | |
| Enrolled in device management; standard image or profile applied | | |
| Disk encryption, screen lock, firewall and malware protection read back as on | | |
| Standard user account only; no local admin | | |
| Work folders syncing to the approved store | | |
| Access granted through [JOINER_MOVER_LEAVER_CHECKLIST.md](JOINER_MOVER_LEAVER_CHECKLIST.md), not here | | |
| Handover accepted by the user: care, loss reporting, return | | |

### 4. Admin rights request

| Field | Entry |
|---|---|
| Person, device, task that needs it | |
| Why a standard account or IT doing it once is not enough | |
| Separate admin account, start and end date (never open-ended) | |
| Approved by (not the requester); granted by | |
| Removal read back on | |

### 5. Refresh plan

| Asset ID or group | Age and support end | Action (keep, repair, replace, retire) | Quarter | Estimated cost and source | Budget line |
|---|---|---|---|---|---|

### 6. Network register

No passwords or keys; reference the secret store entry.

| Site or cloud account | Device or service | Address or range (static or dynamic) | Purpose and segment | Administrators (named accounts) | Configuration backup | Last change and reason |
|---|---|---|---|---|---|---|

### 7. Telephone number register

| Number or range | Holder on the provider's record | Number host | Calling service used | Routes to | Admin owner | Contract end |
|---|---|---|---|---|---|---|

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|


## How an agent runs it

1. **Read.** Export device management, the register and console settings with read-only scopes. A console you cannot read is "unknown".
2. **Compare.** Fill section 2 against the approved standards. Where no standard is approved, write the decision needed and a suggested default; do not adopt it.
3. **If prerequisites are missing.** If any of these is missing (an approved standard, a console read scope, the asset register, a Legal view on call recording, or a separate verifier), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. An Unknown state is treated as not in place.
4. **Draft.** Prepare the refresh plan, admin requests and change requests for their owners.
5. **Verify.** A person repeats the N3 guest test and one E4 file restore; a separate identity reads the results and the E3 admin count back.
6. **Report.** Post the rows that are not in place to the board, highest risk first.

**What the agent may do alone.** Read settings within scope, draft register updates, the catalogue, build document, diagrams, refresh plan, requests and reminders. A person, or an executor on a qualified route, sends every message.

**What the agent may not do alone.** Change a network, firewall, number or device; grant admin rights; buy or dispose of equipment; switch on call recording; scan a network (IT05 needs an exact written scope); set a standard.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every row has a state and, where the state is "in place", evidence with its date.
- [ ] Every row that does not apply says why.
- [ ] Every live admin grant has an end date and an approver who is not the requester.
- [ ] Each network administrator is a named account; no secret appears anywhere.
- [ ] The refresh plan covers every device past, or within a year of, its replacement or support end date.
- [ ] Open decisions are listed, each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The security owner approved the standards, with the date.
- [ ] A separate identity repeated the sample checks (N3, E3, E4).
- [ ] Finance confirmed the refresh plan's budget line.
- [ ] Legal confirmed T2 and C1 for each country in scope.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**Check of 26 November 2026, one office.** Prepared by the IT pooled specialist; verified by the shared independent reviewer. Extract.

| ID | State | Evidence and next step |
|---|---|---|
| E2 | Partly | Enrolment profile exists; two engineer laptops were set up by hand. IT support partner re-enrols both by 11 December |
| E3 | Not in place | 4 of 14 laptops have a local admin; none has a grant on record. CTO decides each request by 4 December; the others are removed |
| E5 | In place | 2 spares in the locked cabinet, matching the register |
| N3 | In place | Guest device could not reach the office printer address, tested 26 November |
| N5 | Does not apply | Staff can work from home within the hour; CTO accepted this on 24 November |
| T1 | Unknown | Provider portal does not show the holder; finance and operations manager asks the provider by 3 December |
| P1, P2 | Does not apply | No equipment at third-party sites |

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Approve or refuse four admin requests | CTO | E3 | PENDING approval |
| 2 | Confirm who holds the phone numbers | Finance and operations manager | T1 | OPEN |

## Common mistakes

- **Writing the standard as if it were the state.** The catalogue says one thing, the last five purchases another. Read back.
- **Open-ended admin rights.** A grant with no end date is the default coming back.
- **Phone numbers held by the calling app.** Changing provider then means losing the number.
- **Forgetting the site you do not own.** A test computer on a manufacturer's line is still your device and still needs updates.
