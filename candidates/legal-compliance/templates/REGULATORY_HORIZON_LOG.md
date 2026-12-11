# Regulatory horizon log

Executes route L07 (regulatory monitoring and policy register). Changes that affect data protection go to [ROPA_AND_DPIA.md](ROPA_AND_DPIA.md) and [PRIVACY_NOTICE_AND_DPA_CHECKLIST.md](PRIVACY_NOTICE_AND_DPA_CHECKLIST.md); contract changes go to [CLAUSE_POSITIONS_RECORD.md](CLAUSE_POSITIONS_RECORD.md); dated duties go to [OBLIGATIONS_AND_RENEWALS_REGISTER.md](OBLIGATIONS_AND_RENEWALS_REGISTER.md).

**Legal status.** This log supports, and never replaces, advice from a qualified adviser. Whether a change applies, when it takes effect and what it requires depends on jurisdiction and facts, and the law keeps moving. UK sources are cited generically (legislation.gov.uk for Acts and statutory instruments; the ICO, Companies House and other regulators for guidance). Every entry is UNVERIFIED until the qualified owner confirms applicability and effective date; nothing in the log states a date, threshold or requirement as fact.

## Purpose

Small businesses rarely miss law because nobody cared; they miss it because nobody was watching, or because someone read a news summary and acted on it. The horizon log gives a short, sourced list of changes that might affect the business, each with an owner, an as-of date and a qualified decision on whether and when it applies.

It also protects against the opposite failure: treating the log as proof of compliance. The log records what was monitored and what the qualified owner decided. It never says the business complies with a regime.

## When to use (and when not)

Use it:

- when a configured source publishes something new (weekly check, or on alert);
- at the quarterly policy register review;
- when the business plans a new product, market, entity or sales channel;
- when another function reports a regulator contact or industry notice.

Do not use it:

- to monitor sources the qualified owner has not listed as authoritative; commentary and news can prompt a check of the authoritative source but are never the source;
- for one-off advice questions unrelated to change; use a research note;
- for incidents and notifications (L09);
- as the policy register itself; adopted regimes and internal policies live there, linked from the log.

## Inputs and evidence

| Input | Source |
|---|---|
| Authoritative source list per regime and jurisdiction | Qualified owner (CONFIG `authoritative_sources`) |
| New or changed text, guidance or consultation | The publisher's own page, retrieved and stored |
| Business profile (products, customers, data, channels, entities) | Policy register, ROPA, contracts register |
| Existing regime entries | Regulatory and policy register |
| Qualified advice | Named qualified owner |

## Template

### Source list (set by the qualified owner)

| Source ID | Regime | Publisher | What to watch (page, feed, list) | Check frequency | Listed by, date |
|---|---|---|---|---|---|
| | | | | | |

### Horizon log entry

| # | Field | Entry |
|---|---|---|
| H1 | Entry ID, date opened | |
| H2 | Entity and jurisdiction | |
| H3 | Regime or topic | |
| H4 | What changed (one paragraph, quoting the source where possible) | |
| H5 | Source ID, exact document, citation, retrieval date, stored copy hash | |
| H6 | Stage as stated by the source (consultation, enacted, in force, guidance draft, guidance final) | |
| H7 | Effective date as stated by the source, labelled UNVERIFIED | |
| H8 | Possible impact on the business (agent research, labelled UNVERIFIED) | |
| H9 | Functions affected and their owners | |
| H10 | Questions for the qualified owner | |
| H11 | Verification status (UNVERIFIED, VERIFIED_SOURCE, QUALIFIED_REVIEWED) | |
| H12 | Applicability decision and effective date confirmed by qualified owner, advice reference | |
| H13 | Actions (task IDs, owners, due dates) and obligations created | |
| H14 | As-of, next review date, status (OPEN, CURRENT, STALE, CLOSED, SUPERSEDED) | |

### Status rules

- An entry past its next review date is STALE and blocks reliance for new decisions until re-verified.
- An entry is CLOSED only when the qualified owner has decided applicability and every action is discharged with evidence, or when the qualified owner records that it does not apply.
- A SUPERSEDED entry links to the entry that replaced it.

### Open decisions and next actions

| # | Decision, question or missing input | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **If prerequisites are missing.** If any of these is missing (a source list set by the qualified owner, the business profile from the policy register, ROPA and contracts register, existing regime entries, or a named qualified owner), do not wait silently: proceed with labelled assumptions in its place (for example a proposed source list marked "proposed, not yet set by the qualified owner", and business facts marked assumption), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or legal advice: a missing approval blocks use, not drafting.
2. **Check sources.** On the configured cadence, check only listed sources. Record what was checked and when, even if nothing changed (a silent check is not evidence of monitoring).
3. **Open an entry.** For each relevant change, retrieve the document from the publisher, store a copy and hash, fill H1 to H10. Quote rather than paraphrase where the wording matters. Never fill H7 from a secondary source.
4. **Research impact.** Compare against the business profile and draft H8 with pointers, labelled UNVERIFIED. List questions for H10 rather than answering them.
5. **Route.** Send new entries to the qualified owner and affected owners in the weekly note; urgent ones (a stated effective date inside the alert window) at once.
6. **Record decisions.** When the qualified owner advises, fill H11 and H12, create tasks and obligations, and set the next review.
7. **Keep fresh.** Mark entries STALE when overdue and include them in the weekly note.

**What the agent may do alone.** Legal research (monitor listed sources, retrieve and quote, draft impact notes and questions, all UNVERIFIED) and legal administration (log entries, hashes, tasks, reminders, stale marking, weekly note).

