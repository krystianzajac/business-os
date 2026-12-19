# Proven agent-team conventions - starter pack

These are small defaults for unattended development. Keep a single project-owned convention register for local details.

1. **One durable record:** a finding/task/decision in the approved board or versioned findings file is authoritative; a chat message is only a notification. Reviewers must be able to persist findings in their isolated folder.
2. **One writer per worktree:** commit/freeze authority is explicit; do not silently let two agents write the same tree. Test lock fencing and recovery after interruption.
3. **A message can cross a freeze:** whenever new findings or messages arrive, confirm their Git SHA/tree relevance before acting. Don't rewrite verified code without a new freeze.
4. **Don't interrupt active work for idle chatter:** agents read asynchronous notifications at task boundaries or safe idle points; urgent stop/security findings use the established high-priority path.
5. **Use the same reviewer during repair rounds:** preserve the independent task context and findings; retire it between tasks, and reuse exact-tree verification evidence rather than rerunning unchanged work.
6. **One independent negative control:** for consequential tests prove the test would fail if the claimed safeguard were absent. A mutation that did not apply is not a test. Show the mutation in place before the run; undo it by hand edit and show it undone, never by a version-control reset.
7. **Never hide exit codes:** use `set -o pipefail` or separate captured statuses; `test | tail` returning zero is not evidence of test PASS. To keep a long test log out of the context without hiding the code, run the command through `CONTROL/scripts/test_digest.py`: it ends with the command's own exit code, writes the full log to a file and prints a short digest (`CONTROL/README.md`).
8. **Rerun after material rebase/change:** a green test on a prior tree isn't a green test on this tree.
9. **Check the finished background job:** stalled browser suites, finished tasks with unread notifications, dead test monitors and pending PR merges need a watchdog-triggered reconciliation.
10. **Retry with evidence, not hope:** no more than two identical retries without changing diagnosis; run focused tests before re-running costly suites.
11. **Separate reversible decisions from governance:** decide low-impact implementation details, record why, tell the owner afterwards. Material scope, money, access and irreversible acts go through trusted authority.
12. **A pause is a switch, not a message:** `heavy_run.py --stop` (or `--hold` to let the running job finish); agents read messages late and keep starting runs.
13. **Stop creating extra trackers:** use the existing source of truth, one index and a resume point. Every recurring defect should prompt a test, lint rule or hook, or a written reason why not.
14. **A failure that happens only under load is a bug, not a flake:** reproduce it locally under deliberate load (through the heavy-job queue) and record a failure rate on the unfixed code first; fix it by forcing the order the test means to test, never with a retry or a longer timeout.
15. **Update the branch before CI:** before starting CI on a branch meant to merge, bring it up to date with its base, and merge nothing else into the base while that run is in flight.
16. **One poller per CI run:** watch each run with one poller at a fixed interval of about two minutes; parallel watchers use up the hosting API's request limit. Cancel stale queued runs for an offline self-hosted runner.
17. **Two review rounds, then an exit:** an independent review of one change has at most two rounds. The reviewer gives every finding a state: OPEN, CLOSED_WITH_EVIDENCE, MITIGATED or DISPROVEN, so round 2 rechecks those findings rather than starting a fresh review. After round 2, each finding still OPEN takes one of three exits. Try the first before the others: more hardening at the cap usually brings the next edge case. A **simplification** (take the feature out of the release, make its scope smaller, or remove what is hard to get right; the changed tree is still rechecked, core rule 6), a **host or environment check** recorded as evidence, or an **accepted risk**, written down by the person who owns that risk, with a concrete trigger that reopens it. The lead may accept only a minor finding on a T2 or T3 change; a T1 finding or a critical finding needs the owner, a security finding needs the waiver `SECURITY/CONTINUOUS_SECURITY.md` asks for, and a critical DA finding still blocks its release (core rule 10).
18. **On a host that several sessions or projects share,** follow "Shared hosts" in `OPERATIONS/DISK.md`: say that you wait, stop only what you own, end what you started, and never set a Git identity in a shared repository.
19. **Read the base before you merge:** a pull request merges into its own base branch, not into main. Before any merge, read the base. For a stack, check that the bottom pull request's files are identical to the approved top commit (same tree), then merge the bottom one into main. Merging the top of a stack puts it on the branch below, not on main. A pre-merge check should refuse a release merge whose base is not main.
20. **A review counts only as a formal review at the reviewed commit:** branch protection counts formal reviews, not comments. A reviewer's instructions require a formal review on the pull request, at the exact commit reviewed, for a pass and for a fail. A host can show an old approval carried onto a later merge commit, so compare the review's time and text with the head before relying on it.
21. **Push everything before round 1:** a change after the last review round leaves a verdict that no longer matches the commit and no round to review it. If a mechanical follow-up is certain, such as a merge from main, announce it in the first request as a delta check: a review of only what changed. Works with item 17.
22. **Announce a structural move before it merges:** moving or renaming many folders on the main branch puts open pull requests in conflict. Tell every session with open work first, so each can finish or plan one update afterwards. A pre-merge check should list the open pull requests the move would conflict with.

Each adopted convention should cite a real failure or measurement in the receiving project's private register. Project data is not copied into the distributable playbook.

## Small traps

- macOS has no `timeout`. This works on macOS and Linux: `perl -e 'alarm shift; exec @ARGV' 600 command`.
- In zsh, `"$sha:refs/heads/x"` changes the value, because `:r` is a modifier. Write `"${sha}:refs/heads/x"`. `set -- $x` does not split words in zsh.
- Runs started by a dependency bot get no Actions secrets. Use the bot's own secret store, with the least access.
- Before running an unfamiliar script or alias that deletes data or touches credentials, read what it does. Never remove a stored credential to fix an error without the owner's yes.
- A guard may need to read a commit message before it runs. Write the message file in one call and pass its literal absolute path in the next; a repeat of the refused command is refused again.
