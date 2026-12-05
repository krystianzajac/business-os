# Supplier and model-provider security questionnaire

Executes route IT09 (supplier, SaaS and model-provider security). Rows land in [ASSET_AND_SAAS_REGISTER.md](ASSET_AND_SAAS_REGISTER.md) columns Q and R; approved data classes come from the IT10 scheme; a supplier breach notice opens [SECURITY_INCIDENT_RUNBOOK.md](SECURITY_INCIDENT_RUNBOOK.md). Legal reviews terms, Finance reserves spend, and the security owner approves providers for sensitive data.

## Purpose

Before a supplier, SaaS tool or model provider receives business data or an agent connects to it, the business should know what happens to the data, who else touches it, whether the provider's terms allow the way it will be used (including automated use by agents), what security evidence exists, and how to leave. This questionnaire collects those answers with evidence, so the security owner and Legal can decide quickly and the decision can be repeated at renewal.

Model providers need extra questions. They receive prompts, files, tool outputs and sometimes credentials by accident; their terms on retention, training use, human review and automated access vary by plan and change over time. A consumer plan used for work and a business plan from the same provider are different suppliers for this purpose.

## When to use (and when not)

Use it:

- before connecting any new supplier, SaaS tool, model provider, agent runtime platform or connector that will hold or process business data;
- when a provider changes plan, terms, sub-processors, processing location or ownership;
- at renewal for tier-one suppliers, and whenever an existing tool is proposed for a higher data class;
- when shadow IT is found and an owner wants to keep the tool.

Do not use it:

- as legal review. Legal reads and decides on the contract and data processing terms;
- to accept terms. No agent accepts third-party terms, including click-through, on the business's behalf (ADR-035); a named human does, after review;
- to test the supplier's security. Ask for evidence; do not probe their systems.

## Inputs and evidence

| Input | Source |
|---|---|
| Business need, data to be shared, users and agents who will connect | Requesting owner |
| Data classification of that data | Data steward (IT10) |
| Contract, terms of service, acceptable use policy, data processing terms, plan description | Supplier documents, with version and date retrieved |
| Security evidence | Supplier trust page or pack: certifications, independent audit reports, penetration test summaries, incident history, security contact |
| Sub-processor list and processing locations | Supplier documents |
| Spend and plan | Finance reservation |

## Template

### 1. Request header

| Field | Entry |
|---|---|
| Supplier and product; plan or tier | |
| Requesting owner; contract owner; entity | |
| Purpose and data classes requested | |
| Humans and agent identities that will connect | |
| Terms documents reviewed (name, version, date retrieved) | |
| Prepared by (agent); reviewed by (Legal for terms; security owner for decision) | |

### 2. Data handling

| # | Question | Answer | Evidence |
|---|---|---|---|
| D1 | What data will the supplier receive, store or process? | | |
| D2 | Where is it processed and stored (countries)? | | |
| D3 | How long is it retained, including logs and backups? Can we delete it, and how is deletion confirmed? | | |
| D4 | Is customer data used to train or improve models or products? Is that default on or off for our plan, and can we opt out contractually? | | |
| D5 | Can supplier staff view our data (for example for abuse monitoring or support)? Under what controls? | | |
| D6 | Sub-processors that touch our data, and how we are told of changes | | |
| D7 | Is data encrypted in transit and at rest? Who holds the keys? | | |
| D8 | Does the plan offer a zero or reduced retention option, and does it apply to our use? | | |

### 3. Automated and agent use

| # | Question | Answer | Evidence |
|---|---|---|---|
| U1 | Do the subscription terms and acceptable use policy permit automated use, API use or use by AI agents for our purpose? Quote the clause | | |
| U2 | Are there limits on scraping, rate, volume, reselling or using outputs to build competing services? | | |
| U3 | Can each agent runtime have its own identity or key, scoped and revocable, rather than a shared login? | | |
| U4 | Are service identities supported, or would an agent need a human seat (not acceptable)? | | |
| U5 | Native spend caps, usage alerts and audit logs available to us? | | |
| U6 | Can we revoke a key or identity immediately, and what is the observed revocation latency? | | |

