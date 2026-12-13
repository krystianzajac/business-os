# Engineering specification

Use before design starts, and whenever a requirement changes. It turns what the product must do into limits an engineer can test.

## Inputs and evidence

Frozen product requirements, expected field life and use, target markets from Product, standards from the compliance owner, cost target from Finance, past field faults.

## When to use another route

Product requirements (Product management R5) say what users need. A test plan (H6) says how a revision is proved.

## How an agent runs it

**Prerequisites.** Get the requirement revision and the compliance owner's name. If markets are not decided, draft the rest and hold the design freeze.

1. Map each product requirement to at least one engineering requirement with value, tolerance, condition and proving test.
2. Add what users do not ask for: environment, power, safe state, update and recovery, repair, test access, standards.
3. Mark unknowns, rank them by the damage a wrong guess would do, and send the worst to a prototype. Pass the draft to a verifier.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Product [ID]. Specification [revision]. Product requirements [ID, revision]. Field life [years, use per day, conditions]. Markets [list, confirmed by]. Cost target [value, volume, source].

| ID | Product requirement | Engineering requirement: value, tolerance, condition | Proving test | State |
|---|---|---|---|---|
| E-[n] | [ID] | [measurable] | [test] | [agreed, Unknown] |

| Always decide | Value or owner's decision |
|---|---|
| Temperature, humidity, water, dust, shock | [limits] |
| Power source, life, behaviour when low | [limits] |
| Safe state on fault or lost connection | [behaviour] |
| Update, recovery from a bad image, security floor | [behaviour] |
| Identity, keys and debug access in the field | [rule] |
| Repair, spare parts, disposal | [rule] |
| Standards and certificates per market | [list, compliance owner, date] |

| Risky unknown | Damage if wrong | Prototype question or source |
|---|---|---|
| [unknown] | [effect] | [H3 reference] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Basis | Specification S-2 revision 1 from requirement PRD-2 revision 1. Field life 36 months at 20 presses a day. |
| E-1 | "Works in gloves" becomes: press force 4 to 7 newtons over a button at least 18 mm wide, from 0 to 40 degrees. Test T-1. |
| E-2 | "Lasts" becomes: 36 × 30 × 20 = 21,600 presses; tested to 43,200, twice the need. Test T-2. |
| E-3 | Update: a power cut at any point leaves the old or the new image running. Test: hardware-in-the-loop. |
| E-4 | Lost connection: store 200 presses and send them in order later. 200 is ten days of normal use. |
| Risky unknown | Battery life at 0 degrees. Damage: early returns. Prototype question PQ-1. |
| Markets | Market one confirmed. Market two not decided by Product. |

**Open decision.** Product decides on market two by week 10. The radio standard, and so the design freeze, waits.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Every product requirement maps to at least one engineering requirement.
- [ ] Each requirement has a value, tolerance, condition and proving test, or is Unknown with a follow-up.
- [ ] Safe state, update recovery and field access to debug ports are decided.
- [ ] Standards are listed per market with the compliance owner and date.
- [ ] Unknowns are ranked by damage, and the worst have a prototype question.

## Adoption gates

Product accepts the revision. The compliance owner confirms the standards list. A verifier confirms each requirement can be tested. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: continue with E-1 to E-4. Hold the design freeze for the second market.
