# Changelog

Template: CHANGELOG v1

## Changes

Version v8.1.0-rc.1, 16 December 2026 (candidate, open for field testing, not released). New capability, nothing removed, so a minor version. What is new: onboarding: a first-10-minutes path at the top of START_HERE (which version to adopt, what to read first, one batched ask to the owner), a plain-language glossary, the plugin made optional, an identity check at the start of the first hour, and no pointer to a separate messaging repository; a capture step in the done step: before closing, the agent asks whether the work made something new and hard to copy, and if so drafts an entry for the private [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) for the owner to approve; the shared recipe `stay-current`, a scheduled update check (weekly by default) that reads the public release list, checks a download's SHA-256, and proposes an upgrade to the owner; the check is read-only and ends at the proposal: it compares the package manifest and the bundled files listed in `SOURCE.txt` (`RECIPES/` included), reports added, changed and removed files and marks scripts high risk, and it finds the published version in the `last_published` record while the next version is a candidate; installation is a separate procedure the owner authorises from a reviewed action list bound to the package's SHA-256; and the first-hour checklist has a line to set it up; the retry line of the agents page follows template v4: a warning nobody confirms goes to the next eligible recipient, not to the deputy; the release ZIP names its shared recipes folder `RECIPES/`, in capitals like the rest of the package, and START_HERE says so; three context ideas from an outside contributor: the `CLAUDE.md` form imports `AGENTS.md` with an `@` line, restates eleven rules for every turn and has a Compact instructions section (its Role contract, Runtime and learning and Delivery profile paragraphs are folded into those rules, each obligation kept and listed in a test, so the form stays under its 700-word limit), because Claude Code reloads that file from disk after compaction and loses what was only read with a tool; `CONTROL/scripts/test_digest.py` runs a test command, keeps the full log in a file and prints a short digest while ending with the command's own exit code; and `CONTROL/scripts/output_trim_hook.py`, an optional hook beside the pre-tool guard that sends a plain test-runner command through that script instead of the `| tail` filter, which hides the exit code, (an unexpected success in a unittest run counts as a failure, not as a pass; a pytest xfailed or xpassed test is counted as executed and shown apart), plus `CONTROL/scripts/ci_poll.py`, one poller per CI run (one lock per run id, whether or not the repository is written out). Context ideas A, C and D contributed by Adam (GitHub: adam-the-hero), from his pull requests #114, #116 and #117. They were built on Coding 6.11 and ported here to the 8.1 structure; his resume and size-count scripts and the skill-folder layout were not taken (the plugin builds its skills from the playbook's pages). It builds on the released 8.0.1 and keeps its pre-tool guard unchanged (the change log entry of 8.0.1 is below). a refused command can no longer hide behind a mention-only command such as `grep` or `git commit -m`, and the guard refuses text it cannot read. Agent copies are watched and ended on purpose: `CONTROL/scripts/copies_report.py` lists worktrees (subagent ones under `.claude/worktrees` included) and scratch folders against a budget (5 GB by default, exit 3 over it); a report-only hook runs it on `SubagentStop`, `SessionStart` and `Stop`; `--remove PATH` removes one finished worktree at task close and refuses unless it is not in use, has no untracked file and no ignored file (when only ignored files are in the way, the message lists the largest ones and points to the project's own clean command), and its HEAD is shown on the remote now (a recovery ref is kept); the report lists the largest scratch children and flags `node_modules`, and scratch is never removed by the script; `watchdog_probe.py` names the largest monitored folders when space is low; the watchdog and the hook are required first-hour steps. Field-lesson rules added: agent-team conventions 19 to 22 (read a pull request's base before merging, count only a formal review at the reviewed commit, push everything before round 1, announce a structural move), a "Silent integration failures" section (relay error rates, silence as unknown) with a re-probe of every consumer after a credential change, a narrow allowance for clearing build output inside agent worktrees, never pruning or killing by pattern on a shared host, and the disk floor lowered only by the account owner's `limits.json`. It stays a candidate until a real business has run it.

If you are on 8.0.1 (or 8.0.0): you may change nothing and keep working as before. To adopt it, keep the register in a private place with controlled access, name its owner, add the question to your close step and set up the update check. The `CLAUDE.md` change is a replacement of your project's file: take the `@AGENTS.md` line, the rules block (which now holds what the Role contract, Runtime and learning and Delivery profile paragraphs said) and the Compact instructions section into it, and keep the stronger local controls you have. The hook and the scripts are optional: install them as `CONTROL/README.md` says, and prove in a fresh session that a failing test command still shows a failing exit status. A candidate is for field testing: stay on 8.0.1 unless you want to test. If you are still on 8.0.0, update the guard first (see 8.0.1 below).

**What is risky in this upgrade.**

