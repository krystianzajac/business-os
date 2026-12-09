# Common architecture 0.2.0-rc.1 (candidate)

Version: **0.2.0-rc.1**, under the project's versioning rule (MAJOR.MINOR.PATCH in full, `-rc.N` for a candidate). The document calls itself "v0.2 (review candidate)"; it is not edited, so its own wording stays as published.

[COMMON_ARCHITECTURE.md](COMMON_ARCHITECTURE.md) is the common architecture contract v0.2, a **candidate: not released and not certified**, and no grant of authority. The released common architecture is v0.1.2 in [`core/`](../COMMON_ARCHITECTURE.md).

It is published exactly as it was reviewed, so that the nine department playbook candidates, which pin it, can be checked against it:

- Source revision: 30 November 2026 (`common-architecture-v0.2-candidate`, revision 2026-11-30 in `packages.json`), copied byte for byte from the project's private source.
- SHA-256: `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`

The document is not edited here. Some of its links and names point to material that is not public yet (companion documents and later candidates); they are left as they are.

The `validate` workflow runs `scripts/check_candidate.py --contract core/v0.2-candidate/COMMON_ARCHITECTURE.md` on every candidate that pins it. A match says the copy is the pinned revision; it is a design-level check, not proof that running teams interoperate.
