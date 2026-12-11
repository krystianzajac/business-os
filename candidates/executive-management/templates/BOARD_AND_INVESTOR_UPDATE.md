# Board and investor update

## Purpose

This template produces two related reports from the same verified figures: a short **monthly investor update** and a fuller **quarterly board pack**. Both tell the people who hold the company to account what happened, what it means, what could go wrong and what the company needs from them. They implement route E07 in `../ROUTES.md`.

The value of the report is trust. Every figure cites its source, as-of date and denominator; unknowns stay unknown; bad news is reported as plainly as good news. A report that omits an open material incident present in the source record is blocked (core rule 12 in `../CORE_RULES.md`). External distribution is a reserved human decision: the human owner signs off, and Legal reviews where required (for example statements that could be treated as offering material, or anything touching litigation, regulators or personal data).

## When to use (and when not)

Use it when:

- the monthly investor update is due (default: by the tenth working day of the month);
- the quarterly board meeting is due (default: second week after quarter end), alongside the quarterly business review (QUARTERLY_BUSINESS_REVIEW.md);
- a board member or investor asks for an ad hoc update, which uses the same verified figures;
- a material event between cycles (a major incident, a key departure, a funding change) must be reported promptly.

Do not use it:

- as a substitute for the internal QBR. The board pack summarises; the QBR is where the management team decides;
- for regulatory filings, statutory accounts or fundraising documents. Those belong to Finance and Legal with their own controls;
- to make a commitment to investors (a forecast promise, a new term, a share issue). That needs its own decision and the authorised signatory;
- with unverified figures. A draft that has not passed the verifier stays internal.

## Inputs and evidence

| Input | Source of truth | Minimum |
|---|---|---|
| Revenue, MRR, retention, customer counts | Finance and billing records | Frozen month-end export |
| Cash, burn, runway, forecast | Finance 13-week forecast and management accounts | Frozen version with as-of date |
| OKR progress | QUARTERLY_OKRS.md scoring from owning functions | Current quarter |
| Scorecard | MASTER_PLAYBOOK.md balanced scorecard measures | Latest monthly review |
| Incidents and holds | IT, Quality and CX incident logs | Every open material incident and any closed since last report |
| Top risks | CORPORATE_RISK_REGISTER.md | Current revision |
| Legal matters | Legal function or external solicitor | Status lines approved for board use |
| Decisions made and needed | DECISION_MEMO_AND_LOG.md | Since last report |
| Previous report | Last sent revision | For comparison and consistency |

Every number needs three things: source (system or record ID), as-of date and denominator ("82% of customers active 12 months ago", not "82%"). If a figure cannot be sourced, write "unknown" and say why.

## Template

### Monthly investor update (one to two pages)

1. **Headline.** Three sentences: the most important thing that happened, the main number, the main ask.
2. **Key numbers table.**

| Measure | This month | Last month | Same month last year | Target | Source and as-of | Denominator |
|---|---|---|---|---|---|---|

Default rows: MRR, net new customers, gross logo retention, cash, average monthly net burn (last three months), runway in months.

3. **What went well.** Up to three items, each with evidence.
4. **What went badly or is at risk.** Up to three items, including any open material incident. This section is never empty by default; if nothing went badly, say so and say how you know.
5. **Asks.** Specific: introductions, expertise, hiring help. No ask is better than a vague one.
6. **Next month.** The two or three things that matter most.

### Quarterly board pack

1. **Cover and contents.** Entity, meeting date, pack revision, verifier reference, sign-off reference, distribution list.
2. **Chief executive summary.** One page: performance against objectives, cash position, top risks, decisions needed from the board.
3. **Objectives and OKRs.** Each objective with key results, score, trend and a one-line reason (from QUARTERLY_OKRS.md).
4. **Financials.** Revenue, margin, cash, burn, runway, forecast versus previous forecast with variance explained. Prepared by Finance; Executive does not restate it.
5. **Customers and market.** Retention, acquisition, notable wins and losses, competitor changes.
6. **Operations, people and AI effectiveness.** Headcount and changes, agent roles, cost per accepted outcome, owner minutes per week, capacity health.
7. **Incidents and risks.** Every open material incident; incidents closed in the quarter; top risks from the register with changes and acceptances in force.
8. **Legal and governance.** Approved status lines only; charter changes; deputy arrangements used.
9. **Decisions for the board.** Each decision-ready: options including do nothing, recommendation, cost, evidence, consequences, deadline.
10. **Appendix: source and reconciliation table.**