Text only (low risk): 12 documents and forms changed, which a person reads and judges: `AGENTS/README.md`, `BOOTSTRAP/FIRST_HOUR.md`, `CHANGELOG.md`, `CONTROL/README.md`, `COOKBOOK.md`, `FORMS/CLAUDE.md`, `MASTER_PLAYBOOK.md`, `NOTICE.md`, `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, `REVIEW.md`, `START_HERE.md`, `VALIDATION.md`. The checksum lists were rebuilt.
Scripts that changed (high risk, because a script runs): `CONTROL/tests/test_v69_consistency.py`, SHA-256 `ef84d3b11d9295572601fa0a02973f8ac3db6ca19fea108e6630cccea5b8d655` (it checks the version number). The pre-tool guard `CONTROL/scripts/pretool_guard.py` and its tests are those of 8.0.1, unchanged.
New scripts (high risk, because a script runs; none runs by itself, and the hook only after you merge it into your settings). Read each before you run it:

- `CONTROL/scripts/test_digest.py`, SHA-256 `6d6bcf921e2ebc96b9e8040b6666e993fd5e8dcc96f676f8252262b276d1a8f3`
- `CONTROL/scripts/output_trim_hook.py`, SHA-256 `5582f8f784c415e144b37da63eac3509cf9b9c13186cdfb8a3ccd1041da8ab58`
- `CONTROL/scripts/ci_poll.py`, SHA-256 `d2379cdf72acafa2150cee1f7c4156dc341680e431465f4f007cb677d0fb22dc`
- `CONTROL/tests/test_test_digest.py`, SHA-256 `05976ab95da13a8a77534bf2628adbb6bb22225b2833594de7fbb3e01031de75`
- `CONTROL/tests/test_output_trim_hook.py`, SHA-256 `aa5904e06c301ba2179b752e07aecfebe62ac5234191a2b819b9f932558cebcd`
- `CONTROL/tests/test_ci_poll.py`, SHA-256 `0cf0a958428504b85a732820bf2eed1d44dd0b4781980203d0c901f4b73d1bef`
- `CONTROL/tests/test_claude_md.py`, SHA-256 `4b824e9563fbc4814e929ef62ddc6f8cf5fa0f18ae2cede85463f786c6522b99`
- `CONTROL/tests/fakes.py` (a helper of the three tests above), SHA-256 `47426e50dbac01dc53c701f683bce2f2317e6f80401500ab515661bd77aee827`

New settings files (they change what a hook does when you copy them): `CONTROL/examples/output_trim_runners.json`, SHA-256 `eb25b1f11f2d23fa87ee140bddcd00bcf88350b5a90a88eaec80e90751e7d625`; `CONTROL/examples/claude_hook_fragment_with_trim.json`, SHA-256 `3ea46ea3234ee05c9a66df95d4ade320dfafc3f4c6cae615d5840bf797aa8620`.

Not tried in a real session: the tests run the scripts with fake tools; they do not show that Claude Code reloads the `CLAUDE.md` after compaction or applies the hook's rewrite (NOT CHECKED).

Version v8.0.1, 17 December 2026 (security release, released, not certified). A patch: a security fix that changes no rule and no duty. If you are on 8.0.0: update the guard; this closes bypasses where a refused command could hide behind a mention-only command. In 8.0.0, `CONTROL/scripts/pretool_guard.py` dropped a `grep`, `rg` or `git commit -m` command from the text it judged, after reading the text with its own lexer. In five places that lexer read the text differently from bash and zsh, so a refused command (a force-push, an options-first `git reset --hard`, a `op read`) on a later line or after a `;` was read as part of the mention-only argument and let through: a `#` followed by a quote and a line break; an ANSI-C quote `$'...'`; a backslash escaped by a backslash before a line break; a backslash and line break inside double quotes; and a quote inside a heredoc body. The first four were refused by 6.12.0 and are regressions in 8.0.0; the fifth was open in both. The fix: text with an ANSI-C quote, a backslash before a line break, a heredoc (`<<`, not `<<<`), or a comment mark over several lines is no longer trusted as "only a search or a message". It, and any text with a pipe, a file, an expansion or a substitution, is also judged with every quote ignored and split at each separator and line break, so a refused command is found wherever it hides. This also closes the known gap that an options-first refused command inside a double-quoted `$(...)` or backticks was allowed. Red-team testing of the fix then found more ways for the shell to read a refused command that the guard did not (138 of 230 hand-written samples were allowed before it). The guard now reads quotes, escapes, ANSI-C quotes (`$'\x67it'`, `$'--force'`), brace lists (`{git,push,-f}`, `-{f,x}`), globs that could name the program (`g?t`), comments and line breaks the way bash does, follows a variable, `${IFS}`, an empty expansion or a substitution that builds a command, an alias or function defined in the same text, and the text that `eval`, `sh -c`, `env -S`, `watch`, `trap` or an assignment runs; and it refuses what it cannot read, with exit 2 and the reason "incomplete shell text" for an unclosed quote, `$(`, backtick, `${`, `<(` or heredoc and a trailing pipe or `&&`, and also: an expansion that could supply a force flag, a subcommand or a path; `xargs` with `git push`, `git reset` or `rm -r`; a shell that takes commands from a pipe or a process substitution; git option abbreviations (`--forc`, `--h`); `git -c alias.x=` and `remote.x.push`; `op document|inject|run`; `security dump-keychain`; a credential path spelled with quotes, escapes, braces or a glob (`.e*`); a control character such as NUL. A property test builds thousands of combinations of mention-only prefixes, separators, wrappers and spellings of each refused command, and a test with very long text keeps the time bounded. A word that only might be a program (an expansion, a glob, an alias) counts only in command position and only with a refused subcommand or flag after it; an expansion among arguments is data, so `cp "$a" "$b"` and `git commit -m "uses $HOME and $USER"` pass, and a variable that the text itself sets to a plain value is replaced by that value. A replay of 396 ordinary commands that the 8.0.0 guard allowed is a test: only the 21 listed classes are refused, each with its reason. Ordinary single-line searches and commit messages that name a refused command are still allowed. What it now refuses although harmless: a push or reset with an argument that is an expansion (`git push origin "$(git branch --show-current)"`: write the branch or `HEAD`), `rm -rf` of a path that starts with a variable (`"$DIR/x"`), any text that spells `.env`, `.ssh` or `.aws` (also in a message) or a glob that could match one, a shell that reads a pipe, and a multi-line text with a heredoc or a backslash before a line break that merely names a refused command; send each command as its own single-line call, and write a commit message to a file (`git commit -F FILE`). Reported in business-os#135. The guard is still a best-effort check for obvious mistakes, not a shell parser, and what remains open is stated, not hidden: text made at run time (`printf` or `echo -e` escapes, base64) unless it is piped into a shell; a command, flag or path held in a variable, alias or file made by an earlier call; another program that does the same (`find -delete`, `python`, a copied or linked `git`); relative paths for `rm` (`..`, `.`, `*`); remote branches deleted or mirrored (`git push --delete`, `--mirror`, `:ref`); other `security` and `op` subcommands; and a new form of a command in text that cannot be parsed. A multi-line call whose heredoc body contains punctuation, followed by a pipe in the same call, can be refused although harmless; send the file write and the command as separate calls. The refusal message does not name which rule fired; naming it is an open improvement, not made in this release. No independent review of this version yet (see REVIEW.md).

