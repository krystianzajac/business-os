# Open architecture questions (not applied)

Q1 Decision and authority ledger owner. Common §5 lists sources of truth per record type but names none for decisions and standing authority. This package assumes Executive owns decision content, IT holds the protected authority source and Legal owns statutory resolutions. Decision needed: confirm or assign, and state whether one record can serve both.

Q2 Agent role assignment. RESPONSIBILITY_MATRIX.md of the common architecture v0.2 candidate (a companion document of the common architecture v0.2; not included in this repository) has no row for deciding which agent runtime fills a logical role; IT owns the directory, People owns employment. Only a human appoints to an accountable role. For other roles this package assumes Executive decides within mandate and IT provisions. Decision needed: add a matrix row and say whether role swaps that keep identical permissions may be standing-mandate decisions.

Q3 WIP limit. XFI-04 counts scarce reviewers but defines no WIP unit or who enforces the start gate. This package assumes Executive sets the limit in the baseline and PM's board applies it. Decision needed: common definition and owner.

Q4 Verified output awaiting a next step. The common state vocabulary has no field requiring a next owner and due date once an output is verified but its downstream decision is pending. Decision needed: make `next_owner` and `next_due` mandatory on verified handoff-relevant outputs, or accept a local rule.

Q5 Reserved-decision deputy. Common §5 names an incident deputy but no general deputy for reserved decisions when the owner is unavailable. Decision needed: whether a scoped, expiring deputy is a common requirement.

No shared files, pins or other packages modified.
