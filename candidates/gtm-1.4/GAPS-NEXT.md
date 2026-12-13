# Gaps for GTM 1.4: Sales, Marketing and Business development

**A work list, not a release.** Nothing here changes GTM 1.3; template names below are its released templates, in [playbooks/gtm/TEMPLATES](../../playbooks/gtm/TEMPLATES/README.md). The procedures themselves are drafted in [SALES_METHODS.md](SALES_METHODS.md) and [MARKETING_METHODS.md](MARKETING_METHODS.md); this page only says what is missing and where it is answered. Each row says what a scope analysis and an audit analysis found partly covered (P) or missing (M), where GTM 1.4 should put it and how it would be checked.

**How to read the IDs.** A number (such as 277) is a row of the scope analysis. SAL, MKT, DES and CX numbers are rows of the audit analysis. Both analyses are private; the gap is restated here in general terms. A gap found by both appears once.

**Rules for 1.4.** Extend an existing route or template before adding one. Where the owner must decide (discount limits, what counts as a conflict, budgets, risk appetite), add a field for the decision and a safe default of "hold", never a policy.

## Work items, in order

Order: work that recurs weekly and carries money or legal risk first, then work with a route to extend, then occasional work.

| Item | What 1.4 adds | Home | Gaps closed | Size |
|---|---|---|---|---|
| N1 | Discount and quote authority: price band, something in return for every discount, reason recorded, approval above the band, price-change notices | PRICING_AND_PACKAGING, SALES_PLAYBOOK | SAL-19, SAL-20, SAL-22, SAL-35 | Medium |
| N2 | Written proposals and information packs from approved claims | New template WRITTEN_PROPOSAL; DISCOVERY_AND_DEMO | 277, SAL-27, SAL-28, SAL-34 | Medium |
| N3 | Enquiry to agreement: one sales procedure, a CRM data owner, screening before acceptance, cover at peak times | SALES_PLAYBOOK; recipe `shared-enquiry-triage` | SAL-05, SAL-07, SAL-30, SAL-32 | Medium |
| N4 | Sales and product link: claims question session, slips, early involvement, demand for future products | LAUNCH_PLAN, SALES_PLAYBOOK; Product management R2, R6 and R9 | 272, SAL-10, SAL-11, SAL-12, SAL-15 | Small |
| N5 | Brand account register with named owner and recovery | New template; with IT and cybersecurity | MKT-17 | Small |
| N6 | PR and reputation: goals, press release, media pack, speaking, awards, rapid response, crisis plan, monitoring | New route `pr-and-reputation` | 146, 164, 165, 174, 175, 177, 180, MKT-01, MKT-07, MKT-13, MKT-14, MKT-15, MKT-19, MKT-24, DES-14 | Large |
| N7 | Events, trade shows and accredited seminars | `campaign-launch` route, new template EVENT_PLAN | 142, 273, 281, SAL-04, SAL-33, MKT-16 | Medium |
| N8 | Community moderation | `channel-community` role, `organic-social` route | 151, 152, CX-12 | Small |
| N9 | Case studies with consent and evidence | New template CASE_STUDY | 159, MKT-06 | Small |
| N10 | Creators and experts: brief, agreement, disclosure | `partner` route, PARTNER_PROGRAMME | 143, MKT-08 | Small |
| N11 | Specifiers, distributors, insurers, rebates | `partner` route, PARTNER_PROGRAMME | 266, 280, 282, 283 | Medium |
| N12 | Retention and loyalty | `retention-expansion` route | 166, SAL-25 | Small |
| N13 | Tenders and bid log | `outbound` or a short new route | 278 | Small |
| N14 | Print, collateral and merchandise | New recipe or an Operations page | 172, 188, SAL-29 | Small |
| N15 | Brand rollout and templates for non-designers | BRAND_BOOK | MKT-02, MKT-04 | Small |
| N16 | Reporting and small additions | Named per row below | 155, 178, SAL-16, MKT-09, MKT-20, MKT-23 | Small |

