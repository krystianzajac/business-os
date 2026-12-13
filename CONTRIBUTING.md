# Contributing

Thank you for helping. Contributions come as pull requests from a branch; the maintainer reviews and merges them.

1. **Open an issue first** for anything beyond a small fix, and say what outcome you want and how it can be checked.
2. **One change per pull request**, with what changed, why, how you tested it (commands and their exit codes), what it does not cover, and anything that needs migration.
3. **Tests:** run `python3 -I scripts/validate.py` and `python3 -I -m unittest discover -s tests` from the root, and the package's own checks (for the Coding playbook `python3 -I -m unittest discover -s CONTROL/tests` in playbooks/coding). Released packages are pinned in releases.json: changing one is a release, not an edit. A pull request that changes behaviour adds a test that fails without the change.
4. **Writing:** British English, sentence case, plain language; no en or em dashes in new prose. Keep exact quoted and licence texts unchanged.
5. **Never include** credentials, personal data, customer or business records, or material you have no right to share. Synthetic examples only (example.com, example names).
6. **Rights:** by contributing you confirm you may license your contribution under this repository's licence (CC BY-SA 4.0 for documentation, Apache 2.0 for code, see LICENSING.md), and that third-party material keeps its notices.
7. **Authority:** nothing in this repository grants a contributor authority to merge, release, deploy, pay or disclose. The one standing approval is the engineering lead's, for release-ready pull requests ([release rule](GOVERNANCE.md#release-rule)). Protected files (governance, licences, release pins, validators and their tests) change only with the maintainer's explicit approval. The release rule makes one exception: a release may change its own entry in `releases.json`.

Security problems: see SECURITY.md, never a public issue.
