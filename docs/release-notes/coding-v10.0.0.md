# Coding playbook v10.0.0

New and sharper rules, nothing removed. It builds on 9.0.0. There is no plugin for this version: if you installed `coding-9`, remove it and read the pages from this release. You have to do and record some things differently, so it is a major version.

## What is new
- **Recovery, stop and permission code starts from its states** (T23): starting states, writers and locks before the first review; each outside call is made to fail in turn; each refusal has a test.
- **Proof behind a word** (S9): "sent", "pushed", "tests pass" and "ready" are reported from the result. A wish that becomes a rule gets a line, two roles, a test and a later look. A security report closes with its repair.
- **Real parts** (S6, S2, T15): run on them before "ready", list what stayed simulated, read each setting as its part does, run installers from the delivered form.
- **Tests** (T6, T14, T19, T21): rounds instead of fixed waits, counted checks with three refusal outcomes, freeze-proof tap guards, tools found by users' words.
- **Upgrades and releases** (T22, master playbook section 6): scripts may stop anywhere, written orders are run, ways back compare first, a live fix ends in the source.
- **Budgets** (`AGENTS/lead.md`, convention 17): every outside tool and helper has a named model, effort and budget; review gets finished, tested work.
- **Shared hosts and keys** (`OPERATIONS/DISK.md`): end processes by number, measure the whole account; one key for each project at a shared provider (advice).
- **Newer shared recipes**: replies stay where the person chose, a decision says what it leaves alone, and deadlines in mail join the daily promise summary if you name the mailboxes.
- **No support for an old state or version** unless a real place where it exists is named. Pages that disagreed, scouting among them, now say one thing.

**What you do differently:** write the states, writers and locks before recovery, stop or permission code is reviewed, and fail each outside call in turn; report sent, pushed, tests pass and ready with their proof; give a wish that becomes a rule its line, roles, test and later look; name the real place before you support an old state; close a security report with its repair and count the old open ones; run on real parts and list what stayed simulated; run installers from their delivered form and written orders before you rely on them; count your checks; set a model, effort and budget for every outside tool and helper; send finished, tested work to review; make upgrade scripts safe to stop and resume; end only your own processes; replace your copies of the lead, implementer and reviewer role files. Nothing to migrate: no record, form, setting or script changes its shape. A team on 6.11 or 6.12 has [one page](../upgrade/coding-6-to-10.md). Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `da8c43ae34f66f5a0d4d4691002c4c75f0a337cebf803dfb63154b01e26a3443` | a test; only the version number changed |

## How to go back
Go back to 9.0.0: download `Coding-Playbook-v9.0.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v9.0.0, check it against SHA-256 `5831be934ca59ea2f0daa3917b50ce3c93104c4f3f500c16e478026fcc1edc56`, and replace the folder and your copies of the role files. If you had the plugin, install `coding-9` again from the tag `coding-v9.0.0`. Keep your own records and lists, with their history; never remove them.
