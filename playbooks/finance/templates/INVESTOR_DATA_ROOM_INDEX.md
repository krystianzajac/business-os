# Investor data room index (optional module)

Executes route R10 (optional fundraising). Use only when the finance owner has mandated a financing goal and the fundraising module is enabled. Draws on every other template: [MANAGEMENT_ACCOUNTS_BOARD_PACK.md](MANAGEMENT_ACCOUNTS_BOARD_PACK.md), [BUDGET_AND_ROLLING_FORECAST.md](BUDGET_AND_ROLLING_FORECAST.md), [CASH_FLOW_13_WEEK.md](CASH_FLOW_13_WEEK.md) and [UNIT_ECONOMICS_AND_PRICING.md](UNIT_ECONOMICS_AND_PRICING.md).

## Purpose

A data room is the controlled set of documents an investor (or lender, or acquirer) reviews during due diligence. The index is the map: every folder and document, its owner, status, sensitivity, and which audience may see it at which stage. A good index shortens diligence, shows the business is well run, and, most importantly, stops the wrong document reaching the wrong person.

The index is a disclosure control as much as a filing system. What goes in, who sees it and when are decisions for the finance owner and Legal, not for whoever uploads.

## When to use (and when not)

Use it:

- when preparing for an equity round, venture debt, a significant loan or an acquisition approach;
- to keep an "always ready" core set (corporate, financial, cap table) updated quarterly, even with no live process;
- for annual investor reporting where investors have information rights.

Do not use it:

- without a finance owner mandate for the process and a named Legal owner;
- as a general shared drive. Only documents approved for the stated audience belong in it;
- to share anything with a party that has not signed the required confidentiality terms (an NDA is necessary where required, but not sufficient on its own).

## Inputs and evidence

| Input | Source |
|---|---|
| Mandate: purpose, target investors, timetable | Finance owner, board minute |
| Corporate and share records | Legal, statutory registers |
| Financial statements, management accounts, forecasts | Finance |
| Commercial data (customers, contracts, pipeline) | GTM, CRM, contracts |
| Product and technology summaries | Product, Engineering |
| People data (anonymised summaries only) | People |
| Legal, IP, data protection, insurance | Legal, IT |
| Access policy, NDA register, approved recipient list | Legal, finance owner |

## Template

### 1. Index header

| Field | Entry |
|---|---|
| Process name and purpose | |
| Mandate reference and date | |
| Data room platform and administrator (human) | |
| Legal owner | |
| Access stages (for example S1 teaser, S2 first meeting, S3 confirmatory diligence) | |
| Default access expiry | |
| Watermarking and download settings | |

### 2. Index (one row per document)

| Ref | Folder | Document | Owner | Status (draft, approved, uploaded, superseded) | Version and date | Sensitivity (internal, confidential, restricted) | Earliest stage | Personal data (Y/N, minimised) | Approved by | Notes |
|---|---|---|---|---|---|---|---|---|---|---|

### 3. Standard folder structure

| Folder | Typical contents | Usual sensitivity | Usual stage |
|---|---|---|---|
| 1 Corporate | Certificate of incorporation, articles, statutory registers, board minutes (summaries or redacted where advised), group structure | Confidential | S2 |
| 2 Cap table and equity | Fully diluted cap table, share register reconciliation, option scheme rules and grants (anonymised), shareholder agreements, convertibles | Restricted | S3 |
| 3 Financials | Statutory accounts, management accounts (latest 24 months), KPI definitions, budget, 13-week cash forecast, debt and grant summary | Confidential | S2 (summary), S3 (detail) |
| 4 Tax | Corporation tax returns, VAT returns summary, R&D claims, adviser letters | Restricted | S3 |
| 5 Commercial | Customer metrics (aggregated), cohort retention, top customer concentration (anonymised until approved), pricing, standard terms, material contracts | Confidential | S2 (aggregates), S3 (contracts) |
| 6 Product and technology | Product overview, roadmap summary, architecture summary, security posture, open source licence summary | Confidential | S2 |
| 7 People | Organisation chart (roles), headcount and cost by function, key terms summary, policies | Restricted | S3 |
| 8 Legal and IP | Material disputes, IP assignments, trade marks, licences | Restricted | S3 |
| 9 Data protection and security | Privacy notices, records of processing summary, data processing agreements list, incident log summary | Confidential | S3 |
| 10 Insurance | Policy schedule summary | Confidential | S3 |
| 11 Q&A log | Questions, answers, owner, approval | Confidential | S3 |

### 4. Access register

| Recipient organisation | Named individuals | Purpose | NDA reference | Stage approved | Approved by | Granted | Expiry | Revoked | Access log reviewed |
|---|---|---|---|---|---|---|---|---|---|

### 5. Q&A log

| Q ref | Date | From | Question | Owner | Draft answer | Approved by | Answered | Documents added |
|---|---|---|---|---|---|---|---|---|

### 6. Readiness checklist

| Item | Status |
|---|---|
| Cap table reconciles to the statutory register and option records (Legal confirmed) | |
| Management accounts reconcile to statutory accounts for the overlap period | |
| KPI definitions in the room match those in board packs | |
| Forecast clearly labelled with version, assumptions and "forecast, not a commitment" | |
| Customer and employee data aggregated or anonymised unless Legal approved otherwise | |
| No document contains credentials, bank details beyond what Legal approves, or personal data not needed | |
| Every document has an owner and approval | |