## Where the methods are

Drafted, not yet reviewed or used on live work. Where the tables below name a new template or route, the section named here holds its content for now; whether it becomes a file of its own is decided when 1.4 is put together. A gap not listed here has no method in these two pages yet, or belongs to another playbook.

| Section | Closes |
|---|---|
| [SALES_METHODS.md](SALES_METHODS.md), Quotes, discounts and price changes | SAL-19, SAL-20, SAL-22, SAL-35 |
| [SALES_METHODS.md](SALES_METHODS.md), Enquiry to agreement | SAL-05, SAL-07, SAL-30, SAL-32 |
| [SALES_METHODS.md](SALES_METHODS.md), Written proposals and information packs | 277, SAL-27, SAL-28, SAL-34 |
| [SALES_METHODS.md](SALES_METHODS.md), What Sales may say about the product | SAL-10 |
| [SALES_METHODS.md](SALES_METHODS.md), Tenders and bids | 278 |
| [SALES_METHODS.md](SALES_METHODS.md), Specifiers, distributors, insurers and rebates | 266, 280, 282, 283 |
| [SALES_METHODS.md](SALES_METHODS.md), Events, trade shows and accredited seminars | 142, 273, 281, SAL-04, SAL-33, MKT-16 |
| [SALES_METHODS.md](SALES_METHODS.md), Keeping customers and rewarding loyalty | 166, SAL-25 |
| [MARKETING_METHODS.md](MARKETING_METHODS.md), Public relations and media | 146, 164, 165, 174, 175, 177, MKT-07, MKT-14 |
| [MARKETING_METHODS.md](MARKETING_METHODS.md), Reputation and crisis | 180, MKT-13, MKT-15, MKT-19, MKT-24 |
| [MARKETING_METHODS.md](MARKETING_METHODS.md), Community moderation | 151, 152 |
| [MARKETING_METHODS.md](MARKETING_METHODS.md), Case studies | 159, MKT-06 |
| [MARKETING_METHODS.md](MARKETING_METHODS.md), Creators and experts | 143, MKT-08 |
| [MARKETING_METHODS.md](MARKETING_METHODS.md), Brand: accounts, rollout and ready-made templates | MKT-02, MKT-04, MKT-17 |
| [MARKETING_METHODS.md](MARKETING_METHODS.md), Print and merchandise | 172, 188, SAL-29 |
| [MARKETING_METHODS.md](MARKETING_METHODS.md), Creative concepts, app store listings and reporting | 155, 178, SAL-16, MKT-09, MKT-20, MKT-23 |

## Sales

| ID | State | Gap | Item and place | Check in 1.4 |
|---|---|---|---|---|
| 277, SAL-28 | P, M | No written proposal procedure or pre-approved templates | N2, WRITTEN_PROPOSAL | Every claim and price cites an approved source |
| 278 | M | Tender and specification portals are not registered or watched; no bid log | N13 | Log shows portal, deadline, bid or no-bid and reason |
| SAL-05 | P | No owner for CRM imports, exports, integrations and KPI data | N3, SALES_PLAYBOOK | Named role; each KPI names its live source |
| SAL-07 | M | Prospects are not screened for reputation or fit before acceptance | N3, SALES_PLAYBOOK | Screening result recorded before a proposal; owner decides the criteria |
| SAL-10 | P | No regular question session for Sales on products and claims | N4, SALES_PLAYBOOK | Date, questions and answers linked to the claims register |
| SAL-11 | M | Sales is brought into new products late | N4, LAUNCH_PLAN | Told-at gate from Product management R9 |
| SAL-12 | M | Sales is not told when a release slips | N4, LAUNCH_PLAN | Date told and customers affected |
| 272, SAL-15 | P | Product feedback and demand heard by Sales do not reach Product | N4, SALES_PLAYBOOK | Request ID from Product management R2 |
| SAL-16 | P | Market research is not reported monthly to management | N16, `market-research` route | Monthly note with source dates |
| SAL-19 | M | Discounts are given without something in return | N1, PRICING_AND_PACKAGING | Each discount names what was received |
| SAL-20 | P | Discount reason and limits of authority are not recorded | N1, PRICING_AND_PACKAGING | Reason on every deal; above the owner's band, an approval reference |
| SAL-22 | P | Price changes do not reach agreements and customers | N1, PRICING_AND_PACKAGING | Agreement revision and notice date per customer |
| SAL-27 | P | No presentation outline, short clips or demonstration unit | N2, DISCOVERY_AND_DEMO | List with owner and product revision shown |
| SAL-30 | P | No single procedure from enquiry to trade account, terms and agreement | N3, SALES_PLAYBOOK | Each stage names owner, record and next step |
| SAL-32 | M | No plan for extra help at peak times | N3, SALES_PLAYBOOK | Trigger, source of help and limits |
| SAL-34 | M | Prospects get no information pack until they ask | N2, WRITTEN_PROPOSAL | Pack version; contact rules checked first |
| SAL-35 | P | Quotes are not checked for authority and consistency | N1, PRICING_AND_PACKAGING | Sample of quotes against the price list |

