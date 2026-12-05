# Known limits of this copy

This repository starts from one import commit of earlier private work. Pinned files (those listed in a package's MANIFEST.sha256, SHA256SUMS.txt or MANIFEST.json) were kept byte for byte, except the Coding playbook, the GTM playbook and the design kit, which were edited here and their manifests regenerated (see below). So some pinned files still:

- name commits, issues, pull requests and comments of the earlier history, which do not exist here;
- name earlier repositories whose content is now in this repository (`recipes/`, `playbooks/`);
- refer to finding numbers and field inputs whose records are not public.

None of these is needed to use or check a package. They will go when each package gets its next reviewed revision. Please report a reference that hides a step you need, rather than editing a pinned file.

The proposals (`proposals/`: the common architecture v0.2 candidate, alignment notes, packaging and standards) and the lessons page are left out of this first version until each has a clean, reviewed revision. Some documents still name them without a link.

The candidate functions are back, as candidates: nine department playbooks (`playbooks/customer-experience`, `executive-management`, `finance`, `it-cybersecurity`, `legal-compliance`, `operations`, `people-culture`, `project-management`, `quality-management`) and the GTM v1.3 templates (`playbooks/gtm-candidate-1.3`). Each is labelled in its START_HERE.md (README.md for GTM v1.3) and in the README: **not released, not certified**, and no grant of authority. They are not in `releases.json`; `packages.json` lists them with status `candidate`. Product and innovation is not included: its last review asked for corrections that have not been rechecked. Their limits:

- Each department playbook requires the common architecture v0.2 candidate at a dated revision and SHA-256 recorded in `packages.json`. That contract is not published here, so it is marked unavailable to installers and compatibility is not asserted; the v0.1 contract in `core/` lacks the cross-functional rules (XFI-01 to XFI-07) they apply. `scripts/check_candidate.py --contract <file>` verifies a copy and fails on a missing or different file.
- Eight of them pin the revision of 28 November 2026, but their newest core rule (capture first: a new idea waits for the owner's decision, while faults, incidents and standing duties go ahead) cites section 10 of the contract, which first appears in the revision of 30 November 2026. Only Quality management pins that later revision. The eight must move their pin, after reading what changed, before any release.
- Their own checks (synthetic policy models, package checks and manifests with complete file lists) run in the `validate` workflow on Node.js 26.13.1. They test each playbook's model, not live enforcement. The GTM v1.3 templates have no policy model, manifest or checks of their own.
- Commit references, private record IDs and paths into the earlier private repository were replaced with plain descriptions; contract revisions are named by date. Each change log names the private source revision it was copied from, by date. Field inputs from the founder's own practice are described, not identified.

The Coding playbook (6.11), the GTM playbook (1.2) and the design kit (1.0) here differ from their releases: their review records and saved run results are left out, history-specific wording is rewritten and their manifests regenerated, so releases.json marks each as not yet released in this repository.
