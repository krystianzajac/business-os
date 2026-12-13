# Adoption, failure and recovery

## Before real devices

1. Start in shadow with one rig board. Write the rig register and prove that a request for an unlisted device is refused by the tool that flashes, not only by the agent's instructions.
2. Show on the rig: an expired authorisation, a used one, a wrong image, a wrong hardware revision and an active halt are each refused.
3. Show that the physical stop works with the agent, network and rig computer off.
4. Only then may the owner decide about a first field device. One device, staffed hours, a spare unit ready, and read-back before the next.
5. Delegation of a class of field updates is a separate written decision with limits and expiry. Evidence from rigs alone does not earn it. If any control fails, return to shadow.

## When something goes wrong

| Signal | First response | Resume when |
|---|---|---|
| Smoke, heat, swelling battery, shock or injury | Use the physical stop if safe, move people away, follow the site's emergency procedure, tell the safety owner and Quality | The safety owner releases the area and Quality the units |
| Devices stop responding after an update | Stop the rollout, keep already updated devices unchanged, start the incident, tell CX | Cause reproduced on a rig, fix passed H7, owner approves a new plan |
| Uncertain flash result | Mark Unknown, keep the claim, read the device by a second route | State read; new authorisation if another flash is needed |
| Signing key or device key may be exposed | Stop signing and updates, tell IT and cybersecurity at once | IT confirms new keys and which devices trust them |
| New critical vulnerability in shipped firmware | Match it to deployed versions, tell IT, assess a temporary protection | Fix released, or risk accepted by the owner with an expiry |
| Test result cannot be repeated | Set the verdict to NOT CHECKED, qualify the rig again | The rig separates known good from known bad |
| Certificate found not to cover the shipped revision | Hold shipments to that market, tell the compliance owner and Legal | Written decision from the compliance owner |
| Part fails or is withdrawn by its maker | Find affected revisions and serials, tell Quality and Operations | Disposition for stock, line and field |
| Manufacturer built an older revision | Quarantine the lot, confirm files in use | Quality disposition and new acknowledgement |

## Resume after a restart

Read the board, the revision map, open claims, the rig state and any halt. An open claim means the device state is Unknown: read it first. Never repeat a flash from a checkpoint. A rollout stage that was interrupted is counted from devices' own reports, not from the sending log.
