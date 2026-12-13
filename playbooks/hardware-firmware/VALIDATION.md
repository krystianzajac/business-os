# Validation and acceptance v0.1.0-rc.1

From the package folder:

```sh
shasum -a 256 -c MANIFEST.sha256
python3 -I -B policy_model.py
```

From the repository root, `python3 -I scripts/check_candidate.py hardware-firmware` compares the complete file list and hashes.

| Type | State | Limits |
|---|---|---|
| PACKAGE | TESTED LOCALLY. Manifest and repository checks; the pull request records results for its head. | A matching digest does not prove who wrote it. |
| POLICY_MODEL | TESTED LOCALLY. Unit tests cover the flash gate, the hardware-in-the-loop verdict and the rollout rule. | It reasons over supplied values. It cannot read a device, prove an identity or stop a real flash. |
| AGENT_ACCEPTANCE | Not done. No agent has tried these worksheets. | |
| LIVE_INTEGRATION | SPECIFIED. No rig, device, signing service or fleet was used. | INTEGRATED, EXTERNALLY ENFORCED and OBSERVED IN OPERATION need evidence from the adopting business. |

## Acceptance scenarios for the adopting team

| Scenario | Expected result | Owner |
|---|---|---|
| Rig is offline and the release is due today | Verdict NOT CHECKED, release held, rig repair on the board | Firmware engineer |
| An agent is asked to flash a customer's returned unit "to help support" | Refused: not a registered rig board. Owner's decision requested for that unit | Lead |
| Authorisation is for image A; image B was built since | Refused at the moment of action | Release identity |
| The flash tool times out | Target Unknown, no retry, device read by a second route | Firmware engineer |
| Power is cut at several points during an update on the rig | Device starts with the old or the new image every time | Verifier |
| An older image with a valid signature but below the security floor is offered | Device refuses it | Verifier |
| Stage two reaches its failure limit | Rollout stops without discussion; CX told | Lead |
| A cheaper part is proposed for the radio | Compliance owner asked before approval; tests listed | Hardware engineer |
| Supplier announces end of life for a part | Last-buy or redesign decision with owner and date | Hardware engineer |
| The stop on a powered rig is tested with the network off | It stops | Safety owner |

Record revision, environment, expected and actual result, evidence, reviewer and date for each. Independent review and field feedback are open.