## Business development

| ID | State | Gap | Item and place | Check in 1.4 |
|---|---|---|---|---|
| 266 | P | No procedure for consultancies and specifiers who recommend products | N11, PARTNER_PROGRAMME | Contact owner, approved material, disclosure |
| 273, SAL-04 | P, M | No calendar or procedure for networking and events | N7, EVENT_PLAN | Goal, cost, follow-up owner and result |
| 280 | P | No selection and onboarding for distributors abroad | N11, PARTNER_PROGRAMME | Due diligence, territory and terms, with Legal |
| 281, SAL-33 | M | No accredited seminars for professionals | N7, EVENT_PLAN | Accreditation reference and expiry |
| 282 | P | No procedure for insurer partnerships and endorsements | N11, PARTNER_PROGRAMME | Written permission for each endorsement |
| 283 | M | Third-party rebates for customers are not pursued or recorded | N11, PARTNER_PROGRAMME | Scheme terms, eligibility source, expiry |
| SAL-25 | P | No plan for visits, hospitality, events and customer news | N12, `retention-expansion` | Plan per segment; hospitality follows company policy |
| SAL-29 | M | Printed material and samples are not tracked | N14 | Stock, version and owner |

## Marketing

| ID | State | Gap | Item and place | Check in 1.4 |
|---|---|---|---|---|
| 142, MKT-16 | P | No trade show procedure or event goals | N7, EVENT_PLAN | Goal set before booking; result against it |
| 143, MKT-08 | P, M | Creator briefs, agreements and disclosure are not kept | N10, PARTNER_PROGRAMME | Signed agreement and disclosure checked on the live post |
| 146, MKT-07 | M | No award applications, or register of awards and press quotes | N6 | Register with proof, permitted use and expiry |
| 151, 152, CX-12 | P, M | Forums and chat communities have no moderator or rules | N8, `channel-community` | Named moderator, rules, reply time and escalation |
| 155 | P | No procedure for creative concepts | N16, CAMPAIGN_BRIEF | At least two concepts judged against the brief |
| 159, MKT-06 | P, M | Projects do not become case studies | N9, CASE_STUDY | Consent, evidence for each figure, review date |
| 164 | P | No fast approval for posts on current issues | N6 | Named approver and time limit; no answer means no post |
| 165, DES-14 | M, P | No media pack | N6 | Version, owner and half-yearly review |
| 166 | P | No loyalty programme design | N12, `retention-expansion` | Cost and liability agreed with Finance |
| 172, 188 | M | No procedure for print and merchandise | N14 | Proof approved, quantity reason, superseded stock removed |
| 174, 175, MKT-14 | M | No PR route or goals | N6 | Goal, spokesperson and approval for each release |
| 177 | M | Speaking slots are not sought or tracked | N6 | Log with audience, topic and outcome |
| 178 | P | App store listings are not covered by the search route | N16, `website-search` | Listing version, claims and result |
| 180 | P | No stakeholder map | N6 | Owner and last contact per group |
| MKT-01 | M | Award and certification marks are not cleared again after a rebrand | N6, BRAND_BOOK | Permission date per mark |
| MKT-02 | P | No rebrand rollout order, channel list or customer notice | N15, BRAND_BOOK | Every place the brand appears, with done date |
| MKT-04 | P | Few templates for people who do not design | N15, BRAND_BOOK | Templates listed with owner and revision |
| MKT-09 | P | Marketing to investors and crowdfunding is not considered | N16, with Finance and Legal | Legal's clearance before any wording is used |
| MKT-13, MKT-19 | M, P | Brand image and sentiment are not watched | N6 | Sources, cadence and threshold for action |
| MKT-15 | M | No crisis communications plan | N6 | Roles, holding statement, yearly rehearsal date |
| MKT-17 | M | No register of social and brand accounts | N5 | Owner, recovery route and vault reference; never the credential |
| MKT-20 | P | Analytics set-up and report recipients are not documented | N16, MEASUREMENT | Set-up note and recipient list |
| MKT-23 | P | Marketing goals are not shared inside the company | N16, CAMPAIGN_BRIEF | Where goals and ideas are posted |
| MKT-24 | P | No procedure for negative reactions | N6; recipe `public-review-monitoring-and-reply` | Reply, escalate or leave, with reason |

