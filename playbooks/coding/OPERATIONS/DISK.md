# Disk: every copy has an owner and an end

**Where the bytes come from.** A test helper that copies a folder for each test and never removes it, run again and again by a mutation harness or repeated suites, fills a disk without anyone noticing. So first:

1. **Every test's temporary folder is removed on success and on failure.** The suite-level check is the runner's: a run fails when its temporary folder isn't empty at the end, and then the folder is removed.
2. **Mutation and repeated runs go only through `heavy_run.py`.** It gives the run one private `TMPDIR`, removed whole when the run ends, except what the job locked, which stays and is named. Four limits, each weighed for itself, and the ceiling (10 GB unless set) is not a total: all retained folders together at a start (ceiling); the live folder (ceiling); the tool cache while a job runs (ceiling); the tool cache at a start (1 GiB). The tool cache (Playwright's) is never emptied by the runner: over 1 GiB, or locked, every start is refused until somebody looks inside and clears it. Together they can hold three ceilings and more, for as long as a job writes faster than it is weighed. Anything written outside `TMPDIR` escapes it. No whole-suite repeat or whole-code mutation where a targeted one answers the question (`PLAYBOOK.md` section 9, item 5).
3. **"Pause" means `heavy_run.py --stop --who NAME --why TEXT`** (or `--hold`, which lets the running job finish), not a message: agents read messages late and go on starting runs. It reports STOPPED only on the runner's own word; BUSY and UNKNOWN are not stopped, and an idle stop says only that no run record is open: a job somebody accepted may still be alive. `--release` ends the hold.
4. **What a run or a crash leaves is shown and never removed by a program.** A run that did not record its end (a crash, or a group that couldn't be confirmed ended) refuses every later run, with its id, path and size, until somebody who looked gives `heavy_run.py --accept RUNID --who NAME`. That closes the record; it deletes nothing and signals nothing. The folder stays, is named at every start and counts against the ceiling; an accepted leftover whose size can't be read (locked, over 100 deep, a disk mounted inside, not a folder) refuses every start, which names what it saw; whoever wants it gone looks (a disk may be mounted inside, a job may still be alive) and removes it by hand.

## Where copies end

Copies are ordered all over this playbook; this is where they end. Remove a worktree or checkout with `git worktree remove PATH` (it refuses uncommitted work: look before forcing). What `heavy_run.py` left: point 4 above. Don't remove by variable, wildcard or age, and never remove what this session can't show it made: list it for the owner.

| What | Rule | Removed by |
|---|---|---|
| Worktree, branch checkout | One per task, in one folder named in the setup record, with the task and owner in its name | Implementer at task close; lead at session end and at resume |
| Verification checkout | One per verifier: the next frozen SHA is checked out in it, and checked to be clean and exact. Text and code only: media, datasets and build output are never copied into it | Verifier at PASS/FAIL, if no further round is due; otherwise at task close |
| Dependencies | Shared, or cloned copy-on-write (`cp -c` on APFS, `cp --reflink=always` on Btrfs/XFS) from one install per lockfile hash; never installed once per copy. An untrusted candidate never writes to the shared install | Lead when no open task uses that lockfile |
| Heavy jobs (suite, browser, build, mutation, fuzz) | Only through `heavy_run.py`: one per account, own folder, floor, ceiling and time limit. A stopped, refused or unknown job is not a PASS | The runner when the run ends; after a crash a person or the lead, by hand, after looking |
| Mutation and breakage runs | Copy only the files under test, never the tree | The runner |
| Screenshots, videos, traces, logs | Last run only, plus what a finding or release record cites; the record itself is kept | Whoever starts the next run |
| Xcode `DerivedData` | Named per task (`-derivedDataPath`) inside the worktree; the default folder is keyed by path, so it outlives the worktree | With the worktree |
| Gradle | One shared user home; project `build/` and `.gradle/` inside the worktree | `build/` with the worktree; the shared home by the owner's chosen schedule |
| CocoaPods, pub, npm and browser downloads | One shared cache per host | Owner's chosen schedule, with the tool's own clean command |
| Simulators, emulators | One named set per host, reused; not one per task or agent | Lead removes what it created at task close; runtimes by the owner |
| Trivy, OSV, SAST databases | One shared cache per host; not one per checkout | The tool's own clean command |
| Container images, volumes | Labelled with the task | Lead at task close, by label; never a host-wide prune |

Session start and resume: list the copies and what `heavy_run.py` says is left, remove the ended ones this project made, and compare the rest with the **temp space budget** in the setup record. Over budget: stop making copies and remove before continuing.

**Watch:** `watchdog_probe.py` with a `disk` policy, scheduled in the first hour (`CONTROL/WATCHDOG_SETUP.md`). It alerts well above the runner's stop floor, but a scheduled probe can come after a fast job was already stopped: the order of the numbers is not a promise of a warning. Numbers are provisional defaults, all settable: the runner's in `limits.json` in its own folder, the probe's in its inventory.

**Where it runs:** the account's home on a file system of one of these kinds: APFS or HFS+ that macOS lists as local; ext, xfs, tmpfs or btrfs on Linux. Anything else is refused. The kind is all it checks: it doesn't know whether a disk is internal. Tested so far only on APFS on macOS.

**Not enforced:** anything written outside `TMPDIR` escapes the runner; a process that leaves the job's group (a build daemon, for example) isn't seen or ended; an adversary of the same account is out of scope, and can release a hold or edit the limits; a job started without the runner; anything on a host where the probe isn't scheduled (`WATCHDOG_NOT_AUTOMATED`).
