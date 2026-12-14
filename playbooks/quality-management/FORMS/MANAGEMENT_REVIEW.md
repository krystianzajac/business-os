# Management review agenda and minutes

Executes the management review half of route R09 (audit and management review), using the measures in MASTER_PLAYBOOK "Measures" and "Measurement and management review". Inputs come from the [internal audit checklist](INTERNAL_AUDIT_CHECKLIST.md), the [NCR form](NCR_FORM.md), the [CAPA and root cause worksheet](CAPA_AND_ROOT_CAUSE.md), the [risk register and FMEA](RISK_REGISTER_AND_FMEA.md) and the [supplier quality questionnaire](SUPPLIER_QUALITY_QUESTIONNAIRE.md); decisions that change documents go through the [controlled document register](CONTROLLED_DOCUMENT_REGISTER.md).

## Purpose

Management review is where top management looks at the evidence on quality as a whole and decides what to change and what to resource. Its output is owned decisions and actions with due dates, not a slide deck.

The agenda follows the input topics of ISO 9001 clause 9.3 (ISO 9001:2015 numbering), paraphrased. The mapping helps a business that uses the standard; it is not a claim of conformity, and holding a review does not certify anything. Certification is a separate external process by an accredited certification body. Check the topics against the edition you hold.

## When to use (and when not)

Use it:

- at the interval the business sets (Fernhill: twice a year), and after any major incident, recall or material change to scope;

Do not use it:

- to make a hold, lift, disposition or recall decision: those stay with the qualified Quality owner on their own records, and a management review cannot override them;
- to approve a document change directly: decide the change, then run it through document control;
- to replace a legally required qualified review or an external audit.

## Inputs and evidence

| Input | Source |
|---|---|
| What customers told us: complaints, praise and any suspected harm | CX case data, NCRs |
| Quality measures against target, each with its source, denominator and date | Scorecard, inspection, NCR and hold registers |
| What failed, whether the fixes held, and the state of test equipment | NCR, CAPA and equipment registers |
| What audits found and how suppliers performed | Audit reports, supplier scorecard and questionnaires |
| What changed: obligations, products, suppliers, scope | Risk register, Legal and Product notes |
| Whether people, time and tools are enough; risks and openings; ideas from the team | Quality owner, Finance, People, risk register, lessons log, team suggestions |
| Actions from the last review | Previous minutes and action log |
| Cost of poor quality | Finance, labelled actual or estimate |

## Template

### 1. Header

| Field | Entry |
|---|---|
| Review ID | MR-YYYY-NN |
| Date, time, place or call | |
| Chair (top management) | |
| Attendees (roles) and apologies | |
| Period reviewed | |
| Data as-of date and time | |
| Minutes drafted by | |
| Minutes approved by (chair) and date | |

### 2. Agenda

| # | Item | Presenter | Paper |
|---|---|---|---|
| 1 | Actions from the previous review | Quality owner | Action log |
| 2 | What has changed, inside and outside the business: our situation, duties, scope, products, suppliers | Quality owner | Risk register extract |
| 3 | What customers and others who rely on us told us, including complaints and harm | CX lead | Complaint summary |
| 4 | Objectives, and measures against target (with unknowns) | Quality owner | Scorecard, adoption sample |
| 5 | What failed, what is on hold, and whether fixes held | Quality owner | NCR and CAPA log |
| 6 | What audits found | Quality owner or auditor | Audit report |
| 7 | How suppliers performed | Ops owner with Quality owner | Supplier scorecard |
| 8 | Test equipment and people's competence | Quality owner | Equipment register, competence matrix |
| 9 | What could go wrong or go better, and whether our actions on it worked | Quality owner | Risk register |
| 10 | People, time and tools; cost of poor quality | Finance | Finance note |
| 11 | Ideas for improvement | Any attendee | Lessons log |
| 12 | Decisions, actions and next review date | Chair | |

### 3. Measures table (paper for item 4)

