# Product manual

Use for the instructions that ship with or support a product: installation, use, care, faults, safety and disposal.

## Inputs and evidence

Frozen requirements, verified behaviour for the exact revision, hazard and safety text from qualified owners, CX's most common questions, brand and writing standards.

## When to use another route

CX writes help articles for single questions. Engineering keeps internal service and test procedures.

## How an agent runs it

**Prerequisites.** Get the shipped revision, a real unit or account and the list of markets. If safety text is missing, draft the rest and hold publication.

1. List the readers and their tasks in the order they meet them. Write one task per section, with what is needed, numbered steps, the expected result and what to do if it fails.
2. Put each warning immediately before the step it protects, in the wording its qualified owner supplied. Do not write, shorten or translate safety text yourself.
3. Have someone new to the product follow it on the exact revision, fix every stop, then publish under document control with the revisions covered.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Manual [document ID, version]. Covers [product, hardware and software revisions]. Readers [installer, user, maintainer]. Languages and markets [Legal's list]. Formats [print, web, accessible version].

| Task | Reader | Source of truth, revision | Warning, owner | Tested by and result |
|---|---|---|---|---|
| [task] | [reader] | [requirement or test record] | [text reference or none] | [person, pass or stop point] |

Section pattern: [task title]. You need [items]. 1 [step]. Expected result [observable]. If not [what to do, who to contact].

| Always included | State |
|---|---|
| Intended use and limits; what is in the box; safety; set-up; daily use; care; faults; data and privacy; warranty route; repair, spare parts and disposal; contact; version | [included, or not applicable with reason] |

| Change to product | Sections affected | Manual version | Old copies withdrawn, including print |
|---|---|---|---|
| [change ID] | [sections] | [version] | [evidence] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Document | MAN-P2 version 1.1.0, covers hardware revision C with firmware 1.2.x. Readers: site supervisor (set-up), operator (use). |
| Section | Pair the beacon. You need the beacon and a signed-in phone. 1 Hold the button for 5 seconds until the light is blue. 2 Choose Add beacon. 3 Press once when asked. Expected: the light turns green and the beacon appears in the list. If not: move within 1 metre and start at step 1. After two failures contact support. |
| Test | A person new to the product stopped at step 1: version 1.0.0 said 3 seconds, but firmware 1.2 needs 5. Corrected and repeated without a stop. |
| Warning | Battery text W-2 comes from the qualified safety owner and stands before "Replace the battery". |
| Withdrawal | 200 printed cards of version 1.0.0 held by Operations: quarantined in week 31, destruction record due week 32. |

**Open decision.** Legal confirms the languages for the second market by week 33. No shipment to that market until then.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] The manual names the exact product revisions it covers and its own version.
- [ ] Every step has an observable result and a next action if it fails.
- [ ] Safety, regulatory and translated text each cite their qualified owner.
- [ ] Someone new to the product followed it on the covered revision, with every stop recorded.
- [ ] Superseded copies, including print in stock or in boxes, are accounted for.

## Adoption gates

Qualified owners approve safety and regulatory text, Legal confirms languages, and document control releases the version. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: publish 1.1.0 for the first market once the old cards are accounted for.
