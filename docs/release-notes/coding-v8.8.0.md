# Coding playbook v8.8.0

Something new, off until you turn it on, nothing removed. It builds on 8.7.0.

## What is new
- **Elevated mode has a second, separate switch: no permission prompts** (`OPERATIONS/ELEVATED_MODE.md`, "Second switch"; in Claude Code `--dangerously-skip-permissions`). The agent works on without its tool asking "may I run this?". The owner turns each switch on separately, neither brings the other, and this one is off until the owner turns it on in the same record.
- **What must be in place first:** a place of its own, only the keys it needs, checks that can still block and that the agent cannot switch off, and the owner's record. Auto mode, where the tool offers it, is the starting point.
- **The form** (`FORMS/ELEVATED_MODE.md`) has a line for the new switch; no is the default, and a short record serves an owner who wants only this switch. The risks to accept gain a sixth.
- `START_HERE.md`, `BOOTSTRAP/MOBILE_DELIVERY.md` and `CONTROL/WATCHDOG_SETUP.md` point to the new switch.

An installation that changes nothing works as before, and an earlier owner's record does not include the new switch. The "Always ask first" list, tests and separate review stay. Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `e2d4cec9a6a0af7d16c28ffc1ceccc75760434bf5d4668f3f29038ff0d724f25` | a test; only the version number changed |

## How to go back
Go back to 8.7.0: download `Coding-Playbook-v8.7.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.7.0, check it against SHA-256 `eb8e2955e713c72d5b34180451b5aff03d128faf20a906e4ed0eb931e0607b56`, and replace the folder. If you used the new switch: record it as off, end the running sessions, take the mode out of your saved user settings (`permissions.defaultMode`), start again with a named mode (in Claude Code `--permission-mode auto`; `manual` where auto mode is not available), and check the mode that the session shows. Keep your own records and any pages you started, with their history; never remove them.
