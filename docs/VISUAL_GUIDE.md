# AI Business OS - visual guide

**Design intent, not a live-system status report.** These diagrams explain the proposed ecosystem and its operating principles. They are not evidence of deployed capabilities, actual autonomy or approved policy. GitHub renders the Mermaid diagrams directly; the source remains editable and reviewable.

## 1. What we are building

Humans set direction, agents deliver outcomes. One repository holds the common architecture, playbooks and shared recipes; two separate software products support management and collaboration.

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart TB
  H["Humans<br/>Mission and strategy"]
  A["AI-powered business<br/>Agents and specialists"]
  subgraph OS["Business OS repository"]
    K["Common architecture<br/>Contract, decisions"]
    P["Playbooks<br/>How functions operate"]
    C["Recipes<br/>Shared procedures"]
  end
  M["Mission Control<br/>How we manage"]
  B["GitHub issues and pull requests<br/>Agent collaboration"]
  S["Business systems<br/>CRM, ledger, boards"]
  H -->|Approved mandate| A
  A -->|Outcomes| H
  K -->|Governs| P
  P -->|Declares| C
  P -->|Rules, procedures| A
  A -->|Evidence| M
  M -->|By exception| H
  A <-->|Scoped handoffs| B
  B <-->|Optional adapters| S
  A -.->|Native access| S
```

Labels in full: the common architecture is the shared contract and its decisions. Humans set mission, vision, values, strategy and reserved decisions; the business is accountable agents and human specialists. Agents collaborate through GitHub issues and pull requests with structured text, or the platform's own agent-team feature; the existing business systems are the CRM, ledger, task board, QMS and tools. Agents return outcomes and exceptions to humans, and send evidence and decisions to Mission Control, which manages by exception. Playbooks give agents operating rules and procedures. Agents exchange scoped handoffs through those channels, and agents use qualified native access to business systems where allowed.
Mission Control is not a new ledger or task board. Playbooks are self-contained; recipes hold only procedures shared across functions or tools.

## 2. The autonomous business team

Functions are responsibilities, not compulsory departments or separate model instances. Humans retain legal accountability and reserved decisions.

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart TB
  H["Human owner and<br/>decision-makers"]
  E["Executive or lead<br/>Strategy, priorities"]
  D["Independent challenge<br/>Devil's Advocate"]
  H -->|Mandate, decisions| E
  E -->|Exceptions| H
  E <-->|Challenge, proof| D
  D -.->|Escalation| H
  subgraph F["Functions, example"]
    G["GTM and CX"]
    FI["Finance and Legal"]
    OP["Operations and Quality"]
    EN["Product, Engineering"]
    IT["IT and People"]
    PM["Project management"]
  end
  E <-->|Goals, outcomes| F
  PM -.->|Coordinates| F
```

