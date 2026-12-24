# Blueprints (candidate)

A Blueprint is a department ready to set up: scripts, invented records, acceptance checks and a full rollback, with one START-HERE file to follow.
Each business runs it on its own machine, under its own authority; Business OS never logs in to, reads or changes that setup.

**Every Blueprint here is a candidate: not released, not certified**, and none grants authority. See [KNOWN_LIMITS.md](../KNOWN_LIMITS.md).

| Blueprint | Version | Start here |
|---|---|---|
| Finance on Hermes, stage 1 | 0.13.1 (pre-release) | [finance-on-hermes/START-HERE.md](finance-on-hermes/START-HERE.md) |

Versions follow [`core/VERSIONING.md`](../core/VERSIONING.md). Finance on Hermes builds 1 to 13 ("Version: 13" in the feed) were pre-release and are recorded as 0.13.0, and the repair of their scripts and checks is 0.13.1; its next release will be 1.0.0, known internally as v14 while it is prepared.

- [UPDATES.md](UPDATES.md): the feed of changes, newest first. Check it before adopting anything.
- [ADOPTER-AGENT.md](ADOPTER-AGENT.md): the instructions a business's own Claude Code follows to pick up changes.
- [The Blueprint contract](../blueprint-contract/README.md) (draft): the schema, examples and validator a Blueprint will be declared in. It is not a Blueprint and is not in the feed.
