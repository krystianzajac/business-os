# Pricing and packaging

## Purpose

Pricing and packaging decide what customers pay for (the value metric), what they get at each level (tiers), what stops the wrong customers taking the cheapest option (fences), the price points themselves, how much anyone may discount, and how prices change over time. This template turns willingness-to-pay evidence and the Finance unit economics model into a recommendation that an authorised human can accept, change or reject.

It does not set prices. Public price changes, new plans, discounts outside policy and new terms are material decisions (tier T3 in the playbook): an authorised human decides, every time. The agent's job is to make that decision well informed and easy to take.

## When to use (and when not)

Use it when:

- launching a product or plan, or entering a new segment;
- win/loss notes, churn reasons or support tickets keep naming price or packaging;
- gross margin or payback by plan has moved (the Finance model shows it each quarter);
- sales asks for discount authority, or discounts are being given case by case without a rule;
- a competitor's public pricing changes materially.

Do not use it:

- without the Finance unit economics model for the same period. Price recommendations without margin and payback are guesses;
- to justify a price rise already decided. If the evidence says otherwise, report it;
- to run live price tests on the public site without approval. A price shown to real customers is a pricing change and a public claim.

## Inputs and evidence

| Input | Source | Note |
|---|---|---|
| Unit economics: gross margin by plan, paid and fully loaded CAC, payback, capped lifetime gross profit | The business's Finance owner (whoever owns the business's financial figures), for the current quarter: gross margin by plan, paid CAC and fully loaded CAC, payback in months, and lifetime gross profit with its cap. Optional external resource: the AI Business OS Finance playbook's unit economics template (`playbooks/finance/templates/UNIT_ECONOMICS_AND_PRICING.md` in the source repository; not part of this package) | Use Finance's definitions unchanged; if Finance has none yet, record each figure as Unknown with the Finance owner as the open decision's owner |
| Willingness-to-pay evidence | Pricing survey, interviews, trial-to-paid conversion by price shown, sales call notes | Mark stated (said) and observed (paid) separately |
| ICP segments and personas | IDEAL_CUSTOMER_PROFILE.md, BUYER_PERSONAS.md | Segments must match Finance's cuts |
| Competitor public pricing | COMPETITOR_ANALYSIS.md, dated price page notes | Re-check before use |
| Churn and downgrade reasons | Cancellation survey, exit calls, journey map | |
| Current price list, terms, discounts in force | Approved price list, billing | Including any undocumented discounts found in billing |
| Claims register entries for price and terms | Private workspace | FH-style IDs, status and expiry |

Every statement is marked **evidence** (with source and date) or **assumption** (with a test). Stated willingness to pay is weaker than observed behaviour; say which you have.

## Template

### 1. Decision requested

One paragraph: what decision, by whom, by when, and what happens if nobody decides (the default is no change).

### 2. Value metric

| Candidate metric | Grows with customer value? | Easy to understand and predict? | Easy to measure and bill? | Fair across segments? | Evidence |
|---|---|---|---|---|---|

Choose one primary metric. A good value metric rises as the customer gets more value, is simple to forecast on the buyer's side, and cannot be gamed cheaply.

### 3. Tiers and fences

| Tier | For whom (segment) | Included | Excluded | Fence that keeps other segments out | Price | Evidence |
|---|---|---|---|---|---|---|

Fences are the rules that make a tier fit one segment: feature limits, usage limits, support level, contract term. Prefer few tiers with clear fences over many tiers with blurry ones.

### 4. Price points

| Tier | Current | Proposed | Stated willingness to pay (range, segment) | Observed evidence | Competitor reference (dated) | Gross profit per unit | Payback (paid and fully loaded) |
|---|---|---|---|---|---|---|---|

Gross profit and payback come from the Finance model, recalculated for the proposed price with Finance's formulas: payback = CAC / (starting MRR per new customer x gross margin %).

### 5. Scenarios

| Scenario | Change | Assumed user loss or gain | New GP per user | Break-even user loss | Net monthly GP effect | Risks | Decision owner |
|---|---|---|---|---|---|---|---|

Break-even user loss = 1 - (current GP per user / new GP per user), as in the Finance template.

### 6. Discount policy

| Discount type | Maximum | Who may grant | Conditions | Expiry | How recorded |
|---|---|---|---|---|---|

Include: what is never discounted, the floor below which no discount goes (set by margin and payback, not by negotiation), and the rule that agents never offer or agree a discount alone.

### 7. Change governance

- Who proposes, who reviews (Finance, CX, risk), who decides.
- Notice to existing customers, as required by their terms and consumer or contract law; legal review where terms change.
- Grandfathering rule for existing customers.
- Claims register updates: every public price, saving, comparison or "from" statement is a claim with an approver and expiry; on change, block and sweep all surfaces (site, ads, templates, partner collateral, sales decks).
- Billing system change, read-back and reconciliation.

