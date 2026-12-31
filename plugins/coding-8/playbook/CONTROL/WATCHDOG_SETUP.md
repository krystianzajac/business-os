# Durable local watchdog - setup and limitations

`CONTROL/scripts/watchdog_probe.py` is a *real executable liveness probe*, not a running daemon and not an autonomous restart controller. It inspects current OS PIDs, file modification times, locks and disk space against an operator-maintained inventory. It deliberately warns when a live PID has a stale transcript: running is not the same as progressing.

## Install on an agent host

1. Establish an **independent** OS-privileged scheduler **outside the lead Claude process**: systemd timer, macOS launchd job or a locked-down scheduler suited to the host. Keep the inventory and scheduled command outside an implementer's edit permissions. Keep spending/CPU within the approved envelope. A per-user macOS scheduler (a LaunchAgent) loads only after a graphical login. Where nobody logs in, the account owner installs a LaunchDaemon that runs as the agent's user, or uses cron, as far as the host allows, and a real reboot proves it (step 5). Before recreating schedules after a restart, list the ones that already exist and create only the missing ones.
2. Create a project-specific inventory using `CONTROL/examples/watchdog_inventory.json`. Point agent transcript paths to *actual verified* artefacts; their location is Claude version/host dependent, so inspect on each upgrade. Set a threshold appropriate to the longest legitimate wait. Maintain one writer lock/fence per worktree.
3. Schedule `python3 -I /path/to/watchdog_probe.py --inventory /trusted/path/inventory.json` every ~5-10 minutes, and alert to the existing owner/operations channel for non-zero exit. Every scheduled job records its last run, and the check fails when the last run is older than the job's period plus a margin: an installed schedule is not proof that it ran (the housekeeping probe below does this for drills). Have a separate service manager own the lead process itself. Test a dead PID, stale transcript and lock, unreadable inventory and low disk.
4. On alert, the supervisor **reconciles** the actual process, Git locks, PR/CI status and last durable resume point before attempting restart. Never run two writers for the same worktree. Never blindly `kill -9` or delete a lock from an expired transcript alone.
5. Test host reboot, sleeping Mac, network disconnect, quota exhaustion, watcher crash and controller restart. The scheduler is required in the first hour. If it cannot be installed yet, mark `WATCHDOG_NOT_AUTOMATED` as an open first-hour gap with an owner and a date: the first hour is not complete, and no 24/7 recovery is claimed.

Do not put `claude --dangerously-skip-permissions` under a privileged system service with broad owner credentials merely to avoid prompts. Use an isolated unprivileged service identity and protected release machinery where possible. When the owner has switched permission prompts off, the conditions are in [OPERATIONS/ELEVATED_MODE.md](../OPERATIONS/ELEVATED_MODE.md), "Second switch"; a start script that you add checks the record before it uses the flag.

## Disk policy

`disk` holds `path` (one volume per inventory), `min_free_gb` and `min_free_share` (one is enough; with both the stricter wins; with neither, 20% of the disk up to 70 GB), `max_growth_gb_per_hour`, `state_file` (an absolute path: the one file the probe writes, outside implementers' edit permissions) and `folders` (absolute `path`, `max_gb`) such as the temp folder, the worktree folder and the build caches. Whatever is not named takes the default in the script; the defaults are provisional. A growth reading compares free space with the oldest reading of the last 75 minutes, and counts less than an hour as an hour; with no reading in those 75 minutes (a machine that slept, a schedule that stopped) it says unknown. A damaged state file is reported and watching starts again. An inventory with `min_free_mb` and any descriptive keys of its own works as before 6.11; a near miss of a real key is taken for a misspelling and is an error (a few such names, like `warn_free_mb`, are known and tolerated), and so is any unknown key in an inventory without `min_free_mb`. `swap_warn_gb` and `process_warn_gb` (both optional, in GB) turn on the memory reading, on macOS and Linux: the result's `notes` give swap in use and the five largest processes (names only), an alert says that swap or a process is over its limit, and a reading the probe cannot take is an alert saying "not checked". Set `swap_warn_gb` so the warning comes before the disk floor. A missing folder is not an alert; an unreadable one is. Keep the alert floor above the stop floor of `heavy_run.py`.

## Optional full-host reboot

If an owner wants unattended recovery after RAM exhaustion, use `OPERATIONS/HOST_REBOOT_AND_RESUME.md`. This is a separate, default-disabled authority from restarting the lead process; prove reboot recovery before delegating host restart. A watchdog alert must not automatically grant reboot privileges.

## Housekeeping probe

`CONTROL/scripts/housekeeping_probe.py` is read-only, runs on the watchdog's schedule and reports two things that a rule alone does not prevent:

- **Forgotten copies:** a worktree or checkout of your own projects that nobody has touched for a day and that is not on the allow list. It reports name, age and size. It never deletes; the lead finds the owner first.
- **Overdue drills:** every recurring drill (restore, key rotation, access review) names its period and its own log, one line per run: date, what it ran on, PASS or FAIL. The probe warns when the last PASS is older than the period plus a margin, when the last run failed, and when there is no run on record. "Monthly, as a checklist item" is not a control. Where a responsibilities register already shows an overdue occurrence, use that instead of a second log.

What it cannot read it prints as NOT_CHECKED. When you add a drill, date its log back once, see the warning, and put it right again.
