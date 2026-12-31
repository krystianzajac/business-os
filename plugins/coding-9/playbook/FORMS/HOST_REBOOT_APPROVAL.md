# Owner-approved host reboot delegation (optional)

**Status:** DISABLED / APPROVED / REVOKED (select one; agent cannot self-approve)

- Host identifier and asset owner: [ ]
- Delegated project(s), agent OS identity, trusted supervisor identity: [ ]
- Protected authenticated owner decision and evidence link (outside agent write scope): [ ]
- Security posture: FileVault and disk encryption [ ]; login/unlock behaviour [ ]; physical controls [ ]; customer-data classification [ ]
- Approved reason(s) and observable trigger(s): [ ]; diagnosis/less-disruptive alternatives [ ]
- Blackout/quiet windows, host-wide coordination and checkpoint requirements: [ ]
- Maximum restarts per time window and independent enforcement mechanism: [ ]
- Exact delegated restart executable/arguments and config owner: [ ]
- Supervisor/launcher protected path and release/version: [ ]
- Lock/lease and correct session-identification evidence: [ ]
- Remote connectivity readiness and independent notification destination: [ ]
- Successful dry-run, owner-initiated boot, permission-denial, agent-initiated reboot and failure-drill evidence (dated): [ ]
- Recovery procedures for failed login, network or restart loops, and owner-controlled revocation: [ ]
- Accepted residual risks, including any deliberate auto-login / FileVault compromise, and approver/date: [ ]

**Rule:** Default DISABLED. Record here is a template, not a grant. Actual permission requires authenticated external approval and verified OS enforcement. If owner cannot demonstrate unattended recovery, stop before enabling reboot rights.