### 8. Measures and review

Leading measures (trial-to-paid, plan mix, discount rate), lagging measures (gross margin, payback, 12-month retention by segment), counter-metrics (complaints about price, downgrade rate), review date.

## How an agent runs it

1. **Confirm the brief.** An authorised task, an accountable human owner (usually the founder or CEO with the head of growth) and the question to answer. If the Finance model for the period is missing, request it from the finance owner and work on evidence gathering meanwhile.
2. **If prerequisites are missing.** If any of these is missing (the Finance unit economics model, ICP, competitor analysis or current price list), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist, with the action, an owner and what it unblocks. Without the Finance model, mark every margin and payback figure Unknown and ask Finance for it; never compute your own. If no claims register or named claims approver exists yet, draft a starter claims register in the output with every claim PROPOSED, label any copy that uses those claims "draft: claims not yet approved", and list naming the claims approver as the first open decision; nothing built on them is used externally until the claims are approved (see POSITIONING_AND_MESSAGING.md). If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes the adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Freeze inputs.** Record versions: Finance model, ICP, competitor analysis, price list. Use Finance's definitions exactly; do not recompute CAC or margin on your own basis.
4. **Gather willingness-to-pay evidence.** Pull trial-to-paid by segment, plan mix, churn and downgrade reasons, loss reasons naming price. Any new survey or interview programme with real people follows the playbook's data rules (lawful basis, minimal data, approved store) and goes out only through an approved channel.
5. **Check competitor prices.** Public pages only, dated. Record the shape each takes (per job, subscription, one-off or service) and mark the shape you choose a hypothesis until buyers confirm it. Any comparison you want to use publicly becomes a PROPOSED claims register entry.
6. **Draft value metric, tiers and fences.** Mark evidence and assumptions.
7. **Model scenarios** with Finance's formulas. Ask Finance to check the arithmetic rather than asserting it.
8. **Draft discount policy and governance**, using margin and payback to set floors.
9. **Buyer lens, then independent challenge.** First run the [buyer lens check](../../../recipes/buyer-lens-check/RECIPE.md) on the proposed price or package: would the main buyer pay for it? Its reaction is an assumption, not evidence, and a real buyer's reaction outranks it. Then the Devil's Advocate review: is stated willingness to pay overstated, does a fence push good customers away, does a discount make a segment unprofitable, does any change disadvantage existing customers unfairly?
10. **What the agent may do alone.** Research, analysis, modelling, drafting and PROPOSED claims entries (T0).
11. **What the agent may not do alone.** Change a public price, plan, discount, trial length or term; show a different price to any real customer; offer a discount in a sales conversation; edit the pricing page or billing configuration. All of these are T3 decisions for an authorised human, executed through L1 with exact approval of the final version. Any public price claim needs approval in the claims register.
12. **Hand over.** Send the pack to the decision owner with options and a recommendation. After a decision, create follow-up tasks: billing change, claims sweep, sales enablement, customer notice, Finance model refresh.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Finance model version and definitions are cited; margin and payback come from it.
- [ ] Segments match the ICP and Finance cuts.
- [ ] Stated and observed willingness to pay are shown separately, with sample sizes.
- [ ] Each tier has a named segment and at least one fence.
- [ ] Every scenario shows break-even user loss and names the decision owner.
- [ ] Discount floors are justified by margin and payback.
- [ ] Existing-customer impact, notice and grandfathering are covered.
- [ ] Every price, saving or comparison statement intended for public use has a claims register entry.
- [ ] The default (no decision means no change) is stated.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Devil's Advocate findings are recorded and closed or accepted.

## Worked example

*Fictional example. Fernhill, its customers, survey, figures and approvals are invented for illustration.*

### 1. Decision requested

The founder, with the head of growth, is asked to decide by 15 January 2027 on three items: (a) whether to change the Core price from £39 per user per month; (b) whether to introduce an annual prepay option; (c) a written discount policy for inside sales. Default if no decision: no change to prices, no annual option, no sales discounts.

### 2. Value metric

| Candidate | Grows with value? | Predictable? | Measurable? | Fair? | Evidence |
|---|---|---|---|---|---|
| Per user (current) | Yes: more engineers on the schedule means more value | Yes: owners know headcount | Yes, billing already does it | Office-only staff pay the same as engineers | Interviews I-01 to I-22: 18 of 22 called per-user "fair" |
| Per job | Yes | No: seasonal swings, owners dislike variable bills | Yes | Penalises firms doing many short jobs | 14 of 22 said a variable bill would worry them |
| Flat per firm | Weakly | Yes | Yes | Sole traders subsidise larger firms | Assumption |