If you are on 8.0.0: update the guard. Copy `CONTROL/scripts/pretool_guard.py` over your copy (and the test file `CONTROL/tests/test_pretool_guard.py` if you keep the tests), then run the guard tests. Nothing else changes. A project that relies on the guard should test this one soon.

**What is risky in this upgrade.**

Text only (low risk): 7 documents changed, which a person reads and judges: `CHANGELOG.md`, `KNOWN_LIMITS.md`, `MASTER_PLAYBOOK.md`, `NOTICE.md`, `REVIEW.md`, `START_HERE.md`, `VALIDATION.md`; the checksum list was rebuilt.
Scripts that changed (high risk, because a script runs): `CONTROL/scripts/pretool_guard.py`, SHA-256 `0d3dd6dc4898c7067dbd5e0ed062975e0f93251788b65f6f243b351b1484b29c`; `CONTROL/tests/test_pretool_guard.py`, SHA-256 `dfadee7722a4ffc2c1027629527f517c413d69f28c910ba3d4eca138811cd368`; `CONTROL/tests/test_v69_consistency.py`, SHA-256 `55447a70d954dd4e530533a86dfa2649a95ed1278adcb22a632be4bb6aa9b886`. Read each before you run it.

Version v8.0.0, 14 December 2026 (release prepared, not yet published). The playbook now follows the common playbook templates (`templates/playbook/`, each template at its current version), so that every playbook has the same standing documents in the same order. **No existing rule, gate, route, condition, authority or check was weakened or removed, and none was reworded.** The text moved under the template headings, word for word. The sixteen core rules keep their numbers. This is a major version because the template text adds duties that adopters must carry out (below) and renames two paths. Not tried in a project, and no independent review of this version yet (see REVIEW.md). The title of this file was "Release history - shareable edition".

Moved or renamed. `PLAYBOOK.md` is now `MASTER_PLAYBOOK.md`, with its seventeen numbered sections and their numbers unchanged, after the template sections; its status, objective and design-rationale paragraphs are now under "Scope". The `TEMPLATES/` folder is now `FORMS/`. The rules of `CORE_RULES.md` are grouped under eight headings, each as a bullet with its own number in bold: 1 Outcome and ownership; 2 Authority; 11 Sources and privacy; 3, 5 and 6 Checks and separate duties; 7 and 10 Actions and unknown results; 9 and 12 Stop and escalate; 8 and 16 Keep work moving; 4, 13, 14 and 15 Rules for this function. In `WHY_THIS_PLAYBOOK_EXISTS.md`, sections 1, 3, 4 and 2 are now under "The problem", "Lessons built in", "Design choices and trade-offs" and "What success looks like", and sections 5 to 9 keep their numbers. In `BOOTSTRAP/FIRST_HOUR.md`, "Ten decisions, with safe defaults" is "Owner questions, with safe defaults", "Day-one minimum" is "First-hour checklist", and "Before the first production release" is "Before any route leaves SHADOW". The role write guard allows one more folder, `.playbook/reviews/protected-findings/` (see the duties below). The safe action protocol, the conditions of `KNOWN_LIMITS.md` and the fallback rows of `AGENTS/README.md` were written more precisely after review. In `VALIDATION.md` the old sections follow the template's sections under their own headings. In `AGENTS/devils-advocate.md` the older sections "Financial adversarial challenge", "Cybersecurity adversarial challenge" and "Challenge process learning" are bold lead-ins under "Always challenge", and the earlier prohibitions are under "Also must not do here". In the lead's role file, the lead's sections are under the template headings. Paths cited in the pages, the tests and the plugin's skill list follow the renames.