### 4. Security evidence

| # | Question | Answer | Evidence |
|---|---|---|---|
| S1 | Independent certifications or audit reports, scope and date | | |
| S2 | Single sign-on and enforced multi-factor authentication for our users | | |
| S3 | Admin audit log available, retention period | | |
| S4 | Breach notification commitment and contact | | |
| S5 | Vulnerability disclosure route | | |
| S6 | Recent publicly reported incidents and the supplier's response | | |
| S7 | Backups and restore options for our data | | |

### 5. Exit and continuity

| # | Question | Answer | Evidence |
|---|---|---|---|
| E1 | Export format and completeness | | |
| E2 | What happens to data after termination | | |
| E3 | Manual fallback if the supplier is unavailable | | |
| E4 | Alternative approved providers (for model providers, a failover only between approved providers) | | |

### 6. Assessment

| Field | Entry |
|---|---|
| Unanswered or unsatisfactory items | |
| Data classes recommended (highest) | |
| Conditions (settings, plan, opt-outs, per-agent keys, caps) | |
| Recommendation | Approve with conditions, approve for lower class only, reject, need more evidence |
| Legal review of terms (reference) | |
| Security owner decision and date | |
| Review again by | |

### 7. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Collect.** Retrieve the supplier's published documents and record version and date. Quote relevant clauses; do not paraphrase training, retention or automation terms.
2. **If prerequisites are missing.** If any of these is missing (the requesting owner's purpose and data list, the data steward's classification, a supplier document or evidence pack, a contract owner to send questions, or a Legal reviewer), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. An Unknown term or control is treated as not in place (training on, retention unlimited, agent use not permitted), never as acceptable, and no data is sent or account created on an assumption.
3. **Ask.** Draft questions the documents do not answer for the contract owner to send. The agent does not create accounts or start trials to find out.
4. **Assess.** Mark each answer with its evidence. Missing evidence is "unknown", never "likely fine".
5. **Recommend.** Propose the highest data class supported by evidence and the conditions that make it safe.
6. **Hand over.** Legal reviews terms; Finance reserves spend; the security owner decides. Record the decision in the asset register.
7. **Monitor.** Watch for term and sub-processor change notices; reopen on change.

**What the agent may do alone.** Read public supplier documents, draft the questionnaire and questions, compare plans, quote clauses, recommend, and update the register after a decision.

**What the agent may not do alone.** Accept, click through or agree to any terms; sign up for trials or create accounts; send business data to an unapproved provider, even to "test quality"; approve a provider for any data class; decide that a contract clause is acceptable (Legal) or commit spend (Finance); interpret ambiguous automation terms in the business's favour; use a consumer plan for business data.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does. Here "used" means any business data reaches the supplier or any agent connects to it.

### Draft quality (a first draft must pass these)

- [ ] Terms documents are named with version and date retrieved; key clauses are quoted, not paraphrased.
- [ ] Training use, retention and staff access are answered with evidence or marked unknown.
- [ ] Automated and agent use is explicitly permitted by the plan's terms, with the clause quoted, or the request is held.
- [ ] Each agent runtime can have its own scoped, revocable identity or key; no human seat for agents.
- [ ] Native spend caps and audit logs are available, or the gap is stated.
- [ ] Exit and fallback are answered or marked unknown.
- [ ] The recommendation names a data class and conditions, and rests only on answers with evidence.
- [ ] Unanswered items, pending reviews and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Legal reviewed the terms, with a reference.
- [ ] Finance reserved the spend.
- [ ] The security owner's decision on data class and conditions is recorded with its date.
- [ ] Terms were accepted by the human contract owner after review, never by an agent.
- [ ] The decision is recorded in the asset register, and conditions that depend on outstanding evidence are met before the higher data class is used.