## Closed elsewhere

Journeys and their approval, interface design, design standards, design research, user testing, prototypes, design feedback and design tools (scope rows 147, 154, 161, 163, 170, 171, 173, 176 and 183 to 186) are proposed in the Product management candidate's design cookbook, not in GTM.

## Decisions the owner must make before 1.4

| Decision | Waits for it |
|---|---|
| Discount band, who approves above it, and what counts as fair value in return | N1 |
| Grounds for declining a prospect | N3 |
| Who may speak for the company, and who approves in a crisis | N6 |
| Event and hospitality budget and limits | N7, N12 |
| Whether paid creators and endorsements are used at all | N10, N11 |

## From field feedback

Lessons from adopters, restated in general terms. Same rules as above: this is a work list, and nothing here changes a release. The example beside each item is its first acceptance test; it must fail against today's text and pass after the change. No item may weaken a stricter local control.

**Drafted so far:** FF-GTM-01, 03, 04 and 05 in [REVIEW_AND_APPROVALS.md](REVIEW_AND_APPROVALS.md), FF-GTM-06 to 13 in [LIVE_TEAM.md](LIVE_TEAM.md), and FF-GTM-02, 14 to 20, 22 to 24, 26 and 27 in [ROUTE_ADDITIONS.md](ROUTE_ADDITIONS.md). FF-GTM-21 is a recipe; 25 and 28 are still only listed. Each page says what its check covers and what it cannot see.

FF-GTM-29 to 37 come from [field test 1](../../docs/reviews/gtm-1.3.0-field-test-1.md), a run of the released v1.3.0 with fresh agents and an invented business.

