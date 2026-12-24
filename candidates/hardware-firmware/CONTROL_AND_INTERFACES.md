# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

Agents read the register, the records and the rig's readings through their own read-only identities, and write drafts in the private workspace. The one effect an agent may carry out is a write to a device, inside one approval on the form, with the decider's signature and the named bench person present. Agents never hold a signing key, contact a customer, spend or use the owner's access. That is enforced outside the agents: the programmer accepts only a file the signing service has released, the rig's power has a stop that works without the agent, the halt is a switch the agent cannot set back, and the tool checks the approval before the write. A prompt is not enforcement. Where the business cannot enforce one of these, the write stays with a person and the agent only prepares it.

## Records

The records are the register of devices and revisions, the change record, each flash approval with its way-back record and readings, the counts after each stage and the weekly review, in the business's existing system. A handover contains the exact revision and file digest, the decision wanted, pointers to the evidence, the next owner and date, and every Unknown with its owner and date.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| Quality | Change notice, test records, failure analysis input and field faults, by exact revision | The risk assessment, calibration status, holds and disposition | An affected revision stays held until Quality answers. This function owns the design and its evidence; Quality keeps the technical file and certificate list |
| Coding, or the building project | The device protocol, rig results, the file's digest | The code change, its security and signed-update checks, the release record | The project's own gate releases the code. This function owns only the write |
| Operations | Part-list revisions, change notices, the test method for the line | Lead times, stock and a first unit from the line | No order is placed on an estimate from here |
| Legal, and the qualified person | Intended use, markets, the change and its effect on radio, power, safety or enclosure | Standards interpretation, the certification route, who may sign | A qualified person signs; shipment to a market waits. No agent here says a product is compliant |
| Product management | Feasibility, cost and how the change will be checked on a real device | The frozen requirement | A changed requirement returns as a new revision. The owner decides whether the change meets it |
| IT and cybersecurity | The device inventory, vulnerabilities found in shipped firmware and, at once, any suspected key exposure | Key custody, the signing service, the test-rig network | No signing and no update of a device in the field, the business's own included, without IT's confirmation of the exact digest |
| Customer experience | Notice of an affected revision and of a fix | Device faults and the customers who hold a revision | Customer experience never writes firmware or runs a hazardous command. A fault goes to it and to Quality at once |

## Who decides conflicts

The Hardware Lead sends a conflict to the owner of the record concerned. A conflict between functions about priority or capacity goes to the executive owner (the owner, in a small business) as one decision with its evidence and the cost of delay. Whether a file may be written is decided by the named decider on the form, and a halt or hold from Quality, Legal or IT stands until its owner lifts it. Where a protected control (Quality, Legal, IT's signing, the building project's release gate) is involved, the control stands until its owner decides.