| Measure | Definition and source | Period value | Count and exposure | Previous | Target | Data status |
|---|---|---|---|---|---|---|
| | | | | | | Current, stale (as-of), or UNKNOWN |

For low volumes, report counts with exposure ("9 units of 60 in the lot reached customers") and a qualitative reading; do not calculate a rate on a small or undefined denominator. Where data is missing, write UNKNOWN and say why; never enter zero.

**Adoption sample (paper for item 4).** For each critical process, sample a few real transactions from the period plus at least one exception, against the procedure revision current at the time:

| Process and procedure revision | Documented | Approved | In use (records sampled) | Evidenced | Effective (outcome against criterion) | Gap, owner, corrective action | Retest trigger |
|---|---|---|---|---|---|---|---|

A procedure that is approved but not in use is either restored with an owner or proposed for withdrawal through document control; it is never left to lapse. Retest after a change to the procedure, absence of its usual performer or a peak period.

### 4. Minutes

| Item | Summary of evidence discussed | Decision | Rationale |
|---|---|---|---|

### 5. Action log

| Action ID | Action | Owner (role) | Original due date | Resources agreed | Linked record | Status | Effectiveness criterion and result |
|---|---|---|---|---|---|---|---|

Formula for overdue actions: `=COUNTIFS(G:G,"<>closed",D:D,"<"&TODAY())`. Never overwrite an original due date; record an extension as a new decision with reason.

### 6. Outputs summary (required)

- Improvement decisions:
- Changes needed to the QMS (each routed to document control):
- Resource needs and who approved them:
- Next review date:

### 7. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Collect.** Four working days before the review, extract measures and registers with source and as-of time; label every gap UNKNOWN.
2. **Check freshness.** Flag any input older than the period end; ask the owner for a current figure or record it as stale.
3. **If prerequisites are missing.** If any of these is missing (current measures with source and as-of time, previous minutes and action log, audit, NCR, CAPA and supplier records, Finance cost figures, or a confirmed chair), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision. Write UNKNOWN for missing data; never zero. Nothing in the pack proposes a hold, lift or disposition.
4. **Draft papers and agenda.** One page per item: facts, trend, options and consequence of delay; nothing on any hold, disposition or lift.
5. **Independent sample.** The shared reviewer agent samples the measures back to source records before circulation, and draws the adoption sample from full populations of real transactions, including at least one exception.
6. **Record.** During the meeting record evidence discussed, decisions and dissent as stated.
7. **Draft minutes and action log** the same day for the chair's approval; then create board actions and route document changes to the register.
8. **Follow up.** Chase actions weekly; report status at the next review.

**What the agent may do alone.** Extract and compute measures; draft agenda, papers and minutes; flag unknowns; create board tasks from approved actions; chase owners.

**What the agent may not do alone.** Approve minutes; record a decision nobody made; convert silence into approval; present an estimate as an actual; replace UNKNOWN with zero; omit a complaint or finding from the pack; change an original due date; treat a review decision as a hold lift, disposition or document approval. Approvers: the chair approves minutes and resource decisions within their authority; the Quality owner retains hold and disposition; Finance confirms cost figures.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] All agenda input topics covered or marked not applicable with a reason.
- [ ] Every measure shows source, as-of, denominator or exposure, and data status.
- [ ] Unknowns published as UNKNOWN; no zeros for missing data.
- [ ] Estimates labelled as estimates, with who made them.
- [ ] Every decision has an owner, due date and, where needed, resources.
- [ ] Previous actions all reported, including overdue ones with original dates.
- [ ] No hold, lift or disposition decided in the review; those stay with the named qualified Quality owner.
- [ ] QMS changes routed to document control, not edited in the meeting.
- [ ] Adoption sample covers each critical process from real transactions and an exception; unused procedures have a restore or withdraw proposal.
- [ ] Every action has an effectiveness criterion; the review judges results against it, not only whether the action was done.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before the output is used or published)