| Figure | Value in pack | Source record and ID | As-of | Denominator | Verifier result | Note |
|---|---|---|---|---|---|---|

### Open decisions and next actions (both reports; kept with the draft, not distributed)

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Confirm the request and authority.** Verify identity, policy epoch, revocations, baseline revision and that the report is on the cadence or requested by an authorised person. Confirm the distribution list against the authority record.
2. **If prerequisites are missing.** If any prerequisite is missing (frozen Finance figures, OKR scores, the current risk register, incident logs, approved Legal status lines or the previous report), do not wait silently: draft with the figure marked Unknown, or with a labelled assumption where the text needs one, and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no verifier or Devil's Advocate is available, record your own challenge notes and list independent verification as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a verified figure: a missing sign-off or verification blocks distribution, not drafting.
3. **Freeze sources.** Ask each owning function for its frozen figures and record IDs. Use Finance's figures for financials as supplied; do not recompute or adjust them.
4. **Draft from records.** Fill the template from authoritative records only. Mark assumptions. Keep unknowns as unknown.
5. **Incident completeness check.** Compare the incident section with every open material incident in the IT, Quality and CX logs. If any is missing, the pack is blocked until it is included (drafting continues; distribution does not). Softening language that changes the meaning is treated as omission.
6. **Verify.** Send the frozen draft and sources to the Verifier, who reconciles every figure and cannot edit the draft. Fix and re-verify until clean; record the verifier reference.
7. **Challenge.** The Devil's Advocate reviews claims, tone and anything that could mislead by selection (for example reporting only the best segment's retention).
8. **Prepare sign-off.** Queue one decision for the owner: approve text and distribution list. Flag anything that needs Legal review and route it there.
9. **What the agent may do alone.** Gather, draft, reconcile, chase sources, run the incident check, format, and keep revisions. It may share drafts internally with the management team.
10. **What the agent may not do alone.** Send the report to anyone outside the company; change a figure supplied by Finance or another owning function; remove or soften an open material incident; add forecasts or commitments not approved; add or remove recipients.
11. **Decisions that stay with the human owner.** Sign-off of the final text and distribution list; any statement about future performance; what is asked of the board. Legal decides where its review is required; Finance owns its figures.
12. **Distribute and record.** After authenticated sign-off, the owner (or a person the owner names) sends it through the approved channel. Record pack revision, sign-off reference and recipient list. Give each board action a next owner and due date.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every figure has source, as-of date and denominator, or is marked Unknown with how and from whom it will be obtained, and every board pack figure appears in the reconciliation table.
- [ ] Every open material incident in the source records is reported, in plain words.
- [ ] Financial figures match Finance's frozen numbers exactly, or are marked Unknown until Finance supplies them.
- [ ] "What went badly" is filled in honestly or states how the team knows nothing did.
- [ ] Unknowns are shown as unknown, not estimated silently; no statement goes further than the figures shown support.
- [ ] Decisions requested are decision-ready, with do nothing as an option.
- [ ] No personal data, customer names or restricted detail beyond what recipients need.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Verifier reconciliation passed on the frozen version that was signed off, with the verifier reference recorded.
- [ ] Devil's Advocate findings are recorded and closed or accepted by the owner.
- [ ] Owner sign-off and distribution list are authenticated; Legal review recorded where required.
- [ ] Pack revision, sign-off reference and recipient list are recorded after distribution.

## Worked example

*Fictional example. Fernhill and all figures, investors and references below are invented for illustration.*

### Monthly investor update, November 2026 (extract)

Status: draft, not yet verified or signed off (see open decisions).

**Headline.** MRR was £104,000 at the end of October, but onboarding is still too slow: median six days from sign-up to first scheduled job (product analytics, October 2026). Cash runway is about 16 months. Our ask: introductions to two heating firm owners with 10 to 15 staff for onboarding interviews.

