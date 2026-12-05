# Common architecture pin

This package requires the Common Architecture v0.2 candidate, revision 2026-11-28.

- Pinned file: COMMON_ARCHITECTURE.md of the v0.2 candidate (not published in this repository)
- SHA-256: 7e49c5b5e1f39962623e451008745de4c7a6ef3b1082410e0f46e7d66e75e08f

That contract is not published here, so installers cannot obtain it and compatibility is not asserted. The contract published here is v0.1 ([core/COMMON_ARCHITECTURE.md](../../core/COMMON_ARCHITECTURE.md)), which does not contain the cross-functional interface rules (XFI-01 to XFI-07) this package applies. To verify a copy of the pinned contract, run the package check with `--contract <file>`: it fails on a missing or different file. Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control. The package does not carry its own copy of the contract.
