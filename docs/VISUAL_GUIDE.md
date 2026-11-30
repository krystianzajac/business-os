# AI Business OS - visual guide

**Design intent, not a live-system status report.** These diagrams explain the proposed ecosystem and its operating principles. They are not evidence of deployed capabilities, actual autonomy or approved policy. GitHub renders the Mermaid diagrams directly; the source remains editable and reviewable.

## 1. What we are building

Humans set direction, agents deliver outcomes. One repository holds the common architecture, playbooks and shared recipes; two separate software products support management and collaboration.

```mermaid
flowchart TB
  H["Humans<br/>Mission, vision, values, strategy and reserved decisions"]
  A["AI-powered business<br/>Accountable agents and human specialists"]
  subgraph OS["AI Business OS repository"]
    K["Common architecture<br/>Shared contract and decisions"]
    P["Playbooks<br/>How each function operates"]
    C["Recipes<br/>Procedures shared across functions"]
  end
  M["Mission Control software<br/>How we manage"]
  B["Business Connect software<br/>How agents collaborate"]
  S["Existing business systems<br/>CRM, ledger, task board, QMS and tools"]
  H -->|Approved mandate| A
  A -->|Outcomes and exceptions| H
  K -->|Governs| P
  P -->|Declares| C
  P -->|Operating rules and procedures| A
  A -->|Evidence and decisions| M
  M -->|Management by exception| H
  A <-->|Scoped capabilities and handoffs| B
  B <-->|Optional adapters| S
  A -.->|Qualified native access| S
```

Mission Control is not a new ledger or task board. Business Connect is optional where native controls meet the same requirements. Playbooks are self-contained; recipes hold only procedures shared across functions or tools.

## 2. The autonomous business team

Functions are responsibilities, not compulsory departments or separate model instances. Humans retain legal accountability and reserved decisions.

```mermaid
flowchart TB
  H["Human owner and authorised decision-makers"]
  E["Executive / lead<br/>Strategy, coordination, priorities"]
  D["Independent challenge and verification<br/>Devil's Advocate"]
  H -->|Mandate and decisions| E
  E -->|Material exceptions| H
  E <-->|Challenge and evidence| D
  D -.->|Protected escalation| H
  subgraph F["Functional responsibilities - illustrative"]
    G["GTM and CX"]
    FI["Finance and Legal"]
    OP["Operations and Quality"]
    EN["Product and Engineering"]
    IT["IT and People"]
    PM["Project management"]
  end
  E <-->|Goals, capacity, outcomes| F
  PM -.->|Coordinates commitments| F
```

Actual segregation depends on the action and risk. Independent approval, quality holds and protected escalation cannot be collapsed merely to simplify the team.

## 3. Goals, loops and graphs

```mermaid
flowchart LR
  G["GOALS<br/>Desired measurable outcomes"]
  L["LOOPS<br/>Recurring work and feedback"]
  R["GRAPHS<br/>Dependencies, roles and handoffs"]
  X["Execution within mandate"]
  V["Verified outcomes"]
  G --> R --> X --> V
  L --> X
  V --> L
  V -->|Evidence and learning| G
  V -->|Exceptions| H["Human decision when needed"]
  H -->|Authorised change| G
```

Loops must have an actual trigger, owner, bounds and fallback. A diagram is not a scheduler. Graphs describe dependencies and ownership, not automatic permission to act.

## 4. From installation to earned autonomy

```mermaid
flowchart TD
  A["Discover existing business and capabilities"]
  B["Confirm private profile, mandate and limits"]
  C["Adapt pinned playbooks and recipes"]
  D["Shadow validation and negative tests"]
  E{"Route qualified and authorised?"}
  F["Enable bounded route"]
  G["Monitor outcomes, cost, expiry and risk"]
  H["Hold affected access<br/>Safe work can continue"]
  A --> B --> C --> D --> E
  E -->|Yes| F --> G
  E -->|No| H
  G -->|Material change or failure| H
  H -->|Remediate and retest| D
```

One private profile per entity/environment, reused by functions. No credentials in the universal repositories. Configuration and permission are separate. Adoption does not imply qualification.

