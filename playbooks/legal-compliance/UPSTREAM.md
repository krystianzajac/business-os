# Open architecture questions (not applied)

Q1 Essential-notice decisions at speed. C-3 makes Legal or the qualified owner decide essential-notice eligibility but sets no time bound, deputy or reuse rule. Per-instance decisions on routine contractual notices (for example a payment-due notice under signed terms) would make Legal a bottleneck. This package assumes the qualified owner may record a standing eligibility determination for a defined notice class, with scope and expiry, reused by the contact-policy owner. Decision needed: allow standing class determinations, and name the deputy when the qualified owner is unavailable before a notice deadline.

Q2 Acceptance of third-party terms. RESPONSIBILITY_MATRIX.md of the common architecture v0.2 candidate (a companion document of the common architecture v0.2; not included in this repository) has no row for accepting vendor, platform or API terms; the IT package says "Legal reviews terms". Common §5 says legal commitments need authorised signatories but doesn't say click-through acceptance is one. Decision needed: add a matrix row (A: authorised signatory; C: Legal verdict, IT security, Finance spend) and an explicit common rule that agents never accept terms, including browser and API acceptance.

Q3 Publication gate owner. OS_ARCHITECTURE.md of the common architecture v0.2 candidate (a companion document of the common architecture v0.2; not included in this repository) requires qualified legal review and maintainer approval before publication but names no route owner. This package assumes Legal owns the ownership and licence gate, the maintainer approves, and Engineering or an authorised human publishes. Decision needed: confirm and say whether a merge to a public repository counts as publication.

Q4 Legal hold reference. Common §4 records carry no hold field, so a deletion or retention job in another function can't check holds without bespoke integration. Decision needed: add an optional `legal_hold_ref` to the common record, owned by Legal, checked by the data steward's retention route.

Q5 Qualified owner definition. The common contract uses "qualified owner" without definition. This package assumes: a named human qualified for the configured jurisdiction and matter type, internal or external, never an agent. Decision needed: adopt a common definition so every function means the same thing.

No shared files, pins or other packages modified.
