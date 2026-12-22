# Changelog

Template: CHANGELOG v1

## Changes

Version 0.1.0-rc.3, 22 December 2026. Adds one severity table in MASTER_PLAYBOOK.md, with who sets and who may lower a level and a rating rule for a missing or optional required check; R01 and the estate inventory record the required checks and whether the secret scan is among them; R01 takes the owner's scope, not every repository on the host; R02 names a minimum set of scan categories, including CI workflows and host settings, full-history scanning and a proof that a scanner can find something; one reading list for a first run and for later runs; a small-estate path for the first sweep only in START_HERE.md; a 90-day window and a run-level proxy in R06; a new owner question 11 asks which projects use each shared base repository; severity levels also cover findings that are not missing checks; scan coverage records the commits actually scanned and a positive control with the same configuration; findings carry confidence and owner status; the read-only way to record the steward identity's permissions. Removes the undefined "owner's limit" in R01 and the repeated loop column. No rule, authority or check was loosened. What an adopter must do: nothing; it is not released.

Version 0.1.0-rc.2, 16 December 2026. A refresh of wording, nothing added or removed, so the next candidate number (`core/VERSIONING.md`). AGENTS/README.md follows template v4, whose retry line says an unconfirmed warning goes to the next eligible recipient, not to the deputy. START_HERE.md names the `RECIPES/` folder of the release ZIP, not `recipes/`. Nothing else changed. What an adopter must do: nothing; it is not released.

Version 0.1.0-rc.1. First candidate. Adds the playbook: eight routes, five agent roles files and human cards, eight forms, and the standing documents on the shared templates. Why: a company's existing code needs a schedule and an owner that no single project has. What an adopter must do: nothing yet, it is not released; to try it, follow [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) in shadow mode. No rule, authority or check was loosened, because nothing existed before.
