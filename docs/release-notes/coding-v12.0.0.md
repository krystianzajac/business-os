# Coding playbook v12.0.0

Three checks that stop a tester or a release from failing on the way in. It builds on 11.0.0. There is no plugin for this version: read the pages from this release.

## What is new
- **Before you ask a person to test**, walk the whole way in as that person: invitation, every sign-in method, password reset link, test data. The request says `done`, `failed`, `not checked` or `not applicable` for each, and names one way in that works. Without one, the request waits or becomes smaller (`BOOTSTRAP/QUALITY_BASELINE.md`, `AGENTS/lead.md`).
- **The sign-in return address** is the same in what the app sends, what the installed app registers and what the sign-in provider allows, with one test for each app variant (`BOOTSTRAP/QUALITY_BASELINE.md`, T24).
- **As soon as a release is in sight, and again before it goes**, the setting names that the new version reads are compared with those in the hosting account; it does not go while a needed one is missing (`CONTROL/RELEASE_ENFORCEMENT.md`, S12).

**What you do differently:** do these three, record their results, and replace your copy of the lead role file. Nothing to migrate. Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `cfc0dab8749e1a3776739b6f7642f75ffc8a956aeabfd878abef58f76de9eedd` | a test; only the version number changed |

## How to go back
Go back to 11.0.0: download `Coding-Playbook-v11.0.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v11.0.0, check it against SHA-256 `7f088179f004d44dccccafde0b48a7facdb76a73bfa144c48782dac0a47a7d4d`, and replace the folder and your copies of the role files. Keep your own records and lists, with their history; never remove them.
