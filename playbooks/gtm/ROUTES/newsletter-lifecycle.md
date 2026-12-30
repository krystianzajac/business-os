# Newsletter, nurture and lifecycle

Accountable AI role: lifecycle (see AGENTS/lifecycle.md). Lead coordinates.

## Inputs
Journey stage, consent/eligibility, trigger, contact frequency, suppression, template, offer, and the sign-up promise: the content, frequency and data use shown when the person joined.

## Route graph
Brief and feasibility -> specialist work -> self-check -> risk/compliance where relevant -> independent DA and verification as required -> approval or standing authority -> executor preflight -> commit -> read-back -> monitor -> close/learn. Internal-only tasks do not require external release.

## Specific execution
Segment by permitted data; distinguish transactional from marketing; design useful content and trigger; QA rendering, opt-out, identity, links, event and timing; simulate trigger to prevent duplicates; send through controlled executor; monitor activation, unsubscribes, complaints and conversion; hold on suppression failure.

- **Sign-up promise.** Compare each marketing send with it. Hold a promotional send that goes beyond it until the person makes a fresh choice. If the promise is unknown, hold promotional sends only; service messages go on. The way out is one owner-approved message that says what the person will get, with an easy opt-out, and only where the law still allows marketing contact. Where the law requires consent, the owner takes legal advice before that message goes out. Until then the hold stays. No reply is not consent.
- **Content in exchange for an address.** The brief says why it is not simply open. Ask only for what the follow-up needs, say what will be sent, and keep the follow-up to that subject. Record which item the person came for. Safety information, prices and help are always open.
- **Merged fields.** Fill one only from a verified, current record. Otherwise use neutral wording. Before sending, test an empty, a wrong and a very long value.
- **Display.** Check with images off and on a phone: text alternatives, one clear action, and a footer with the sender, a working opt-out and the address the recipient's country requires ([UK](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guide-to-pecr/electronic-and-telephone-marketing/electronic-mail-marketing/), [US](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business); both read on 13 December 2026, so check for changes).
- **Split tests.** Change one element and send both versions at the same time. Choose on clicks or the primary outcome, never on opens. Send the winner on the same weekday and hour, or report the difference.
- **People who never respond.** Period: *owner decides*. Until it is set, only report the number. After it, pause marketing to anyone with no click, reply, order or visit, as far as tracking is permitted. Report list size only beside complaints and unsubscribes.

## Acceptance criteria
Verified delivery/event records and cohort readout; updated customer journey; promise, merged-field and display checks on record.

Use CORE_RULES.md, OPERATIONS/AUTHORITY.md and OPERATIONS/WORK_ENGINE.md for gates, SECURITY/ for eligibility/claims/access and FORMS/RECORDS.md for records. Document actual checks, scope, approval and evidence; block if any mandatory requirement fails. Follow-up tasks have owners and deadlines.
