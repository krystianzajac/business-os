# Master playbook v0.1.0-rc.1

## Who does what

| Role | Owns | Does not |
|---|---|---|
| Lead | Board, revisions, dependencies, dates, hand-offs | Approve own work or field releases |
| Hardware engineer | Schematics, layout, components, prototypes, verification plan | Certify a product |
| Firmware engineer | Firmware, debugging, update path, rig software | Hold signing keys |
| Verifier | Independent verdict on the frozen revision | Repair what they verify |
| Release identity (human or protected pipeline) | Signing and publishing | Change the image |
| Owner | Field releases, risk appetite, budget, target markets | |

A small team can give one engineer both engineering roles. The verifier stays separate, borrowed from another team if needed.

## From requirement to field

1. H1 fixes the specification and the standards that apply.
2. H2 and H3 turn it into a design, parts list and working prototype.
3. H4 and H5 build the firmware and the rig that proves it.
4. H6 and H9 gather verification and certification evidence for the frozen revision.
5. H10 hands the revision to manufacturing. H7 and H8 release firmware to rigs, then to the field.
6. H11 keeps what was learned.

Product management's lifecycle gates decide whether work goes on. This function supplies evidence to them and does not run a second gate process.

## Records that must always exist

| Record | Content | Home |
|---|---|---|
| Revision map | Product, hardware revision, firmware versions allowed on it, units in the field, status | REVISION_AND_CHANGE_NOTICE |
| Rig register | Rig, boards, sensors, calibration, owner, state | TEST_RIG_RECORD |
| Certificate list | Product, standard, market, certificate, revision covered, renewal date, cost | CERTIFICATION_FILE |
| Design archive | Source files, simulations, bill of materials and reports by revision | The business's version control or document system |

## Rhythm

| When | What |
|---|---|
| Every firmware change | H4, then the hardware-in-the-loop checks in H7 |
| Weekly | Rig health; open field faults; rollout readings while one is running |
| Monthly | Certificates and tests due in the next six months; parts with an end-of-life notice; firmware advisories |
| Half-yearly | Bill of materials cost review; production technology review with Operations |
| Each new revision | Full verification plan, certificate impact and manufacturer notice |

## Measures

| Measure | Calculation | Read with care |
|---|---|---|
| Update success | Devices confirmed on the new version / devices targeted | Silent devices count as Unknown, never as success |
| Stranded devices | Devices needing a visit or return after an update | The target is zero; one stops the rollout |
| Escaped faults | Field faults that a rig test could have caught | Each one adds a rig test |
| Rig availability | Hours ready / hours planned | Low availability hides as NOT CHECKED results |
| Parts at risk | Parts with no second source or with an end-of-life notice / all parts | Weigh by the cost of redesign |