Added. `ROUTES.md` (the index of the three routes), `COOKBOOK.md`, `DEPLOYMENT.md`, `CONTROL_AND_INTERFACES.md`, `KNOWN_LIMITS.md`, `REVIEW.md` and `AGENTS/README.md`, each written from the playbook's existing text. In `MASTER_PLAYBOOK.md`: the roles table, the loop table, the first-week setup of goals, loops and graphs, one fictional goal, the safe action protocol, the measures table and the weekly retro signals (the same as in `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`). A "Spend fewer tokens" section in `START_HERE.md` (nothing measured: NOT CHECKED).

Changed wording, listed in full. The first page's title paragraph states the status and that the playbook grants no authority. The devil's advocate file is the shared one: its old description ("Standing proactive sceptic; ...") is replaced by the shared description, and its name is now `coding-devils-advocate`. The hook of that file still names the role `devils-advocate`. The assurance levels of `VALIDATION.md` are a table. Sentences of the role files stand where the template's headings put them. In the optional host reboot page, line 15, "insurer/compliance" is now "insurer, compliance": two entries, with no change of meaning.

### If you are on 7.0.0

A project can stay on 7.0.0 until it is ready: nothing changes for it before it adopts this version. What you must do when you adopt it:

- **Name a person for every row of "People and routes"** in `AGENTS/README.md` before the first live draft, the independent person included. Nothing goes live until every row has a name (first-hour question 1).
- **Stop on cases about the business's own people.** If a matter may be about what somebody in the business did, failed to do or hid, or could gain from, or if that is unsure, the agent stops work on that item and says only "Stopped: a matter for the independent person." The business handles the matter under its own policy. An urgent warning is never held back. This is a new, stricter control (`AGENTS/README.md`, `KNOWN_LIMITS.md`).
- **Complete the first-week setup of goals, loops and graphs** (`MASTER_PLAYBOOK.md`) with evidence. It is now the first box of "Before any route leaves SHADOW" in `BOOTSTRAP/FIRST_HOUR.md`.
- **Carry the shared devil's advocate definition.** A serious concern may go straight to the owner without asking the lead; no reason to disagree is invented and no work is held over taste; a matter about the business's own people is stopped. The older prohibitions stay in force.
- **Role files follow templates v4.** They have no `model` key in the front matter, and the line `Model: the lead names the model when it starts this agent.` is in the body; the devil's advocate's line adds "; it is at least as capable as the model that did the work it challenges". **If you copied the role files from 7.0.0, remove any `model:` line from your copies** (normally in `.claude/agents/`), because Claude Code reads that field as a model name, and copy the `Model:` line into the body instead. The rule that the lead names a model for every agent is unchanged ("Model choice" in `AGENTS/lead.md`).
- **If you copied the devil's advocate file,** its `name` is now `coding-devils-advocate`. Update your copy; the hook entry is unchanged.
- **Follow the renames.** Use `MASTER_PLAYBOOK.md` for `PLAYBOOK.md` and `FORMS/` for `TEMPLATES/` in project instructions, scripts and copies. The first-hour questions are numbered 2 to 11 where they were 1 to 10; question 1 is new.

- **The carrier** passes on only the item's ID and the sentence "Stopped: a matter for the independent person." to the independent person, and holds the item until the business says how it goes on.
- **The independent person** opens the `protected-findings` folder every working day. Name them, and give them read access to that folder alone.
- **A matter about the independent person:** the agent saves nothing about it and says only "Stopped." The business needs its own route for this. An urgent warning that is also due still goes out.
- **Replace `CONTROL/scripts/role_write_guard.py`** if you copied it. It now also lets the devil's advocate, the T1 verifier and the T2 combined reviewer write in `.playbook/reviews/protected-findings/`, in addition to their own folder; the UX reviewer and the lead still may not. Create the folder before the first use (the guard refuses a write while it is missing, is not a directory or is a symlink), give read access to the independent person only (a host setting that the guard does not check), and run the handoff test (`VALIDATION.md`, A16). If the deposit is unavailable the agent saves nothing and only stops (A17).
- **State the time within which an urgent warning must be acknowledged,** with the names. A retry goes only to someone eligible, never back to a person who is, or may be, the person concerned; if nobody eligible acknowledges in time, the agent says only "Stopped." and puts one blocked card on the existing board (`WARNING_UNACKNOWLEDGED`, A19).
- **Name the recipient of each mandatory urgent warning** and its confidential fallback, one for each of: danger to a person, suspected fraud or theft, a statutory or legal deadline, a security or cyber exposure, a legal hold, a payroll cut-off and a spend incident (`AGENTS/README.md`).
- **Use the safe action protocol for every action outside the workspace.** A release follows the checks of its profile, `protected_ci` or elevated. An urgent warning and an update on the owner's board have their own authority and read-back steps, and need no release. While a result is unknown, the reserved spend and the lock on the SHA and branch stay held, and no second attempt starts (`MASTER_PLAYBOOK.md`).
- **Check the conditions in `KNOWN_LIMITS.md`.** The independent release credentials are a condition of a protected release, and the external watchdog scheduler a condition of 24/7 operation only; neither is a condition of development.
- **If you use the `coding-brief` skill:** the brief-and-scope recipe's Coding question still names the old `TEMPLATES/` records. Read `FORMS/TASK_CARD.md`, `FORMS/PRODUCT_BRIEF.md` and `FORMS/FEATURE_SPEC.md` instead (`COOKBOOK.md`). The recipe itself is shared and is changed in a separate change.

