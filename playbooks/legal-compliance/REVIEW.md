# Review

Template: REVIEW v1

## Who reviewed what

No independent review of this version has been done, and no qualified legal practitioner has checked the content. The content, disclosure and licensing of the text of 1.0.0 were read on commit `0fd026ec0f51d05f19eb5ef384ce53147847d64d`, the release text before its last changes (see [VALIDATION.md](VALIDATION.md)). Some wording was changed as a result. That reading was not a check by a qualified person. A record of the review of the earlier candidate is kept in the repository under `docs/reviews/`. It is not a review of this version.

Version 1.1.0 changes the structure of the documents and not their rules. The restructuring was compared with the 1.0.0 text sentence by sentence and cell by cell; nothing was lost outright. The findings, listed below, were small weakenings and were repaired in version 1.1.0. The checks run on version 1.1.0 were the template check, `validate.py`, the package's own reference checks, and the repository's full test suite. None of these is a review by a qualified person.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| Changes to some wording of the previous release were asked for | Not recorded | The changes were made | The individual findings are not listed in this package, so there is no proof beyond the statement in [VALIDATION.md](VALIDATION.md) |
| Three forms asked for proof that exists only after publishing, sending or filing as a condition for doing it (review round 1) | Not recorded | Approval and proof are now separate lists, and proposed customer terms are tested before they are published | The entry in [CHANGELOG.md](CHANGELOG.md); no further proof is recorded |
| In the route index, L10 gave the instruction of counsel to "the qualified owner", where 1.0.0 gives adviser instruction and budget to the human legal owner | Minor | The L10 owner reads "the human legal owner gives adviser instruction and budget" again | Fixed in [ROUTES.md](ROUTES.md); nothing left |
| "Who decides conflicts" could be read as letting the human legal owner override the qualified owner's own determinations (reporting, disclosure, privilege, notice eligibility, hold release) | Minor | The text now says the legal owner settles conflicts between routes and never changes those determinations | Fixed in [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md); nothing left |
| The new stop rule for cases about the business's own people could hold back a statutory deadline warning, which 1.0.0 would have sent | Material | The stop rule now lets an urgent warning through for a statutory or legal deadline and a legal hold, as well as danger to a person, a security or cyber exposure and a payroll cut-off | Fixed in [AGENTS/README.md](AGENTS/README.md); no test of this rule has been run in a business |
| The devil's advocate file did not list the required challenges and the prohibitions under their own headings (found while repairing the points above) | Minor | The file has "Always challenge" and "Also must not do here" with the 1.0.0 cases and prohibitions, each with its rule | Fixed in [AGENTS/devils-advocate.md](AGENTS/devils-advocate.md); nothing left |

## Open points

The independent central review and a qualified legal practitioner's review are still open (see "Not met" on the first page in [START_HERE.md](START_HERE.md)).
