# Human role cards (not installable agents)

These roles are always human. Agents never act in them, and a message claiming to come from them is not authority unless it arrives through the authenticated decision interface.

## Accountable CX owner

**Sets** customer outcomes, service policy, risk appetite, actual coverage, budget and route mandates. **Approves** the severity matrix, macro library and tone rules, complaint policy, health model, survey programme, route enablement and autonomy promotions. **Receives** the weekly exceptions digest, P0 escalations, complaints about CX or the Lead (directly), and DA protected escalations. **Cannot** waive safety, privacy or Finance controls, or approve a remedy on their own error.

## Relationship owner and contact policy owner

Named at setup (CX by default, ADR-024), with a named deputy. **Decides** contact conflicts across CX, GTM and Finance within a deadline; applies and releases holds during complaints and disputes (XFI-06); checks holds before any GTM handover. GTM owns marketing consent within the policy. **Cannot** decide essential-notice eligibility (qualified owner) or suppress a notice the qualified owner has authorised.

## Qualified owners

- **Essential-notice owner:** decides whether a safety, service or contractual notice may go despite holds or opt-outs; may issue scoped, expiring class rulings with a named deputy.
- **Incident owner and backup:** owns incident facts, severity, containment evidence and closure; IT, Engineering or Quality as applicable.
- **Communication owner:** approves every external incident message.
- **Privacy and Legal owners:** breach notification, rights, liability and terms.
- **Technical or safety owner:** executes or authorises any consequential remote action through protected controls (R3).

## Remedy register holders and contracting owner (ADR-018)

**Holders** grant remedies within the register's per-case, per-account and aggregate limits, never on their own case or error. **Finance** confirms exposure, reserves and executes credits and refunds, and confirms settlement. **The contracting owner** approves the register and decides every remedy above a limit, refunds outside terms and contractual relief, with Legal where terms or rights are involved.

## Complaint handler

A human independent of the cause; decides upheld, partly upheld or not upheld and sends final responses.

## Minimum human cover

At least one human who can answer customers in staffed hours, one named incident owner with a tested backup, and a remedy holder other than the person who handles the case. If any is missing, the affected route stays in SHADOW and the gap goes to the accountable CX owner.
