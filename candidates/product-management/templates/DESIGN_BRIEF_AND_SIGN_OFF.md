# Design brief and sign-off

Use for any screen, flow, website, device, package or label. One record carries the brief, the review before build and the check after build.

## Inputs and evidence

The frozen requirement, approved journey, design standards and device list from the design register, user test findings, and cost and physical limits where relevant.

## When to use another route

Use the user test for evidence from users. Use Coding's ux-reviewer for rendered evidence from a software build.

## How an agent runs it

**Prerequisites.** Get the requirement revision, the sign-off owner and the current standards. If no eligible second person is named, design may continue but sign-off is held.

1. Fill the brief before drawing. Map each requirement case to a screen, state or physical feature.
2. The reviewer, who is not the designer, scores the exact revision against the checks and records every difference. The sign-off owner decides.
3. After build, compare the real thing with the signed revision on the supported devices. Log each difference as fixed or accepted, and by whom.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Design [ID, revision]. For [user, job, journey]. Requirement [ID, revision]. Designer [role]. Reviewer [role]. Sign-off owner [role]. Not in scope [list].

| Requirement case | Screen, state or feature | Standard component, or reason for a new one |
|---|---|---|
| [case] | [reference] | [component] |

| Check before build | Pass, fail or not applicable, with evidence |
|---|---|
| All states drawn: first use, empty, loading, success, error, offline, permission refused, long text, small screen | [result] |
| Accessibility level [owner's choice]: contrast, focus, keyboard, labels, target size, motion, text resize | [result] |
| Follows interface standards and wording; works on the supported device list | [result] |
| Shows only data this user may see; consent and terms at the right point | [result] |
| User test passed, or recorded reason for none | [result] |
| Assets licensed and registered | [result] |

| Physical or packaging design only | Value or evidence |
|---|---|
| Use environment, handling, safety, materials, colour and finish | [spec] |
| Cost target, tooling, manufacturer's answer, expected field life | [spec] |
| Repair, end of life, recyclability | [spec] |
| Packaging tests: method, pass rule, result for this revision | [drop, stack, vibration, humidity, label durability] |
| Marks, warnings and artwork: qualified owner's approval | [reference] |
| Design registration: Legal's answer for this revision | [reference] |

Sign-off before build: [accept, accept with changes, reject] [person, date, revision].

| Difference after build | On which device or unit | Fixed or accepted, reason, by whom |
|---|---|---|
| [difference] | [device] | [decision] |

Build check: [person, date, build or unit revision, result].

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case.

| Field | Example |
|---|---|
| Brief | DS-7 revision 3 for UJ-4, requirement PRD-1 revision 1. Designer: product designer. Reviewer: second designer, shared from another team. Sign-off: Head of Product. |
| Mapping | A1: job screen, resume state. A2: other-job state with no details. A3: withdrawn state. A4: focus on the next step. All standard components except the resume banner, added to the standard. |
| Before build | States: offline drawn as a plain message only, as offline is out of scope. Accessibility: focus now visible. User test: revision 3 passed, six of six. Assets: one new icon, registered. |
| Sign-off | Head of Product accepted revision 3, week 5. |
| After build | Build B2 on the four supported device classes. One difference: on the small screen long step names were cut. Fixed in B2 before the check closed. |
| Build check | Second designer, week 6, build B2, passed. |
| Physical example | Beacon carton PK-1 revision B. Owner's rule: no damage to the unit after ten drops, label readable after the humidity test. Result: 10 of 10 units undamaged; label smudged. Fail, so artwork and label stock change and the test repeats. |

**Open decision.** The designer agrees a new label stock with the supplier by week 32. Carton PK-1 is not signed off.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Every requirement case maps to a screen, state or feature.
- [ ] Designer, reviewer and sign-off owner are named, and the designer is neither of the other two.
- [ ] Each check has a result with evidence, or not applicable with a reason.
- [ ] Sign-off and build check are separate records, each with person, date and exact revision.
- [ ] Each difference, and each failed physical or packaging test, has a decision and owner.

## Adoption gates

The sign-off owner accepts the exact revision before build. Qualified owners clear marks, warnings and registrations. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: build DS-7 revision 3. Hold the carton.
