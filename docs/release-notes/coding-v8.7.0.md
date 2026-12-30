# Coding playbook v8.7.0

Something new, nothing removed. It builds on 8.6.0.

## What is new
- **Seven new lessons.** Work that waits is tried again before it goes in, two good parts are checked together, and one doubtful item no longer stops the rest.
- **In use today.** The first page says who uses the playbooks.
- **"Not run" is explained** where the limits are listed.

### Details

- **Waiting work gets old** (`CONTROL/RELEASE_ENFORCEMENT.md`, S6; `BOOTSTRAP/QUALITY_BASELINE.md`, T6): a finished change that waits for a later merge day is run again with the test clock moved to that day and to some weeks after it. A test that depends on the date sets its own clock.
- **Review the join, not only the parts** (`MASTER_PLAYBOOK.md`, new review rule R11): two reviewed parts can break together. The joined state has its own review, and whoever joined them lists every decision they made beyond the conflicts.
- **A hold as narrow as the doubt** (`MASTER_PLAYBOOK.md`, new review rule R12): one item in doubt does not stop the nine beside it, and every hold says when it ends.
- **"Cannot be read just now" is not "empty"** (`BOOTSTRAP/QUALITY_BASELINE.md`, T17): a file with unsent work stays where it is, new work is saved beside it, and the report says "not known", never "nothing".
- **"Sent" needs the sender's word** (T8): a page never concludes it because a draft is gone.
- **Changing an early step of a pinned chain** (`CONTROL/RELEASE_ENFORCEMENT.md`, new rule S11): the old chain is replayed first, then the new one.
- **When a provider updates a service under you** (`OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`): the behaviours you rely on are on a list, and each one is compared and tried before you accept the new version.
- `CONTROL/tests/test_heavy_run_queue.py`: one test waits until the whole job has ended before it stops the runner. The runner itself is unchanged.
- `START_HERE.md` says that the Business OS playbooks are in use today, by Krystian, who created this project, on Krystian's own projects, in Krystian's own business and in businesses of friends.
- `KNOWN_LIMITS.md` says what "Not run" means: there is no recorded result for that check on that version. It does not mean that nobody uses the playbooks.

What gets stricter: Seven rules are new or sharper: waiting work is run again, a join has its own review, a hold is narrow and has an end, an unreadable file stays in place, "sent" needs the sender's word, a pinned chain is replayed old before new, and a provider's new version is compared before you accept it. Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `a09407142a3be7197a237a1fe3274d3e0fced0ac6ea42030b65fc0a7271327a4` | a test; only the version number changed |

## How to go back
Go back to 8.6.0: download `Coding-Playbook-v8.6.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.6.0, check it against SHA-256 `88141f5f9b1f50df39d1674177a417d4bb728fb75709560846f543abaa8a67b8`, and replace the folder. Keep your own records and any pages you started, with their history; never remove them. 8.6.0 reads them too.
