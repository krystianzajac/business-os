# Durable memory - core module, common architecture v0.1.1 (proposed)

Status: shared rule for every department's agents; not an installed runtime or grant of authority. It adds to `COMMON_ARCHITECTURE.md` v0.1 (section 6, "Durable memory") and changes nothing in it. Lifted from the Coding playbook v6.11 (`OPERATIONS/DURABLE_MEMORY.md`), which stays as released.

## The rule

1. **A small index of current facts.** Memory is a short index, read at every start, of facts that are true now. It is not a transcript.
2. **One fact per file.** Each fact file records its source, the date it was last verified, and which earlier fact it supersedes. Retire an obsolete fact; do not append a contradicting one. Each correction or lesson is classed one-off (it stays on its own item) or durable (a standing rule, recorded with its scope, effective date and what it supersedes, or "none").
3. **Memory is never authority.** A memory file grants no permission, budget, release right or approval. Protected owner decisions live outside agent-writable memory.
4. **The authenticated source wins.** At start, reconcile the index with the authoritative records and systems before acting. Where memory and an authenticated source disagree, the source wins and the memory is corrected.
5. **No customer data in memory.** Point to the authoritative record instead. Company-specific identifiers and internal incidents stay in that company's private workspace.

Before stopping, summarising or handing over, record the exact next action and its state. The [`durable-memory-and-resume`](../recipes/durable-memory-and-resume/RECIPE.md) recipe gives the steps and templates.

## Memory services (optional)

An approved memory service may sit beside the files; see the Blueprint for the engine in use. The files stay the system of record, and nothing a service returns is authority.

## Compatibility and migration

- Additive. `COMMON_ARCHITECTURE.md` is unchanged, so its v0.1 pin and the copies bundled in GTM v1.2 and the design kit v1.0 stay valid. No released package changes.
- Coding v6.11 already follows this rule in its own words. GTM v1.2 and the design kit pin v0.1 and need nothing.
- Candidates keep their common architecture v0.2 candidate pin unchanged; they do not re-pin to v0.1.1. To adopt this module, a candidate's own reviewed change adds it as a separate pin (this file's path and SHA-256), adds it to what agents read at start, and maps its memory text to the five points above. Every v0.2 control stays in force, and any stricter local rule wins.
- Rollback: for a candidate, remove only that module pin and the start-up reference; its v0.2 pin is untouched. For this repository, set the core back to v0.1 and remove the module and its entry.

Evidence level: SPECIFIED.