### 7. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Confirm mandate and owners.** Check the R10 mandate, Legal owner, platform administrator and access stages. If any is missing, prepare offline drafts only.
2. **If prerequisites are missing.** If the mandate, Legal owner, administrator or an approved source document is missing, do not wait and do not create the missing item: build the index offline, mark each missing owner, version or approval Unknown with who will supply it, keep those documents at draft, and list each gap in section 7 with an owner and what it unblocks. No access is granted while any of these is missing.
3. **Build the index.** Create rows for each standard document, assign owners, and record status.
4. **Prepare financial documents.** Use the locked, approved versions only; tie forecasts to the latest approved budget and cash forecast; label every forecast.
5. **Minimise.** Aggregate or anonymise customer and people data. Flag any document with personal data for Legal.
6. **Readiness check.** Run section 6 with the controller and Legal; the DA reviews the financial folder for inconsistencies between documents.
7. **Track.** Maintain the Q&A log drafts and index status; draft answers for owner approval.

**What the agent may do alone.** Build and maintain the index, prepare and reconcile financial documents from approved sources, draft Q&A answers, and run readiness checks, all inside the private workspace.

**What the agent may not do alone.** Upload or release documents to investors, grant, extend or revoke access, create share links, send anything externally, answer investor questions, change the cap table, or describe interest as committed. Data room access and material external reporting are HUMAN_EXECUTED by default; the finance owner and Legal approve each access stage and each recipient (R10, CONTROL_AND_INTERFACES). Any suspected leak goes through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) at once and access is recalled by the administrator.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Mandate, Legal owner and administrator are named, or Unknown with offline drafts only.
- [ ] Every document has an owner, version, sensitivity, earliest stage and approval status.
- [ ] Financial documents are taken from locked or approved versions, or marked draft, and reconcile to each other or the difference is listed.
- [ ] Forecasts are labelled as forecasts with assumptions; unsigned funding is not in base cash.
- [ ] Personal data is minimised and documents containing it are flagged for Legal.
- [ ] Gaps and readiness findings are listed in section 7, each with an owner.

### Adoption gates (before anything is uploaded or shared)

- [ ] Flagged documents are Legal-approved, and every document is approved before upload.
- [ ] Access register shows NDA, approval, grant and expiry for every recipient.
- [ ] No public or open links exist.
- [ ] Q&A answers are approved before release.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Process.** "Growth round 2027": the board asked (minute BM-2026-11) for an always-ready core room so that Fernhill can respond if a growth investor approaches in 2027, and to test whether a raise of about £2.5m would let it hire ahead of the FY2028 budget. No live process yet; no investor has access. Legal owner: external solicitors (fictional). Administrator: finance and operations manager. Stages: S1 teaser (no room access), S2 first meeting, S3 confirmatory diligence.

**Index (extract).**

| Ref | Folder | Document | Owner | Status | Version and date | Sensitivity | Stage | Personal data | Approved by |
|---|---|---|---|---|---|---|---|---|---|
| 1.1 | Corporate | Certificate of incorporation and articles | Legal | Approved | Articles as adopted 2023 | Confidential | S2 | N | External solicitors |
| 2.1 | Cap table | Fully diluted cap table at 30 Nov 2026 | Legal with Finance | Draft: register reconciliation open (two option grants not yet on the register) | v0.2, 30 Nov 2026 | Restricted | S3 | Y (shareholders; Legal to decide redaction) | Not yet |
| 3.1 | Financials | Statutory accounts FY2025 and FY2026 | Finance | Approved | As filed | Confidential | S2 | N | Board (as filed) |
| 3.2 | Financials | Management accounts, Nov 2024 to Oct 2026 | Finance | Approved (FINAL packs only) | Each FINAL pack, latest v1.0, 12 Nov 2026 | Confidential | S3 | N | CEO |
| 3.3 | Financials | FY2028 budget and three-year plan | Finance | Not started (budget work begins January 2027) | None | Confidential | S3 | N | Not yet |
| 3.4 | Financials | KPI definitions v1.0 | Finance with GTM | Approved | v1.0, Oct 2026 | Confidential | S2 | N | CEO and head of growth |
| 5.1 | Commercial | Cohort retention by segment | Finance with CX | Draft: cohort and monthly churn bases not yet reconciled | v0.1, Nov 2026 | Confidential | S2 | N | Not yet |
| 5.2 | Commercial | Customer concentration (top 20, anonymised) | Finance | Approved | v1.0, Nov 2026 | Confidential | S3 | N | CEO |
| 7.1 | People | Headcount and cost by function | Finance with People | Approved | v1.0, Nov 2026 | Restricted | S3 | N (aggregated) | People owner |

**Readiness findings.** R1: cap table and register differ by two option grants (Legal to fix before S3). R2: cohort retention figures do not yet reconcile with board-pack churn; document 5.1 stays draft until the reconciliation with the CX lead closes, because inconsistent churn figures in diligence would undermine trust in everything else. R3: the FY2028 budget is not yet prepared; if a process starts before it is board approved, the room shows the FY2027 forecast only. Access register: empty; no recipient is approved and no share link exists. **Honest gap:** the platform's watermarking has not been tested with a real download; the administrator will test it with a dummy recipient before any S2 access (N-DR-01, finance and operations manager, due 29 January 2027 and in any case before the first S2 grant, OPEN). Readiness findings R1 to R3 are tracked in section 7 with the owners named above..

## Common mistakes

- **Dumping the shared drive.** Unreviewed folders leak personal data, old drafts and contradictory numbers.
- **Inconsistent metrics.** Investors cross-check; one churn figure in the deck and another in the room costs credibility.
- **Forecasts that look like commitments.** Label, version and state assumptions.
- **Open links and forever access.** Every recipient is named, approved and expires.
- **NDA as the only control.** It does not stop over-sharing; minimise and stage disclosures.
- **Agents answering diligence questions.** Answers are representations; owners approve them.
