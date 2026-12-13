# Information security management readiness

Executes route R09 for a business working towards an information security management system. IT and cybersecurity owns the controls ([IT routes](../../it-cybersecurity/ROUTES.md)); Quality owns the management system around them: scope, documents, audit, review and improvement.

## Purpose

Help an owner decide whether a formal information security management system, such as one built to ISO/IEC 27001, is worth it, and then build it on records the business already keeps. It prepares for an outside audit. It does not certify anything and does not replace the standard, which the business must buy and read.

## When to use (and when not)

Use it:

- when a customer, tender or investor asks for certification, or the owner wants the discipline;
- to find the gaps before spending money on a certification body;
- yearly, to keep the system alive.

Do not use it:

- to claim conformity or certification;
- as a list of the standard's requirements; the text is copyright and is not reproduced here;
- to write policies nobody will follow. Start from what people do.

## Inputs and evidence

| Input | Source |
|---|---|
| The current standard, bought by the business | Standards body |
| Why we want it, who asks, what it is worth | Owner, Sales |
| Asset list, access reviews, restore tests, incidents, supplier checks | IT and cybersecurity records |
| Data processing records, legal duties | Legal |
| Documents, audits, management review, training | This package's records |

## Template

### 1. Is it worth it? (owner decision)

| Question | Answer |
|---|---|
| Who needs it, by when, and what is lost without it? | |
| Would a smaller scheme satisfy them (for example Cyber Essentials in the UK)? | |
| Cost in the first year and each later year: people's time, tools, certification body | |
| Who will run it, for at least half a day a week? | |
| Decision, by whom, date, and when to look again | |

### 2. Scope

| Field | Entry |
|---|---|
| Services, sites, people, systems and data inside | |
| Outside, and why that is honest to a customer reading the certificate | |
| Who relies on us, and what they expect | |
| Dependencies on suppliers | |

### 3. Readiness by topic (our own words; check against the standard you hold)

State: in use with evidence, written but not used, missing, unknown.

| ID | Topic | Record that shows it | Owner | State and evidence | Gap, due |
|---|---|---|---|---|---|
| M1 | Leaders set direction, name owners and give time | Policy approved; roles; budget | Owner | | |
| M2 | Security risks are found, rated and owned in one consistent way | [Risk register](RISK_REGISTER_AND_FMEA.md) | Security owner | | |
| M3 | Each risk has a treatment; the list of controls we chose, with reasons for those left out, is kept | Control list, approved | Security owner | | |
| M4 | Goals are measurable and reviewed | Scorecard | IT Lead | | |
| M5 | People are competent and aware | [Competence matrix](TRAINING_AND_COMPETENCE_MATRIX.md); awareness record | People; IT | | |
| M6 | Documents are controlled | [Document register](CONTROLLED_DOCUMENT_REGISTER.md) | QMS steward | | |
| M7 | Changes to systems are planned and checked | Change records | IT Lead; Engineering | | |
| M8 | Assets, access, suppliers, updates, backups, logs and incidents are managed | IT records for each | IT Lead | | |
| M9 | Work continues through a disruption | Restore test; exercise | IT; Operations | | |
| M10 | Legal, contract and privacy duties are known | Legal's registers | Legal | | |
| M11 | Independent internal audit covers the whole scope | [Internal audit checklist](INTERNAL_AUDIT_CHECKLIST.md) | Quality owner | | |
| M12 | Leaders review results and decide | [Management review](MANAGEMENT_REVIEW.md) | Owner | | |
| M13 | Problems are corrected at the cause | [CAPA form](CAPA_AND_ROOT_CAUSE.md) | Process owners | | |

### 4. Path to an outside audit

| Step | Done when | Date |
|---|---|---|
| Gaps that matter closed, and the system in real use for long enough to have records (the certification body says how long) | | |
| One full internal audit and one management review done, findings acted on | | |
| Certification body chosen: accredited for this standard, independent of whoever advised us, quote for three years | | |
| Document stage passed; findings closed | | |
| Evidence stage passed; certificate scope read word for word before anyone quotes it | | |
| Yearly visits on the calendar | | |

### 5. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|


## How an agent runs it

1. **Ask first** whether it is worth it, and bring facts for section 1.
2. **Reuse.** Link each topic to a record that already exists; create a new one only for a real gap.
3. **If prerequisites are missing.** If any of these is missing (a copy of the standard, the owner's decision, a named person to run it, or evidence for a topic), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. A topic without evidence that was opened is not in place.
4. **Rank gaps** by the harm they allow, not by how easily a document can be written.
5. **Prepare** the evidence index for the internal audit, then for the certification body.

**What the agent may do alone.** Collect evidence, draft the scope, gap list and control list, and keep dates.

**What the agent may not do alone.** Decide scope, accept a risk, approve a policy, act as internal auditor of work it did, speak for the business to a certification body, or say that the business conforms.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] The reason, cost and smaller alternative are written down.
- [ ] The scope would not mislead a customer.
- [ ] Each "in use" points to evidence dated within the year.
- [ ] No text is copied from the standard.
- [ ] Gaps have owners and dates.
- [ ] Open decisions are listed, each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The owner decided to proceed and gave someone the time.
- [ ] The security owner approved the risk treatment and the control list.
- [ ] An independent person audited the whole scope.
- [ ] Marketing uses no claim until the certificate is issued, and then only its exact scope.

## Worked example

*Fictional example. Fernhill Software Ltd, its people and every record below are invented for illustration.*

**Readiness check, 27 January 2027.** Two prospects asked for certification; neither made it a condition.

| Question | Answer |
|---|---|
| Smaller scheme enough? | One prospect accepts Cyber Essentials for now; the other has not replied |
| Who will run it | Nobody has half a day a week before April |
| Decision | Not now. CEO, 29 January. Look again on 1 September 2027, or when a signed deal depends on it |

Three gaps are worth closing anyway: M2 (security risks are in two lists), M9 (no exercise this year) and M3 (no reasons recorded for controls left out).

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Merge the two risk lists | CTO | M2 | OPEN |
| 2 | Ask the second prospect whether Cyber Essentials is enough | Head of growth | Decision at the next review | OPEN |

## Common mistakes

- **Buying a folder of policies.** An auditor asks people what they do.
- **A scope so narrow that it means nothing.** Customers read it.
- **Writing the control list before the risks.** The risks are the reason for the controls.
- **Saying "compliant" before the audit.** Say "working towards", or nothing.
