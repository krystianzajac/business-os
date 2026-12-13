# Business continuity plan

Executes routes O10 (recall, hold and continuity) and O11 (cost and continuity improvement). Uses the [supplier scorecard](SUPPLIER_SCORECARD.md), [supplier onboarding and due diligence](SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md) and [capacity plan and available-to-promise check](CAPACITY_PLAN_AND_ATP_CHECK.md); feeds the [order-to-delivery procedure and exception log](ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) and the IT incident plan held by IT.

## Purpose

When a supplier fails, a store room floods, a van breaks down or the one person who knows how things work is off sick, a business needs to know, in advance, what must keep going, how long it can stop, who decides and what the workaround is. This plan records that for each critical activity, with owners, recovery targets, dependencies and pre-approved workarounds, and it records the tests that show the plan works.

It is not a promise of continuous cover. It states the actual cover the business has, including the hours when nobody is watching, so that agents and humans do not assume a response that does not exist.

## When to use (and when not)

Use it:

- to write the plan within the first quarter of adopting the playbook, and to review it at least annually;
- after any material disruption or near miss, and after any change to a critical supplier, site, system or key person;
- quarterly, to check that the alternate suppliers, contacts and workarounds it relies on are still valid.

Do not use it:

- as an incident response script for cyber incidents (IT owns that plan; this plan links to it);
- as authority to buy from an unqualified supplier, lift a hold or skip a check because there is an emergency;
- to describe cover the business does not have.

## Inputs and evidence

| Input | Source |
|---|---|
| Products, services and commitments that must continue | Order book, contracts, capacity plan |
| Critical suppliers, single-source status, lead times | Supplier scorecard, onboarding records |
| Sites, stock locations and stock value | Stock record, Finance valuation |
| Key people and their unique knowledge | Ops owner, role cards |
| Systems and their recovery arrangements | IT incident and recovery plan |
| Insurance cover and exclusions | Insurance schedule (Finance) |
| Quality hold and recall procedure | QMS (Quality owner) |
| Contact details for owners and deputies | Private contact register, access-restricted |

## Template

### 1. Plan header

| Field | Entry |
|---|---|
| Plan version, approved date, next review date | |
| Plan owner (accountable Ops owner) and deputy | |
| Approved by | |
| Linked plans: IT incident plan, Quality recall procedure, insurance schedule | |
| Actual cover hours (for example, working days 08:00 to 18:00); after-hours arrangement | |

### 2. Critical activities

| # | Activity | Maximum tolerable disruption | Recovery time target | Minimum service level during disruption | Owner | Deputy |
|---|---|---|---|---|---|---|

The maximum tolerable disruption is how long the activity can stop before harm becomes unacceptable (contractual breach, safety, cash). The recovery time target must be shorter.

### 3. Dependencies and single points of failure

| Activity | Depends on (supplier, site, system, person, vehicle) | Lead time normal / worst case | Substitute available? | Single point of failure? | Existing mitigation | Gap |
|---|---|---|---|---|---|---|

### 4. Disruption scenarios and workarounds

| Scenario | Detection signal | First response (who, within what time) | Workaround | Pre-approved? (reference) | Limits of the workaround |
|---|---|---|---|---|---|

Include logistics scenarios: carrier failure or strike, border delay, loss or theft in transit, store damage, one route or port unavailable, and a shipment whose value is above the insurance limit.

A workaround is pre-approved only if its authority already exists: an approved alternate supplier within its scope, a standing mandate, a tested manual procedure. Anything else is a decision for the named owner at the time.

### 5. Holds, exposure and custody during disruption

| Rule | Owner |
|---|---|
| Quality owner decides any hold, release, recall or disposition; Ops applies containment and records custody. An acknowledged hold is not containment: containment needs evidence that affected units cannot leave (XFI-02) | Quality owner, Ops owner |
| Units whose custody is unknown (lost, transferred, damaged site) are recorded as not confirmed contained and unavailable to promise | Ops owner |
| Emergency purchases still need a Finance reservation within authority; Finance sees aggregate exposure including expedite fees | Finance |
| Customer communication about delays goes through CX under contact arbitration | CX lead |
| Cyber or system compromise: IT incident plan applies; Ops does not attempt system recovery | IT owner |

### 6. Contact tree

| Role | Primary | Deputy | Reach by | Hours covered |
|---|---|---|---|---|

Names and numbers live in the access-restricted contact register; this table holds roles and references only.

### 7. Test schedule and exercise record

| Test | Type (tabletop, walk-through, live drill) | Frequency | Last run | Next due | Owner |
|---|---|---|---|---|---|

Exercise record:

| Field | Entry |
|---|---|
| Date, type, scenario | |
| Participants (roles) | |
| What worked | |
| Findings (gap, impact, owner, due) | |
| Plan changes made, version | |

### 8. Open decisions and next actions

