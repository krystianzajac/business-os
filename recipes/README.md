# Recipes

Reusable procedures for human and AI teams, under the [recipe contract](recipe-contract/CONTRACT.md). They describe how to execute and reference capability IDs and policy, not mandatory vendors. They grant no authority. All are candidates, not approved, and **draft-only**. New recipes start from the [template](recipe-contract/TEMPLATE.md).

**When draft-only ends, for adopters:** when someone independent has checked the classification for your setting, and a person wherever the contract's row B applies. `merge-verified-candidate` and `independent-parallel-verification` always need a person's check, and merging also needs the repository owner's recorded written mandate, a frozen commit verified by someone who did not write it, and no open reserved owner decision: merging follows each owner's own recorded rules, and a recipe grants no authority.

"Reported, unchecked" is what a recipe's author said of their own use. Nobody independent has checked it against a dated, version-matched result.

| ID | Outcome | Mode and evidence |
|---|---|---|
| [merge-verified-candidate](merge-verified-candidate/RECIPE.md) | A frozen commit, verified by someone who did not write it, merges under branch protection without bypass | Draft-only: classified, not yet checked. SPECIFIED |
| [independent-parallel-verification](independent-parallel-verification/RECIPE.md) | Someone who did not write the work reproduces it from exact SHAs; the verdict gates the merge | Draft-only: classified, not yet checked. SPECIFIED |
| [qualify-agent-for-role](qualify-agent-for-role/RECIPE.md) | A human decides an agent's qualification from fixed criteria and source records | Draft-only: classification and contract fields missing. SPECIFIED |
| [agent-teams](agent-teams/RECIPE.md) | A lead stays available to humans while a standing, role-named team delivers in parallel | Draft-only: classification and contract fields missing. SPECIFIED |
| [onboard-agent-identity](onboard-agent-identity/RECIPE.md) | An agent gets its own least-privilege identity with no credential fallback | Draft-only: classification and contract fields missing. Composition of two linked recipes. SPECIFIED |
| [durable-memory-and-resume](durable-memory-and-resume/RECIPE.md) | Any agent can stop, hand over and resume without losing the goal, the next safe action or what was verified | Draft-only: classification and contract fields missing. SPECIFIED |
| [register-recurring-responsibility](register-recurring-responsibility/RECIPE.md) | Every recurring responsibility has one canonical schedule, an owner and deputy, a verified source, acceptance evidence and an honest automation status | Draft-only: classification and contract fields missing. SPECIFIED |
| [council-session](council-session/RECIPE.md) | A human decision owner gets independent, challenged advice on one hard decision, with dissent kept and the decision recorded with an owner and due date | Draft-only: classification and contract fields missing. SPECIFIED |
| [brief-and-scope](brief-and-scope/RECIPE.md) | Every commissioned piece of work starts from a one-page brief the requester confirmed in one tap, with a functional spec only where a stated rule calls for one; question banks for coding, projects, product design and the other departments | Draft-only: triggers listed, not yet classified or checked by anyone named. SPECIFIED |
| [label-financial-figures](label-financial-figures/RECIPE.md) | Every reported figure carries one figure label, a source, a currency, an as-at time and an entity; funding states are never added into cash | Draft-only: classification and contract fields missing. SPECIFIED |
| [verify-contact-and-pipeline-history](verify-contact-and-pipeline-history/RECIPE.md) | Claims of prior contact rest on recorded searches; a contacted stage on the sent message, a replied stage on the party's incoming reply; never on a draft or a CRM stage | Draft-only: classification and contract fields missing. SPECIFIED |
| [sabotage-tests](sabotage-tests/RECIPE.md) | Every test, guard, monitor, backup, alert and CI gate has a recent deliberate break that it caught; mutants on scratch copies only, at least three per changed safety-relevant file, every survivor a finding | Draft-only: triggers listed, not yet classified or checked by anyone named. SPECIFIED |
