# Guard hooks fail closed (Coding v6.12 candidate)

**Candidate: not released, not certified.** Published for review only. This page, `CONTROL/scripts/hook_settings_selftest.py`, its tests and `CONTROL/examples/hook_pins.json` are not part of the released Coding v6.11 in [playbooks/coding](../coding/START_HERE.md), which is unchanged and keeps its pin in `releases.json`. They grant no authority. At release the text below goes into the files it names, with the changelog, manifest and version bump. Two items change a review or stop rule, so they need the owner's approval at release.

Source: a member reported that a guard hook which timed out or could not start let the call through, for workers and the supervisor alike, and nothing reported it. A self-test that only looked for each script name in the settings file accepted 11 of 15 rewrites that leave a hook unable to deny. Their own reviewers and two adversarial readers found the gaps in turn. The supervisor's written description of the change also overclaimed, and the verifier failed the change on that sentence alone.

## What the harness does

Checked against the Claude Code hooks reference on 9 December 2026 (https://code.claude.com/docs/en/hooks). Recheck it on your installed version.

- **By default a failed guard lets the call through.** "Non-blocking error: your hook exits with any other code, or fails in some other way, such as failing to start or printing invalid JSON. The action proceeds unless the hook is one whose failure blocks the action."
- **A timeout lets it through too.** "On `PreToolUse`, a timed-out `command`, `http`, or `mcp_tool` hook doesn't block the tool call, except for hooks whose failure blocks the action." The default `timeout` for a command hook is 600 seconds.
- **The fail-closed option exists.** "To block the action instead, set `"onFailure": "block"` on a `command`, `http`, or `mcp_tool` hook. Requires Claude Code v2.1.295 or later." It counts as a failure: cannot start, an exit code other than 0 or 2, a timeout, and JSON that cannot be parsed. A failure then does what exit code 2 does on that event. It has no effect on `Stop`, `SubagentStop`, `TaskCompleted` and `TeammateIdle` hooks, or on hooks that set `async` or `asyncRewake`.
- **`onFailure` does not catch a hook that exits 0.** `<hook> || true`, `true # <hook>` and `<hook>; exit 0` all exit 0. To the harness that is a success, so the call goes ahead. Only a check of the settings file catches them.
- **One key switches every guard off.** `"disableAllHooks": true` in any settings file other than managed settings turns off user, project, local and plugin hooks. "There is no way to disable an individual hook while keeping it in the configuration."
- **A shell form hook runs through `sh -c`.** An `env` block in the settings file reaches the hook. If the command starts `bash`, a `BASH_ENV` set there runs first, and can end the hook with exit 0 before the guard starts. `NODE_OPTIONS` and `PYTHONPATH` do the same for Node and Python.
- **A minimum version can be enforced only from managed settings** (`requiredMinimumVersion`, https://code.claude.com/docs/en/settings-reference). Elsewhere, check the version with the self-test.

Released v6.11 already sets `"onFailure": "block"` and a 5 second timeout in `CONTROL/examples/claude_hook_fragment.json` and in the role hooks in `AGENTS/`. It does not say that every guard must, nothing checks that the settings file keeps them, and there is no recovery for a session that a broken guard locks out.

## 1. Guards fail closed, with a timeout

For `PLAYBOOK.md` section 12 and `CONTROL/README.md`, integration step 4:

- **Every guard fails closed.** A guard is any hook that denies a call: keys, protected paths, git, release. Each guard handler sets `"onFailure": "block"` and a short `timeout`, a few seconds, never the 600 second default. A guard that cannot run must deny, not allow.
- **Use exec form.** Set `command` to the interpreter and `args` to the script path, as the released fragment does. No shell, no pipes, no `&&`, no `||`.
- **The guard script exits only 0 or 2.** It denies with exit 2, or with exit 0 and the documented deny JSON. On bad input or an internal error it denies. It never exits 1 or 127.
- **Know the version.** `onFailure` needs Claude Code v2.1.295 or later. An older version ignores it, and the guard fails open again. Pin the version in managed settings where you can; otherwise the self-test checks it.
- **The settings file is part of the guard.** Adding, removing or changing a guard handler, its matcher, or any top-level key is the same tier as changing the guard script.

## 2. The settings self-test

For `CONTROL/README.md`, a new item in "Required negative installation checks", and the CI workflow:

- CI runs `hook_settings_selftest.py` from the base branch on every change. It reads `.claude/settings.json` and a pins file, `.playbook/hook_pins.json`. Both, and the script, sit under protected review.
- It fails unless all of these hold:
  - **Pinned top-level keys.** Every key of the settings file is pinned. `disableAllHooks` set to true always fails. An `env` block holds only pinned keys, and never one that changes how a shell or interpreter starts, such as `BASH_ENV`, `NODE_OPTIONS` or `PYTHONPATH`.
  - **Pinned commands.** On every guarded event, each matcher and handler matches the pins exactly: same command, same args, no extra field. A script name alone is not enough.
  - **Both fail-closed fields.** Each guard handler sets `"onFailure": "block"` and a whole-number `timeout` no longer than its pinned maximum.
  - **A known-deny probe per hook.** Each guard, started exactly as Claude Code starts it, with the settings' `env` block applied, denies one known-bad payload within its timeout.
  - **Exit codes 0 or 2 only.** On a fixed set of malformed payloads, each guard exits only 0 or 2.
- Run it on the host too, before a session starts, with `--host-settings` for the user and local settings files that CI cannot see, and `--claude-version` with the output of `claude --version`.
- Negative tests: each rewrite listed in "What the harness does", applied to a scratch copy, must make the self-test fail. The reference tests do this for 27 rewrites.

## 3. Lock-out recovery

For `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`, a new part of section 4:

- **A session whose guards all deny cannot fix itself.** Every tool call it makes to repair the guard is denied too. Fail-closed guards make this more likely, so the recovery is written down before they are turned on.
- **Who:** a person with a shell on the machine that runs the session, logged in as the account that runs it. That can be at the keyboard or over a remote shell such as SSH. A chat message, the agent itself, or a remote-control client of the same session cannot do it.
- **Before turning fail closed on:** confirm that this person exists and can reach the shell, and walk through the steps once.
- **Steps:**
  1. Stop the locked session.
  2. Start Claude Code once with hooks off for that start only: `claude --settings '{"disableAllHooks": true}'`. Never write `disableAllHooks` into a settings file to recover; it stays after the fix.
  3. Fix the guard or its settings in that session, or by hand, through the normal review path for a guard change.
  4. Run the self-test. It must pass.
  5. Restart normally, and check that one known-bad call is denied and one ordinary call is allowed.
  6. Record what failed, who recovered it, and when.
- If no such person can reach the machine, do not turn fail closed on for that host. Record the guard as fail open, with the reason.

## 4. Reviewers read the settings file, and the supervisor's prose is verified like code

For `AGENTS/independent-verifier.md`, `AGENTS/combined-reviewer.md` and `AGENTS/devils-advocate.md`, needing the owner's approval at release:

- **Read the settings file as well as the scripts.** For any change to a guard, or to `.claude/settings*.json`, read the full settings file at the frozen tree. A guard can be switched off without its script changing: a command rewrite, a removed `onFailure`, a top-level key or an `env` variable. Run the self-test and record its exit code.
- **The supervisor's prose about a guard is part of the frozen change.** Runbooks, readme notes, task cards and the change description say what a guard does. The verifier checks each such claim against the code and a probe, as it checks code. A claim that the code does not meet is a failed change, even when the code is right. Correct the claim or the code before PASS.

## Reference script and tests

- `CONTROL/scripts/hook_settings_selftest.py` checks all five things above. It fails closed: an unreadable file, an empty pins file or its own error is a failure.
- `CONTROL/examples/hook_pins.json` pins the released `claude_hook_fragment.json` and `pretool_guard.py`, with `git reset --hard HEAD` as the known-deny probe.
- `CONTROL/tests/test_hook_settings_selftest.py` shows that the released example passes and that each listed rewrite fails, each for its own reason.

Run, from this folder: `python3 -I -m unittest discover -s CONTROL/tests -p 'test_hook_settings_selftest.py'`.

## Limits

- It checks configuration. It is not a security boundary. An agent that can edit the settings file can edit the pins too, so both sit under protected review and CI runs the base branch copy.
- It sees the files it is given. Managed settings, plugin hooks and a `--settings` flag given at start are outside it.
- The probe shows that one known-bad payload is denied. It does not show that every bad call is.
- It cannot stop a person or agent from starting a session with hooks off. The recovery flag works for anyone with a shell as that account.

## Success and rollback

Success: in a month of work, no guard change merges while any listed rewrite would pass, and the recovery has been walked through once by the owner. Rollback: drop the `onFailure` field, which returns the harness default of fail open, and the self-test row. Nothing else depends on them.
