# Coding playbook v9.0.0

New and sharper rules, nothing removed. It builds on 8.8.0. You have to do some things differently, so it is a major version.

## What is new
- **A page for testing by hand is read before it is used** (`BOOTSTRAP/QUALITY_BASELINE.md`, "Manual and exploratory testing"): an independent reader checks each step against the code; the page has a time limit, a "must" part and an "if there is time" part that names the tests.
- **The second tap of a double tap** (T19): after the content moves, taps are ignored for a short, measured moment. Assistive technology and keyboards are not held.
- **A shared function has its contract asserted at the function, and a fault that a test injects is raised inside the real step, not before it** (T3, and review rule R11 points to it).
- **One queue for all writers of a small local store** (T20), the clearing at a change of user included.
- **Error and performance reports are built from an allow-list** and proved on the bytes that leave; **the app starts without its monitoring**, and reports kept from before it was ready pass the same list (`OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`, section 3; the quality checklist points there).
- **One wave or several** (`MASTER_PLAYBOOK.md`, section 6, step 6): a comparison before planning; whoever owns the release decides.

**What you do differently:** have a hand test page read before it is used; where content moves under the finger, hold taps for a moment; assert a shared function's contract at the function; raise a fault that a test injects inside the real step, not before it; give a small local store one queue; build reports from an allow-list; keep the start of an app free of its monitoring; compare before you plan a queue of finished versions. That is why this is a major version. Nothing to migrate: no record, form, setting or script changes its shape. The plugin for this major version is `coding-9`; `coding-8` stays at 8.8.0. Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `aa262868e3f8c1873c285f05340d1ddcd084f2528a742bedcea8a9a22ff6316c` | a test; only the version number changed |

## How to go back
Go back to 8.8.0: download `Coding-Playbook-v8.8.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.8.0, check it against SHA-256 `7c907c064d600c9a63dfae527ba5f3e9163f85fbba0fa4cccc01c69b62548f27`, and replace the folder. If you installed the plugin `coding-9`, remove it and install `coding-8` at the tag `coding-v8.8.0`. Keep your own records, queues and any pages you started, with their history; never remove them.
