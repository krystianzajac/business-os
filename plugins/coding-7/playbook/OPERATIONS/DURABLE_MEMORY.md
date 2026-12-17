# Durable memory and resume across compaction

Memory is a small index of *current facts*, not a transcript dump. Store one durable fact per file (with source, verified date and supersession); maintain `TEMPLATES/MEMORY_INDEX.md` as the short load-on-resume index, and `TEMPLATES/RESUME_POINT.md` as the exact next action and relevant Git state. Keep protected owner decisions outside agent-writable memory.

At session start: read the index, reconcile with current repository, board, actual runtime and trusted authority, then read only the relevant fact files. At compaction/task handover: persist the current goal, next action, pending test job, SHA/tree, unsettled DA findings, blockers and outstanding costs. Retire obsolete facts instead of appending contradictory summaries.

A memory file never grants a new API permission, financial budget or release authority. If its claim conflicts with an authenticated external source, the external source wins. Company-specific customer identifiers or internal incidents stay private within that company's workspace.
