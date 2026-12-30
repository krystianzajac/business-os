# Common architecture pin

This package requires the Common Architecture v0.2 candidate, revision 2026-11-30.

- Pinned file: COMMON_ARCHITECTURE.md of the v0.2 candidate ([in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md), not in the download)
- SHA-256: c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15

That contract is still a candidate. Compatibility is not asserted. To verify a copy, run `python3 -I scripts/check_candidate.py --contract <file> product-management` from the repository root: it fails on a missing or different file. Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control. The package does not carry its own copy of the contract.
