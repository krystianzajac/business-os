# Objection handling and battlecards

## Purpose

Objection handling gives sellers, support staff and agents an agreed, truthful way to respond when a buyer raises a concern. Battlecards condense the competitor analysis into one page per alternative: when we win, when we lose, what to ask, what to say, and what never to say. Together they let anyone answer hard questions consistently without inventing facts or attacking competitors.

Every factual statement on a battlecard or in an objection response comes from the claims register with APPROVED or APPROVED_WITH_LIMITS status for the surface where it will be used. If there is no approved claim, the response relies on questions and honest admissions, not on improvised proof.

## When to use (and when not)

Use it when:

- the competitor analysis or positioning has been approved or updated;
- the same objection appears in several lost deals or support tickets;
- a competitor changes price, product or terms;
- new sellers, partners or sales-support agents start.

Do not use it:

- as public comparison content. Battlecards are internal sales enablement; anything published or sent in bulk is new external work with its own approvals;
- to win arguments. Some objections are correct; the right answer is sometimes "we are not the right fit";
- with facts not in the register. If the claim is not approved, it is not on the card.

## Inputs and evidence

| Input | Source |
|---|---|
| Alternatives, strengths, weaknesses with evidence, win/loss themes, wedge | COMPETITOR_ANALYSIS.md |
| Objections already drafted, words to use and avoid | POSITIONING_AND_MESSAGING.md |
| Persona objections and "says no when" | BUYER_PERSONAS.md |
| Claims register: wording, qualifiers, surfaces, status, expiry | Private workspace (canonical) |
| Loss reasons and win/loss interviews | CRM, WIN_LOSS_INTERVIEW_GUIDE.md outputs |
| Price list and discount policy | PRICING_AND_PACKAGING.md (approved) |

## Template

### 1. Objection library