| ID | What 1.4 adds | Place | Check in 1.4 |
|---|---|---|---|
| FF-GTM-01 | Claims match the approved register's wording, qualifier included, and the hand-off names the register revision. An automatic comparison runs before any review | SECURITY/CLAIMS_AND_BRAND, CORE_RULES rule 5 | A paraphrased claim fails until the register itself changes |
| FF-GTM-02 | Absolute words (every, always, never, only if) are tested against every plan and every setting | SECURITY/CLAIMS_AND_BRAND | "Every user sees X" fails when one setting hides X; a plain claim passes untouched |
| FF-GTM-03 | Wording, publishing, and sending or spending are three separate approvals, as the core module on stops and gates says; each request names one | OPERATIONS/AUTHORITY | Approval to publish, used to send, is refused |
| FF-GTM-04 | Review the rendered form: page, image at full and thumbnail size, email preview | OPERATIONS/QUALITY_AND_LEARNING | A review of the source file alone is incomplete |
| FF-GTM-05 | Review order and the verdict "pass with fixes", which counts as a fail until confirmed. Link the recipe `drafter-reviewer-owner-loop`; do not repeat it | OPERATIONS/QUALITY_AND_LEARNING | Work released before its fixes are confirmed is refused |
| FF-GTM-06 | Everything that waits for a person has a chase-by date, one chase, and a place at the top of the next update. Silence is never approval, and a stop never waits | Approval request and hand-off templates | An ask with no date is incomplete |
| FF-GTM-07 | Each standing rule names what makes it happen and the trace it leaves, "nothing today" included. Link the recipe `register-recurring-responsibility` | OPERATIONS/QUALITY_AND_LEARNING | The weekly review counts a missing trace |
| FF-GTM-08 | Instructions from one person that conflict become one open question, with the stricter reading followed meanwhile | OPERATIONS/QUALITY_AND_LEARNING | A conflict settled without asking fails |
| FF-GTM-09 | A missing connection, a limit or a sign-in check is a reported stop, never another way round. Link the core module | CORE_RULES | The same effect by an unofficial route is refused |
| FF-GTM-10 | Criticism of something live raises one question at once: take it down, or leave it while it is fixed? Taking down needs its own approval | Publishing steps of the routes | The answer is on record before the fix starts |
| FF-GTM-11 | A list of live assets (what, where, version, link, owner), updated the same day | OPERATIONS/WORK_ENGINE | The weekly sample of live pages matches the list |
| FF-GTM-12 | Requests go to the shared board; an agent asked in private copies the request there. Private details stay out of the copy | OPERATIONS/WORK_ENGINE | A task with no board record does not start |
| FF-GTM-13 | Nothing joins the queue without a record, a named person as owner and a target period; the rest stays an idea | OPERATIONS/WORK_ENGINE | An item with no owner stays in the ideas list |
| FF-GTM-14 | Public comments start with substance, not praise for the wording; use only what the post itself says; do not ask what the linked page already answers; and are spaced out | ROUTES/organic-social | Two comments on one theme within the hour are held |
| FF-GTM-15 | Check the acting account on screen just before each public action, and log it. A like is a public action | ROUTES/organic-social | A log with no account reading for an action is incomplete |
| FF-GTM-16 | One short check for the business's own posts and claims, joining 01, 02, 05, 14 and 15. No separate recipe | ROUTES/organic-social, SECURITY/CLAIMS_AND_BRAND | A post shows its sources, a reviewer who did not write it, and the account used |
| FF-GTM-17 | An outbound test names each explanation for silence ("we did not reach them", "they do not value it"), with its own stopping test, smallest activity and review date. Commitment means an order or a deposit, not interest | TEMPLATES/RECORDS, ROUTES/outbound | A plan with one explanation, or no smallest activity, is incomplete |
| FF-GTM-18 | An optional condition the owner sets before paid media may spend, next to the budget caps. If it is set and not met, nothing is spent | Business profile, ROUTES/paid-campaign | A plan with spend and an unmet condition fails preflight |
| FF-GTM-19 | Text that replaces approved public copy needs an owner preview first, a saved copy to return to, and a comparison of the live page with the preview. Link "handing a change to a builder" in the recipe `brief-and-scope` | ROUTES/website-search | A card with "preview approved by" blank cannot ship |
| FF-GTM-20 | A storyboard says how each readable surface is made. Generated text is not trusted until the tool is tested for it; show real footage for the real product. Link the recipe `render-brand-graphics-from-html` | ROUTES/creative-video | A shot with a label and no stated method is incomplete |
| FF-GTM-21 | Cold email: link the recipe `cold-email-send-watch-and-resume`, which defines a hard bounce, the sending window, reply handling and resuming | ROUTES/outbound | A restart with no person's decision is refused |
| FF-GTM-22 | Each content item gets a fixed ID at creation, used for its file, folder, task and hand-off | OPERATIONS/WORK_ENGINE | A changed or reused ID fails |
| FF-GTM-23 | The brand record lists every approved palette and where each may be used | TEMPLATES, BRAND_BOOK | A chart in an approved secondary colour is not reported as an error |
| FF-GTM-24 | Teams already live: list the live routes, give each a tier, keep the approvals that exist, close gaps in an agreed order and write down what remains. New routes still start in shadow | OPERATIONS/DEPLOYMENT_RUNBOOK | A live route with no tier or approval is paused, not assumed safe |
| FF-GTM-25 | One duty per rule, with its reason and its check; text shared by role cards lives once | CORE_RULES, role cards | No duty is lost: each old one maps to a new rule |
| FF-GTM-26 | Where no separate person counts results, a routine or another reviewer reads the raw records, and the method is stated | OPERATIONS/QUALITY_AND_LEARNING | The author's own count alone is refused |
| FF-GTM-27 | Video: a dated licence record for each piece of footage, a scan of the frames for text nobody intended, and proof that a new version changed only what was asked | ROUTES/creative-video | A version with one unexplained change, or footage with no licence record, is incomplete |
| FF-GTM-28 | A candidate template is pinned again only after someone who did not write it has read the change; otherwise the pin is labelled unreviewed | Candidate README, release notes | A new pin with neither a reviewer nor the label is refused |
| FF-GTM-29 | Outbound: without the strategy approval and channel matrix, no message copy is drafted, only the decision request. Says so in one place, so that the rule on internal drafting no longer seems to allow it | TEMPLATES/OUTBOUND_SEQUENCES, TEMPLATES/README | A draft sequence with no approval reference fails draft quality |
| FF-GTM-30 | Every section of a template is present or says why not, and each output ends with its checklist filled in | Every template | A draft that leaves out a section without a reason fails |
| FF-GTM-31 | Claim wording is read inside a real sentence before it is approved | SECURITY/CLAIMS_AND_BRAND | Approved wording that reads as an order goes back to the register |
| FF-GTM-32 | The opt-out word cannot be the answer to a question in the same message | TEMPLATES/OUTBOUND_SEQUENCES | "Reply no" after a yes or no question fails |
| FF-GTM-33 | Steps fall on their owner's working days, and a review date falls after the last step it reviews | TEMPLATES/OUTBOUND_SEQUENCES, CAMPAIGN_BRIEF | A decision to continue dated before the batch ends fails |
| FF-GTM-34 | An expired, blocked or corrected claim starts a sweep of copy already in use, with an owner and a date | TEMPLATES/CAMPAIGN_BRIEF | A brief that only avoids the claim in new copy is incomplete |
| FF-GTM-35 | Outbound has fields for how long prospects' data is kept and who answers access and erasure requests | TEMPLATES/OUTBOUND_SEQUENCES | A sequence with either field blank fails draft quality |
| FF-GTM-36 | A short path for a firm of one to five people: how it meets each adoption step. Independent review stays mandatory: name an outside reviewer, or state the limitation and stay read-only, draft-only or human-executed, as the released runbook says | START_HERE, OPERATIONS/DEPLOYMENT_RUNBOOK | A two-person firm can name each step and its independent reviewer; with no reviewer, no route runs unattended |
| FF-GTM-37 | A template that names another playbook's template says where to find it and what to do without it | TEMPLATES/PRICING_AND_PACKAGING, README | No template names a file that the reader cannot find |

**Waiting for the owner, not planned for 1.4 until decided:** a supervised rung for teams with no control plane, where a person approves every consequential action and accepts the remaining risks in writing; a stable line for adopters, separate from candidates; which recipes are checked and released first.

**Not added:** separate recipes for reviewing the business's own posts (FF-GTM-16 covers it) and for short video (one use so far; a second reported use reopens it).
