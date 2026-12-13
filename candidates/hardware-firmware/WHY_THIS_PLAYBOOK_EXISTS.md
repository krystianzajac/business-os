# Why this playbook exists

Software can be taken back in minutes. A device on a customer's wall cannot. A bad update can need a visit to every unit, and a changed resistor can end a certificate. General coding rules do not cover power cuts, stranded boards, component shortages or laboratories.

Three ideas carry the package:

- **The real board is the judge.** Simulators miss timing, power and radio faults. A missing rig result is therefore never rounded up to a pass.
- **The gate is about the target, not the tool.** The same command is harmless on a rig board and serious on a customer's device. So the flash gate checks which device, which image and who decided.
- **Evidence belongs to a revision.** Most arguments about whether something was tested are arguments about which version was tested.

The worked examples use a fictional firm, Merefield, and its job beacon: a small battery button that marks a job step done. Every figure is invented.

Small team, few devices? Keep the rig register, the eight checks, the revision map and the owner's decision for field devices. Everything else can start as a short note.
