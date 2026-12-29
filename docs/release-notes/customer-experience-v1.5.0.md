# Customer experience playbook v1.5.0

A minor release: new lessons, nothing removed. It builds on 1.4.0.

## What is new

- **Agents that work together, set up in ten minutes.** For a business with more than one agent or session: one shared page, one list of the owner's decisions, one line to each agent and one outside reviewer, with a check the same day. The page is `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`; the first-hour checklist has a new line for it.
- **Testing together.** The recipe `work-with-other-agents` has a new step 9, "Test together with care": each side writes its notes before it sees the other's, with its own known faults at the top, and rehearses alone first; no heavy job runs beside a timed test; a clean-up touches only what its owner made, or asks first; a search that finds nothing proves something only after it has found a thing that is known to be there.
- **Share the fact and its time, never the notes behind it,** when you tell another agent what you work on.
- **One job that needs several departments.** The new shared recipe `one-job-several-departments` (`RECIPES/one-job-several-departments/RECIPE.md`, with a worked example in `templates/WORKED_EXAMPLE.md`) is carried in this ZIP, together with `keep-every-promise`, which it links to. It is for a customer who has several things due at once, from several departments: each department looks before it writes, shares the fact and not the reason, and carries on with routine work; a hold needs the business's written rule and has a last day; when departments disagree, one question goes to the relationship owner; the customer gets one message, which the owner approves and sends first.
- In `AGENTS/README.md` (contact arbitration) the relationship owner decides when departments disagree about a customer, and the owner's one message goes first.
- In `ROUTES.md` a new offer or quote to a customer with an open complaint waits for the relationship owner's yes, and a renewal notice that the contract requires is not an offer and goes under that route. The recipe is named in the recipe tables of `START_HERE.md` and `COOKBOOK.md`.

Scripts and example files that changed: 2, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `PROFILE.template.json` | `636a835f44b7c9ac00d4f5be04b406d115665cbc90baad0e253b07606b0eda56` | an example file; only its version number changed |
| `RECIPES/keep-every-promise/scripts/promises.py` | `66585ed8b2bf7a3c903e8b1feb3ac92e0688a2661bad658b319eb240a320c305` | new in this ZIP, with the recipe it belongs to |

## How to go back
Go back to 1.4.0: download `Customer-experience-playbook-v1.4.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.4.0, check it against SHA-256 `9097345ea7d0be06e3dabd8b170c6d8dcf993aea9cb216435b49d52cee464d06`, and replace the folder. Keep your list of decisions, your shared page and your retro register, if you started them, with their history; never remove them. 1.4.0 does not have the new steps, but those files stay as plain files that people and agents can still read.
