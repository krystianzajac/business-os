# IP and licence register

Executes route L05 (licensing, IP, ownership and publication) and records vendor terms verdicts from L04. Links to [ROPA_AND_DPIA.md](ROPA_AND_DPIA.md) for data terms, [OBLIGATIONS_AND_RENEWALS_REGISTER.md](OBLIGATIONS_AND_RENEWALS_REGISTER.md) for licence renewals and re-check dates, and [CONTRACT_REVIEW_CHECKLIST.md](CONTRACT_REVIEW_CHECKLIST.md) for full contract review.

**Legal status.** This register supports, and never replaces, advice from a qualified adviser. Ownership of work, the effect of licences and the treatment of machine-generated material differ by jurisdiction and are changing. UK sources are cited generically (copyright and patents legislation on legislation.gov.uk; trade mark searches on the UK Intellectual Property Office register). A screen or verdict recorded here is research, not clearance or advice.

## Purpose

The business should know what it is allowed to use, on what terms, and what it owns and may give away. That matters most at three moments: when agents or automated routes start relying on a tool or data source (are we allowed to use it that way?); when someone proposes to publish code, documents or data (do we own it, and under what licence will it go out?); and when a new name is chosen (has anyone checked who else uses it?).

This register holds one row per inbound licence or terms, outbound licence, ownership review and name screen. Its most important control is the publication gate: nothing is published or licensed outward until ownership is reviewed, the licence decision is recorded, scans are clean and the founder-reserved publication decision is made (ADR-036). A licence decision applies only from publication.

## When to use (and when not)

Use it:

- for any new tool, provider, API, data source or platform, and any change from interactive to automated or agent use (L04);
- for any proposal to publish or license code, documents, datasets or models outward;
- for inbound contributions, new dependencies and contractor deliverables;
- for any new product, brand or feature name or slogan;
- on vendor change notices and monthly for automated routes.

Do not use it:

- to accept terms; recording a verdict is not acceptance, and acceptance is by an authorised human;
- as trade mark clearance; a screen is a starting point for the qualified owner;
- for private merges inside the business's own repositories; publication is a separate gate.

## Inputs and evidence

| Input | Source |
|---|---|
| Vendor terms, acceptable use policy, data terms, version and retrieval date | Vendor's own published pages |
| Intended use (interactive, automated, agent, scraping, resale) | Route owner or task card |
| Authorship and commit history | Version control |
| Employment and contractor terms (IP clauses) | People records, contracts register |
| Terms of the tools that generated material (including model providers) | IP register inbound entries |
| Dependency licences | Dependency manifest and licence scan |
| Secrets and personal data scan results | IT and Engineering |
| Name searches | UK IPO register and other configured registers, common use searches |

## Template

### Part A: Inbound licences and vendor terms

| # | Field | Entry |
|---|---|---|
| A1 | ID, entity | |
| A2 | Vendor or licensor, product | |
| A3 | Terms documents, version, URL, retrieval date, stored copy hash | |
| A4 | Intended use (describe exactly; who or what uses it, how often, with what data) | |
| A5 | Clauses checked: automation, agent use, scraping, rate limits, resale, data training, confidentiality, liability, auto-renewal, jurisdiction | |
| A6 | Verdict: PERMITS (with conditions), PROHIBITS, UNCLEAR, UNCHECKED | |
| A7 | Conditions or open questions; qualified review or written vendor confirmation needed | |
| A8 | Checked by, date; qualified reviewer if UNCLEAR | |
| A9 | Accepted by (authorised human), date, method | |
| A10 | Re-check date and trigger | |

### Part B: Ownership review

| # | Item | Entry |
|---|---|---|
| B1 | Asset and scope (files, commit range, hash) | |
| B2 | Human contributors and their basis (employee, contractor, external contributor) with contract pointer | |
| B3 | Contractor or contributor IP terms (assignment, licence, none) | |
| B4 | Agent-generated material: which tools, which accounts, terms of each tool on ownership and output use (Part A IDs) | |
| B5 | Third-party content (copied code, text, images, data) and its licence | |
| B6 | Dependencies and their licences; any copyleft obligations | |
| B7 | Standards or specification text reproduced | |
| B8 | Gaps and questions for the qualified owner | |
| B9 | Qualified owner advice reference | |

