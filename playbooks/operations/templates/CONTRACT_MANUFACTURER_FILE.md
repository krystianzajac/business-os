# Contract manufacturer file

Executes route O14 (manufacturing). One file for each outside manufacturer. Builds on [supplier onboarding](SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md) and the [supplier scorecard](SUPPLIER_SCORECARD.md). Quality owns audits, inspection, holds and traceability; Legal owns contract wording; Engineering owns specifications and revisions.

## Purpose

Run an outside manufacturer so that you always know what you own there, what the contract protects, how your product is really made, what they owe you, and how you would leave. If production happens in your own factory, use sections 3, 5, 6 and 7 and the [equipment register](EQUIPMENT_AND_MAINTENANCE_REGISTER.md).

## When to use (and when not)

Use it when choosing a manufacturer, before each production run, when a design change goes to production, after a failed run, and at the yearly review.

Do not use it for suppliers of standard parts (supplier onboarding is enough) or to change a specification or accept quality.

## Inputs and evidence

| Input | Source |
|---|---|
| Contract and amendments | Contract register (Legal) |
| Approved specification, bill of materials, test limits | Engineering and Quality controlled documents |
| Purchase orders, deposits, invoices, credits | Purchasing record and Finance ledger |
| Yield, failures, warranty returns | Manufacturer's run report, Quality records, CX cases |
| Tooling and equipment purchases | Finance asset record |

## Template

### 1. Header

Manufacturer ID, sites, products and revisions made there, our account owner, their named contact, Quality owner, next review date.

### 2. Our property there (tooling register)

| ID | Item (mould, stencil, test rig, laptop, material) | Proof we own it | Site and place | Condition, last seen by, date | Maintenance owner, next due | Insured by |
|---|---|---|---|---|---|---|

Confirm by photo or visit at least once a year and after any move. Computers at the manufacturer also need an IT owner and an update step before each run.

### 3. How it is made

- **Process map:** each step from incoming parts to packed goods, with place, owner, time and test.
- **Goods flow map:** where parts and goods sit, who has custody, and where stock changes owner, across all sites. Mark known pain points.
- **Production data pack:** machine settings, work instructions, fixtures, test software version and limits, approved part sources, packaging, yield per step. Note what the manufacturer refuses to share.

### 4. Contract position (Legal confirms each answer)

| Point | Where in the contract | Position | Gap and owner |
|---|---|---|---|
| Who owns tooling, and right to collect it | | | |
| Who owns designs, data and improvements | | | |
| Warranty: what counts as their fault, time limit, how proved | | | |
| Repair, rework, scrap and who pays | | | |
| Price basis, change rule, deposits, payment | | | |
| Minimum volumes and other commitments | | | |
| Notice period, last order, handover help | | | |
| Use of subcontractors and part substitution | | | |
| Safety, substances and environmental duties | | | |

### 5. Before each run

| Check | Evidence | Owner | Pass? |
|---|---|---|---|
| Revision and bill of materials frozen and acknowledged by the manufacturer | | Engineering | |
| Design change introduced: first units checked, old stock and parts decided | | Quality | |
| Printed items (labels, boxes, manuals) current, owner named, durability checked | | Product | |
| Tooling serviced, test rigs calibrated, site computers updated | | Operations, IT | |
| Mistake-proofing: for each known easy mistake, a fixture, part shape, scan or test stops it, or an added check catches it | | Quality, Engineering | |
| Substances evidence in date for each part that needs it | | Quality | |
| Safety rules and training shown for each position | | Manufacturer, seen by Operations | |
| Capacity, long-lead parts and ship date confirmed in writing | | Operations | |
| Balance agreed: deposits, invoices, credits, stock owned | | Finance | |

### 6. During and after the run

| Measure | Rule |
|---|---|
| Output against plan | Accepted units / planned units, by day or week |
| First-pass yield | Units passing first time / units tested, per step |
| Slowest step | Where work queues; one improvement at a time |
| Most-failed parts | Ranked list by failures per units used, updated every run |
| Downtime | Minutes and cause |

**Reaction guide** (built from past problems):

