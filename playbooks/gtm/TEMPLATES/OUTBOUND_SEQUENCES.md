# Outbound sequences

## Purpose

An outbound sequence is a planned series of first-contact messages (email, phone, professional network messages) to prospects who have not asked to hear from you. Done well, it reaches a small number of well-chosen businesses with a relevant, honest message and makes it easy to say no. Done badly, it is spam, it breaches privacy and marketing law, and it damages the brand and the sending domain.

This template designs sequences that sit inside the playbook's data and channel limits ([SECURITY/DATA_AND_CHANNELS.md](../SECURITY/DATA_AND_CHANNELS.md)) and its outbound route ([ROUTES/outbound.md](../ROUTES/outbound.md)): verified eligibility per recipient, lawful data sources, suppression checked twice, frequency and volume caps, stop thresholds, and human approval. Agents prepare outbound; they never start it alone.

## When to use (and when not)

Use it when:

- the ICP includes businesses that rarely search or respond to marketing, and the owner has approved outbound as a strategy (a T3 decision: new channel and audience);
- a jurisdiction and channel matrix exists for the target audience and has had appropriate review;
- sales has capacity to respond within a day.

Do not use it:

- for consumers or anyone whose recipient classification is unknown. Unknown classification or consent means no marketing send;
- with bought, rented or scraped lists, or lists of unverified provenance;
- to work around an opt-out, a platform restriction or a spam filter;
- as a substitute for a product people want. If inbound is weak because the offer is weak, outbound amplifies the problem.

## Inputs and evidence

| Input | Source |
|---|---|
| ICP, disqualifiers, scoring | IDEAL_CUSTOMER_PROFILE.md |
| Personas and pains | BUYER_PERSONAS.md |
| Approved claims and pitches | POSITIONING_AND_MESSAGING.md, claims register |
| Jurisdiction and channel matrix | Deployment configuration, with the review record |
| Lawful data sources for business details | Public registers, the prospect's own website, permitted business directories, referrals with permission |
| Central suppression list | Suppression source of truth |
| Sender identity and domain health | Approved sending account, authentication records |
| Sales capacity | Head of sales |

### Consent and channel rules (stated generically)

This section is a control design, not legal advice. The deployment's jurisdiction and channel matrix, with qualified review, governs actual sends. In general terms, UK rules:

- **Distinguish recipient types.** Electronic marketing rules treat individual subscribers (which usually include sole traders and some partnerships) differently from corporate subscribers (such as limited companies and limited liability partnerships). Unsolicited marketing email or text to individual subscribers generally needs prior consent or a narrow existing-customer exception. Messages to corporate subscribers may be permitted without prior consent, provided the sender is identified and a simple opt-out is offered and honoured.
- **Treat business email addresses of named people as personal data.** Data protection law still applies: you need a lawful basis (often legitimate interests, with a recorded balancing assessment), a privacy notice at first contact or within a reasonable period, minimal data, a retention period and a way to handle rights requests.
- **Screen phone calls.** Live marketing calls must be screened against the applicable preference registers and the business's own suppression list. Automated recorded calls need specific prior consent.
- **Honour objections everywhere.** An opt-out on one channel is recorded centrally and applied across channels, profiles and tools.
- **Follow platform rules.** Professional networks and messaging platforms have their own terms; automation that breaches them is not permitted.

## Template

### 1. Approval record

| Field | Content |
|---|---|
| Strategy approval (T3) for outbound to this segment, jurisdiction and channel | |
| Matrix version and review reference | |
| Sequence version approved (exact copy, T2) | |
| Batch manifest reference (recipients, window, maximum sends) | |
| Owner and approver | |

### 2. Segment and eligibility

| Criterion | Rule | How verified | Evidence kept |
|---|---|---|---|
| ICP fit | | | |
| Recipient type (corporate or individual subscriber) | | | |
| Lawful basis and balancing assessment | | | |
| Data source and freshness | | | |
| Suppression (checked at queueing and at send) | | | |
| Existing relationship (active customer, open deal, open support case: exclude) | | | |