### Part C: Outbound licence and publication gate

| # | Gate step | Evidence | By (role), date |
|---|---|---|---|
| C1 | Ownership review complete (Part B) and qualified advice received | | |
| C2 | Licence decision by the authorised owner (separate licences for software and documentation if chosen), recorded as applying only from publication | | |
| C3 | Notices present (licence file, copyright notices, third-party notices) | | |
| C4 | Secrets scan clean | | IT or Engineering |
| C5 | Personal data scan clean | | Privacy owner |
| C6 | Security and confidentiality clearance | | IT (ADR-036) |
| C7 | Legal clearance on ownership and licence | | Qualified owner (ADR-036) |
| C8 | Maintainer approval of the exact version and hash | | |
| C9 | Founder-reserved publication decision (Executive owns, ADR-036) | | Founder |
| C10 | Published by authorised human or separately qualified publishing route; publication reference and date | | |

### Part D: Name or mark screen

| # | Field | Entry |
|---|---|---|
| D1 | Proposed name, goods or services, territories | |
| D2 | Registers searched, classes, date | |
| D3 | Common use and domain searches, date | |
| D4 | Results labelled SCREEN, NOT CLEARANCE | |
| D5 | Qualified owner advice, business owner decision | |

### Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Inbound terms.** Retrieve the current terms from the vendor's own site, store a copy and hash, record exactly how the business intends to use it, and check every clause in A5. Propose a verdict. UNCHECKED and UNCLEAR are flagged to the owner and block unattended routes; PROHIBITS blocks.
2. **If prerequisites are missing.** If any of these is missing (current vendor terms, a precise description of intended use, contributor contracts, the terms of tools that generated material, dependency or scan results, or the frozen version and hash), do not wait silently: proceed with labelled assumptions in their place (a missing contract or tool term is recorded as GAP or UNCHECKED, never assumed), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no qualified owner or independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or legal advice: a missing approval blocks use, not drafting.
3. **Ownership review.** From version control and contracts, list every contributor and their basis, every agent-generated part and the tool that produced it, and every third-party element and dependency. Record gaps; do not resolve them by assumption.
4. **Prepare the gate.** Collect scan results, notices and the frozen version and hash. Route C2, C6, C7 and C9 to their owners in one pack.
5. **Name screen.** Search configured registers and common use, record results as a screen, and send to the qualified owner.
6. **Keep it current.** Set re-check dates; on a vendor change notice, re-check and update the verdict.

**What the agent may do alone.** Legal research (retrieve terms, check clauses, propose verdicts, run screens, list contributors and dependencies, labelled UNVERIFIED) and legal administration (register entries, hashes, tasks, internal reminders, gate pack assembly).

**What the agent may not do.** Accept terms of any kind, including click-through, browser or API sign-up; choose the outbound licence; decide ownership or that material is free to use; clear a name; make the publication decision; publish, push to a public repository or upload a package; tell a vendor or contributor the business's position. Acceptance is by an authorised human; ownership and clearance advice by the qualified owner; the licence decision by the authorised owner; publication by the founder under ADR-036.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every tool agents use has an inbound entry with a dated proposed verdict; any UNCHECKED or UNCLEAR entry is flagged as blocking unattended use.
- [ ] Intended use is described specifically enough to test against the terms.
- [ ] Every contributor to the asset has a basis and contract pointer, or a recorded GAP.
- [ ] Agent-generated material names the tool and account and links its terms (Part A ID), or a recorded GAP.
- [ ] Dependency licences checked, obligations listed.
- [ ] Name screens are labelled as screens, with registers and dates.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] No tool is relied on unattended while UNCHECKED or UNCLEAR; inbound terms are accepted by an authorised human (A9).
- [ ] Every ownership GAP is closed or accepted on qualified owner advice.
- [ ] Licence decision by the authorised owner recorded as applying only from publication.
- [ ] Secrets and personal data scans clean on the exact version and hash published; maintainer approval of that hash recorded.
- [ ] Security and legal clearances recorded (ADR-036).
- [ ] Founder decision recorded before publication.
- [ ] Any name relied on for a product has qualified owner advice and a business owner decision.

