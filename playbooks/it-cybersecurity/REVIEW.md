# Review

Template: REVIEW v1

## Who reviewed what

No independent review of this version has been done. No qualified expert has checked the content. The content, disclosure and licensing of the 1.0.0 text were reviewed while it was being prepared, on the release commit named in [VALIDATION.md](VALIDATION.md); changes to some wording were asked for and made. That was a tool-based review, not a check by a qualified person. Version 1.1.0 changes the structure of the documents and not their rules. The 1.0.0 text was compared with version 1.1.0 sentence by sentence, and nothing was lost outright. The findings and what was done about each are in the table below. The review of the earlier candidate is kept in the repository under `docs/reviews/`. It is not a review of this version.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| The two mentions of a version of the Coding playbook (module M1, host reboot, and the mode table) were reduced to "Coding's principles" | Minor | Kept as "Coding's principles", because those two files do not carry versions. The change is disclosed in CHANGELOG.md | Proof: CHANGELOG.md. Left: the version of the Coding playbook is no longer named in this package |
| The new stop rule for cases about the business's own people overrode the older protected direct route and urgent routes, and only "danger to a person" kept a warning. A security or cyber exposure was not carved out | Material | The stop rule now has the template's fixed text: a security or cyber exposure, a statutory or legal deadline, a legal hold, a payroll cut-off and danger to a person all still get their urgent warning. The devil's advocate file says the same. CHANGELOG.md says this is new and stricter | Proof: text in AGENTS/README.md and AGENTS/devils-advocate.md. Left: no agent test of the rule has been run |
| Not a finding: the devil's advocate file of 1.0.0 had its prohibitions and mandatory cases set out only in running text | Minor | Found while repairing version 1.1.0, not by a reader. The prohibitions are restored word for word under "Also must not do here", and a new "Always challenge" section lists the mandatory cases, each with its rule | Proof: the comparison of old and new text. Left: nothing |

## Open points

A qualified expert has not checked the content (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)).
