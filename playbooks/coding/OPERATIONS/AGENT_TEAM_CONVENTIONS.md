# Proven agent-team conventions - starter pack

These are small defaults for unattended development. Keep a single project-owned convention register for local details.

1. **One durable record:** a finding/task/decision in the approved board or versioned findings file is authoritative; a chat message is only a notification. Reviewers must be able to persist findings in their isolated folder.
2. **One writer per worktree:** commit/freeze authority is explicit; do not silently let two agents write the same tree. Test lock fencing and recovery after interruption.
3. **A message can cross a freeze:** whenever new findings or messages arrive, confirm their Git SHA/tree relevance before acting. Don't rewrite verified code without a new freeze.
4. **Don't interrupt active work for idle chatter:** agents read asynchronous notifications at task boundaries or safe idle points; urgent stop/security findings use the established high-priority path.
5. **Use the same reviewer during repair rounds:** preserve the independent task context and findings; retire it between tasks, and reuse exact-tree verification evidence rather than rerunning unchanged work.
6. **One independent negative control:** for consequential tests prove the test would fail if the claimed safeguard were absent. A mutation that did not apply is not a test.
7. **Never hide exit codes:** use `set -o pipefail` or separate captured statuses; `test | tail` returning zero is not evidence of test PASS.
8. **Rerun after material rebase/change:** a green test on a prior tree isn't a green test on this tree.
9. **Check the finished background job:** stalled browser suites, finished tasks with unread notifications, dead test monitors and pending PR merges need a watchdog-triggered reconciliation.
10. **Retry with evidence, not hope:** no more than two identical retries without changing diagnosis; run focused tests before re-running costly suites.
11. **Separate reversible decisions from governance:** decide low-impact implementation details, record why, tell the owner afterwards. Material scope, money, access and irreversible acts go through trusted authority.
12. **A pause is a switch, not a message:** `heavy_run.py --stop` (or `--hold` to let the running job finish); agents read messages late and keep starting runs.
13. **Stop creating extra trackers:** use the existing source of truth, one index and a resume point. Every recurring defect should prompt a test, lint rule or hook, or a written reason why not.

Each adopted convention should cite a real failure or measurement in the receiving project's private register. Project data is not copied into the distributable playbook.
