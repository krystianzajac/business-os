# Cookbooks - visual guide

Proposed design, not an installed workflow or authority grant. Recipes describe how to execute; Playbooks define the operating boundaries.

## From a goal to a verified outcome

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart TD
  G["Goal or trigger"] --> R["Select compatible<br/>versioned recipe"]
  R --> P["Preflight<br/>Inputs, mandate, tools"]
  P --> Q{"Eligible to execute?"}
  Q -->|No| H["Hold or use a safe<br/>authorised alternative"]
  Q -->|Yes| A["AI leads execution"]
  A --> B{"Human input<br/>or approval needed?"}
  B -->|Yes| C["Authorised human<br/>decision or expertise"]
  C --> A
  B -->|No| V["Verify acceptance<br/>criteria"]
  V --> D{"Outcome achieved?"}
  D -->|Yes| E["Record evidence<br/>and close"]
  D -->|No| F["Reconcile, repair<br/>or escalate"]
  F --> P
  E --> L["Capture reusable<br/>lesson"]
```

Labels in full: preflight checks inputs, mandate, tools and limits. If the recipe is not eligible to execute, work is held or an authorised safe alternative is used.
Do not retry unknown side effects blindly. Reconciliation comes before any retry. A recipe may be human-executed where AI lacks capability, but does not confer authority.

## Anatomy of a reusable recipe

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart LR
  R["Recipe ID<br/>and version"] --> T["Trigger and<br/>intended outcome"]
  R --> P["Policy pin and<br/>prerequisites"]
  R --> A["Steps and<br/>human gates"]
  R --> S["Limits, stop,<br/>recovery"]
  R --> E["Acceptance<br/>evidence"]
  C["Private business<br/>configuration"] -.-> P
  C -.-> A
```

Labels in full: the recipe defines limits, stop conditions and recovery. The private business configuration adds to the policy pin and prerequisites, and to the steps and human gates.
Examples of proposed strategic recipes: fundraising, brand building, product discovery and continuous innovation. Keep private business data outside universal recipes.

[Central ecosystem visual guide](VISUAL_GUIDE.md). All diagrams are illustrative; verify against reviewed contracts.
