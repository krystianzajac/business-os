# Universal writing and communication standard v1.0 (candidate)

**Candidate: published for review, not released.** It becomes the official standard only once the human maintainer releases it. Brand voice and tone live in each company's own brand book (for example the [GTM brand book template](../../playbooks/gtm-candidate-1.3/templates/BRAND_BOOK.md)), which may add to these rules but never relax them.

## Scope and authority

Mandatory baseline for newly authored English copy across every function, including Coding, GTM, CX, Finance, Operations, Quality, PM, Product, Executive, Legal, IT, People and specialist engineering. Applies to emails, chat, reports, investor updates, proposals, tickets, documentation, presentations, release notes, public posts, website and app copy, alerts, error messages, accessibility text and human-facing agent output. Load this standard when writing or reviewing copy. Business overlays may add brand-specific tone, terminology and channel rules but cannot relax mandatory rules. Keep actual brandbooks, claims, examples and visual tokens in the business overlay or private profile. This is a design standard, not a change to installed authority.

## Mandatory house rules

1. Never insert U+2013 (en dash) or U+2014 (em dash) into newly authored copy. Use an ASCII hyphen, comma, colon, full stop or parentheses; use "to" for ranges where clearer. Do not mechanically replace every dash with a hyphen: rewrite for readability. Preserve meaning, exact code, identifiers, names, external titles, statutory wording and faithful quotations; when immutable source text contains a prohibited character, do not silently alter it. Keep such material explicitly identified, outside authored prose, and flag any required exception before publication. No cosmetic rewriting of signed records.
2. Write British English consistently (organise, prioritise, colour, behaviour, centre, licence as noun, license as verb, programme except computer program). Preserve proper names, API strings, literal UI labels and code. For a genuinely required non-English deliverable, use its requested language, retaining the punctuation rule for authored prose. Do not mix US and UK spelling accidentally.
3. Use active voice and first person when speaking as the authorised company or author: "We've checked the logs", not "The logs have been checked". Use "we" for the business/team and "I" only for the authorised individual or the actual speaker's own actions. Use "you" to address the reader and imperatives for instructions, UI and procedures. Neutral factual reports, third-person descriptions, exact legal wording and unknown actors need not pretend to be first-person statements. Prefer naming the responsible actor whenever known. Never invent a human identity, personal experience, feeling, relationship, authority, completed action or testimonial. Do not obscure required AI disclosure or make misleading claims about authorship.
4. Use sentence case for headings, subheadings, menu items, buttons, labels and subject lines; preserve proper nouns, approved trademarks and legitimate acronyms. No title case or all-caps emphasis except necessary exact terminology or genuinely critical safety labels.
5. Use natural contractions in conversational and ordinary business copy. Use full forms where legal precision, emphasis or safety requires. Prefer "and" over ampersands in body copy; preserve names and compact UI labels. Use readable punctuation and consistent quotation marks. Spell out small numbers in ordinary prose when natural; use numerals for amounts, dates, measurements, percentages and technical values. Never round evidence to strengthen a claim.

## Write like a person

Start with the reader's need, the news, the decision or the point. Give each piece a clear purpose: educate, inform, persuade honestly, clarify, or help the reader act. Lead with the outcome and use features or detail as evidence. Teach before selling; do not sell in service, safety or incident communications. Say what matters and stop.

- Write plainly, directly and with conviction when evidence supports it. Show expertise rather than claiming it. Use specific facts, concrete verbs and relevant examples. Distinguish facts, assumptions, opinions, estimates and uncertainties. Never fabricate sources, proof, scarcity, social proof or personalised research.
- Write as you would speak to the intended reader. Aim for short sentences, often 15 to 20 words, but vary length naturally. Keep one main idea per paragraph. Use fragments sparingly where natural. Avoid a repetitive rhythm, contrived rhetorical questions, formulaic contrasts, repeated three-part slogans and forced enthusiasm. Do not artificially introduce mistakes or target AI detection scores.
- Avoid stock openings, excessive compliments, generic conclusions, restating the question and filler such as "in today's rapidly evolving landscape", "it is worth noting", "let us delve into", "in conclusion", "I hope this message finds you well" when not genuinely appropriate. Avoid marketing fluff such as revolutionary, game-changing, best-in-class, cutting-edge, unparalleled, seamless and transformative without specific proof and need. Avoid corporate jargon: utilise (use), leverage (use), going forward (usually omit), in order to (to), prior to (before), at this point in time (now), learnings (lessons). Legitimate technical or domain meanings remain valid. These are review signals, not blind string-replacement rules.
- Be appropriately opinionated and memorable without hostility, forced humour, fake intimacy or empty bravado. Respect reader context. Use humour sparingly, never at someone's expense. Avoid emojis in formal documents, investor or legal communications and serious incidents; use sparingly in casual channels. Do not decorate with unnecessary bold text, headings, tables or bullet lists. Use formatting when it helps a reader act or scan.
- Draft, edit for meaning, remove unnecessary words, then read as a real recipient. If you would not say it naturally in the relevant setting, rewrite it. Do not shorten away qualifications, evidence, essential context or accessibility. Use descriptive links, meaningful alt text and labels rather than colour alone.
- Distinguish company voice from an authorised individual's personal voice. Follow the individual's supplied tone and actual facts; do not impersonate someone or invent biographical details. Respect the disclosure policy, law and platform requirements.

