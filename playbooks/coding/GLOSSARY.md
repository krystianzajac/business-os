# Glossary

Plain words for the terms this playbook uses. One sentence each.

- **Plugin:** an optional bundle of skills for Claude Code that opens the playbook's pages when a task needs them; the owner installs it by typing a command.
- **Skill:** a short instruction file that tells the agent which pages to open for one kind of task.
- **Release profile:** the owner's choice of who and what may release to production, either `protected_ci` or `lead_held_keys_accepted`.
- **`protected_ci`:** the default profile, where a protected release service with required checks releases, and the agent cannot change those checks.
- **Elevated mode:** an opt-in profile where the lead agent holds some release keys, allowed only after the owner records the decision somewhere the agent cannot edit.
- **T1, T2, T3:** risk tiers for a change: T1 is the highest (security, money, customer data, infrastructure) and needs a separate verifier, T2 needs one independent review, and T3 needs automatic checks and the lead's look; see [CORE_RULES.md](CORE_RULES.md), rule 5.
- **Candidate vs release:** a candidate (tag with `-rc`) is open for field testing and not yet run by a real project; a release is a final tag and the one to adopt.