- [ ] Measures traced to source and the adoption sample drawn or checked by the independent reviewer before circulation.
- [ ] Cost figures confirmed by Finance.
- [ ] Minutes approved by the chair and dated.
- [ ] Resource decisions approved by the chair within their authority.

## Worked example

*Fictional example. Fernhill Software Ltd, its people, suppliers and every figure below are invented for illustration.*

**MR-2027-01, 27 January 2027, 10:00 to 11:30, office meeting room.** Chair: CEO. Attendees: Head of Product (Quality owner), CTO (Quality deputy), finance and operations manager, CX lead, customer success lead. Period: 1 July 2026 to 15 January 2027, brought forward after the charger incident. Data as-of: 22 January 2027, 17:00. Minutes drafted by the Quality Lead agent; measures sampled by the shared reviewer agent on 23 January (6 values traced to source, all matched).

**Measures paper extract.**

| Measure | Value | Count and exposure | Source | Data status |
|---|---|---|---|---|
| Escaped defects | 1 event | 9 FK-ACC packs of 60 in lot A-2611 reached customers | NCR-2026-11 | Current |
| Field action status | 7 of 9 confirmed contained | 7 chargers returned; 1 signed disposal statement (not custody evidence, decision pending); 1 customer unreachable (unknown) | Hold record QH-2026-03 | Current |
| Customer harm | 0 reported | No harm reported by the 8 contacted customers; 1 unreachable | CX case data | Current; harm for 1 unit UNKNOWN |
| Held-release violations | 0 | 2 holds in period | Hold register | Current |
| Time to contain (on-site units) | 1 hour 45 minutes | Signal 14:10 to photographed quarantine 15:55, 2 Dec | NCR-2026-11 | Current |
| NCRs opened | 5 | NCR-2026-09, 10 and 11, NCR-2027-01 and 02, by opening date | NCR register | Current |
| CAPAs open | 1 | CAPA-2026-07, effectiveness review 31 March 2027 | CAPA register | Current |
| Audit findings open | 2 minor, 1 observation | IA-2027-01 | Audit report | Current |
| Setup Day first-pass acceptance | UNKNOWN | Signed sheets not yet linked to visits before November | Setup Day sheets | UNKNOWN: records incomplete; customer success lead to link them (A4) |
| Cost of poor quality, charger event | about £1,240 | Supplier credit excluded | Finance note, 21 Jan 2027 | Estimate, by Finance (finance and operations manager) |

**Adoption sample extract** (drawn by the shared reviewer agent from full populations, 23 January).

| Process and procedure revision | Documented | Approved | In use (records sampled) | Evidenced | Effective | Gap, owner, corrective action | Retest trigger |
|---|---|---|---|---|---|---|---|
| Goods-in, SOP-QMS-003 v1.1 | Y | Y | 2 receipts since 14 Dec, both | Y | 1 qualifying receipt, zero failures | None | Absence of the operations assistant |
| Courier dispatch, SOP-OPS-002 v1.1 | Y | Y | 5 of 19 dispatches since 1 Dec, plus ORD-2026-1184 | Y | Hold recheck worked on ORD-2026-1184 | Obsolete print at the bench (F2), finance and operations manager | Next change to SOP-OPS-002 |
| Setup Day hold check, SOP-OPS-003 v1.1 | Y | Y | 3 visits | Partly: sheets not linked before November | UNKNOWN | Link sheets (A4), customer success lead | Peak period |

**Minutes extract.**