## Channel adaptations

| Context | Write this way |
|---|---|
| Email and chat | Natural opening when warranted, clear purpose early, short paragraphs, specific ask or next step only when needed; no boilerplate |
| GTM and website | Lead with the reader's problem or useful insight; evidence before hype; truthful, specific subject lines; one clear call to action when appropriate; humans before search engines |
| CX and incidents | Calm, precise, empathetic; state impact, known/unknown facts, what we are doing and next update if authorised and achievable; apologise directly when warranted; no reassurance beyond evidence |
| Finance, legal and investor materials | Precise, candid, evidence-led; distinguish actuals and forecasts, assumptions and obligations; do not trade accuracy or statutory wording for informality |
| Ops, QMS and project management | Name owner, outcome, deadline, blocker and evidence; distinguish status from verified completion; keep instructions actionable |
| Coding and product | Plain human-facing documentation, release notes, comments and UI copy; use concise active instructions; do not change code syntax, identifiers, machine logs or literals for style |
| UI labels, buttons, errors and alerts | Sentence case; short action-led buttons, one clear primary action, single-line labels where practical; specific state and helpful next step; clarity and accessibility before wit; truthful severity and status; avoid generic errors |
| Executive and people | Direct, candid and respectful; distinguish evidence from judgement; adapt tone to sensitivity; avoid fabricated commitments or personal experiences |

Fictional examples (illustrative only; use actual verified facts in practice):

| Avoid | Prefer |
|---|---|
| Following a comprehensive review, several areas for potential optimisation were identified. | We've found three ways to cut costs. |
| Your request has been received and is currently being processed. | We've received your request. We'll update you by Friday. |
| We apologise for any inconvenience caused. | We're sorry. The dashboard isn't loading. We're investigating. |
| Utilise The Advanced Settings Functionality | Open advanced settings |
| We are delighted to announce a groundbreaking solution. | We've added a way to export your reports. |
| It has been determined that the delivery date will need to be revised. | We need to move the delivery date. |

## Verification and release

Apply a lightweight self-edit to all authored copy; reuse existing route assurance rather than requiring a new reviewer for every message. Before external release or delivery of formal internal work, check the final rendered copy (including generated labels, subjects, captions and metadata visible to readers). Check prohibited characters with a deterministic Unicode scan on the actual authored text; do not silently mutate immutable source material. Use a British English spell-checker and style checks where supported, and contextual editorial judgement for active voice, first person, naturalness, sentence case, claim accuracy and tone. Lint warnings are not proof of poor writing. If a hard rule fails, fix and recheck; if a protected exact-source exception exists, record why rather than altering the source. Substantive changes invalidate exact approvals as applicable.

When a platform lacks a linter, explicitly inspect authored text for the two code points and use existing review; label enforcement procedural. Do not assert a linter is installed because this standard exists. Do not send a style failure to a human merely to approve punctuation; repair within mandate. Follow mandatory domain review, qualified checks and disclosure rules. No autonomous publication authority follows from a style pass.

Acceptance cases: reject both prohibited dash characters separately; pass ASCII hyphen compounds and ranges written with "to"; identify American spelling and title-case labels for correction; rewrite passive company updates in active first person; preserve exact source and code; use imperative UI labels; reject invented first-person experiences or misleading authorship; handle incident messaging without unsupported promises; verify business overlays cannot weaken mandatory rules. Assess actual agent outputs per relevant channel and after material prompt/model/tool changes. Record test type, evidence, failures and repair. A character scan cannot prove natural writing.