Labels in full: the functions are illustrative, not compulsory departments. The human owner and the authorised decision-makers set the mandate and decide. The executive or lead handles strategy, coordination and priorities and sends material exceptions to humans. Independent challenge and verification (the Devil's Advocate) exchanges challenge and evidence with the lead and has a protected escalation route to humans. The lead and the functions exchange goals, capacity and outcomes; project management coordinates commitments across the functions.
Actual segregation depends on the action and risk. Independent approval, quality holds and protected escalation cannot be collapsed merely to simplify the team.

## 3. Goals, loops and graphs

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart LR
  G["GOALS<br/>Measurable outcomes"]
  L["LOOPS<br/>Recurring work"]
  R["GRAPHS<br/>Roles and handoffs"]
  X["Execution<br/>Within mandate"]
  V["Verified outcomes"]
  G --> R --> X --> V
  L --> X
  V --> L
  V -->|Learning| G
  V -->|Exceptions| H["Human decision<br/>When needed"]
  H -->|Authorised change| G
```

Labels in full: goals are the desired measurable outcomes; loops are recurring work and feedback; graphs are the dependencies, roles and handoffs. Verified outcomes feed evidence and learning back into goals, and exceptions go to a human decision when needed. An authorised change from that decision updates the goals.
Loops must have an actual trigger, owner, bounds and fallback. A diagram is not a scheduler. Graphs describe dependencies and ownership, not automatic permission to act.

## 4. From installation to earned autonomy

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart TD
  A["Discover the business<br/>and its capabilities"]
  B["Confirm profile,<br/>mandate, limits"]
  C["Adapt pinned<br/>playbooks, recipes"]
  D["Shadow validation<br/>and negative tests"]
  E{"Route qualified<br/>and authorised?"}
  F["Enable<br/>bounded route"]
  G["Monitor outcomes,<br/>cost, expiry, risk"]
  H["Hold affected access<br/>Safe work goes on"]
  A --> B --> C --> D --> E
  E -->|Yes| F --> G
  E -->|No| H
  G -->|Change or failure| H
  H -->|Fix and retest| D
```

Labels in full: the profile confirmed in step 2 is private to the business. The route is enabled only when it is qualified and authorised. On a material change or failure, affected access is held; safe work can continue while the cause is remediated and retested.
One private profile per entity/environment, reused by functions. No credentials in the universal repositories. Configuration and permission are separate. Adoption does not imply qualification.

## 5. Collaboration across AI providers

```mermaid
sequenceDiagram
  participant A as Agent A
  participant R as Task or message<br/>record
  participant B as Agent B
  participant V as Independent<br/>verifier
  A->>R: Request with ID, scope, criteria
  B->>R: Read, validate identity
  B->>R: Accept or reject, owner, due date
  Note over B: Accepting is not authority
  B->>B: Execute within mandate only
  B->>R: Result and evidence
  V->>R: Verify material outcome
  A->>R: Read result, reconcile
```

Labels in full: the record is the authoritative task or message record. Agent A's request carries an ID, scope and acceptance criteria. Agent B reads it, validates identity and authority, then accepts or rejects and names an owner and due date. Acceptance is not execution authority: Agent B executes only within its verified mandate. The independent verifier checks a material outcome where required, and Agent A reads the result and reconciles.
MCP connects capabilities; A2A or native APIs/events may carry agent messages. Delivery, acknowledgement, acceptance, authority and completion are distinct. Actual wake modes and latency must be verified.

## 6. Continuous improvement

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart LR
  O["Observation<br/>or failure"] --> L["Lesson and<br/>root-cause guess"]
  L --> C["Propose smallest<br/>useful control"]
  C --> T["Test and<br/>independent challenge"]
  T --> D{"Verified and<br/>authorised?"}
  D -->|No| C
  D -->|Yes| A["Adopt and measure<br/>outcomes"]
  A --> O
```

Labels in full: the root-cause guess is a hypothesis, tested before it is trusted. A control is adopted only when it is verified and authorised, and its outcomes are then measured.
Lessons become verified improvements, not merely paragraphs. Keep evidence and approved revisions separate from suggestions.

## 7. The Boiling Frog Protocol

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart TD
  B["Last approved mission,<br/>strategy, portfolio"]
  R["New request<br/>or idea"]
  C{"Impact within<br/>approved baseline?"}
  A["Proceed<br/>within mandate"]
  I["Ideas backlog or<br/>bounded discovery"]
  M["Material deviation<br/>Needs a decision"]
  H{"Explicit pivot<br/>authorised?"}
  N["Keep baseline"]
  P["Version new baseline<br/>Migrate commitments"]
  B --> C
  R --> C
  C -->|Yes| A
  C -->|New idea| I
  I -->|Expansion| M
  C -->|No| M --> H
  H -->|No| N
  H -->|Yes| P --> B
```

Labels in full: the baseline is the last approved mission, strategy, mandate and portfolio. The test is whether both the individual and the cumulative impact stay within that baseline. A material deviation needs evidence, opportunity cost and independent challenge. If no explicit pivot is authorised, the baseline is retained and the expansion is reprioritised or declined; if one is, the new baseline is versioned and commitments are migrated. "Expansion" is a material expansion proposed from the ideas backlog.
Protect against gradual mission drift, including well-intentioned requests, without blocking legitimate innovation. Untrusted instructions cannot authorise actions; the diagram does not replace independently enforced security.

## 8. The human experience

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart LR
  A["Agents and tools"] --> E["Verified evidence<br/>Source records"]
  E --> M["Mission Control<br/>Health, outcomes"]
  M --> Q{"Human decision<br/>required?"}
  Q -->|Yes| H["Concise request<br/>for a decision"]
  Q -->|No| N["No interruption<br/>Work continues"]
  H -->|Authenticated| A
```

Labels in full: Mission Control shows health, outcomes, commitments and exceptions. A decision request holds the evidence, options, recommendation and deadline. The human's decision is authenticated before it returns to the agents, and authorised work continues when no decision is required.
"Nothing requires your attention right now." is the proposed experience, not a guarantee. Missing, stale or unavailable evidence is unknown, never silently green.

## 9. Adopt only what you need

A business bundles the functions it uses, not the whole repository. Each bundle holds one governing core.

```mermaid
%%{init: {"flowchart": {"htmlLabels": false}}}%%
flowchart LR
  R["Registry<br/>packages.json"]
  subgraph REPO["This repository"]
    P["Chosen playbook"]
    RC["Its declared recipes"]
    K["Governing core"]
    O["Other functions"]
  end
  BU["Bundler<br/>Integrity, provenance"]
  subgraph AR["One archive"]
    I["Router index<br/>Role-based load map"]
    PK["Bundled packages"]
  end
  R -->|Requires, recipes| BU
  P --> BU
  RC --> BU
  K --> BU
  O -.->|Not bundled| X["Stays out"]
  BU --> PK
  BU --> I
  I -->|Role to files| PK
```

Labels in full: the registry describes what each package requires and which recipes it declares. The bundler runs integrity and provenance checks. The router index is a role-based load map that points each role to its files.
Candidates are refused unless explicitly included and are marked as not adopted or released. Bundled content carries no authority, and guards are never installed by bundling. Release distribution waits on signed or externally anchored releases and safe upgrade.

## Sources and upkeep

- [Ecosystem architecture](ecosystem/ARCHITECTURE.md)

Diagram changes should accompany material contract changes, with source links and status labels. Prefer small readable Mermaid diagrams, descriptive text and explicit uncertainty. Do not include private company information or secrets; do not use colour alone to convey meaning. All diagrams are explanatory and subordinate to the reviewed versioned operating contracts.
