# Why this playbook exists

Template: WHY_THIS_PLAYBOOK_EXISTS v1

## The problem

A file written to a device is the one step in software work that can leave an object that no longer starts. A small company that builds devices tends to test on one board, update the rest by hand or by script, and learn which units failed from a customer. An agent that can run a programmer makes this faster, and a wrong write faster too. Nobody can say which revision a unit has, a way back exists only in somebody's head, and a radio or power part changes before anyone asks whether the certificate still stands.

## Lessons built in

- A good bench test says nothing about the file in hand, so the approval names the file by its digest and the gate compares it with the file about to be written.
- A way back nobody tested is a hope, so it is tested on the same revision first, and a file is never its own way back.
- A reading nobody takes cannot stop anything, so a missing reading, or a gap, is a stop.
- Whoever wrote the change should not decide it, and a name that looks the same must be the same.
- One unit shows only what happened to that unit, so it comes first, with a person at the bench, then a small batch, and then a named person decides whether to go wider.
- A device that did not answer may be stranded, so it is never counted as a success.

## Design choices and trade-offs

One form and one decision per write keep the gate easy to check, at the cost of a person's time for each small batch. The limit of five devices is deliberate: it stops this playbook short of a fleet update, which needs its own control. The model only calculates and refuses, so a person still decides and a tool that enforces the form still has to be built.

## What success looks like

After three months an owner would see: every device written under a form that a person decided; every written device read back; no device stranded, or each one recovered and counted; a way back tested before each first write; and no one surprised by a change to a radio or power part. The measures are in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md).