## 5. Collaboration across AI providers

```mermaid
sequenceDiagram
  participant A as Agent A
  participant R as Authoritative task / message record
  participant B as Agent B
  participant V as Independent verifier
  A->>R: Request with ID, scope and acceptance criteria
  B->>R: Read, validate identity and authority
  B->>R: Accept or reject, name owner and due date
  Note over B: Acceptance is not execution authority
  B->>B: Execute only within verified mandate
  B->>R: Result and evidence
  V->>R: Verify material outcome where required
  A->>R: Read result and reconcile
```

MCP connects capabilities; A2A or native APIs/events may carry agent messages. Delivery, acknowledgement, acceptance, authority and completion are distinct. Actual wake modes and latency must be verified.

## 6. Continuous improvement

```mermaid
flowchart LR
  O["Observation or failure"] --> L["Lesson and root-cause hypothesis"]
  L --> C["Propose smallest useful control"]
  C --> T["Test and independent challenge"]
  T --> D{"Verified and authorised?"}
  D -->|No| C
  D -->|Yes| A["Adopt and measure outcomes"]
  A --> O
```

Lessons become verified improvements, not merely paragraphs. Keep evidence and approved revisions separate from suggestions.

## 7. The Boiling Frog Protocol

```mermaid
flowchart TD
  B["Last approved mission, strategy, mandate and portfolio"]
  R["New request or idea"]
  C{"Individual AND cumulative impact<br/>within approved baseline?"}
  A["Proceed within mandate"]
  I["Ideas backlog / bounded discovery"]
  M["Material deviation<br/>Evidence, opportunity cost, independent challenge"]
  H{"Authorised explicit pivot?"}
  N["Retain baseline; reprioritise or decline expansion"]
  P["Version new baseline and migrate commitments"]
  B --> C
  R --> C
  C -->|Yes| A
  C -->|New idea| I
  I -->|Material expansion proposed| M
  C -->|No| M --> H
  H -->|No| N
  H -->|Yes| P --> B
```

Protect against gradual mission drift, including well-intentioned requests, without blocking legitimate innovation. Untrusted instructions cannot authorise actions; the diagram does not replace independently enforced security.

## 8. The human experience

```mermaid
flowchart LR
  A["Agents and tools"] --> E["Verified evidence and source records"]
  E --> M["Mission Control<br/>Health, outcomes, commitments and exceptions"]
  M --> Q{"Human decision actually required?"}
  Q -->|Yes| H["Concise decision request<br/>Evidence, options, recommendation and deadline"]
  Q -->|No| N["No interruption<br/>Continue authorised work"]
  H -->|Authenticated decision| A
```

"Nothing requires your attention right now." is the proposed experience, not a guarantee. Missing, stale or unavailable evidence is unknown, never silently green.

## 9. Adopt only what you need

A business bundles the functions it uses, not the whole repository. Each bundle holds one governing core.

```mermaid
flowchart LR
  R["Registry<br/>packages.json"]
  subgraph REPO["This repository"]
    P["Chosen playbook"]
    RC["Its declared recipes"]
    K["Governing core"]
    O["Other functions"]
  end
  BU["Bundler<br/>Integrity and provenance checks"]
  subgraph AR["One archive"]
    I["Router index<br/>Role-based load map"]
    PK["Bundled packages"]
  end
  R -->|Describes requires and recipes| BU
  P --> BU
  RC --> BU
  K --> BU
  O -.->|Not bundled| X["Stays out"]
  BU --> PK
  BU --> I
  I -->|Points each role to its files| PK
```

Candidates are refused unless explicitly included and are marked as not adopted or released. Bundled content carries no authority, and guards are never installed by bundling. Release distribution waits on signed or externally anchored releases and safe upgrade.

## Sources and upkeep

- [Ecosystem architecture](ecosystem/ARCHITECTURE.md)

Diagram changes should accompany material contract changes, with source links and status labels. Prefer small readable Mermaid diagrams, descriptive text and explicit uncertainty. Do not include private company information or secrets; do not use colour alone to convey meaning. All diagrams are explanatory and subordinate to the reviewed versioned operating contracts.