**What the agent may not do.** Decide whether a regime applies or when; add or remove authoritative sources; advise any function what the law requires; change policies, terms or product behaviour; respond to a consultation or contact a regulator; state or imply that the business complies. Applicability and effective dates are decided by the qualified owner; business changes by the business owner; any external response by an authorised human.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every entry cites a listed authoritative source with retrieval date and stored copy.
- [ ] Stage and effective date are taken from the source and labelled UNVERIFIED until confirmed.
- [ ] Impact notes point to the business facts they rely on.
- [ ] Questions are recorded rather than answered by the agent, and no action is treated as required or not required in the draft.
- [ ] Every entry has an as-of date, a next review date and a status.
- [ ] Actions have owners and dates; obligations are in the obligations register.
- [ ] Overdue entries are STALE and visible.
- [ ] No entry or note says the business complies.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The source list was set by the qualified owner, with name and date.
- [ ] Qualified owner decision recorded (H11 and H12) before any action is treated as required or not required.

## Worked example

*Fictional example. Fernhill Software Ltd, its people, record IDs and dates are invented for illustration. The regimes below are described generically; their stages and dates are deliberately not stated and must be checked against the authoritative source.*

**Source list (set by the external solicitor, 2 October 2026).** S1 legislation.gov.uk new legislation for data protection, consumer and company law; S2 ICO guidance and consultations pages; S3 Companies House guidance on filing changes; S4 the relevant government department's pages on consumer subscription rules. Weekly check by the agent on the human-started trigger.

**Log extract, week of 23 November 2026.**

| ID | Topic | What changed (summary) | Source, retrieved, stored copy | Status | Next review | Next step |
|---|---|---|---|---|---|---|
| RH-2026-11 | UK data protection reform | Further commencement provisions published (S1); ICO updated guidance pages that refer to them (S2). Agent quoted the provisions and listed the Fernhill processes that might be touched (ROPA-C-04, rights handling, cookies on the marketing site) | S1 and S2, retrieved 24 November 2026, copies hashed in the log | UNVERIFIED | 4 December 2026 | External solicitor to confirm which provisions are in force and what changes for Fernhill |
| RH-2026-12 | ICO guidance on AI and personal data | Updated guidance chapter relevant to the job notes summary DPIA (S2) | S2, retrieved 23 November 2026, copy hashed | QUALIFIED_REVIEWED | 1 March 2027 | Solicitor confirmed relevance; DPIA updated to cite it (LA-2026-31) |
| RH-2026-13 | Subscription contract rules under consumer protection reform | Draft secondary rules and guidance published for consultation (S4) on renewal reminders and cancellation | S4, retrieved 24 November 2026, copy hashed | UNVERIFIED | Consultation close date as stated by S4, UNVERIFIED | Open question to the external solicitor: do they reach Fernhill's sole-trader customers? Linked to LQ-2026-03 |
| RH-2026-14 | Direct marketing rules | ICO consultation on changes to electronic marketing guidance (S2); possible effect on GTM's email to trades businesses | S2, retrieved 25 November 2026, copy hashed | UNVERIFIED | 11 December 2026 | Question to the external solicitor; routed to head of growth for awareness; no action until advised |
| RH-2026-09 | Companies House identity and filing changes | Opened September; next review 15 November passed | S3, retrieved 9 September 2026, copy hashed | STALE | Overdue since 15 November 2026 | Agent marked STALE and will re-verify against S3; finance and operations manager asked to re-check the business facts |

**What happened next.** The external solicitor reviewed RH-2026-13 on 27 November; RH-2026-11 is booked for 4 December and stays UNVERIFIED. For RH-2026-13 the advice (LA-2026-34) was that applicability depends on whether particular customers act as consumers, and that the rules were not yet final; the CX lead and head of growth were asked for the number of customers signed up without a company or trading name, so the solicitor could assess exposure. The agent created task T-LC-118 for that data request (owners CX lead and head of growth, due 11 December 2026) and set the next review to the date the source says the consultation closes, labelled UNVERIFIED. No product change was made, and the weekly note to the CEO said "monitoring; qualified decision pending", not "compliant".

**Honest gap.** S4 is a single department page; if rules are issued by a different body, the agent would not see them. The solicitor has been asked whether a second source should be listed.

**Open decisions and next actions.**

| # | Decision, question or missing input | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Confirm which RH-2026-11 provisions are in force and what changes for Fernhill | External solicitor | RH-2026-11 applicability decision | OPEN |
| 2 | Supply the count of customers signed up without a company or trading name (T-LC-118) | CX lead and head of growth | RH-2026-13 exposure assessment | OPEN |
| 3 | Advise on RH-2026-14 | External solicitor | Any change to GTM email | OPEN |
| 4 | Re-check RH-2026-09 against S3 | Agent, with finance and operations manager for business facts | RH-2026-09 no longer STALE | OPEN |
| 5 | Decide whether to list a second source beside S4 | External solicitor | Coverage of consumer subscription rules | OPEN |

## Common mistakes

- **News as source.** Commentary is a prompt to check, never the citation.
- **Dates from summaries.** Effective dates come from the source, then the qualified owner, never a blog.
- **Agent applicability calls.** "This does not apply to us" is advice.
- **Silent weeks.** Record each check, or nobody can show monitoring happened.
- **Stale entries left green.** An overdue review blocks reliance; show it.
- **Compliance language.** The log shows monitoring and decisions, not compliance.
