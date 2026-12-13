# Lifecycle gates and introduction readiness

Use from admission to retirement for a product or major change. One record holds the gate decisions and the list of who must be ready before customers meet the product.

## Inputs and evidence

The approved strategy and roadmap entry, frozen requirements, verification records, Finance's business case, and readiness answers from CX, Sales, Marketing, Design, Operations, Quality and Legal.

## When to use another route

Use launch readiness (R7) for one exposure wave after the launch gate passes. Use Project management's plan for tasks and dates.

## How an agent runs it

**Prerequisites.** Find the owner's gate decision: deciders, evidence and the tell-by gate for each function. If undecided, propose the defaults below and hold the first gate.

1. Agree the stages that apply and the stop condition for the next one before its work starts.
2. Link evidence to the exact revision. A reader who did not produce it marks each row met, missing or not applicable with a reason.
3. The named decider records continue, change, hold or stop. Notify the functions due at that gate and record what they acknowledged.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Product or change [ID, revision]. Covers [software, hardware, service]. Gate deciders [by gate]. Tell-by gates [owner's decision].

| Gate | Default evidence | Decider | Stop condition set beforehand | Decision, date, evidence revision |
|---|---|---|---|---|
| G1 Problem | Real, sized problem; strategy fit; no better existing answer | [role] | [signal] | [decision] |
| G2 Concept | Feasible approach; cost target; design and user-test result; rights, standards and markets listed | [role] | [signal] | [decision] |
| G3 Build | Frozen requirements; plan; funding; suppliers; test plan | [role] | [signal] | [decision] |
| G4 Verified | Requirements verified on the production-equivalent revision; certificates | [role] | [signal] | [decision] |
| G5 Launch | Beta exit criteria met, or a recorded reason for no beta; every readiness row below met | [role] | [signal] | [decision] |
| G6 Continue or retire | Health and post-launch reviews; obligations | [role] | [signal] | [decision] |

| Function | Told at | Ready when | Owner | State and evidence |
|---|---|---|---|---|
| CX | [default G2] | Trained on the real product, help content live, known faults and escalation agreed | [role] | [met, missing] |
| Sales | [default G2] | Briefed, product knowledge pack read, price and availability confirmed, question session held | [role] | [met, missing] |
| Marketing and Design | [default G2] | Approved claims and claims to avoid, assets, journeys updated | [role] | [met, missing] |
| Operations and manufacturer | [default G2] | Stock, capacity, packaging, returns route | [role] | [met, missing] |
| Quality, Legal, Finance, IT | [default G2] | Release, terms, certificates, price and cost, access | [role] | [met, missing] |
| All staff | [default G4] | Can see or try the product as a customer does | [role] | [met, missing] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Scope and deciders | Job beacon P2: device, firmware and app pairing. Product owner decides G1 and G2, Executive G3 and G5, Quality and Product together G4. |
| G1, week 2 | Continue. FR-21: operators wear gloves and skip the app step. Stop condition for concept: fewer than six of ten operators can use a mock-up gloved. |
| G2, week 8 | Continue. Eight of ten used mock-up M2 gloved. Cost target 12 currency units, estimate 11 to 14, so cost is the named risk. CX, Sales, Marketing, Design and Operations told the same day; five acknowledgements recorded. |
| G3, week 12 | Continue, with a stop if the estimate passes 14 units. |
| G4, week 30 | Hold. All requirements pass on revision C, but the cold-battery test ran on revision B. Missing evidence, so no pass. |
| Readiness at week 30 | Marketing and Sales met. CX missing: training used pictures, not a device. All staff missing. |

**Open decision.** Hardware engineering repeats the cold-battery test on revision C by week 32. G4 and G5 wait.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Each gate names its decider, evidence and a stop condition written before the stage began.
- [ ] Evidence names the exact revision, and evidence for another revision counts as missing.
- [ ] Every function has a tell-by gate, readiness test, owner and state.
- [ ] Each decision is continue, change, hold or stop, with a date. Missing evidence never reads as continue.
- [ ] Sunk cost is not used as a reason, and the next gate date is set.

## Adoption gates

The owner approves deciders and tell-by gates. Each decider records their own decision. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: hold P2 at G4. Two weeks for a test is cheaper than a recall.