| ID | Objection (buyer's words verbatim with a source ID, or a paraphrase without quotation marks) | Persona | Stage it appears | Frequency (count, period) | What is usually behind it | Response (acknowledge, ask, answer) | Proof (claim IDs, status) | When to walk away |
|---|---|---|---|---|---|---|---|---|

Response structure:

1. **Acknowledge** the concern without arguing.
2. **Ask** a question to find what is behind it.
3. **Answer** with an approved fact, a demonstration or an honest limit.
4. **Confirm** whether that resolves it.

### 2. Battlecard (one per alternative)

| Section | Content |
|---|---|
| Alternative and type | |
| Last verified (date) and next check | |
| When we win (situation, evidence) | |
| When we lose (situation, evidence) | |
| Their genuine strengths | |
| Questions that surface our wedge | |
| What to say (approved claims only, with qualifiers) | |
| Landmines: what not to say | |
| Proof assets allowed and their surfaces | |
| When to concede and refer | |

### 3. Claims used on cards

| Claim ID | Exact approved wording | Qualifier | Surfaces allowed | Status | Expiry |
|---|---|---|---|---|---|

This is an extract. The canonical register wins if they differ. When a claim expires or is blocked, every card using it is updated the same day.

### 4. Never say

A short list of statements nobody uses, with the reason: blocked claims, disparaging remarks, guesses about competitors' plans, unverified figures.

### 5. Feedback loop, evidence and open decisions

How sellers report new objections and outcomes, who reviews, and the refresh cadence.

Every evidence (E) and assumption (A) ID cited above, as an extract of the business's single evidence register (README shared conventions: IDs are reused across documents, never renumbered; a source with no date of its own is recorded as "undated, received <date>"):

| ID | Statement | Type (evidence or assumption) | Source, described exactly, and date | Sample size |
|---|---|---|---|---|

Open decisions and next actions:

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Confirm inputs.** Approved competitor analysis and positioning versions, claims register extract dated today.
2. **If prerequisites are missing.** If any of these is missing (the competitor analysis, positioning or objection data), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist, with the action, an owner and what it unblocks. If no claims register or named claims approver exists yet, draft a starter claims register in the output with every claim PROPOSED, label any copy that uses those claims "draft: claims not yet approved", and list naming the claims approver as the first open decision; nothing built on them is used externally until the claims are approved (see POSITIONING_AND_MESSAGING.md). If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes the adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Mine objections.** From CRM loss reasons, call summaries, tickets and win/loss interviews: count objections by persona and stage. Use account IDs; quote buyers only as anonymised, marked verbatim.
4. **Draft responses** using the acknowledge, ask, answer, confirm structure. For the answer, use only claims whose status and surfaces allow sales use. Where no claim exists, answer with a question, a demonstration of the real product or an honest limit. Create PROPOSED register entries for proof that sellers need but do not have.
5. **Draft battlecards** from the competitor analysis. Re-verify every competitor fact against its dated public source; anything older than its re-check date is removed or marked unknown.
6. **Ethics and claims pass.** No disparagement, no claims about a competitor's intent or finances, comparisons like-for-like and dated, qualifiers inside the claim's sentence.
7. **Independent challenge.** Devil's Advocate role-plays the sceptical buyer against each response: does it dodge, mislead or overstate?
8. **What the agent may do alone (T0).** Analysis, drafting, non-sensitive internal updates with no downstream effect, PROPOSED claims entries, flagging expiring claims on cards. An update that touches sensitive data, or that can trigger a message or any other external action, takes the highest applicable tier instead (sensitive processing is T3; see [AUTHORITY.md](../OPERATIONS/AUTHORITY.md)).
9. **What it may not do alone.** Approve claims; publish or send cards outside the sales team; use a card in an external message without the message's own approval (T2); quote a price or discount outside the approved list (T3).
10. **Approval.** The head of sales or growth approves cards for internal use; claims are approved in the register by their named approvers. Store versioned cards in the private workspace.
11. **Refresh.** Re-verify competitor facts on the competitor analysis schedule and whenever a claim on a card changes status.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Every objection has a frequency count and period.
- [ ] Objection wording in quotation marks is verbatim with a source ID; anything else is written as a paraphrase, without quotation marks.
- [ ] Every response follows acknowledge, ask, answer, confirm.
- [ ] Every factual statement maps to a claim ID with its status shown; any response using a claim not yet approved for sales use is labelled "draft: claims not yet approved".
- [ ] Each claim in a response is the register's whole sentence, with its qualifier inside.
- [ ] Each battlecard lists the competitor's genuine strengths and when to concede.
- [ ] Each competitor fact has a source date inside its re-check window.
- [ ] "Never say" includes all BLOCKED claims relevant to the cards.
- [ ] No disparaging language and no speculation about competitors.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every factual statement maps to a claim ID that is APPROVED or APPROVED_WITH_LIMITS for sales use.
- [ ] Owner approval, version and next refresh date are recorded.

## Worked example

*Fictional example. Fernhill, "Platform A", "Platform B" and all data are invented for illustration. The platform names are placeholders, not real companies. Evidence and assumption IDs come from Fernhill's single evidence register and match the other templates' examples.*

Inputs: competitor analysis v1.0 (4 Nov 2026), positioning v1.1, claims register extract 1 Dec 2026, CRM deal export (E2), interview log (E3), call summaries (E14).

### 1. Objection library (extract)

Objections are paraphrases unless marked verbatim with a source ID.

| ID | Objection | Persona | Stage | Frequency | Behind it | Response | Proof | Walk away |
|---|---|---|---|---|---|---|---|---|
| OB-01 | Engineers will not use it | Owner | Trial | 11 of 38 losses, Nov 2025 to Oct 2026 (E2) | Fear of wasted money; past failed rollout | Acknowledge: "That is a fair worry; the engineers have to want it." Ask: "Who would decide whether it works on site?" Answer: "Engineers can record job sheets, photos and signatures with no signal; they sync when the phone is back online, and it needs some free storage." Show it, and suggest the senior engineer tries it on two real jobs, including no-signal locations. Confirm: "Would that test settle it?" | FH-C-003 (APPROVED) | They want to track engineers outside working hours |
| OB-02 | Paper works fine for us | Owner | Qualify | 13 of 22 interviews, Sep to Oct 2026 (E3) | Real comfort; no visible pain | Acknowledge: "That makes sense if it is working for you." Ask: "What happens when a sheet goes missing, or when the office needs to know who is where?" Answer only if a pain appears. Confirm: "Is that worth solving now, or later?" | None needed: no factual statement | No pain appears: suggest they come back when they hire office help |
| OB-03 | Another monthly bill | Owner | Decision | 6 of 38 losses (E2) | Cash flow | Acknowledge: "Cash flow matters." Ask: "What would it need to replace to be worth it?" Answer: "Prices start at £39 per user per month, plus VAT. The plan is monthly with no setup fee, and you can cancel any time; the notice period is in our terms." Confirm: "Does that fit how you budget?" | FH-C-001, FH-C-010 (APPROVED) | They need it free |
| OB-04 | *"We tried software before and setup took months."* [verbatim, I-09] | Office manager | Discovery | 4 wins against Platform A, Nov 2025 to Oct 2026 (E2) | Past pain | Acknowledge: "That sounds painful." Ask what made it slow. Answer: "You can import your customer list from a spreadsheet in one of the listed formats. Most new customers schedule their first job within two days of signing up (median, 2026 sign-ups)." Confirm: "Would a spreadsheet import cover your data?" | FH-C-004 (APPROVED), FH-C-002 (APPROVED_WITH_LIMITS; expires 31 Mar 2027) | They need custom workflows built |
| OB-05 | Will it keep us gas safety compliant? | Owner | Any | 9 of 60 call summaries, Oct 2026 (E14) | Regulatory worry | Acknowledge: "It is the right thing to check." Ask: "Which records do you need to keep?" Answer: "Fernhill stores your job records, photos and service dates; compliance stays with you and your registered engineers." Do not imply more. Confirm: "Does that answer it?" | FH-C-018 (APPROVED) | They need a certified compliance product |
| OB-06 | Does it work with our accounts package? | Bookkeeper | Decision | 8 of 22 interviews, Sep to Oct 2026 (E3) | Fear of re-keying | Acknowledge: "Nobody wants to type invoices twice." Ask which package. Answer: "You can turn a finished job into an invoice in supported accounting software." Then check their package against the linked supported list. Confirm whether it is on the list. | FH-C-005 (APPROVED) | Package not supported: say so |

### 2. Battlecard: Platform A

| Section | Content |
|---|---|
| Type | Direct competitor, field-service platform for firms of 20 plus (E11) |
| Last verified | Public price page and documentation, 3 Nov 2026 (E11). Next check 2 Jan 2027 |
| When we win | Firms of 4 to 15 who want to be live within a week and dislike annual commitments (31 of 74 wins cited speed, E2) |
| When we lose | Over 25 staff, multiple depots, routing needs (7 of 38 losses, E2) |
| Their strengths | Route optimisation, asset history, contract management, dedicated account managers (E11) |
| Questions | "How many depots do you dispatch from?" "How soon do you need engineers using it?" "Do you want an annual contract or monthly?" |
| What to say | "Our plan is monthly, where some larger platforms require an annual contract." (FH-C-011, APPROVED_WITH_LIMITS: sales comparison sheet only, no competitor named in writing) |
| Landmines | Do not say Platform A is "hard", "outdated" or "expensive". Do not quote its prices from memory. Do not cite review patterns as fact to buyers. |
| Proof assets allowed | Sales comparison sheet (FH-C-011) and price and terms sheet (FH-C-001, FH-C-010), in sales conversations only |
| Concede | Multi-depot firms over 25 staff: say Platform A or similar may suit them better |

### 3. Battlecard: do nothing (paper, whiteboard, messaging)

| Section | Content |
|---|---|
| Type | Do nothing; the most common alternative (46% of sign-up mentions, Jul to Oct 2026, E13) |
| Last verified | Sign-up data to Oct 2026 (E13). Next check with the competitor analysis refresh, 2 Jan 2027 |
| When we win | Trigger present: office hire, fifth engineer, maintenance contract needing proof of visit (E3) |
| When we lose | No trigger; engineer adoption fear unresolved (E2) |
| Their strengths | Free, familiar, works with no signal, nothing to learn (E3) |
| Questions | "What changed recently that made you look?" "Where do job sheets go after the job?" |
| What to say | "Engineers can record job sheets, photos and signatures with no signal; they sync when the phone is back online, and it needs some free storage." (FH-C-003) "You can import your customer list from a spreadsheet in one of the listed formats." (FH-C-004) |
| Landmines | Never mock paper; many owners are proud of their system |
| Proof assets allowed | Short mobile app demo and import guide, in sales conversations and the help centre |
| Concede | Firms of 1 to 3 with no admin help: point to self-serve, no sales time |

### 4. Battlecard: Platform B (summary)

Last verified 3 Nov 2026 (E11); next check 2 Jan 2027. Strengths: broad suite, attractive to firms on its own accounting product (E11). Win when field usability and accounting choice matter; lose when the firm already uses its accounting product heavily (assumption A12). Concede: firms running their accounts on Platform B's own product. Offline mode: Unknown from public documentation, so never claim Platform B lacks it. No comparison claim is approved for Platform B; see Never say.

### 5. Claims used on cards

| ID | Wording | Qualifier | Surfaces | Status | Expiry |
|---|---|---|---|---|---|
| FH-C-001 | Prices start at £39 per user per month, plus VAT. | "plus VAT" | All | APPROVED | On price change |
| FH-C-002 | Most new customers schedule their first job within two days of signing up (median, 2026 sign-ups). | "median, 2026 sign-ups" | Web, sales, email | APPROVED_WITH_LIMITS | 31 Mar 2027 |
| FH-C-003 | Engineers can record job sheets, photos and signatures with no signal; they sync when the phone is back online, and it needs some free storage. | "it needs some free storage" | All | APPROVED | On app release |
| FH-C-004 | You can import your customer list from a spreadsheet in one of the listed formats. | "in one of the listed formats" | All | APPROVED | On release |
| FH-C-005 | You can turn a finished job into an invoice in supported accounting software. | "supported accounting software"; link to the list | All | APPROVED | On integration change |
| FH-C-010 | The plan is monthly with no setup fee, and you can cancel any time; the notice period is in our terms. | "the notice period is in our terms" | All | APPROVED | On terms change |
| FH-C-011 | Our plan is monthly, where some larger platforms require an annual contract. | "some larger platforms"; no competitor named in ads | Sales comparison sheet | APPROVED_WITH_LIMITS | Re-verify every 60 days |
| FH-C-018 | Fernhill stores your job records, photos and service dates; compliance stays with you and your registered engineers. | "compliance stays with you and your registered engineers" | Sales, help centre | APPROVED | On release |

### 6. Never say

"Get paid faster" (FH-C-006, PROPOSED). "Save 5 hours a week" (FH-C-007, BLOCKED). "Keeps you compliant" (FH-C-009, BLOCKED). "Easier than Platform B" (FH-C-012, BLOCKED). Any customer quote (FH-C-008 PROPOSED until written permission). Any guess about a competitor's roadmap or finances.

### 7. Feedback loop, evidence and open decisions

Account executives tag new objections in the CRM. The sales-support agent counts them monthly and proposes card changes. The head of growth approves (version 1.0 approved 2 Dec 2026). Next refresh 2 Jan 2027, aligned with the competitor price re-check, or the day FH-C-002 is re-verified or lapses.

| ID | Statement | Type | Source and date | Sample |
|---|---|---|---|---|
| E2 | Loss themes: engineer adoption 11, price 6, routing 7 of 38; 31 of 74 wins cited speed; 4 wins cited slow setup with Platform A | Evidence | CRM deal export, Nov 2025 to Oct 2026, exported 3 Nov 2026 | 112 deals |
| E3 | Coded findings of interviews I-01 to I-22, as cited (I-09 is in this log) | Evidence | Interview evidence log, Sep to Oct 2026 | 22 interviews |
| E11 | Platform A and Platform B public facts, as in competitor analysis v1.0 | Evidence | Public sites, price pages and documentation, checked 3 Nov 2026 | Not applicable |
| E13 | Alternatives named at sign-up; paper 46% | Evidence | Sign-up form, Jul to Oct 2026 | 310 responses |
| E14 | Gas safety compliance asked about in 9 of 60 calls | Evidence | Sales call summaries, Oct 2026 | 60 calls |
| A12 | Platform B wins where firms use its accounting product heavily | Assumption | Sales team view, undated, received 1 Nov 2026 | None |

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Tag objections in the CRM so OB-02 and OB-05 counts come from deal data, not samples | Sales-support agent | Frequency column | OPEN |
| 2 | Re-verify FH-C-002 before 31 Mar 2027, or remove it from OB-04 | Head of Growth | OB-04 | OPEN |
| 3 | Re-check Platform A and B public sources by 2 Jan 2027 | Head of Growth | Battlecards | OPEN |
| 4 | Test A12 in win/loss interviews | Head of Growth | Platform B card | OPEN |

## Common mistakes

- **Rebuttals that do not listen.** Answering before asking turns a concern into an argument.
- **Improvised proof.** A number said on a call is a claim; if it is not in the register, do not say it.
- **Attacking competitors.** It sounds desperate and risks misleading or disparaging comparisons.
- **Stale battlecards.** A competitor's old price quoted with confidence is worse than no card.
- **Claiming an unknown as a weakness.** "Unknown" stays unknown.
- **Never conceding.** Admitting where an alternative is better builds the trust that wins the right deals.
- **Cards leaking outside sales.** Internal enablement is not approved public content.