| Signal | Stop what? | Who decides | First checks | Past cause and fix |
|---|---|---|---|---|

**Process audit** (on the cycle the owner sets, and after a serious fault). Someone who does not run the line watches a step from start to finish. Agree access with the manufacturer first.

| Step watched, date, auditor | Work instruction and revision | What was really done | Difference | Could it affect product already made? (Quality) | Action, owner, due |
|---|---|---|---|---|---|

Lessons from each run update the guide, the training material and the next pre-run check. Improvement ideas from anyone are logged, answered and credited; whether there is a reward is the owner's decision.

### 7. Shifts and cover (own production or supervised line)

| Shift | Positions needed | Trained people available | Gap | Cover or cross-training plan |
|---|---|---|---|---|

### 8. Warranty recovery

| Claim ID | Units, cause evidence (Quality) | Contract term | Cost (Finance-valued) | Claim sent by, date | Answer, credit received | Status |
|---|---|---|---|---|---|---|

Every quarter, list returns where Quality found a manufacturing cause and no claim exists.

### 9. Yearly choice and exit test

| Question | Evidence |
|---|---|
| Why this manufacturer: price, quality, communication, place, capacity, risk, against at least one alternative | |
| What do competitors' public products suggest about methods and materials? | |
| What environmental and resource-use evidence did they give? | |
| Could another maker start from our data pack? What is missing? | |
| Time and cost to move, stock needed to bridge it | |
| Decision (stay, improve, second source, move), approver, date | |

### 10. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Build sections 1, 2 and 4 from records; send contract questions to Legal.
2. **If prerequisites are missing.** Record the answer as Unknown with an owner in section 10. Unknown ownership, revision or substances evidence fails the pre-run check.
3. Before a run, collect evidence for section 5 and show every "no" to the accountable Operations owner.
4. During a run, compare reports with the plan and use the reaction guide to alert the named decider.
5. Each month, hand the balance to Finance to reconcile. Each quarter, draft warranty claims.
6. Each year, prepare section 9.

**What the agent may do alone.** Keep the file, collect evidence, calculate measures, draft questions and claims.

**What the agent may not do alone.** Approve a run, change or waive a specification, accept a substitute part, judge fault, send a claim, agree a price, move tooling or give notice. Each belongs to the named owner.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] Every item we own has proof of ownership or is listed as a gap.
- [ ] Every contract answer cites a clause or says Unknown.
- [ ] Every measure shows its denominator.
- [ ] The data pack says what is missing.

### Adoption gates (before a run or a decision)

- [ ] Legal confirmed section 4; Quality and Engineering passed their rows in section 5.
- [ ] Finance agreed the balance.
- [ ] Someone saw the tooling, in person or by dated photo.
- [ ] The accountable owner approved the run or the yearly decision.

## Worked example

*Fictional example; Fernhill, its supplier and all details are invented.*

Fernhill owns one mould for the Field Kit case, held by accessory supplier SUP-022. The agent finds the purchase invoice but no contract line on who owns the mould, so it marks the point Unknown and asks Legal. The pre-run check fails on two rows: mould ownership is Unknown, and the box label still shows the old revision. The run stays on hold. The Head of Product approves a new label. The supplier signs a contract addition, dated 12 October 2026, that says Fernhill owns the mould, and Legal confirms it. Every row now passes, and the accountable owner approves the run on 14 October. After the run, 12 of 400 cases fail the hinge test: first-pass yield is 388 / 400 = 97%, and the hinge goes to the top of the most-failed list. Quality finds a moulding fault. The agent drafts a claim for 12 cases, and the finance and operations manager sends it.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Get mould ownership written into the contract (signed 12 October 2026) | CEO, with Legal | The run, and a safe move to another maker | DONE |
| 2 | Obtain moulding settings for the data pack | Finance and operations manager | The exit test | OPEN |

## Common mistakes

- **Finding out who owns the mould on the day you leave.**
- **Paying for their faults.** Without a quarterly claim check, warranty cost stays with you.
- **Keeping the know-how only in their factory.**
- **Letting labels and manuals fall between teams.** Name one owner.