## Worked example

*Fictional example. Fernhill Software Ltd, model provider B and every detail below are invented for illustration.*

**SQ-2026-011, model provider B, for support ticket summaries.** Requesting owner: CX lead. Contract owner: finance and operations manager. Purpose: summarise inbound support tickets into categories and draft replies for human review. Data: customer names, contact details, job addresses, free-text ticket bodies (personal and confidential). Connecting: one new CX drafting agent runtime. Documents retrieved 19 November 2026: terms of service, acceptable use policy, data processing addendum and plan comparison page, each with its version label. Prepared by the IT pooled specialist; terms reviewed by the external solicitor on Legal's behalf (LG-2026-091); decision by the CTO. Table extract: the private record quotes each clause in full, and items not shown are answered or marked Unknown there.

| Item | Finding |
|---|---|
| D2 | Processing in the UK and EU on the business plan; the trial plan in use does not state a location |
| D3 | Business plan: prompts retained 30 days for abuse monitoring, then deleted; trial plan: retention not stated |
| D4 | Trial plan: "content may be used to improve our services" unless opted out in settings. Business plan: no training on customer content by contract |
| D5 | Staff may review flagged content for abuse on both plans |
| U1 | Business plan terms permit API and automated use "including by software agents acting for the customer"; trial plan terms limit use to "personal evaluation", so agent use under the trial is not permitted |
| U3 | Per-project API keys, scoped and revocable |
| U4 | Service identities supported through API keys; no human seat needed |
| U5 | Native monthly spend cap and usage alerts on the business plan only |
| S1 | Independent security audit report available under NDA; not yet received: Unknown until the contract owner obtains it |
| S3 | Admin audit log on the business plan; retention period not stated: Unknown, asked in the contract owner's questions |
| E1 | Export of prompts and outputs not offered; Fernhill keeps its own copy in the support desk |
| E3, E4 | Fallback: support staff write summaries by hand, as now; no second approved provider for this use |

**Assessment.** Approve for internal data now and for confidential personal data only after: business plan in place; the business plan's no-training clause (D4) confirmed in the signed order form; audit report received; one key for the CX drafting runtime with a spend cap; staff in support told summaries are drafts. The two-week trial with real tickets proposed by the CX lead was stopped: the trial terms do not permit agent use and may allow training on content. Finance reserved the plan's spend on 21 November (reservation FR-2026-077). The CTO approved the conditions on 24 November; the contract owner (a human) accepted the business plan terms on 26 November after the solicitor's review. The register row A-053 moved from exception E-09 to "approved, internal only, pending S1" on 26 November, after that morning's register sync. Review again by November 2027, or on any change notice.

**Honest gap.** Fernhill cannot verify the provider's deletion after 30 days; it relies on the contract and the audit report. That residual risk was accepted by the CTO in writing for 12 months.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Obtain the independent audit report under NDA (S1) | Finance and operations manager (contract owner) | Confidential personal data | OPEN |
| 2 | Confirm the no-training clause in the signed order form | Finance and operations manager, with the solicitor | Confidential personal data | OPEN |
| 3 | Issue one key for the CX drafting runtime with a spend cap, through IT03 | IT support partner (credential owner) | Any agent use | OPEN |
| 4 | Tell support staff that summaries are drafts | CX lead | Confidential personal data | OPEN |

## Common mistakes

- **Treating a free or trial plan as the business plan.** Terms on training, retention and automation often differ.
- **Assuming agent use is allowed.** Read and quote the clause; personal-use plans usually exclude it.
- **An agent clicking "accept".** Terms acceptance is a human act after review.
- **Testing with real data first.** Use synthetic data until the provider is approved.
- **One shared key for every agent.** Lose attribution and revocation; ask for per-runtime keys.
- **No exit plan.** Find out how to leave before data goes in.