| Item | Evidence | Decision | Rationale |
|---|---|---|---|
| 1 | First review since the QMS register began in October 2026 | No previous actions to report | |
| 2 | Field Kit FK-ACC added to FMEA-FK-01; no change of scope or obligations | Noted | |
| 3 | 8 of 9 field customers contacted by the CX lead using Quality-approved wording; external legal adviser's determination recorded on LEG-2026-052 | CX lead continues contact attempts for the last customer (A5); hold stays as the Head of Product decides | Hold and field scope are the Quality owner's decision, not the review's |
| 4 | Measures and adoption sample above; one measure UNKNOWN | Link Setup Day sheets (A4) | A false zero would hide the gap |
| 5 | CAPA-2026-07 actions A1 to A5 done, A6 open; effectiveness not yet shown (one qualifying FK-ACC receipt so far of three needed) | CAPA stays open to 31 March 2027; Head of Product reports then | Task completion is not effectiveness |
| 6 | IA-2027-01: two minor NCs, one observation, one positive | Accept report | Report already accepted by the Quality owner on 22 January |
| 7 | SUP-022 requalified with conditions 12 Jan; single accessory supplier | Evaluate a second accessory supplier (A1) | Single source for a safety-relevant part |
| 8 | EQ-Q-01 in calibration; one person competent on WI-QMS-004 | Train a second person (A2) | Holiday cover for goods-in |
| 9 | Observation that stock record cannot block a pick by lot (RR-Q-09) | CTO to cost a lot-level block option (A3) | People-only control at pick |
| 10 | Thermal checking adds about 2 hours per receipt (finance and operations manager's estimate) | Approve 2 hours per receipt of operations assistant time for 2027 (A6) | Within CEO's budget authority |
| 11 | No improvement proposals beyond A1 to A4 | None | |
| 12 | Actions below; next review July 2027 | As below | |

**Action log.**

| ID | Action | Owner | Original due | Resources | Link | Status | Effectiveness criterion |
|---|---|---|---|---|---|---|---|
| MR-2027-01-A1 | Onboard and evaluate a second accessory supplier | Finance and operations manager with Head of Product | 30 Apr 2027 | Up to 2 days staff time | Ops onboarding, SQ form | Open | A second FK-ACC source approved for scope, or a recorded decision not to |
| MR-2027-01-A2 | Train and observe a second goods-in performer on WI-QMS-004 | Head of Product | 28 Feb 2027 | Customer success lead 4 hours | TCM-01 | Open | Two CURRENT rows for WI-QMS-004; no receipt waits for lack of a performer |
| MR-2027-01-A3 | Cost a lot-level pick block in the stock record | CTO | 31 Mar 2027 | Vendor quote | RR-Q-09 | Open | Costed option presented at MR-2027-02 |
| MR-2027-01-A4 | Link Setup Day signed sheets so first-pass acceptance can be measured | Customer success lead | 31 Mar 2027 | None | Scorecard | Open | Measure reported with a source at MR-2027-02 |
| MR-2027-01-A5 | Keep trying to reach the last field customer | CX lead | 10 Feb 2027 | None | QH-2026-03 | Open | Customer reached, or the attempts recorded for the Head of Product's decision |
| MR-2027-01-A6 | Schedule 2 hours of operations assistant time per FK-ACC receipt | Finance and operations manager | 1 Feb 2027 | Approved by the CEO | WI-QMS-004 | Open | No FK-ACC receipt released without its thermal check |

**Outputs.** Improvement decisions: A1, A3, A4. QMS changes: none decided in the meeting; any SOP change from A3 goes through the register. Resources: 2 hours per receipt approved by the CEO (A6). Next review: July 2027, or sooner after a major incident. Cost figure and its estimate label confirmed by Finance on 21 January. Minutes approved by the CEO on 28 January 2027.

**Honest gap:** the QMS register only began in October 2026, so most measures have no previous figure; the pack says so rather than inventing trends. Owner: Head of Product; review at MR-2027-02.

## Common mistakes

- **Reporting zero for missing data.** UNKNOWN invites action; a false zero hides the gap.
- **Rates on tiny numbers.** "15% escape rate" from 9 of 60 misleads; give counts and exposure.
- **Deciding a hold in the meeting.** Seniority does not carry Quality authority.
- **Actions without owners or dates.** They become next review's surprise.
- **Closing CAPA because the actions are done.** Effectiveness needs its evidence window.