Each proposed tolerance awaiting the owner, workaround marked "decision required", missing input, pending approval and known gap, with an owner and what it unblocks.

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Draft.** From the order book, capacity plan, supplier scorecard and stock record, draft sections 2 to 4. Propose disruption tolerances from contractual commitments; mark each as "proposed" until the owner sets it.
2. **If prerequisites are missing.** If any of these is missing (contracts and the order book for tolerances, supplier scorecard and onboarding records, lead times, the IT incident plan, the Quality recall procedure, the insurance schedule, the actual rota for cover hours), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a physical observation: a missing approval blocks use, not drafting. A workaround whose authority is Unknown is written "decision required", never "pre-approved", and Unknown cover is recorded as no cover.
3. **Find single points.** Flag every activity with one supplier, one site, one person, one vehicle or one system.
4. **Check workarounds.** For each workaround, find the authority reference. If none exists, write "decision required" and name who decides; never write a workaround that relies on an unqualified supplier or a skipped check.
5. **Link.** Reference the IT incident plan, Quality recall procedure and insurance schedule rather than copying them.
6. **Verify.** A separate verifier checks that every pre-approved workaround has a valid reference, every owner has a deputy or a stated gap, and cover hours match the actual rota.
7. **Approve.** The Ops owner approves the plan; the Quality owner approves section 5's hold rules; IT confirms the links to its plan.
8. **Exercise.** Schedule tests; prepare tabletop scenarios; record findings and track actions to closure.
9. **During a real disruption.** Open an exception, notify the owner through the contact tree, apply only pre-approved workarounds, keep reservations and unknown states, and record custody.

**What the agent may do alone.** Draft and maintain the plan, flag single points of failure, check references and expiry dates, prepare and facilitate tabletop exercises, record findings, and during disruption open exceptions, notify owners and prepare options.

**What the agent may not do alone.** Approve the plan or its tolerances; invoke a workaround without its authority reference; buy from an alternate supplier outside its approved scope; lift, shorten or work around a Quality hold; release reservations because an order is delayed; contact customers outside CX's process; act on systems during a cyber incident; or claim cover outside the stated hours. The plan is approved by the Ops owner; hold rules by the Quality owner; emergency spend by its normal approver with Finance reservation.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every critical activity has a maximum tolerable disruption (marked "proposed" until the owner sets it), a shorter recovery target, an owner and a deputy or a stated gap.
- [ ] Every single point of failure is listed with mitigation or an owned gap.
- [ ] Critical dependencies show lead time (normal and worst case) and whether a substitute exists; each one without a substitute has a chosen contingency or an owned gap.
- [ ] Every pre-approved workaround cites an existing authority; others say "decision required".
- [ ] Alternate suppliers named in a workaround are approved and qualified for the scope used, according to their onboarding record.
- [ ] Hold, custody and exposure rules match XFI-02 and CORE_RULES.
- [ ] Cover hours and the after-hours arrangement are stated honestly, with no cover assumed that the rota does not show.
- [ ] IT, Quality and insurance plans are linked, not copied.
- [ ] Contact details held in the restricted register, not in the plan.
- [ ] A test schedule is set, with an owner for each test.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] A separate verifier has checked every workaround reference, every deputy or stated gap, and the cover hours against the actual rota.
- [ ] The Ops owner has approved the plan and its tolerances; the Quality owner has approved the section 5 hold rules; IT has confirmed the links to its plan.
- [ ] At least one exercise in the last twelve months, with findings tracked to closure.

## Worked example

*Fictional example. Fernhill Software Ltd, its suppliers and every figure below are invented for illustration.*

**Plan BCP-OPS v1.1, approved 27 November 2026 by the finance and operations manager; hold rules approved by the Head of Product; IT links confirmed by the CTO on 26 November; next review 27 November 2027.** Plan owner: finance and operations manager; deputy: CEO. Verified 26 November by the shared reviewer agent: every workaround reference valid, every activity has a deputy, cover hours match the rota. Linked, not copied: the CTO's IT incident plan, the Head of Product's recall procedure in the QMS, the insurance schedule held by Finance. Contact tree: roles only; names and numbers are in the restricted contact register. Cover: working days 08:30 to 17:30. After hours, the finance and operations manager or the CEO checks the operations mailbox once each evening on a best-efforts basis; there is no overnight or weekend response, and no agent route assumes one. The software platform's own incident cover is in the CTO's IT incident plan and is out of scope here.

**Critical activities.**

| # | Activity | Max tolerable disruption | Recovery target | Minimum service | Owner / deputy |
|---|---|---|---|---|---|
| 1 | Field Kit dispatch | 5 working days | 3 working days | Contracted orders dispatched; new orders taken as estimates only | Finance and operations manager / operations assistant |
| 2 | Setup Day visits | 10 working days per booked customer | 5 working days | Remote onboarding offered for booked visits | Customer success lead / onboarding specialist |
| 3 | Tablet supply | 20 working days of stock cover | 10 working days | Protected buffer of 10 tablets kept for replacements | Finance and operations manager / CEO |
| 4 | Stock and order records | 2 working days | 1 working day | Paper dispatch log and serial list | Finance and operations manager / external accountant |

**Dependencies and single points of failure.**