## Worked example

*Fictional example. Fernhill Software Ltd, its people, tools, record IDs and dates are invented for illustration.*

**Proposal.** The CTO proposes publishing a small library that Fernhill uses internally: UK bank holiday dates for each nation plus a trades calendar (typical working hours, common shutdown periods). Engineering says it would help adoption with integration partners.

**Part B ownership review (OR-2026-04, commit range frozen at hash a3f9...).**

| Item | Finding |
|---|---|
| B2 | Three contributors: CTO (employee), one employee engineer, one former contractor |
| B3 | Employment contracts assign IP (pointer to People records). Contractor agreement from 2024 (contracts register CT-2024-007) grants Fernhill a licence "for use in Fernhill products", no assignment: GAP |
| B4 | Part of the code was written with a coding agent under Fernhill's business account (the CTO's estimate is about a third: assumption, not measured from commit history); tool terms (LI-0012, retrieved 26 November 2026) say outputs belong to the customer, subject to the tool's own terms on similar outputs. Some test fixtures came from a second tool used on an engineer's personal account: GAP, terms Unknown, engineer to identify the tool and account |
| B5 | Holiday dates were typed from a government web page; whether the data and its presentation can be reused under that site's licence: UNCLEAR |
| B6 | Two dependencies, both permissive; notices required, no copyleft obligations |
| B7 | No standards or specification text reproduced |
| B8 | Questions for the qualified owner: the contractor licence (B3), the personal-account fixtures (B4), the government page (B5) |
| B9 | LA-2026-33 |

**Advice.** The external solicitor (LA-2026-33) advised that the contractor's licence does not clearly allow publication under an open licence and suggested a written assignment or permission; that fixtures from the personal-account tool should be rewritten; and that the government page's licence terms should be checked and attributed.

**Gate.** The former contractor signed an assignment of the relevant code (the CEO signed for Fernhill). An engineer rewrote the fixtures. The agent retrieved the government site's licence page and recorded the attribution it asks for. The CEO, as authorised owner, chose a permissive licence for the code and a separate documentation licence, recorded as applying only from publication. Licence, copyright and third-party notices were added. Secrets scan clean; personal data scan found one real customer postcode in a test file, which was replaced. Because the fixtures and test file changed, the version was frozen again (hash c71e...) and both scans re-run clean on that hash; the CTO, as maintainer, approved that hash. The external solicitor gave legal clearance on ownership and licence for hash c71e... (LA-2026-35). The CTO gave the IT security and confidentiality clearance, but the agent's gate pack flagged that the CTO is also the proposer; the founder accepted that with the investor director informed. The founder made the publication decision on 28 November 2026 and the CTO published version 0.1.0 from hash c71e....

**Part A, tool proposed for agents.** LI-0021, the proposed model provider for the job notes summary: terms retrieved from the provider's site and hashed on 27 November 2026, checked by the Legal agent the same day. Terms allow API use; one plan excludes training on inputs, the default plan does not. Proposed verdict PERMITS with condition "business plan only"; re-check monthly. Not yet accepted (A9 open): no agent route uses it until an authorised human accepts the business plan terms.

**Honest gap.** The trades calendar name was screened (D, SCREEN NOT CLEARANCE) on the UK register only, on 25 November 2026; no other territories were searched because the library is not a product. The qualified owner noted that if the name is later used for a paid product, a full search is needed.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Accept the business plan terms for LI-0021, or decline | CTO as authorised human | Agent use of the job notes summary | PENDING approval |
| 2 | Full name search before any paid product uses the trades calendar name | Qualified owner, on request of head of product | Product naming | OPEN |

## Common mistakes

- **Checking terms for interactive use only.** Agent or automated use is often treated differently; describe the actual use.
- **Recording a verdict as acceptance.** A PERMITS verdict says what the terms allow; someone authorised still accepts.
- **Assuming contractors assigned IP.** Many contractor agreements license rather than assign.
- **Ignoring how agent output was made.** The tool, account and terms matter; personal accounts break the chain.
- **Publishing before the decision.** A private merge is not publication; a public push is.
- **Treating a screen as clearance.** No match on one register does not mean a name is free.
