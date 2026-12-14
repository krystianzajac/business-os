# Unattended host, runner and recovery checklist

A dedicated host with a remote terminal and disposable worktrees offers useful access ergonomics, but is **not** a universal prerequisite or a security boundary. An organisation may use managed cloud runners, dedicated VMs or approved isolated hardware. Separate persistent coordinator infrastructure from privileged release infrastructure.

## Build worker (can see source, not production credentials)

- [ ] Dedicated OS identity, VM/container or properly sandboxed workspace; least-privileged filesystem/network access. Separate the user's personal assistant, personal Keychain, browser profiles, GitHub sessions and cloud administration accounts.
- [ ] Agent has only repository-scoped development permission needed to create branches/PRs and read permitted private packages. Verify failed access to another company's repo and production accounts.
- [ ] Durable execution: a remote terminal and persistent session for human access if useful, PLUS a supervised service/heartbeat/restart strategy. Prove restart from a crash or reboot, resumable board/worktree state and one-writer locks; never spawn two concurrent writers on the same task.
- [ ] Store logs and snapshots with retention limits and secret filtering; copies and caches end as `OPERATIONS/DISK.md` says. Have an out-of-band watcher report a dead or stalled process; `health_probe.py` and `watchdog_probe.py` do not schedule themselves and a CLI process alone cannot work while stopped.

## Optional host self-reboot and unattended resumption

For dedicated long-running agent hosts prone to RAM pressure, the lead **may** be authorised to request a host reboot after independent owner approval and a proven resume-after-reboot drill. This is **OFF by default** and not a substitute for fixing memory use, process supervision, or a properly isolated host. See `OPERATIONS/HOST_REBOOT_AND_RESUME.md`, `TEMPLATES/HOST_REBOOT_APPROVAL.md` and `TEMPLATES/HOST_REBOOT_RESUME_NOTE.md`. Protect disk encryption, restart policy and one-writer locks; never disable FileVault silently or give an agent administrator credentials. Reboots require a host-wide quiet window and a rate limit enforced outside the lead.

## CI and production pipeline (must be independent where release-critical)

- [ ] Protected CI executes actual required tests against frozen candidate bytes, with reviewed workflow files and explicit write permissions. Untrusted PRs get no production secret or write token.
- [ ] Choose runner topology based on **total cost and isolation**, not simply 'free'. GitHub recommends ephemeral self-hosted runner lifecycle for autoscaling; persistent self-hosted runners can retain attacker-controlled state between jobs. Avoid broad self-hosted runners for untrusted code.
- [ ] If self-hosted: own the hardware/VM under the correct entity or shared-service contract, apply patching, runner registration/teardown, job isolation, disk wipes, isolation from the coordinator's home directory, monitoring and security controls.
- [ ] If hosted: map runner size/time, every job in the matrix, frequency, retries, preview deployments and billing alerts; verify provider hard-cap behaviour before unattended expansion.
- [ ] Release signer/deployer lives in its **own protected job/identity** after trusted checks. It can fetch the reviewed artefact and ship but cannot let an implementer forge a successful required check.
- [ ] Smoke/read-back checks validate the **live revision** and alerts fire on a forced failure. Rollback exists and a disaster restore drill was run on a separate test system.

## Failure drill (do once before unattended operations)

Kill a worker, expire a development token, interrupt a run at a safe checkpoint, make a required CI check fail, exhaust a test budget and simulate lost telemetry. The lead must resume correctly from immutable task records and never approve/release on incomplete evidence. If a separate supervisor or controlled secrets boundary doesn't exist, mark it NOT ENFORCED and keep the affected unattended capability disabled.

**Watchdog:** start from `CONTROL/WATCHDOG_SETUP.md`; install a durable scheduler and test that it observes live PID + stale transcript, not just nominal running status.

## Containers

Only where the product uses them: a pinned, supported base image; a build from the lockfile; a process that is not root; no secret in any layer; memory, CPU and disk limits; a health check; an image scan whose failure blocks the release; and the running image's digest read back after a deploy. Old images have an owner and an end.