| Activity | Depends on | Lead time normal / worst case | Substitute? | Single point of failure? | Mitigation or gap |
|---|---|---|---|---|---|
| 1, 3 | SUP-014 tablets | 5 / 35 days (onboarding comparison, ON-2026-06) | Yes: SUP-045, 3 / 20 days, approved 23 Nov 2026 for FK-T8 revision C | No, since 23 Nov 2026 | Protected buffer of 10 tablets |
| 1 | SUP-022 accessories | Unknown: the finance and operations manager will ask SUP-022 (open action 2) | Two other stockists, neither onboarded | Yes | Protected buffer of 10 FK-ACC packs; gap: onboard a second source (open action 3) |
| 1 | SUP-031 courier | Next day | No second account | Yes | Gap: second courier account (open action 1) |
| 2 | Leased van (SUP-040) | Replacement within 2 working days per lease | Remote onboarding | Yes, one van | Lease replacement clause |
| 1, 4 | Store room and stock record | Not applicable | Paper dispatch log (SOP-OPS-005) | Yes, one site | Insurance; reconcile on restore |
| 1 | Operations assistant | Not applicable | Finance and operations manager, using the written SOP | Yes, part-time role | Shared reviewer verifies any count discrepancy |

Section 5 hold, exposure and custody rules are adopted as written in the template.

**Scenarios.**

| Scenario | Workaround | Pre-approved? | Limits |
|---|---|---|---|
| SUP-014 cannot supply | Order from SUP-045 within its approved scope (ON-2026-06) under the standing authority | Yes, from 23 Nov 2026 | Same caps; first three receipts fully tested |
| Store room lost (fire, flood, theft) | Stop dispatch; record all stock as unknown custody; insurer notified by Finance; replacement stock via SUP-014 or SUP-045 | Partly: purchasing yes, under the standing purchasing authority (expires 31 March 2027); insurance claim and write-off: decision required, CEO approves | Serials of lost units reported to device management for blocking by the CTO |
| Van off road | Fleet supplier SUP-040 replacement vehicle within 2 working days per lease; otherwise remote onboarding | Yes (SUP-040 lease terms) | Kits for a visit may be couriered ahead only with their normal dispatch checks |
| Operations assistant absent | Finance and operations manager picks and packs using the written SOP | Yes (SOP-OPS-002) | Same person cannot then verify their own material count discrepancy; shared reviewer does |
| SUP-031 courier failure | No second account; customer success lead hand-delivers urgent kits within region | Decision required each time | Second courier account under review |
| Stock record unavailable | Paper dispatch log from last export; no new promises until reconciled | Yes (SOP-OPS-005) | Reconcile every paper entry on restore before any ATP answer |

**Tabletop exercise, 19 November 2026.** Scenario: a supplier notice of faulty vehicle chargers in accessory lot A-2608 arrives at 16:50 on a Friday while SUP-014 is quoting 35-day lead times. Participants: finance and operations manager, operations assistant, Head of Product, CX lead, Ops Lead agent and shared reviewer agent.

Findings:

| Finding | Owner | Due |
|---|---|---|
| The Head of Product acknowledged the hold by message at 17:05, but two kits from lot A-2608 were already packed and awaiting a 17:30 collection. The group agreed the acknowledgement had contained nothing: only the physical recheck at the courier handover (O07) would stop them. Added the hold recheck at collection to the dispatch SOP | Finance and operations manager | 26 Nov 2026 (done) |
| Nobody could say which delivered kits held lot A-2608 accessories, because accessory lots were not recorded at dispatch. Pack lists now record accessory lot | Operations assistant | 30 Nov 2026 (done) |
| Weekend: no one would see a supplier notice until Monday. Recorded as a known limit rather than inventing cover | CEO accepted the limit | 27 Nov 2026 |
| SUP-045 not yet approved at the time of the exercise; approved 23 November, plan updated to v1.1 | Finance and operations manager | 27 Nov 2026 (done) |

**Honest gap:** the courier failure scenario has no pre-approved workaround, and hand delivery depends on the van and the customer success lead's calendar, which is the same capacity Setup Days need. The plan records this as an open gap with a second courier account due for decision by 31 December 2026.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Decide on a second courier account, by 31 December 2026 | Finance and operations manager | A pre-approved courier failure workaround | OPEN |
| 2 | Ask SUP-022 for normal and worst-case lead times | Finance and operations manager | Accessory dependency row | OPEN |
| 3 | Onboard a second accessory source | Finance and operations manager, with the Head of Product as Quality owner | Removing the accessory single point of failure | OPEN |

## Common mistakes

- **Claiming cover you do not have.** "We monitor around the clock" in a plan is worse than an honest gap, because people rely on it.
- **Emergency as authority.** An unqualified supplier or a skipped hold check in a crisis creates the next incident.
- **Treating an acknowledged hold as containment.** Only evidence that affected units cannot leave counts.
- **Releasing reservations because a delay feels certain.** Keep obligations until their owner decides.
- **No deputy.** A plan that depends on one person fails when that person is the disruption.
- **Never testing.** An untested plan is a hypothesis; a short tabletop exercise finds most of its gaps.
- **Copying the IT plan.** Copies drift; link to the owner's current version.
