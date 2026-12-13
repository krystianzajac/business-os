# Revision map and change notice

Use when any released part, drawing, firmware pairing or production method changes, and to answer which revision is where.

## Inputs and evidence

The change reason, files, risk assessment, stock and orders from Operations, certificates, serial ranges and installed units from CX or the device platform.

## When to use another route

Use Quality's non-conformance route for a unit that differs from its drawing by mistake. Use H7 for a firmware-only change with no hardware effect.

## How an agent runs it

**Prerequisites.** Get the current revision map and stock by revision. If field units cannot be placed, show them as Unknown.

1. Describe the change and everything it touches. Ask the compliance owner about certificates and Quality about risk.
2. Agree effective serial, stock treatment, tooling and lead time, then send one notice and collect the acknowledgement.
3. Inspect the first units, withdraw old files and update the map.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

| Revision map: product and hardware revision | Serials | Firmware allowed | Units in field | In stock | Status: current, supported, ended |
|---|---|---|---:|---:|---|
| [rev] | [range] | [versions] | [n, source, date] | [n] | [state] |
| Unknown revision | | | [n] | | [action] |

Change [ID] from revision [x] to [y]. Reason [fault, part end of life, cost, requirement, new production method].

| Affected | Yes or no, action, owner |
|---|---|
| Drawings, parts list, firmware, rigs and line tests | [entry] |
| Spares and interchangeability, both directions | [entry] |
| Certificates: compliance owner's answer | [entry] |
| Risk assessment: Quality's reference | [entry] |
| Manual, label, packaging | [entry] |
| Tests to repeat | [entry] |

| Manufacturing | Agreed |
|---|---|
| Effective from [serial or lot, date], lead time and tooling | [entry] |
| Old stock: use up to [serial], rework, scrap; cost | [entry] |
| Trial of a new method: compared with present method, training, way back | [entry or not applicable] |
| Notice sent, files with digests | [reference, date] |
| Written acknowledgement naming files and revision | [reference, date] |
| First units checked against drawing | [n, result, by] |
| Old files withdrawn at the manufacturer | [evidence] |

CX told how to recognise the new revision [date].

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Map | Revision B: 130 in the field, supported. Revision C: 480 in the field, current. Total 610. Stock: 60 of C. |
| Change | CN-8, C to D: stronger battery door after the drop test failure. |
| Affected | Drawing and tool insert yes. Firmware no. Rig no. Door fits B and C units, so it is also the spare. Certificates: compliance owner says the battery safety report needs an addendum. Repeat T-5 drop. |
| Manufacturing | Effective from serial 0601. Tool change takes 5 weeks. The 60 units in stock get the new door by hand before shipping. |
| Acknowledgement | Manufacturer replied "OK" by message. That does not name the files or revision, so it was not accepted. Second reply names drawing DR-14 revision D. Accepted. |
| First units | Five checked: four right, one door from the old tool. Line held, lot sorted. |

**Open decision.** Operations confirms by week 34 that the old insert is out of use. Serial 0601 onward is held until five of five first units pass.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] The map adds up to all known field units and shows Unknown ones.
- [ ] Everything the change touches is answered, including spares in both directions.
- [ ] Certificate and risk answers come from their owners by reference.
- [ ] The acknowledgement names files and revision, and silence or a bare yes is not accepted.
- [ ] First units were checked, and old files and stock are accounted for.

## Adoption gates

Quality accepts the risk assessment, the compliance owner the certificate effect and Operations the effective date and stock plan. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: hold revision D. One old door in five means the line still has the old tool.
