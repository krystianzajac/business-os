# Cookbooks - visual guide

Proposed design, not an installed workflow or authority grant. Recipes describe how to execute; Playbooks define the operating boundaries.

## From a goal to a verified outcome

```mermaid
flowchart TD
  G["Goal or trigger"] --> R["Select compatible versioned recipe"]
  R --> P["Preflight<br/>Inputs, mandate, tools and limits"]
  P --> Q{"Eligible to execute?"}
  Q -->|No| H["Hold or use authorised safe alternative"]
  Q -->|Yes| A["AI leads execution"]
  A --> B{"Human input or approval needed?"}
  B -->|Yes| C["Authorised human decision or expertise"]
  C --> A
  B -->|No| V["Verify acceptance criteria"]
  V --> D{"Outcome achieved?"}
  D -->|Yes| E["Record evidence and close"]
  D -->|No| F["Reconcile, repair or escalate"]
  F --> P
  E --> L["Capture reusable lesson"]
```

Do not retry unknown side effects blindly. Reconciliation comes before any retry. A recipe may be human-executed where AI lacks capability, but does not confer authority.

## Anatomy of a reusable recipe

```mermaid
flowchart LR
  R["Recipe ID and version"] --> T["Trigger and intended outcome"]
  R --> P["Policy pin and prerequisites"]
  R --> A["Steps and human gates"]
  R --> S["Limits, stop and recovery"]
  R --> E["Acceptance evidence"]
  C["Private business configuration"] -.-> P
  C -.-> A
```

Examples of proposed strategic recipes: fundraising, brand building, product discovery and continuous innovation. Keep private business data outside universal recipes.

[Central ecosystem visual guide](VISUAL_GUIDE.md). All diagrams are illustrative; verify against reviewed contracts.