No existing rule was weakened or removed. Everything above that is new is stricter or adds a record.

### Going back to 7.0.0

Restore the 7.0.0 files, and the old paths `PLAYBOOK.md` and `TEMPLATES/` with them. The new duties above then no longer apply, and nothing else changes.

## v7.0.0 - every project guards its own secrets, reviews end, a lead that keeps moving (prepared 13 December 2026)

**None of these rules has been tried in a real project for this release.** Reviewers checked the text, and tests ran the scripts and examples. Treat each rule as unproven until your own project has shown that it works there.

### If you are on 6.12

A project can stay on 6.12 until it is ready: nothing changes for it before it adopts this version. If you adopt it and want to return, follow [Going back to v6.12.0](#going-back-to-v6120).

**The biggest job, so start here:**

- **Secrets, from day one.** Each project has its own session secret guard and its own required CI secret scan, both proven with a realistic fake and proven to refuse on failure, before work starts; v6.12.0 asked for secret scans before the first production release. A session that cannot be guarded works in restricted mode: no real credentials, and a person checks any text before it leaves the machine (`SECURITY/CONTINUOUS_SECURITY.md`, `BOOTSTRAP/FIRST_HOUR.md`).

**Stricter for every project:**

- **How we work** (`START_HERE.md`): work by the four principles. Compare the work with the last plan the owner approved; delete or simplify before you add; give every commitment an owner and a date; ask for independent views before a decision that is hard or costly to reverse.
- **Reviews.** At least three deliberate breaks for each T1 change (R1), the enforcing layer named (R2), a short recheck only for a purely mechanical merge (R3), critical journeys listed with their tests (R4), one named architecture owner (R5) and a second model family for the riskiest changes, or the owner's accepted gap (R6): `PLAYBOOK.md` section 5. At most two review rounds, then simplify, prove or accept the risk: `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, convention 17.
- **A guard refusal is a stop, even when it looks wrong** (`PLAYBOOK.md` section 2). The only retry is the form that the guard itself names.
- **The owner's queue.** Every ask says since when, what is recommended and what happens with no answer (`PLAYBOOK.md` section 13, `CONTROL/scripts/check_asks.py`).
- **Every agent's start-up instructions cover four points,** in the team's own words: start from the playbook, never idle while work is open, lead helpers, take part in the retro. A person checks them when an agent is added (`BOOTSTRAP/FIRST_HOUR.md`).
- **Every tool that can start work has the same guard**; one without a guard starts nothing (`CONTROL/README.md`).
- **Releases.** A held promotion is pinned, a status follows a read-back, an exemption needs four answers, "ready" means run on the target, a pass names what ran, and support is told first where there is a support team (`CONTROL/RELEASE_ENFORCEMENT.md`, S1 to S9).
- **Owner alerts use fixed wording**, with no text that an agent chose (`OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`, section 6).
- **Tests that meet the real thing.** Seven rules, T1 to T7, each where it applies: the real library over a mocked network, cleared as well as changed values, no fixed delays (`BOOTSTRAP/QUALITY_BASELINE.md`).
- **The lead chooses the model for every agent it starts, and names it** (`AGENTS/lead.md`, "Model choice"). Until now six role files said `model: inherit`, so a whole team could run on the lead's model, often the most expensive one. **If you copied those files, remove that line from your copies too,** normally in `.claude/agents/`; upgrading the playbook does not change them. You can do this today, also if you stay on 6.12. Removing the line is only half of it: Claude Code still falls back to the lead's model unless the lead names one at each start or `CLAUDE_CODE_SUBAGENT_MODEL` is set. This comes from Claude Code's documentation (read 13 December 2026); it was not tested in a live session.
- **The lead is never idle on one blocker.** It keeps a written queue of work that nothing blocks, and starts the next item while it waits (`AGENTS/lead.md`).
- **Recurring drills** each have a log, and a read-only probe warns when one is overdue or a copy is forgotten (`CONTROL/WATCHDOG_SETUP.md`, `CONTROL/scripts/housekeeping_probe.py`).
- **Debt has a share.** The owner sets the share of each cycle for bugs and technical debt (`OPERATIONS/LESSONS_AND_IMPROVEMENT.md`).

**Only if you use that part:**

- **Local guard, shell commands.** It now also stops a hard reset, a forced push, a forced or recursive delete outside the project and a password-tool read when the flags are split or long, when options come first, or after `sudo` and the like. It no longer stops a plain search or a commit message that only names such a command.
- **Connectors.** The local guard now also sees calls to connector (MCP) tools and stops each one that the project has not listed. Until now it checked none of them. Take the new script, the new hook entry and the list together (`CONTROL/README.md`, step 4).
- **`heavy_run.py`.** Replace it in every project of the account at the same time. First clear what the old runner says is left. A job's temporary folder is now in the system temporary area, not under `~/.playbook-heavy` (`OPERATIONS/DISK.md`); a v6.12.0 runner does not look there, so it would call what a v7.0.0 run left "only its record" and would not count it.
- **Heavy jobs need free memory.** `heavy_run.py` starts nothing under 10% free memory (`memory_share`, settable), or when it cannot read the figure.
- **Databases.** Schema changes are reviewed migrations tried on a copy first, accounts are separate, and a database with personal data records who read or changed it (`OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`, section 8).
- **On call,** only where someone has promised a response time: a named person and a back-up for every covered hour, and a page tested monthly (the same page, section 9).
- **Shared hosts.** A job stops and removes only what it started, labels its containers, and never cleans up the whole host on a schedule (`OPERATIONS/DISK.md`).

### Going back to v6.12.0

In this order:

1. Let running jobs end, and look at what v7.0.0 says is left. Clear it while the v7.0.0 runner is still there to name the folder.
2. If `memory_share` is set, remove `memory_share` from `~/.playbook-heavy/limits.json` and keep every other setting. v6.12.0 does not know that key and refuses every job with exit 76 while it is there. v7.0.0 works without it, at 10%.
3. Only then replace the script in every project of the account, at the same time.

If you took the connector entry of the local guard, remove it: the v6.12.0 script lets every connector call through. Give agents read-only connector access instead.

### Also added

- The first page now states the four principles that apply to all work under this playbook.
- Manual and exploratory testing, performance and scale, browsers and languages: `BOOTSTRAP/QUALITY_BASELINE.md`.
- Container disk space and where temporary folders go: `OPERATIONS/DISK.md`. Guards on a shared machine: `CONTROL/README.md`.
- Watchers that do not hide alerts: `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`. Containers, choosing a technology, elevated-mode mechanisms that exist, small shell traps: the page each belongs to.
- Five more points for a lead's routine check, as advice: `AGENTS/lead.md`.
- `OPERATIONS/GITHUB.md`: an Actions budget, ten rules against wasted minutes, and hosted or local agents. Optional.
- A weekly self-improvement retro, with its failure signals and metric: `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`. The duty starts only when the shared rule and recipe are approved; until then the existing weekly review stands.

The pre-tool guard decides as before on file and search tools. Required tests and release authority are unchanged.

## v6.12.0 - heavy jobs in arrival order, one scratch subfolder per agent, scouting (9 December 2026)

- `CONTROL/scripts/heavy_run.py`: heavy jobs start in arrival order. Each job takes a numbered ticket and holds a lock on it while it waits or runs; a dead waiter or holder gives up its place at once; `--accept` never ends the one-job guarantee; one deadline covers the whole wait; a waiter names the holder and calls one past its time limit OVERDUE, never signalling it; a signal while waiting ends only the wait; the one-minute load average is recorded at each end of a hold (`LOAD ROSE`, `LOAD UNKNOWN`). Every v6.11 guard is kept. `OPERATIONS/DISK.md` gains the queue and how a project opts in; synthetic load is a heavy job (`PLAYBOOK.md` section 9, item 5).
- A draft ticket left by a runner that died before naming it (`queue/.new-<hex>`) is removed by the next runner, under the queue lock, if nobody holds it.
- **Action on adoption:** use the same `heavy_run.py` in every project of the account. A v6.11 runner still respects the lock but takes no ticket, so it can start ahead of queued jobs. A run that a v6.11 `--accept` closed (`accepted, outcome unknown`) names no process, so after the upgrade it refuses every start until a person who saw its job end gives `--reconcile RUNID --who NAME`. One `--wait-minutes` deadline also covers the wait for an accepted job: a way that clears only after it gives the turn back.
- One scratch subfolder per concurrent writer: the brief line in `TEMPLATES/TASK_CARD.md` and `AGENTS/lead.md`; a complete **Scratch paths written** line in the verifier, combined reviewer, Devil's Advocate and UX reviewer reports; an optional root-level scratch listing for the lead.
- Scouting before implementation, as a measured trial: `OPERATIONS/SCOUTING.md`, `AGENTS/scout.md`, `TEMPLATES/SCOUT_BRIEF.md` and the read-only helper `CONTROL/scripts/list_test_collaborators.py` with its tests. One sentence each in `PLAYBOOK.md` sections 4 (a scout brief can raise a tier, never lower it) and 6 (Build step 2), and one line each in the implementer, lead, combined reviewer and independent verifier profiles and the task card. No core rule changes.
- `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`: three conventions (a failure only under load is a bug, update the branch before CI, one poller per CI run) and convention 6 wording (a mutation is shown in place and undone by hand edit, never by a version-control reset). Task card: every load experiment goes through the heavy-job queue.
- Adds `NOTICE.md` (credit line, source and licences) and the credit line under the title of `START_HERE.md`, so a copy of this folder alone keeps its licence terms.
- The pre-tool guard is unchanged. No change to review independence, required tests or release authority.

## v6.11 - copies end, and heavy jobs queue (1 December 2026)

- Adds `OPERATIONS/DISK.md`: every test's temporary folder is removed, and every worktree, checkout, build output and cache has an owner and an end, with one short line where each kind of work is ordered. Earlier versions ordered copies and, apart from one sentence in `EXISTING_SOFT.md`, never their end.
- Adds `CONTROL/scripts/heavy_run.py`: one heavy job at a time per account, in its own folder, under a free-space floor, a ceiling and a time limit. The folder is removed when the run ends, and the run fails if anything was left in it; what can't be removed is named, and a run that did not record its end refuses later ones until `--accept`. It removes and judges nothing else. `--stop`, `--hold`, `--release`; every inspection is yes, no or unknown, and unknown never passes for no. What was tested where is in `VALIDATION.md`.
- Extends `watchdog_probe.py`: floor in GB and as a share of the disk, growth per hour, size of named folders. It now writes one state file. Inventories with `min_free_mb`, with or without descriptive keys, work as before, unless such a key is a near miss of a real one: it is then taken for a misspelling and refused (names like `warn_free_mb` and `min_free_pct` are known and tolerated); the alert text now also gives the space left. Defaults are provisional.
- **Action on adoption:** the setup record requires `disk_budget` and `temp_space_budget_gb` from the develop phase, so a record from 6.10 or earlier reads `INCOMPLETE` until they are stated. Projects pinned to an earlier version are unaffected.
- The pre-tool guard is unchanged. No change to review independence, required tests or release authority.

## v6.10 - optional host reboot and unattended recovery (27 November 2026)

- Adds default-disabled owner-delegated host reboot, with proven recovery before granting restart, trusted supervisor, quiet-window coordination, rate limits, narrow privilege and independent post-boot evidence.
- Adds approved-host and resume-note templates; explicitly avoids treating FileVault-off/auto-login as a safe default.
- Adds negative-path documentation tests. No change to existing production release/security authority.

## v6.9 - consistency corrections (23 November 2026)

- Corrects stale adoption and primary playbook version labels.
- Moves release-history and validation headings to the top of their respective files.
- Uses the existing task-state vocabulary in product release notes and a separate descriptive deployment-outcome field rather than inventing machine statuses.
- Adds regression contracts for current-version alignment, header hierarchy and release-status vocabulary. This is a corrective documentation release with no change to release authority or security architecture.

## v6.8 - product release notes (23 November 2026)

- Clarifies that the playbook changelog is distinct from release notes for applications built under the playbook. Adds an evidence-based product release-note workflow and reusable template, including actual deployed revision, customer/internal audiences, privacy-safe disclosures, rollback corrections and publication ownership.
- Connects the workflow to launch guidance and release enforcement checks; adds focused contract regressions. Does not alter v6.7 security, governance or release-authority decisions.

## v6.7 - operational assurance and UK personal data (22 November 2026)

- Adds explicit, proportional standards for independent audit trails, system log collection failure, end-to-end error reporting, independent backups and measured restoration (`OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`).
- Adds a UK GDPR engineering/governance playbook covering controller/processor accountability, lawful bases, DPIA, DSAR, AI vendor data flows, transfers, erasure/backup restoration and timed breach decisions (`SECURITY/UK_DATA_PROTECTION.md`). UK legal details require owner/legal confirmation.
- Adds a non-authoritative structured evidence template and fail-closed reference linter with adversarial negative tests (`CONTROL/scripts/operational_assurance_probe.py`). These check references, **not** operational truth or legal compliance.
- No other v6.6 architecture decisions reopened.

## v6.6 - narrow follow-up (21 November 2026)

- Extends case-insensitive T1 floors to tenant isolation, RBAC, permissions, rate limiting, security-folder proofs and public contact/form handlers, with classifier regressions. Semantic changes still need explicit assessment.
- Removes the persisted checkout token header immediately after trusted-base fetch, including failure cleanup, before PR object inspection. Keeps `pull_request_target` data-only; this sample is not installed governance.
- Gives concrete externally controlled owner-decision evidence examples for small teams, with real access isolation required.
- Clarifies a tightly bounded owner-approved ordinary customer-data opt-in for elevated mode, with enforced named exclusions, read-only data access, independent backup and restore evidence, and setup linter checks. Other excluded classes stay ineligible; the linter cannot authenticate an owner.
- No other v6.5 decisions changed.

## v6.5 - unattended release profiles and hardened starter controls (21 November 2026)

- Fixes high-risk starter-policy defaults: unknown paths now T1, explicit routine-code T2 allowlist, case-insensitive protected filenames for governance, workflows, data/migrations, middleware, webhooks and lockfiles. Also avoids the false positive from overbroad `*lock*` matching and ignores unrelated `Tiered pricing` prose in a commit message.
- Adds `CONTROL/RELEASE_ENFORCEMENT.md` and an example trusted-base-only PR risk workflow. Clearly exposes the self-edit limit of the older `pull_request` sample. Organisation required workflows and separate credentials remain the stronger solution; privileged `pull_request_target` never executes candidate code.
- Adds opt-in `lead_held_keys_accepted` elevated delivery alongside autonomous protected CI, with external authenticated owner decision, data eligibility, existing independent checks and rollback, honest `RELEASE_NOT_ENFORCED` labelling and an exit plan. The setup-record linter now rejects missing elevated decision references and ineligible classes, without treating a self-declared reference as authentication. Neither profile needs repetitive manual Merge or Deploy clicks after setup.
- Adds a tested direct file-tool reviewer Write/Edit fence plus role-specific frontmatter hooks, a tested local PID/transcript watchdog probe (not a scheduler or restart controller), and explicit installation/negative-test guidance.
- Separates a practical first-hour new-project checklist from before-first-release assurance; adds owner direction, ten safe-default decisions, session capabilities, scope-aware data handling and delegated DNS.
- Adds durable memory index/resume point, short agent-team conventions, model guidance, frozen material specs with `[SPEC <ID> AS-n]` scenario trace, and recurring lessons that become permanent regression guards or documented exceptions.
- Adds one machine-status glossary with a contract test; de-duplicates assurance caveats by reference to the rationale map. The existing T1/T2/T3 lanes, independent T1 verification, T2 fast lane, cross-company boundaries, continuous vulnerability monitoring and spend controls remain intact.

## v6.4 - whole-system rationale and adversarial corrections (21 November 2026)

- Adds `WHY_THIS_PLAYBOOK_EXISTS.md`, explaining objectives, decisions and trade-offs. Read once at adoption, not on every agent turn.
- Fixes the **sample** risk-tier policy's inadequate common-filename coverage for authentication, payments, container/IaC, hosting and mobile entitlements. Adds negative Git-history tests and preserves the ordinary docs-only T3 fast lane.
- Adds explicit `self_attested_only` metadata and warning to cost and agent-health probe CLI responses while retaining existing statuses and exit codes. Adds CLI regression tests.
- Adds fail-closed wall-clock bounds for the sample risk checker's Git subprocesses and a CI job timeout to reduce unattended stalled-run cost, with a regression test.
- Requires project-specific sensitive-path mapping and deliberate tier-downgrade tests at bootstrap. The path checker remains a minimum floor, not a semantic reviewer or independently protected CI by itself.
- Preserves the T1/T2/T3 lanes, permanent DA, frozen verification, autonomous protected delivery, privacy boundaries, continuous security, spending authority, Flutter default, company-neutral bootstrap, durable state and controlled lessons loop.

## v6.3 - project bootstrap and continuous improvement (21 November 2026)

- Adds `SECURITY/CONTINUOUS_SECURITY.md`, a security-profile template and a tested optional security snapshot checker covering PR/build scans, post-release vulnerability monitoring, stale/missing reports and incident response. No scanner or vendor schedule is silently installed.
- Adds a one-time, company-neutral project bootstrap with legal/technical boundaries, provider access, CI/cost authority, build-host configuration, recoverability and real unattended delivery proof.
- Makes Flutter/Dart the default for new iOS/Android applications, with an authorised, evidence-backed exception path; keeps existing product stacks where replacement is not justified.
- Adds **ready-to-copy** `TEMPLATES/CLAUDE.md` and `TEMPLATES/AGENTS.md`, drawing on tested short-project-instruction practices. No mandatory duplicate rulebook or task tracker.
- Adds portable quality guarantees and an evidence-based reuse decision checklist. Approved internal component libraries, backends, scaffolders and operations harnesses are optional and must pass real consumer/recovery checks.
- Adds `OPERATIONS/LESSONS_AND_IMPROVEMENT.md` and `TEMPLATES/LESSON_ENTRY.md`, defining event-driven capture, weekly project reflection, bounded experiments and trusted governance for promotion.
- Includes a reference project setup record and offline self-attestation linter, with explicit warning that this does not enforce release authority, spending or mobile signing.
- Preserves the inherited risk classifier, security tripwire, health and cost probes and their tests. See `VALIDATION.md` for current test counts and limitations.

## v6.2 - metered-spend controls

Introduced a spend envelope, recurring CI/API cost estimates, protected budgets, billing/run-rate snapshot checks and documented safe handling of exhausted budgets. Cost-saving measures cannot bypass required security tests or cause unverified releases.

## v6.1 - adversarially corrected monitoring

Expanded input validation and regression tests to prevent incomplete monitoring snapshots falsely reporting healthy states; retained risk tiers and protected release authority.

## v6.0 - specification discipline without a new dependency

Introduced risk-appropriate intent/requirements clarification, traceability, consistency challenges and bounded convergence. No external Spec Kit installation, new tracker or per-task owner review gate.

## v5.1 and earlier - lean autonomous operating system

Established New Soft, Existing Soft and configuration-as-code routes, permanent DA, task-scoped role lifecycles, T1/T2/T3 review, frozen-tree verification, protected autonomous release where proven, test/monitoring reference scripts, conservative usage under fixed subscriptions and preservation of stronger existing project harnesses. Earlier tests corrected Git-history and monitoring edge cases. The templates are never a substitute for installed provider protections.

**Distribution note:** this log intentionally contains no client incidents, private tool names, financial account data or project-specific research measurements. Keep such material in the owning organisation's private incident board, not in a publicly shared playbook.