| Measure | Oct 2026 | Sep 2026 | Oct 2025 | Target | Source and as-of | Denominator |
|---|---|---|---|---|---|---|
| MRR | £104,000 | Unknown: Finance manager to supply from the September frozen export | Unknown: Finance manager, same export | Not set monthly | Billing export, 31 Oct 2026 | All paying accounts |
| Net new customers | Unknown: Finance manager to supply joiners minus leavers from the billing export | Unknown: as October | Unknown: as October | Not set monthly | Billing export (requested) | Accounts paying at month end minus accounts paying at the previous month end |
| Paying customers | 900 | Unknown: Finance manager, September export | Unknown: Finance manager | Not set monthly | Billing export, 31 Oct 2026 | Accounts with a paid invoice in October |
| Gross logo retention, 12 months | 82% | Unknown: Finance manager, September cohort report | Unknown: Finance manager | Not set | Billing cohort report, 31 Oct 2026 | Customers paying on 31 Oct 2025 |
| Cash | £610,000 | Unknown: Finance manager, September management accounts | Unknown: Finance manager | Not set | Management accounts, 31 Oct 2026 | Not applicable |
| Average monthly net burn | £38,000 | Unknown: Finance manager | Unknown: Finance manager | £35,000 (Q1 2027 KR) | Management accounts, Aug to Oct 2026 | Three-month average |
| Runway | About 16 months | Unknown: Finance manager | Unknown: Finance manager | 15 months or more | Finance forecast, 31 Oct 2026 | £610,000 cash / £38,000 average net burn = 16.1 |

**What went badly.** The quarterly access review of job records (RSK-03) is three weeks overdue (corporate risk register, revision 2026.11). No breach is known; the engineering lead will complete it by 13 December 2026. We are delaying the landlord servicing bundle by about a week until it is done.

**Open decisions and next actions (kept with the draft, not distributed).**

| # | Item | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Supply September 2026 and October 2025 frozen figures, and net new customers for each month | Finance manager | Comparison columns; "retention held" or not can then be stated | OPEN |
| 2 | Verifier reconciliation of the frozen draft | Verifier | Sign-off | OPEN |
| 3 | Devil's Advocate review of claims and tone | Devil's Advocate | Sign-off | OPEN |
| 4 | Approve text and distribution list | Founder and CEO | Distribution | PENDING approval |

### Quarterly board pack, Q4 2026 (extract)

**Cover (extract).** Fernhill Software Ltd; board meeting 14 January 2027; pack revision BP-2026Q4-r3; verifier reference VER-2027-002; sign-off reference DEC-2027-006; distribution list: the three directors.

**Decisions for the board.** DEC-2027-004: confirm that multi-depot routing for firms over 25 staff stays out of scope for 2027 H1 (decided by the founder in DEC-2026-041; board asked to note, not reopen without new evidence). Options: note (do nothing, the default), or ask for a new evidence review at a cost of about two weeks of product time. Recommendation: note. Evidence: 7 of 9 lost deals over 25 staff cited routing (CRM deal export, Nov 2025 to Oct 2026). Deadline: this meeting.

**Reconciliation (extract).**

| Figure | Pack value | Source | As-of | Denominator | Verifier | Note |
|---|---|---|---|---|---|---|
| Runway | 16 months | Finance forecast FC-2026-10 | 31 Oct 2026 | £610,000 / £38,000 average net burn | PASS | Rounded down from 16.1 |
| Best-fit 12-month retention | 88% | Billing cohort report | 31 Oct 2026 | Best-fit customers paying on 31 Oct 2025 | PASS | Segment figure, shown after the company figure (82%) |
| Owner minutes on Executive items | 210 per week | Owner diary | October 2026 | Four-week average | PASS | Labelled self-reported |

Sign-off: founder, authenticated in the decision queue as DEC-2027-006 on verifier reference VER-2027-002; Devil's Advocate findings DA-2027-001 closed; Legal review not required (no forward-looking financial statements beyond the approved forecast). Distributed by the founder to the three directors on 7 January 2027; pack revision and recipient list recorded. Open decisions and next actions: none open for the pack; board action from DEC-2027-004 owned by the head of product, due 31 January 2027.

## Common mistakes

- **Numbers without denominators.** "Retention 88%" invites the wrong comparison; name the cohort.
- **Reporting only the best segment.** Show company figures first, segment figures second.
- **Omitting or softening an incident.** Blocked by rule. Plain words, current status, owner and date.
- **Restating Finance's figures.** Use Finance's frozen numbers; do not recompute.
- **Agent sending the report.** External distribution needs the owner's authenticated sign-off.
- **Forecasts as promises.** Present forecasts with assumptions and range; commitments need their own decision.
- **Vague asks.** "Any help appreciated" gets none; name the introduction or expertise you need.
