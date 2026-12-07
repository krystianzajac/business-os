# Coding variant: to a PRD with acceptance criteria

## Produces

The brief as a short product requirements document: who it is for, user stories, acceptance criteria written as given, when, then, and the quality requirements that apply. A spec only by the recipe's rule. In a project that runs the Coding playbook, the output goes into its existing records and adds no new format: a small change into `TEMPLATES/TASK_CARD.md`, a new product into `TEMPLATES/PRODUCT_BRIEF.md`, a spec into `TEMPLATES/FEATURE_SPEC.md` (see [Coding playbook templates](../../../playbooks/coding/TEMPLATES/)). That playbook's rule stands: specification depth follows uncertainty, not risk tier.

## Questions

Ask after the core, only where the answer is not already in the brief, the board or the code.

- **K1** (User story): Who will use this, and what are they trying to do at that moment? Becomes "as a [user], I want [capability], so that [benefit]".
- **K2** (Main path): Walk me through one time it gets used, start to finish. Becomes the first acceptance criteria.
- **K3** (Failure cases): What should happen when it goes wrong: a wrong entry, no connection, someone not allowed? Becomes the negative criteria. Never skip for anything that touches money, personal data or access.
- **K4** (Unchanged): What works today that must keep working exactly as it does? Skip if: it is new and touches nothing existing.
- **K5** (Quality): Does it need to be fast, private, always available, or work on particular devices or for people using assistive technology? Skip if: the project's security profile or product brief already sets these.

## Adds to the brief

- **User stories:** one line each, with their acceptance criteria (given, when, then) under Done when.
- **Quality requirements:** only those that apply, each measurable; the rest `N/A`.
- **Unchanged behaviour:** listed under Constraints.

## Map onto the Coding playbook's feature spec

| This recipe | Coding `FEATURE_SPEC.md` |
|---|---|
| Brief: outcome, why, scope out, constraints | Outcome and boundary |
| Spec: requirements and acceptance, failure cases | Behavioural requirements and acceptance |
| Spec: open questions and assumptions | Clarification and assumptions |
| Spec: trace | Implementation plan and dependency links |
