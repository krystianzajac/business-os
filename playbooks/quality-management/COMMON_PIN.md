# Common architecture pin

This package requires the Common Architecture v0.2 candidate, revision 2026-11-30.

- Pinned file: COMMON_ARCHITECTURE.md of the v0.2 candidate (a copy is in this repository at `core/v0.2-candidate/COMMON_ARCHITECTURE.md`)
- SHA-256: c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15

That contract is still a candidate; a copy is in this repository at `core/v0.2-candidate/COMMON_ARCHITECTURE.md`. Compatibility is not asserted. The released contract is v0.1 ([core/COMMON_ARCHITECTURE.md](../../core/COMMON_ARCHITECTURE.md)), which does not contain the cross-functional interface rules (XFI-01 to XFI-07) this package applies. To verify a copy of the pinned contract, run the package check with `--contract <file>`: it fails on a missing or different file. Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control. The package does not carry its own copy of the contract.
