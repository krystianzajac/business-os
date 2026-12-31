# Reviewer findings: writable records without writable product code

The DA and independent reviewers should preserve durable findings, not rely on chat summaries. Give them Write/Edit in the role profile **only after** their context has been tested with a role-bound `CONTROL/scripts/role_write_guard.py` and, for meaningful isolation, with product source mounted read-only and each role's own writeable findings directory.

- DA: `.playbook/reviews/da/`
- T1 verifier: `.playbook/reviews/verifier/`
- T2 combined reviewer: `.playbook/reviews/combined/`
- UX reviewer: `.playbook/reviews/ux/`
- Lead local resume state: `.playbook/state/lead/`
- Matters about the business's own people (`AGENTS/README.md`): `.playbook/reviews/protected-findings/`. The DA, the T1 verifier and the T2 combined reviewer may write there, in addition to their own folder; the UX reviewer and the lead may not. The guard refuses a write unless the folder already exists as a real directory and is not a symlink, so create it at installation. Reading it is not a guard matter and is a separate installation check: the host gives read access to the independent person only, and no agent identity, and the guard does not verify that. If this folder is missing, redirected by a symlink or not writable, or the guard is not installed, the deposit is unavailable and the agent only stops, as `AGENTS/README.md` says. Test it as the other folders are tested: a simulated `Write` for each allowed role must exit 0, and for the UX reviewer, the lead, another reviewer's folder, a traversal and a symlinked folder must exit 2.

**Integration:** launch each role with a hook installed in that role's actual permission context; hard-code `--role` in that hook configuration, never infer it from agent-provided JSON or from an editable role declaration. Example self-test for the DA: send a simulated `Write` tool event for `.playbook/reviews/da/finding.md` and require exit 0, then `src/app.ts`, a symlink to source and `.playbook/reviews/verifier/finding.md` and require exit 2. The default `pretool_guard.py` remains separate for obvious credential and destructive-command mistakes.

**Limit:** a path hook is a tripwire only. Bash, MCP, a shell heredoc or tools with access to the same OS principal can bypass it. Real containment requires separate runtime identities/containers with read-only source and write-only state bind mounts, plus no production secrets. If that isolation cannot be installed, record `REVIEWER_WRITE_NOT_ISOLATED` and do not claim independent filesystem enforcement. Reviewers still must not edit implementation or their own test evidence to manufacture PASS.
