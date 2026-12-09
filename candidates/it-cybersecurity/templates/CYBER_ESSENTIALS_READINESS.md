# Cyber Essentials readiness checklist (UK)

Executes the baseline part of route IT05 (baseline, patching, vulnerabilities and protection). Scope comes from [ASSET_AND_SAAS_REGISTER.md](ASSET_AND_SAAS_REGISTER.md); user access evidence comes from [QUARTERLY_ACCESS_REVIEW.md](QUARTERLY_ACCESS_REVIEW.md) and [JOINER_MOVER_LEAVER_CHECKLIST.md](JOINER_MOVER_LEAVER_CHECKLIST.md); backups are not a scheme control but are checked through [BACKUP_RESTORE_TEST_RECORD.md](BACKUP_RESTORE_TEST_RECORD.md).

## Purpose

Cyber Essentials is a UK government-backed scheme that sets a baseline of technical controls against common internet-based attacks. Many UK customers and public-sector buyers ask suppliers for it. This checklist helps a small business find its gaps against the scheme's control themes before it applies, assign owners and dates, and collect evidence. It is a readiness tool only.

**This checklist is not the scheme.** It states the control themes generically and does not reproduce, replace or interpret the official requirements. The scheme's requirements, question set, scope rules and certification process are published and revised by the scheme itself. Always work from the current official requirements document and question set, starting at the NCSC's Cyber Essentials pages (ncsc.gov.uk/cyberessentials). Where this checklist and the official requirements differ, the official requirements apply. Passing this checklist is not certification, and nothing produced here may be described as certified, compliant or assessed.

## When to use (and when not)

Use it:

- when the business decides to pursue Cyber Essentials or Cyber Essentials Plus, as a gap analysis before applying;
- yearly before recertification, and after a significant change in scope (new office, new cloud provider, remote working change, new device types);
- as a general baseline health check for a small business that is not applying.

Do not use it:

- to answer the official assessment questions on the business's behalf. A named human answers and signs the assessment, as the scheme requires;
- as a security test. Any scanning or technical verification is done by the certification body under its own process, or under an exact written scope (IT05);
- to claim protection for agent-specific risks. The scheme is a baseline; agent identity, isolation and containment controls in this playbook remain separate and additional.

## Inputs and evidence

| Input | Source |
|---|---|
| Current official requirements document and question set (version, date) | Official scheme pages |
| Scope proposal: whole organisation or a defined, separated subset | Security owner |
| Devices, operating systems, cloud services, network equipment in scope | Asset register; device management |
| Firewall and router settings | Network and cloud consoles, read back |
| Configuration baselines, default accounts, auto-run settings | Device management, cloud and SaaS admin |
| Patch status and support end dates | Device management, cloud consoles |
| Accounts, admins, multi-factor authentication | Identity provider export |
| Malware protection settings | Device management |

## Template

### 1. Readiness header

| Field | Entry |
|---|---|
| Entity and proposed scope (with boundary description) | |
| Official requirements version used and date retrieved | |
| Level targeted | Cyber Essentials, or Cyber Essentials Plus (adds independent technical verification) |
| Preparer (agent); reviewer (separate identity); accountable human signatory | |
| Target application date | |

### 2. Scope check

| # | Question | Answer | Evidence |
|---|---|---|---|
| S1 | Which devices (laptops, desktops, phones, tablets, servers, virtual machines) access organisational data or services? | | |
| S2 | Are personally owned devices used for work (email, chat, files)? The official rules state how these are treated; check them | | |
| S3 | Which cloud services are used (infrastructure, platform, software as a service)? The official rules state which controls apply to each | | |
| S4 | Which network equipment (routers, firewalls) protects in-scope devices, including home working arrangements? | | |
| S5 | Are agent hosts and runtimes in scope (they are devices or cloud services that access organisational data)? | | |
| S6 | Is any subset excluded, and is it truly separated by an enforced boundary? | | |

### 3. Control themes