**No exact words, criterion not met.** A prospect meets a criterion only with the source's own words, its address and the date it was read. A register entry counts as words. A summary, a score from a tool or "probably" does not, and unknown never helps a prospect to qualify. The check `prospects` in [ROUTE_ADDITIONS.md](../OPERATIONS/ROUTE_ADDITIONS.md) compares each quotation with the saved text. The check cannot tell whether the sentence says the opposite, for example with a "not": a person reads each sentence before a prospect counts as met.

### 3. Data and personalisation rules

| Allowed source | Allowed fields | Not allowed |
|---|---|---|

Personalisation uses business facts relevant to the offer, from lawful sources, and is checked by a person before sending. No scraping that breaches terms or law, no personal social media, no inferred sensitive characteristics, no "I noticed you..." based on tracking the person.

| Field | Content |
|---|---|
| How long prospects' data is kept, and what happens then | |
| Who answers access and erasure requests | |

### 4. Sequence

| Step | Day | Channel | Purpose | Message (approved version) | Claim IDs | Personalised fields | Exit if |
|---|---|---|---|---|---|---|---|

Each message: who we are (real sender, real company), why we are writing to this business, one relevant point, one easy next step, a clear opt-out, and a link to the privacy notice.

### 5. Volume, frequency and stop rules

**Before the first send, test the sending domain.** Send one real message to a mailbox you control at each large provider your prospects use. In the received message, all three sender checks pass (SPF, DKIM and DMARC), the visible sender's domain matches, the opt-out works and a reply reaches a person. Asking for all three checks is our choice; the providers ask small senders for less. Test again after any change to the domain, the sending tool or the sender.

Each suggested number is only a start. The owner confirms or changes it, and without that nothing is sent.

