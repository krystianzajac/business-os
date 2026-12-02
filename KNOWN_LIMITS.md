# Known limits of this copy

This repository starts from one import commit of earlier private work. Pinned files (those listed in a package's MANIFEST.sha256, SHA256SUMS.txt or MANIFEST.json) were kept byte for byte, except the Coding playbook, the GTM playbook and the design kit, which were edited here and their manifests regenerated (see below). So some pinned files still:

- name commits, issues, pull requests and comments of the earlier history, which do not exist here;
- name earlier repositories whose content is now in this repository (`recipes/`, `playbooks/`);
- refer to finding numbers and field inputs whose records are not public.

None of these is needed to use or check a package. They will go when each package gets its next reviewed revision. Please report a reference that hides a step you need, rather than editing a pinned file.

The proposals (`proposals/`: the common architecture v0.2 candidate, alignment notes, packaging, standards and candidate functions) and the lessons page are left out of this first version until each has a clean, reviewed revision. Some documents still name them without a link.

The Coding playbook (6.11), the GTM playbook (1.2) and the design kit (1.0) here differ from their releases: their review records and saved run results are left out, history-specific wording is rewritten and their manifests regenerated, so releases.json marks each as not yet released in this repository.