For each theme, the business records how it meets the official requirement and the evidence. The statements below summarise the intent of each theme generically.

| Theme | Readiness question (generic) | Status (met, partly, not met, unknown) | Evidence | Gap and owner | Due |
|---|---|---|---|---|---|
| Firewalls | Is every in-scope device protected by a correctly configured firewall or equivalent, with default administrative passwords changed, unneeded inbound services closed and changes approved? | | | | |
| Secure configuration | Are unnecessary accounts and software removed, default passwords changed, auto-run of untrusted content disabled, and device unlocking protected? | | | | |
| Security update management | Is all in-scope software licensed and supported, set to update automatically where possible, with high-risk updates applied within the scheme's required time and unsupported software removed or isolated from scope? | | | | |
| User access control | Does each user have their own account, with access limited to what the role needs, admin rights only on separate admin accounts used for admin tasks, multi-factor authentication where the official rules require it, and a joiner, mover, leaver process? | | | | |
| Malware protection | Is malware protection active on in-scope devices, or are only approved applications allowed to run, as the official options describe? | | | | |

### 4. Agent and AI additions (not scheme requirements)

| # | Question | Answer |
|---|---|---|
| X1 | Do agent runtimes use their own accounts, never a human's (user access control applies to them too)? | |
| X2 | Are agent hosts patched and inside device management or an equivalent baseline? | |
| X3 | Do agent runtimes run without administrator rights for normal work? | |
| X4 | Are model provider and agent platform accounts protected by single sign-on or multi-factor authentication for admins? | |

### 5. Gap plan

| Gap | Theme | Owner | Action | Due | Evidence when done |
|---|---|---|---|---|---|

### 6. Readiness verdict

| Field | Entry |
|---|---|
| Themes met; partly; not met; unknown | |
| Ready to apply (yes, no) and why | |
| Security owner decision and date | |

### 7. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Retrieve.** Download the current official requirements and question set; record version and date. If unsure which version applies, ask the security owner and hold.
2. **If prerequisites are missing.** If any of these is missing (the current official requirements, the security owner's scope decision, an up-to-date asset register, read access to a console, or a separate reviewer), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. A control whose state is Unknown is recorded as not in place, never as met. The one exception to drafting ahead: if the official version is in doubt, hold the assessment of themes (step 1) until the security owner confirms it.
3. **Scope.** Draft the scope from the asset register, including agent hosts, home working and cloud services, and mark uncertain items for the security owner.
4. **Gather.** Read back settings from device management, identity provider, cloud and network consoles within read scopes. Mark "unknown" where the agent cannot read.
5. **Assess.** For each theme, compare evidence with the official wording. Quote the official requirement in the business's private copy rather than relying on this checklist's summary.
6. **Plan.** Draft gaps with owners and dates; changes run through normal IT05 change routes.
7. **Hand over.** The security owner decides readiness. A named human answers and signs the official assessment.

**What the agent may do alone.** Retrieve public scheme documents, draft scope and gap plans, read settings within scope, chase owners, and track evidence.

**What the agent may not do alone.** Answer or submit the official assessment; sign any declaration; change firewall, device, account or patch settings outside an approved change route; run scans or technical tests; grant or remove admin rights (permission changes are reserved); describe the business as certified, compliant or Cyber Essentials ready to anyone outside the business.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does. Here "used" includes telling anyone outside the business that it is ready, and applying.

### Draft quality (a first draft must pass these)

- [ ] Official requirements version and retrieval date are recorded; the official text, not this summary, was used to judge each theme.
- [ ] Scope covers every device and cloud service that touches organisational data, including agent hosts and personally owned devices where relevant; each scope question S1 to S6 has an answer or Unknown with the owner asked.
- [ ] Every theme has a status backed by read-back evidence with its date, or marked unknown.
- [ ] Every gap has an owner, action and due date.
- [ ] Agent additions X1 to X4 are answered, and any "partly" has a gap with an owner.
- [ ] A human signatory is named for the official assessment.
- [ ] No claim of certification or compliance appears.
- [ ] Missing prerequisites, pending decisions and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] A separate identity reviewed the assessment against the evidence, and the result is recorded.
- [ ] The security owner's readiness decision and date are recorded.
- [ ] The official assessment is answered and signed by the named human signatory, never by an agent.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**CE-READY-2026, 20 November 2026.** Scope proposed: whole organisation. Official requirements version recorded in the private copy with retrieval date 18 November 2026. Target: Cyber Essentials first, Plus after one year. Preparer: IT pooled specialist; reviewer: shared independent reviewer; signatory: CEO. Reason: two larger customers asked for it in supplier questionnaires (from CX and GTM).