| Control | Limit | Suggested start | Where the number comes from |
|---|---|---|---|
| New prospects per day | | 20 | Our starting point, not measured |
| Messages in this batch | | 200 | Our starting point, not measured |
| Touches per prospect in total | | 3 | Our starting point, not measured |
| Days between touches | | 5 or more | Our starting point, not measured |
| Bounce stop | | 3% of a mailbox's sends in a day | Our starting point, not measured. The large providers give no number |
| Spam report stop | | 0.1%, and never 0.3% or more | [Google](https://support.google.com/a/answer/81126): stay below 0.10% and never reach 0.30%. [Yahoo](https://senders.yahooinc.com/best-practices/): below 0.3%. Read on 13 December 2026 |
| Complaint stop | | The first one | Our starting point, not measured |
| Opt-out handling time | | Same day | Our choice. [Google](https://support.google.com/a/answer/14229414) asks for 48 hours and Yahoo for 2 days |
| One company | One sender and one sequence at a time | Fixed | A company that hears from two of your people at once sees a machine |

### 6. Reply handling

Any reply first stops every automated message to that person. The agent may do what the second column says and draft an answer; a person sends it. Unsure between two types: take the more serious one. Times are our starting point, not measured.

| Reply type | What the agent does alone | Who answers (name) | Suggested time |
|---|---|---|---|
| Interested | Stops, drafts | | Same working day |
| Not now | Stops, notes the date they gave | | 2 working days |
| Opt-out or "remove me" | Stops, suppresses on every channel | Nobody, unless they ask | Same day |
| Wrong person | Stops; adds nobody new | | 2 working days |
| Complaint | Stops, pauses that mailbox | | Same day |
| Data rights request | Stops, hands it over unanswered | | Same day |

Automated replies, bounces and restarts follow the recipe [cold-email-send-watch-and-resume](../../../recipes/cold-email-send-watch-and-resume/RECIPE.md). Use any drafting tool you like: these limits and approvals apply to whatever it writes. Run `outbound_send` in [ROUTE_ADDITIONS.md](../OPERATIONS/ROUTE_ADDITIONS.md) before each batch.

### 7. Measures

Positive reply rate, meetings held, qualified opportunities, opt-out rate, complaint rate, bounce rate, cost per qualified opportunity, and the counter-metric of complaints or domain reputation changes.

## How an agent runs it

1. **Check authority first.** Is there a T3 strategy approval for outbound to this segment, jurisdiction and channel, and a reviewed channel matrix? Message copy counts as outbound work. Without the T3 approval and channel matrix, prepare the decision request with options and no message copy. An owner's request for sample copy does not replace that approval.
2. **If prerequisites are missing.** If any of these is missing (the ICP, positioning or brand voice), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist, with the action, an owner and what it unblocks. This fallback never overrides step 1: without the T3 approval and channel matrix, only the decision request is prepared: no message copy, no list and no message sent. If no claims register or named claims approver exists yet, draft a starter claims register in the output with every claim PROPOSED, label any copy that uses those claims "draft: claims not yet approved", and list naming the claims approver as the first open decision; nothing built on them is used externally until the claims are approved (see POSITIONING_AND_MESSAGING.md). If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes the adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting, except for message copy under step 1.
3. **Build the candidate list** only from approved lawful sources, with source and date per record. Deduplicate against the CRM. Classify recipient type; anything unknown is excluded.
4. **Exclude** active customers, open deals, open support cases, suppressed contacts and disqualified accounts.
5. **Draft the sequence** using approved claims and the brand voice. Draft personalised lines from lawful business facts and mark them for human check.
6. **Sample review.** A human checks a sample per segment (at least 10 records or 10%, whichever is larger) for fit, classification, source and personalisation accuracy.
7. **Independent challenge.** Devil's Advocate and risk review: classification errors, legitimate interests balance, tone that could mislead (fake familiarity, false urgency, "Re:" subject lines), claims.
8. **Approval.** The sequence copy is new external work (T2, exact approval). The batch manifest (recipients, window, total maximum) is approved as an immutable batch at autonomy L1 for a first run.
9. **Executor preflight before each send.** Re-check suppression, eligibility, sender identity and account, frequency, rate limits; log message IDs; stop on thresholds.
10. **Process replies** the same day: opt-outs to central suppression across all channels, interested replies to the named seller, complaints and rights requests to the accountable human.
11. **What the agent may never do.** Start a sequence without approval, add recipients after approval, change copy after approval, buy or scrape lists, use a different identity or domain to avoid filters, re-contact someone who opted out, or continue after a stop threshold.
12. **Close and learn.** After the response window, reconcile sends and outcomes, report, and record lessons.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Sequence copy uses only claims register IDs, each with its status shown and its approved sentence word for word; copy using a claim not yet approved is labelled "draft: claims not yet approved".
- [ ] Sender identity, opt-out and privacy notice are in every message.
- [ ] No message copy without the T3 approval reference and channel matrix from section 1.
- [ ] The opt-out uses a word that cannot answer any question in the message, such as "stop".
- [ ] Each step falls on a day when its named owner works, and each review date falls after the last step it reviews.
- [ ] How long prospects' data is kept, and who answers access and erasure requests, are both filled in.
- [ ] Volume, frequency and stop thresholds are set.
- [ ] Complaint and opt-out counter-metrics are defined.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] T3 strategy approval and channel matrix reference recorded.
- [ ] Every recipient has a lawful source, date, classification and lawful basis.
- [ ] Individual subscribers are excluded unless valid consent exists.
- [ ] Suppression checked at queueing and immediately before send.
- [ ] Sequence copy approved as an exact version; claims approved for email or phone.
- [ ] Volume, frequency and stop thresholds are enforced by the executor.
- [ ] Human sample review completed and recorded.
- [ ] Reply handling owners and time limits agreed.
- [ ] Complaint and opt-out counter-metrics are reported.

## Worked example

*Fictional example. Fernhill, its prospects, people and figures are invented for illustration. This is not legal advice.*

### 1. Approval record

Strategy: the founder approved a pilot of outbound email to UK limited companies in heating and plumbing with 6 to 25 staff (APR-2027-015, T3). Matrix v1.0, reviewed by an external adviser (fictional) on 8 January 2027. Pilot: 200 companies over 4 weeks, starting 1 April 2027, after the spring campaign ends, to avoid competing for sales time.

### 2. Segment and eligibility

| Criterion | Rule | Verified by |
|---|---|---|
| ICP fit | Heating, plumbing or gas trade; 6 to 25 staff; one depot | Public register sector code, company website |
| Recipient type | Limited companies only; sole traders and partnerships excluded | Public company register |
| Lawful basis | Legitimate interests; balancing assessment LIA-2027-01 | Recorded |
| Source and freshness | Company website contact page or generic business address; checked within 30 days | Source URL and date per record |
| Suppression | Central list at queueing and at send | Executor log |
| Existing relationship | Exclude customers, trials in last 12 months, open deals | CRM match |

### 3. Personalisation

Allowed: company name, trade, town, a service the company lists on its own website (for example "boiler servicing"), a public job advert for an office role. Not allowed: owner's personal social media, home address, guesses about the business's finances, anything from scraping directories whose terms forbid it. Data of prospects who do not answer is deleted 90 days after the last step; the suppression entry stays. The founder answers access and erasure requests.

### 4. Sequence

| Step | Day | Channel | Message summary | Claims | Exit if |
|---|---|---|---|---|---|
| 1 | 0 | Email from an account executive, real name | "I'm [name] at Fernhill, a UK company that makes job management software for small trades firms. Your site says you do planned boiler servicing. You can see every job and every engineer on one shared schedule. Engineers can record job sheets, photos and signatures with no signal; they sync when the phone is back online, and it needs some free storage. Worth a 15-minute look? To hear no more from us, reply 'stop'." Privacy notice link. | FH-C-019, FH-C-003 | Any reply |
| 2 | 5 | Email | Short follow-up with one practical guide (content calendar CC-01) and the price: "Prices start at £39 per user per month, plus VAT. The plan is monthly with no setup fee, and you can cancel any time; the notice period is in our terms." | FH-C-001, FH-C-010 | Any reply |
| 3 | 12 | Email | Close the loop: "I'll stop here. If timing changes, the trial is on our site." | None | End |

No phone step in the pilot: preference-register screening process not yet tested (Fernhill decision, recorded). No "Re:" or "Fwd:" subject lines; no false urgency.

### 5. Controls

| Control | Limit |
|---|---|
| New prospects per day | 20 |
| Total in manifest | 200 companies, 600 emails maximum |
| Touches per prospect | 3, minimum 5 days apart |
| Bounce stop | Pause at 3% in any day |
| Complaint stop | Pause on the first complaint |
| Opt-out | Applied centrally within 1 working day, across email and phone |
| Domain | Dedicated subdomain, authentication checked before start |

### 6. Reply handling

Interested: account executive same day. "Stop", "no" or any other opt-out: suppression same day; confirmation not sent unless asked. Wrong person: ask once for the right contact, without adding anyone else. Complaint: head of growth, same day, with the record. Rights request: founder as accountable owner, within the legal time limit.

### 7. Result (fictional, pilot to date)

140 companies contacted. 11 positive replies, 6 discovery calls, 2 trials with field tests booked, 9 opt-outs, 0 complaints, bounce 1.4%. One record found to be a sole trader at sample review; source rule tightened to require a company number.

## Common mistakes

- **Treating every business address the same.** Sole traders and many partnerships are individual subscribers; the rules differ.
- **"It's B2B, so anything goes."** Data protection, transparency and opt-out duties still apply.
- **Scraped lists.** Breaches terms, often law, and the playbook. Address verification is not consent.
- **Fake familiarity.** "Re:" subjects, "as promised" or "quick question from a friend" are deceptive.
- **Volume first.** High daily volumes burn domains and reputations; small, relevant batches work better.
- **Opt-outs that only cover one tool.** An objection applies across channels and identities.
- **Agents improvising.** Adding recipients, changing copy or continuing past a stop threshold are never the agent's call.
