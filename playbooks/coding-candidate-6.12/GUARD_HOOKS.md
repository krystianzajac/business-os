# Guard hooks fail closed (Coding v6.12 candidate)

**Candidate: not released, not certified.** Published for review only. This page, `CONTROL/scripts/hook_settings_selftest.py`, its tests and `CONTROL/examples/hook_pins.json` are not part of the released Coding v6.11 in [playbooks/coding](../coding/START_HERE.md), which is unchanged and keeps its pin in `releases.json`. They grant no authority. At release the text below goes into the files it names, with the changelog, manifest and version bump. Two items change a review or stop rule, so they need the owner's approval at release.

Source: a member reported that a guard hook which timed out or could not start let the call through, for workers and the supervisor alike, and nothing reported it. A self-test that only looked for each script name in the settings file accepted 11 of 15 rewrites that leave a hook unable to deny. Their own reviewers and two adversarial readers found the gaps in turn. The supervisor's written description of the change also overclaimed, and the verifier failed the change on that sentence alone.

## What the harness does

Checked against the Claude Code documentation on 9 December 2026: the hooks reference (https://code.claude.com/docs/en/hooks), settings precedence (https://code.claude.com/docs/en/settings#settings-precedence) and the settings reference (https://code.claude.com/docs/en/settings-reference). Recheck them on your installed version.

Scope: these facts, and everything below, are for `PreToolUse` guards run as `command` hooks on macOS and Linux. Other events, other handler types and Windows behave differently; see the hooks reference before relying on them there.

- **By default a failed guard lets the call through.** "Non-blocking error: your hook exits with any other code, or fails in some other way, such as failing to start or printing invalid JSON. The action proceeds unless the hook is one whose failure blocks the action."
- **A timeout lets it through too.** "On `PreToolUse`, a timed-out `command`, `http`, or `mcp_tool` hook doesn't block the tool call, except for hooks whose failure blocks the action." A synchronous `PreToolUse` command hook times out after 600 seconds by default. Some other events have shorter defaults, such as 30 seconds on `UserPromptSubmit`.
- **The fail-closed option exists.** Set `"onFailure": "block"` on the handler. It needs Claude Code v2.1.295 or later for `command` and `http` hooks, and v2.1.328 or later for `mcp_tool` hooks. It counts as a failure: cannot start, an exit code other than 0 or 2, a timeout, and JSON that cannot be parsed. On `PreToolUse` a failure then blocks the call, as exit code 2 does. On `PermissionRequest` a failure denies the request instead, because exit code 2 is not read there. It has no effect on `Stop`, `SubagentStop`, `TaskCompleted` and `TeammateIdle` hooks, or on hooks that set `async` or `asyncRewake`.
- **`onFailure` does not catch a hook that exits 0.** `<hook> || true`, `true # <hook>` and `<hook>; exit 0` all exit 0. To the harness that is a success, so the call goes ahead. Only a check of the settings file catches them.
- **One key can switch every guard off.** Claude Code reads `disableAllHooks` after settings precedence: managed settings, then the command line, then local project, shared project and user settings. So a `true` in any of those files turns off user, project, local and plugin hooks unless a higher level sets `false`. A project `false` overrides a user `true`. "There is no way to disable an individual hook while keeping it in the configuration."
- **A command-line setting lasts one session.** `--settings '{"disableAllHooks": true}'` turns hooks off for that start only, whatever the project files say. It cannot turn off managed hooks: only `disableAllHooks` in managed settings does that.
- **A shell form hook runs through `sh -c`** on macOS and Linux. An `env` block in the settings file reaches the hook. If the command starts `bash`, a `BASH_ENV` set there runs first, and can end the hook with exit 0 before the guard starts. `NODE_OPTIONS` and `PYTHONPATH` do the same for Node and Python.
- **A minimum startup version is a managed setting** (`requiredMinimumVersion`). Without managed settings, the host check below records the installed version.

Released v6.11 already sets `"onFailure": "block"` and a 5 second timeout in `CONTROL/examples/claude_hook_fragment.json` and in the role hooks in `AGENTS/`. It does not say that every guard must, nothing checks that the settings file keeps them, and there is no recovery for a session that a broken guard locks out.

## 1. Guards fail closed, with a timeout

For `PLAYBOOK.md` section 12 and `CONTROL/README.md`, integration step 4:

- **Every guard fails closed.** A guard is any hook that denies a call: keys, protected paths, git, release. Each guard handler sets `"onFailure": "block"` and a short `timeout`, a few seconds, never the 600 second default. A guard that cannot run must deny, not allow.
- **Use exec form.** Set `command` to the interpreter and `args` to the script path, as the released fragment does. No shell, no pipes, no `&&`, no `||`.
- **The guard script exits only 0 or 2.** It denies with exit 2, or with exit 0 and the documented deny JSON. On bad input or an internal error it denies. It never exits 1 or 127.
- **Know the version.** `onFailure` needs Claude Code v2.1.295 or later. An older version ignores it, and the guard fails open again. Pin the version in managed settings where you can; otherwise the self-test checks it.
- **The settings file is part of the guard.** Adding, removing or changing a guard handler, its matcher, or any top-level key is the same tier as changing the guard script.

## 2. The settings self-test

For `CONTROL/README.md`, a new item in "Required negative installation checks", and the CI workflow. There are two uses, and they are not the same:

- **The deployment gate (CI).** A required check runs `hook_settings_selftest.py` from the base branch, never from the change, over the adopter's committed `.claude/settings.json` and `.playbook/hook_pins.json`. The script and both files sit under protected review. It runs in a CI checkout with synthetic data and no credentials, because its probes start the project's guard scripts.
- **Host qualification.** Before agents work on a host, and after any upgrade, run it with `--host`, `--claude-version` set to the output of `claude --version`, and `--host-settings` for every settings file in use there (user and local; CI cannot see them). Also list the managed settings and enabled plugins by hand, since the script does not read them. Then, in a real session, record one harmless allowed call and one harmless denied call through the harness.
- **The reference tests** in this candidate only show that the script behaves as described on fixtures. They are not the gate.

How it works:

- **Static checks first, and nothing starts if any fails.**
  - The pins file has its exact shape. Every guarded event has at least one guard, with deny probes and allow probes.
  - **Pinned top-level keys.** Every key of the settings file is pinned. `disableAllHooks` must be absent. An `env` block holds only pinned keys, each with a string value, and never a key that changes how a shell or interpreter starts, such as `BASH_ENV`, `NODE_OPTIONS` or `PYTHONPATH`. Those can never be pinned.
  - **Pinned commands, one to one.** Each guarded event holds exactly as many groups as there are pinned guards, in order. Each group is exactly a matcher and one handler. The matcher, command and args match the pins exactly, with no extra field. A script name alone is not enough. Events that are not guarded may not appear under `hooks`.
  - **Both fail-closed fields.** Each guard handler sets `"onFailure": "block"` and a whole-number `timeout` no longer than its pinned maximum.
  - In host mode, the version is given and is at least 2.1.295, and each host file exists and sets neither `disableAllHooks` nor a risky `env` key.
- **Then the probes,** for each guard, started as Claude Code starts an exec form hook, with an empty home folder:
  - **Known-deny probes.** Every pinned deny probe is denied within the timeout: exit 2, or exit 0 with JSON that names the event and sets `"permissionDecision": "deny"`. Pin one for each protected operation, not one per hook.
  - **Allow probes.** Every pinned ordinary call is allowed, so a guard that denies everything also fails. Only an explicit `"deny"` passes a deny probe. `"ask"` and `"defer"` are neither deny nor allow, so they fail both kinds of probe.
  - **Malformed payloads are denied.** On each payload in a fixed malformed set, the guard denies, so it exits only 0 or 2 and never lets bad input through.
- **PASS needs a complete record for every pinned guard.** The report lists one `PROBED` line per guard with its deny, allow and malformed counts, and a final line with the number of guards pinned, matched, probed and complete. Anything less is FAIL.
- Negative tests: each rewrite listed in "What the harness does", applied to a scratch copy, must make the self-test fail, and a configuration rejected by the static checks must start no handler.

## 3. Lock-out recovery

For `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`, a new part of section 4:

- **A session whose guards all deny cannot fix itself.** Every tool call it makes to repair the guard is denied too. Fail-closed guards make this more likely, so the recovery is written down, and rehearsed, before they are turned on.
- **Who, and by which route.** The project owner names one maintenance route that a person controls and agents cannot use: for example a separate administrator login, or a remote shell login whose key only that person holds. Write down the route and its holder. A chat message, the agent itself, a remote-control client of the same session, or any login an agent can drive does not count. If agents run under the same account with the same shell access, they can start a session with hooks off too. Record that as a known limit: hooks are not a security boundary, and real containment needs a separate OS identity.
- **Managed policy has its own owner.** Name the owner of any managed settings on the host. A managed guard stays on during this recovery. Only that owner can change it, through the managed settings path.
- **Steps:**
  1. Stop the locked session and any agents of that project.
  2. While nothing runs, repair the guard or its settings by hand from the maintenance route, through the normal review path for a guard change. Prefer this to starting Claude Code.
  3. Only if the repair needs Claude Code, start it once with hooks off for that start only: `claude --settings '{"disableAllHooks": true}'`. Close that session as soon as the repair is done. Never write `disableAllHooks` into a settings file to recover; it stays after the fix.
  4. Run the self-test, with `--host`. It must pass.
  5. Restart normally. In that ordinary session, check that one harmless denied call is denied and one harmless allowed call is allowed.
  6. Record what failed, who recovered it, by which route, and when.
- **Keep it supervised until it is observed.** Until the recovery has been walked through once on that host and the result recorded, keep the affected route supervised: no unattended work that depends on it.
- If no such person and route exist for a host, do not turn fail closed on there. Record the guard as fail open, with the reason.

## 4. Reviewers read the settings file, and the supervisor's prose is verified like code

For `AGENTS/independent-verifier.md`, `AGENTS/combined-reviewer.md` and `AGENTS/devils-advocate.md`, needing the owner's approval at release:

- **Read the settings file as well as the scripts.** For any change to a guard, or to `.claude/settings*.json`, read the full settings file at the frozen tree. A guard can be switched off without its script changing: a command rewrite, a removed `onFailure`, a top-level key or an `env` variable. Run the self-test and record its exit code.
- **The supervisor's prose about a guard is part of the frozen change.** Runbooks, readme notes, task cards and the change description say what a guard does. The verifier checks each such claim against the code and a probe, as it checks code. A claim that the code does not meet is a failed change, even when the code is right. Correct the claim or the code before PASS.

## Reference script and tests

- `CONTROL/scripts/hook_settings_selftest.py` runs the static checks, then the probes, as above. It fails closed: an unreadable file, a malformed or empty pins file, or its own error is a failure, and a static failure starts nothing.
- `CONTROL/examples/hook_pins.json` pins the released `claude_hook_fragment.json` and `pretool_guard.py`, with six deny probes covering each protected operation (hard reset, force push, a key path in a command, and key paths through Read, Write and Grep) and three allow probes.
- `CONTROL/tests/test_hook_settings_selftest.py` installs a recording stub around the released guard. It shows that the released example passes with a complete record, that each listed rewrite fails for its own reason, and that no rejected configuration starts a handler.

Run, from this folder: `python3 -I -m unittest discover -s CONTROL/tests -p 'test_hook_settings_selftest.py'`.

## Limits

- It checks configuration. It is not a security boundary. An agent that can edit the settings file can edit the pins too, so both sit under protected review and CI runs the base branch copy.
- It reads only the files it is given. Managed settings, plugin hooks and a `--settings` flag given at start are outside it; the host check lists them by hand.
- It covers `PreToolUse` command hooks in exec form on macOS and Linux. It refuses other events in the pins rather than passing them.
- The probes show that the pinned payloads are denied or allowed. They do not show that every bad call is denied.
- It cannot stop anyone with a shell as the same account from starting a session with hooks off.

## Release preconditions

This stays a candidate until both are done and recorded:

- live host qualification on a real host: the installed version, every settings source, and one harmless allowed and one harmless denied call recorded through the harness;
- one observed recovery drill along the named maintenance route.

## Success and rollback

Success: in a month of work, no guard change merges while any listed rewrite would pass, and the recovery has been walked through once by the owner. Rollback: drop the `onFailure` field, which returns the harness default of fail open, and the self-test row. Nothing else depends on them.
