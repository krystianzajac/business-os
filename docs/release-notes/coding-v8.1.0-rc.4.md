# Coding Playbook v8.1.0-rc.4: release candidate

**A release candidate for field testing. It is not a release and not certified.** It builds on 8.0.1 and leaves the pre-tool guard (`CONTROL/scripts/pretool_guard.py`) exactly as it is in 8.0.1. It contains everything in rc.1, rc.2 and rc.3, adds one binding rule (design before code), sharpens seven existing rules and adds one small script with its test. Scripts, tests and example settings files listed at the end: 3.

## What is new
- **Design before code.** Anything a person will see or use (a screen, page, app view, dashboard, form, email) has a design before it is built. The agent makes it or asks for one. It shows the journey, the main screens on phone and computer, the real wording, and what people see when something is empty, loading, failed or not allowed. The owner, or the person the owner named for design, agrees that exact version. Until then only mock-ups are made, and none is merged; work that nobody sees goes on. The reviewers compare the built screens with what was agreed.
- "Unknown" is its own answer. A status that people act on has three values: yes, no and unknown. A sender can say "there is something, but I cannot place it"; an older sender that cannot say it counts as unknown, never as no. Each value says when it ends. The test plays every way the data behind a "nothing" can be missing, stale, cut short or unreadable.
- Before an answer of a live service changes (a status or an error code), the real client code of each shipped version still in use runs against the new answer, for a direct action and for one waiting in a queue. A table of versions and answers rejects any cell that says "retries without end" or "told nothing".
- A side record (a history line, a metric, a notification) never decides whether the main action counts as done. It is owed in the same save, sent until the receiver confirms it, and carries an id so that the receiver counts it once. The test makes only the side service slow, then hanging, then failing.
- Before a release that joins several components, one ordinary day is played on a local copy of exactly the versions to be released: real roles, two people at once, a lost connection, and every statement about a number or completion compared with the stored data. The release record holds the log.
- The first plan of a release in stages links the page for the live stage, with its owner, and the page is written before the first stage runs.
- A change to an existing test file proves that no check was lost. The report gives the number of tests before and after, the reviewer reads every removed or changed line, and the new `CONTROL/scripts/check_test_names.py` lists the test names of two copies of a test folder from the source and fails on a name that is gone with no reason. It does not see cases made by a loop or at run time.
- A test that can write without end gets a hard limit in the tool itself, and its brief names an upper bound for its data. The disk check from outside stays as the second line.

## What gets stricter
- No builder starts on a visible part without an agreed design on the task card. The lead, the implementer and a reviewer cannot agree it for the owner, and silence is not a yes. A visible change with no agreed design is a review finding.
- A changed answer with a "retries without end" or "told nothing" cell is rejected. A name gone from a test folder with no written reason fails `check_test_names.py`, and the reviewer reads every removed or changed line of a test file, not only the new ones.

## Who should take it
Take it only if you want to field-test it. If you stay on 8.0.1 and change nothing, nothing breaks. If you take it, name who agrees designs in your product brief, add the design line to open task cards with a visible part, give each status that people act on a third value, add the brief line about data limits to your brief template, and run `check_test_names.py` on each change that touches a test file.

## How to go back
Go back to 8.0.1: download `Coding-Playbook-v8.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1, check it against SHA-256 `e2b632c3d4dbb00126eddcb26978cc4c49633c60a0519ca8cf9cd549196fe298`, and replace the folder.

## What is not tested
None of the rules has been tried in a real business. The script is tested offline on invented test folders. It reads source and sees only literal cases. The agreed design, the reviews of the changed answers, the played day, the page for the live stage and the limits in the tools are judged by a reviewer; no script checks them. This version has had no independent review.

## Scripts that changed
Coming from 8.0.1, also read the lists of scripts in the notes of rc.1 (35 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.1.md, rc.2 (2 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.2.md and rc.3 (5 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.3.md. rc.4 adds two new files and changes one test:
- `CONTROL/scripts/check_test_names.py`, SHA-256 `ea63846407e8875ee23da2ecd0078f729f974ad5d734399b761fdd71312f914d` (new: lists the test names of two copies of a test folder by reading the source, and fails on a name that is gone with no reason; it runs nothing)
- `CONTROL/tests/test_check_test_names.py`, SHA-256 `533c974d1dc687b6f8a3232da14930be840e0caeb2ca7feb44065bcf2b7d0401` (new test)
- `CONTROL/tests/test_v69_consistency.py`, SHA-256 `6528e9fe84d3203f0ea227d01234b8c752fca91eb6ebc277025c4f433bbbf3e3` (a test; it checks the version number)
