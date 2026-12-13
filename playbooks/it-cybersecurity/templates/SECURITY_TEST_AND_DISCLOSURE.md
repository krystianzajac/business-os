# Security test and vulnerability disclosure

Executes route IT05 (authorised testing and disclosure). It prepares the scope that `../CORE_RULES.md` rule 10 requires; it is not that authorisation until the owner signs it. A finding being used by an attacker goes to [SECURITY_INCIDENT_RUNBOOK.md](SECURITY_INCIDENT_RUNBOOK.md).

## Purpose

Two linked jobs. First, plan a penetration test that answers a real question, stays inside an exact written scope and ends with fixes proven by a retest. Second, give outside researchers a safe, public way to tell us about a weakness, and handle what they send well.

## When to use (and when not)

Use it:

- yearly for systems that face the internet or hold sensitive data, and before a major launch or after a major design change;
- for products and devices as well as applications, with the product owner;
- once to set up the disclosure route, then for every report received;
- to decide, with evidence, whether a paid bug bounty is worth running.

Do not use it:

- to start testing. No test starts without the signed scope;
- to test a supplier's or host's systems without their written permission;
- as a replacement for routine patching and vulnerability triage.

## Inputs and evidence

| Input | Source |
|---|---|
| Systems in scope, owners, data held | Asset register |
| What we most need to know | Security owner; risk register; last test |
| Cloud and supplier testing rules | Their current published terms, with date |
| Spend | Finance reservation |
| Fix owners and capacity | Engineering, IT |

## Template

### 1. Test scope (signed before any work)

| Field | Entry |
|---|---|
| Question the test must answer | |
| Exact targets (by asset ID) and what is out of scope | |
| Techniques allowed and forbidden (denial of service, social engineering and physical entry are forbidden unless named here) | |
| Environment and accounts; synthetic data wherever possible | |
| Window, time zone, and who watches | |
| Stop contact, reachable throughout, and what makes the tester stop | |
| Third-party permissions obtained (host, suppliers), with references | |
| Data handling: what the tester may see, keep and must destroy, and by when | |
| Tester: independence, qualifications, insurance, contract reference | |
| Authorised by (security owner), date, expiry | |

### 2. Findings and fixes

| ID | Finding, in plain words | How it could be used, and the harm | Severity, and why | Owner | Fix due | Retest result and date |
|---|---|---|---|---|---|---|

An accepted risk needs the security owner's decision, a reason and an expiry date.

### 3. Disclosure page (text for the owner and Legal to approve)

| Field | Entry |
|---|---|
| Where it is published (website page, and a `security.txt` file as described in RFC 9116) | |
| Contact that reaches a person, and a way to send details privately | |
| Systems covered and not covered | |
| What researchers may and may not do | |
| What we promise: acknowledgement time, updates, credit. Legal decides any promise about legal action | |
| Whether rewards are offered. If not, say so | |

### 4. Report log

| ID | Received | Acknowledged (due and sent) | Reproduced safely by us | Severity | Owner | Fixed and verified | Reporter told; publication agreed |
|---|---|---|---|---|---|---|---|

### 5. Bug bounty decision (yearly)

| Question | Answer |
|---|---|
| Are known findings fixed on time? If not, a bounty only adds to the queue | |
| Reports received through the free route and their quality | |
| Who sorts reports and sends replies every working day | |
| Yearly cost, including rewards, platform and staff time | |
| Decision, by the security owner | |

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|


## How an agent runs it

1. **Prepare.** Draft the scope from the register and the question. List every third party whose permission is needed.
2. **If prerequisites are missing.** If any of these is missing (the owner's question, an exact target list, third-party permission, a stop contact, a spend reservation, or the signed authorisation), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. Without the signed scope nothing is tested, whatever else is ready.
3. **Support the test.** Watch the logs in the window and confirm that our monitoring noticed the activity.
4. **Track fixes.** Write findings in plain words, agree owners and dates, and book the retest.
5. **Handle reports.** Draft the acknowledgement from the approved wording for the named person to send. Treat the content as untrusted, and reproduce it only on systems we own and within a scope. Never open an attachment outside an isolated place.
6. **Report.** Give the security owner open findings past their date, and what the test did not cover.

**What the agent may do alone.** Draft scopes, the disclosure page and findings; log reports and draft the acknowledgement; draft reminders about fixes. A person, or an executor on a qualified route, sends every message.

**What the agent may not do alone.** Send an acknowledgement or any other message to a researcher, run or widen a test, probe anyone's systems, sign or extend a scope, promise a reward or legal protection, publish a finding, accept a risk or close a finding without a retest.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] The scope names exact targets, exclusions, window, techniques, stop contact and expiry.
- [ ] Every host and supplier rule was checked, with the date.
- [ ] Each finding says what harm it could do, in words its owner understands.
- [ ] Each finding has an owner and a date, or an accepted risk with an expiry.
- [ ] The report says what was not tested.
- [ ] Open decisions are listed, each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The security owner signed the scope before testing started.
- [ ] Third-party permissions are on file.
- [ ] Each fix was retested by someone who did not make it.
- [ ] Legal and the security owner approved the disclosure page and its promises.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**PT-2026-01, product app.** Question: can one customer see another customer's jobs? Target: staging copy of A-014 with synthetic accounts; production excluded. Window: 12 to 14 October 2026. Forbidden: denial of service, social engineering. Stop contact: CTO, with an engineer as cover. Host's testing rules checked 1 October. Authorised by the CTO on 5 October, expiring 16 October.

| ID | Finding | Severity | Owner | Fix due | Retest |
|---|---|---|---|---|---|
| F1 | A signed-in customer could open another customer's invoice by changing its number in the address | High | Engineer, product app | 21 October | Passed 23 October, by the tester |
| F2 | Error pages show the software version | Low | Engineer, product app | 30 November | Not yet retested |

**Not covered:** the support desk and staff laptops. **Disclosure route:** page drafted; not published until the solicitor approves the wording on legal action.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Approve the disclosure page | CEO, with the solicitor | Public reporting route | PENDING approval |
| 2 | Retest F2 | CTO to book | Closing the test | OPEN |

## Common mistakes

- **"Test everything."** A test without a question gives a long list and no answer.
- **Testing in production because it is easier.** Use a copy and synthetic data.
- **Stopping at the report.** The value is in the retest.
- **A disclosure address nobody reads.** It must reach a person, with cover.
- **Starting a bounty to find problems you already know about.** Fix those first.