Decision: keep per user as the value metric. Open issue: office-only users. Proposal for a later round, not this decision.

### 3. Tiers and fences

| Tier | For whom | Included | Excluded | Fence | Price |
|---|---|---|---|---|---|
| Core | All segments | Schedule, mobile app with offline mode, job sheets, invoice export to supported accounting software | Automated service reminder texts | Reminder texts only on Plus | £39 per user per month plus VAT (FH-C-001) |
| Plus | Firms with planned servicing (over 30% of work) | Everything in Core, plus automated service reminder texts | Nothing extra | Messaging cost sits here | £55 per user per month plus VAT |

Plus has 396 users against 2,901 on Core (Finance, October 2026). The fence works: Plus carries the messaging cost (£2.12 per user against £0.40 on Core).

### 4. Price points

Willingness-to-pay survey W-01 (fictional): 186 responses from trialists and customers, October 2026, sent with marketing consent only.

| Tier | Current | Stated "getting expensive" median | Observed | Competitor reference | GP per user | Paid payback, best fit |
|---|---|---|---|---|---|---|
| Core | £39 | Best fit £46; sole traders £33 | Trial-to-paid flat at £39 across segments | Platform A quote-based, annual (price page 3 Nov 2026) | £32.16, 82.5% margin | 2.1 months |
| Plus | £55 | Best fit £58 | 12% of users | Not comparable | £44.61, 81.1% | Not separated yet |

Evidence or assumption: survey stated values are evidence of what people said, not what they will pay; low to medium confidence.

### 5. Scenarios

| Scenario | Change | Assumed loss | New GP per user | Break-even loss | Effect | Risks | Owner |
|---|---|---|---|---|---|---|---|
| A: hold | None | 0% | £32.16 | n/a | None | Margin unchanged | Founder |
| B: Core to £42 (Finance scenario) | +£3 | 3% to 6% (assumption) | £35.11 | 8.4% | About +£5,500 per month at 3% loss, +£2,450 at 6%, from £93,300 today (2,901 Core users) | Sole-trader churn already highest; price named in 6 of 12 churn exit calls (journey map) | Founder |
| C: annual prepay, 10% off | Core £35.10 effective | Assumed lower churn for prepaid firms | About £28.32 | n/a (offered as option) | Cash in advance; GP per prepaid user down 11.9% | Firms with weak fit lock in and complain | Founder, finance owner |

Best-fit paid payback under C: £410 / (6 users x £28.32) = 2.4 months, still inside the 3-month target.

### 6. Discount policy (proposed)

| Type | Maximum | Who may grant | Conditions | Expiry |
|---|---|---|---|---|
| Annual prepay | 10% | Published option, no negotiation | Only if scenario C approved | Reviewed each quarter |
| Inside-sales onboarding | Free setup call only; no price discount | Account executive | Firms over 10 staff | n/a |
| Multi-user at signing (16 to 25 staff) | 5% for 12 months | Head of growth | Fully loaded payback stays under 6 months | 12 months then list price |
| Anything else | None | Founder only | Written reason, recorded in CRM | Fixed end date |

Never discounted: Plus messaging fence. No agent offers, hints at or agrees a discount.

### 7. Change governance

Any Core change goes to the founder as a T3 decision after the Finance churn review reports. Existing customers keep their price for 6 months with 30 days' notice (terms v3, legal review requested). Claims FH-C-001 ("from £39") and FH-C-010 (monthly plan) would be blocked and swept across the site, ads, the email templates, partner flyers and the sales comparison sheet (FH-C-011) on the day of change. A new entry FH-C-014 "Pay annually and save 10%" is PROPOSED, blocked until scenario C is approved.

### 8. Recommendation

Hold Core at £39 until the churn review (Finance recommends the same). Approve scenario C as a 6-month test for best-fit firms only. Adopt the discount policy. Review 30 June 2027 against trial-to-paid, plan mix, discount rate and best-fit 12-month retention (target at least 88%).

Decision: pending, requested under APR-2027-012.

## Common mistakes

- **Pricing from cost.** Cost sets the floor; value and alternatives set the price.
- **Stated willingness to pay treated as fact.** What people say in a survey is a hint, not a forecast.
- **Too many tiers.** Every extra tier is a decision the buyer must make and a fence you must police.
- **Discounts without a floor.** Case-by-case discounting quietly destroys payback in the segments sales touches most.
- **Forgetting existing customers.** Notice, grandfathering and fairness are part of the decision.
- **Leaving old prices live.** A price change is a claims change; sweep every surface, including partner material.
- **Agents testing prices on real buyers.** Any price a real customer sees is a pricing decision, and only an authorised human makes it.