**Scope.** S1: 14 company laptops, agent host 1, the cloud hosting account (device management and cloud console read 19 November). S2: one personal tablet reads email (identity provider sign-in log read 19 November); treatment Unknown, CTO to decide against the official rules. S3: office suite, code host, cloud hosting, CRM, support desk, accounting, payment provider and the hosted agent platform (asset register). S4: office router and two home ISP routers. S5: yes, agent host 1 and the hosted runtime. S6: no subset excluded.

| Theme | Status | Evidence | Gap and owner | Due |
|---|---|---|---|---|
| Firewalls | Partly | Laptop firewalls on via device management (14 of 14); office router default admin password changed; cloud security groups read back 19 Nov | Two staff work from home with ISP routers never checked; CTO to issue guidance and confirm | 11 Dec |
| Secure configuration | Met | Baseline profile on all laptops; auto-run disabled; screen lock enforced | None | |
| Security update management | Partly | Laptops auto-update; agent host 1 updates weekly by script | One design laptop runs an unsupported operating system version for a legacy plugin; CTO to replace or remove from scope | 18 Dec |
| User access control | Partly | Own accounts, SSO with multi-factor authentication; quarterly access review QAR-2026-Q4 scheduled 23 to 25 November | Two engineers use their daily accounts for cloud admin; separate admin accounts to be created (CTO, through IT02) | 4 Dec |
| Malware protection | Met | Built-in protection active and reporting on 14 of 14 laptops; agent host 1 covered | None | |
| Scope S2 | Unknown | A personal tablet reads email (sign-in log, 19 Nov) | CTO to decide on device policy | 4 Dec |

Agent additions: X1 met (AIR records for all seven runtimes); X2 partly (hosted runtime is the provider's responsibility; CTO requested a shared-responsibility note from the platform on 20 November, due 4 December); X3 met; X4 met.

**Verdict.** Themes: 2 met, 3 partly, 0 not met, 0 unknown; scope item S2 unknown. Not ready to apply, because three themes are only partly met and S2 is undecided. Earliest realistic application after 18 December 2026. Reviewed against the evidence by the shared independent reviewer on 21 November; security owner (CTO) agreed the verdict on 23 November.

**Honest gap.** The team could not tell from the plan's documentation how the hosted agent platform is treated for scope. This is recorded as a question for the certification body, not answered by assumption.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Ask the certification body how the hosted agent platform is treated for scope | CTO | S3 and S5 for the hosted runtime | OPEN |
| 2 | Shared-responsibility note from the hosted platform | CTO | X2 | OPEN, due 4 Dec 2026 |
| 3 | Decide personal device treatment (S2) | CTO | Scope | OPEN, due 4 Dec 2026 |
| 4 | Answer and sign the official assessment once gaps close | CEO (signatory) | Application | OPEN |

## Common mistakes

- **Working from an old version or a summary.** The scheme revises its requirements; use the current official documents.
- **Leaving out home working, personal devices or cloud services.** Scope is where most applications go wrong.
- **Admin work from everyday accounts.** Separate admin accounts are a baseline expectation.
- **Unsupported software kept "for one tool".** Replace it, remove it, or take it out of scope properly.
- **Forgetting agent hosts.** They are devices with access to organisational data.
- **Calling readiness certification.** Only the scheme's certification process certifies.
