# Brand book

## Purpose

A brand book is the single reference for how the business looks, sounds and behaves wherever a customer meets it. It turns positioning into usable rules: what we stand for, how we write, which colours and type we use, and who can change any of it. A good brand book lets a new hire, an agency or an AI agent produce work that is recognisably yours without asking the founder every time. It is also the brand profile the GTM playbook requires in `SECURITY/CLAIMS_AND_BRAND.md`: voice, language, accessibility, design system, logos, colours, imagery, channel examples, prohibited claims and tone, and disclosure rules.

The words of anything another person will read follow the [copywriting recipe](../../../recipes/copywriting/RECIPE.md); this brand book wins where they differ.

## When to use (and when not)

Use it when:

- positioning and messaging are agreed and you need consistent execution across channels;
- more than one person or agent is producing customer-facing work;
- you are briefing a designer, agency or freelancer;
- a rebrand, new product line or new market is planned (reopen it, do not bolt on).

Do not use it when:

- positioning is not settled. Write the [positioning and messaging](POSITIONING_AND_MESSAGING.md) first; a brand book cannot fix an unclear offer;
- you have no real references yet. Do brand discovery first (see below). A brand book filled with an agent's first guess produces the generic "AI template" look: a gradient hero, a stock photo of smiling people at laptops, a rounded sans serif and words like "seamless" and "empower". That look tells customers nothing about you;
- you need a one-off campaign look. Use the [campaign brief](CAMPAIGN_BRIEF.md) and stay inside these rules.

## Inputs and evidence

| Input | Source | Why it matters |
|---|---|---|
| Positioning, value proposition, message house | Positioning and messaging template | Brand foundations must link to it, not restate a different story |
| ICP and personas | ICP and buyer persona templates | Voice and imagery are chosen for these people |
| Customer language | Interview transcripts, support tickets, reviews, sales call notes | Vocabulary should use the words customers use |
| Founder and team voice | Recorded conversations, emails the founder wrote, talks | The brand should sound like the business at its best, not like a template |
| Real references | Brands, signage, packaging, products the team admires and dislikes, with reasons | Discovery evidence; the antidote to generic aesthetics |
| Competitor look and sound | Competitor analysis, screenshots | Avoid accidental lookalikes and find room to differ |
| Existing assets | Logo files, product UI, past campaigns | Keep what works; record what is retired |
| Accessibility requirements | Target standard (for example WCAG 2.2 AA), customer needs | Colour, type size and imagery rules must pass |
| Claims register | Private claims register | The brand book links to it; it never holds approved claims itself |

Mark each foundation statement as **evidence** (with source) or **assumption**. Brand choices are partly judgement, but the reasons should be traceable.

### Brand discovery before design

Before any colour or font is chosen, collect at least: 10 references the team likes and 5 it dislikes, each with one sentence on why; 10 verbatim customer quotes about the problem and about the business; three samples of the founder explaining the business in their own words; and screenshots of the main alternatives. Run a short workshop or async review to agree three to five personality traits from this material. Only then sketch visual directions, and test at least two against the references and with a few real customers.

## Template

### 1. Brand foundations

| Field | Guidance |
|---|---|
| Purpose | Why the business exists beyond profit, in one sentence a customer would understand |
| Promise | What a customer can rely on every time. Must be deliverable today; check with CX and Product |
| Personality | Three to five traits, each with "this, not that" (for example "direct, not blunt") |
| Positioning link | One line from the positioning statement and a link to the source document and version |
| Audience | ICP segment and primary personas the brand is designed for |
| Proof points | References to claims register entry IDs only; no free-text claims here |

### 2. Verbal identity

**Voice.** Describe the constant voice in three to five principles, each with a do and don't example sentence.

**Tone by context.** Voice stays the same; tone shifts.

| Context | Tone | Example line | Notes |
|---|---|---|---|
| Website and ads | | | |
| Product UI and errors | | | |
| Onboarding and lifecycle email | | | |
| Support and complaints | | | Owned by CX; never playful when something has gone wrong |
| Sales materials | | | |
| Incident or outage notice | | | Facts, impact, next update; follow CX incident route |

**Vocabulary.** Words we use, words we avoid, and product and feature names with correct spelling.

**Style rules.** Spelling standard (for example British English), capitalisation (sentence case for headings and buttons), numbers, dates and times, currency, punctuation (state any banned characters), contractions, inclusive language, plain English reading level, how to write the company name, and how to describe AI use where disclosure is required.

### 3. Visual identity

| Element | What to specify |
|---|---|
| Logo | Versions (full, mark, mono), clear space, minimum size, approved backgrounds, misuse examples, file locations |
| Colour palette | Name, hex, RGB, role (primary, text, background, accent, status), permitted text pairings with measured contrast ratios |
| Typography | Typefaces and licences, weights, sizes per level, line height, fallbacks for email and system UI |
| Imagery | Photography and illustration style, subjects, what to avoid, rights and consent rules, synthetic image rules |
| Iconography | Set or style, stroke, size grid, meaning consistency |
| Layout | Grid, spacing scale, density, use of white space, mobile first rules |
| Motion and sound | Only if used; keep restrained and accessible (respect reduced motion) |

Accessibility: every text and background pairing used in practice must be listed with its contrast ratio. Normal text needs at least 4.5:1 and large text at least 3:1 under WCAG AA. Never rely on colour alone to convey meaning.

### 4. Applications

For each channel give the rules, one approved example and the owner: website, product UI, email (marketing and service), social, sales materials (deck, proposal, one-pager), events and print, vehicle or uniform if relevant. Product UI rules should point to the design system as the source of truth, not duplicate it.

### 5. Dos and don'ts

A short visual and verbal list of the most common errors, ideally with real before and after examples.

### 6. Governance

| Field | Guidance |
|---|---|
| Owner | Named human accountable for the brand (often founder or marketing lead) |
| Approvals | Who approves new templates, new creative and any public claim (per playbook tiers) |
| Change process | How to propose a change, who reviews, version numbering, change log |
| Asset storage | Single source location for logos, fonts, templates and the brand book itself; access rules |
| Review cadence | At least annually, and when positioning, audience or offer changes |
| Exceptions | How to request one, who can grant it, how it is recorded |

## How an agent runs it

1. **Load sources.** Read the approved positioning, ICP and personas, competitor analysis and the claims register. Collect existing assets from the approved asset store. Note the version of each.
2. **If prerequisites are missing.** If any of these is missing (the approved positioning, ICP, personas, competitor analysis or discovery references), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist, with the action, an owner and what it unblocks. Discovery references and founder voice samples are requested, never invented; until they arrive, voice and visual direction stay labelled options. If no claims register or named claims approver exists yet, draft a starter claims register in the output with every claim PROPOSED, label any copy that uses those claims "draft: claims not yet approved", and list naming the claims approver as the first open decision; nothing built on them is used externally until the claims are approved (see POSITIONING_AND_MESSAGING.md). An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Run discovery, do not skip it.** Request from humans: liked and disliked references with reasons, founder voice samples, permission to use interview and support transcripts. Mine transcripts and tickets for verbatim customer language. If no references are supplied, stop at a discovery summary; do not invent a visual direction.
4. **Draft foundations and verbal identity.** Propose personality traits and voice principles that trace back to the evidence, each marked evidence or assumption.
5. **Draft visual direction options.** Prepare at least two directions grounded in the references. Measure contrast for every proposed text pairing and record the ratios. Check font licences.
6. **What the agent may do alone (T0).** Research, transcript analysis, drafting, contrast checks, competitor screenshots for internal comparison, and non-sensitive internal record updates with no downstream effect. An update that touches sensitive data, or that can trigger a message or any other external action, takes the highest applicable tier instead (sensitive processing is T3; see [AUTHORITY.md](../OPERATIONS/AUTHORITY.md)).
7. **What the agent may not do.** Publish or apply the brand to any live surface, commission or buy fonts, stock or design work, add claims or testimonials, generate images of real customers, staff or product UI that does not exist, or approve its own work. Applying new creative to live channels is T2 and needs exact approval; a rebrand, new audience or anything touching pricing or regulated claims is T3.
8. **Review and approval.** Brand owner approves foundations and the visual system. CX lead reviews support and complaint tone. Product lead reviews UI rules. Any proof point goes through the claims register with its named approver.
9. **Store and version.** Save the approved brand book and assets in the private brand store named in the business profile, with version, date, approver and change log. Link it from the brand profile used by GTM agents. Never place it with real customer data in a portable or public package.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Foundations link to a named positioning document and version, or to the labelled assumptions used in its place.
- [ ] Every personality trait has a "this, not that" pair and an example sentence.
- [ ] Tone is specified for support, complaints and incidents.
- [ ] Spelling, capitalisation, dates, numbers and banned characters are stated.
- [ ] Every colour has a role; every text pairing in use is listed with a measured contrast ratio meeting AA.
- [ ] Image rules cover rights, consent and synthetic media labelling.
- [ ] No claim appears in the brand book except as a claims register ID.
- [ ] Governance names a human owner, approvers, change process and asset location.
- [ ] Nothing in it would look at home on any other company's site (test: swap the name; if it still fits, it fails).
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] At least 10 verbatim customer phrases informed the vocabulary, with sources recorded.
- [ ] Discovery references (liked and disliked, with reasons) are attached.
- [ ] CX has reviewed the tone for support, complaints and incidents.
- [ ] Font licences are confirmed to cover web, app and email use.
- [ ] Each application has an owner and an approved example.

## Worked example

*Fictional. Fernhill and all details below are invented for illustration.*

### Foundations

| Field | Fernhill |
|---|---|
| Purpose | Help small trades firms run a tidy business so the owner can finish work at a sensible hour. *Evidence: 15 of 22 interviews (I-01 to I-22) mention evening paperwork unprompted.* |
| Promise | You will always know where every job and engineer is, and nothing booked will be lost. *Checked with CX and Product: true for the current product.* |
| Personality | Straight-talking, not blunt. Practical, not basic. Warm, not chummy. Steady, not dull. |
| Positioning link | "Job management for small trades firms that gets the office, the engineers and the invoices onto one schedule within days." Positioning and messaging, current approved version. |
| Audience | Best fit: UK heating and plumbing firms, 4 to 15 staff, with office help (ICP v1.2). Personas: owner-operator, office manager, engineer. |
| Proof points | Claims register FH-C-001 (price), FH-C-002 (first job within two days), FH-C-003 (works offline), FH-C-010 (monthly plan). Approved wording and qualifiers live there. |

### Verbal identity

**Voice principles.**

1. Say it like a good office manager would. Do: "Your 9am in Leeds has moved to 11." Don't: "A scheduling change has been detected."
2. Trade words, not tech words. Do: "job", "engineer", "van", "callout". Don't: "resource", "asset", "workflow orchestration".
3. Short and specific. Do: "Invoice sent to Mrs Patel." Don't: "Your action was completed successfully."
4. Respect the craft. Our customers are skilled; we never talk down or joke about tradespeople.

**Tone by context.**

| Context | Tone | Example line |
|---|---|---|
| Website and ads | Confident, plain | "Get the diary off the dashboard." |
| Product UI and errors | Calm, exact, tells you what to do | "That slot clashes with Sam's boiler service. Pick another time or swap engineers." |
| Onboarding email | Encouraging, one step per email | "Add your first three jobs, then send one to an engineer's phone." |
| Support and complaints | Serious, accountable, no jokes | "You're right, that reminder went out twice. Here's what happened and what we've changed." |
| Sales materials | Practical, evidence led | Uses approved claims register entries only |
| Incident notice | Facts first | "Job sync is delayed for some customers since 07:40. Jobs are safe. Next update by 09:00." |

**Vocabulary.** Use: job, callout, engineer, van, diary, quote, invoice, your customer. Avoid: solution, seamless, leverage, empower, revolutionise, synergy, game-changer, "users" in customer-facing copy (say "your team"). Product name: Fernhill (the app is "the Fernhill app"). Never "FernHill" or "Fern Hill".

**Style rules.** British English. Sentence case for headings, buttons and menus. Dates "3 March 2027"; times "9am", "2:30pm". Prices "£39 per user per month, plus VAT" with the VAT qualifier in the same sentence. Numerals for all numbers in UI. Contractions welcome. No en or em dashes; use commas, colons or a new sentence. Exclamation marks: at most one per email, never in support or errors. Where an AI assistant drafts replies in the product or in support, say so in the message footer.

### Visual identity

**Discovery summary.** Liked: enamel van signwriting, hardware shop shelf labels, Ordnance Survey maps, workwear catalogues. Disliked: glossy SaaS gradients, cartoon tradesmen, neon "tech" palettes. Direction chosen: "well-kept van": solid colour blocks, strong labels, nothing decorative.

**Logo.** Wordmark "fernhill" in lower case with a simple three-leaf mark. Clear space equal to the height of the "f". Minimum width 96px on screen, 25mm in print. Only on Chalk, White or Fern. Never stretched, outlined, placed on photos without a solid panel, or recoloured outside the palette.

**Colour palette.**

| Name | Hex | Role | Approved text pairing and contrast |
|---|---|---|---|
| Fern | #1E5B3A | Primary, buttons, logo | White on Fern 8.0:1; Fern on Chalk 7.4:1 |
| Ink | #1C2430 | Body text | Ink on Chalk 14.3:1; Ink on White 15.6:1 |
| Chalk | #F7F5F0 | Main background | (background) |
| Hi-vis | #F2A900 | Accent, highlights, badges | Ink on Hi-vis 7.8:1. Never White on Hi-vis (2.0:1, fails) |
| Moss | #DCE8DF | Secondary panels | Ink on Moss 12.4:1; Fern on Moss 6.4:1 |
| Slate | #5B6470 | Secondary text | Slate on Chalk 5.5:1 |
| Brick | #B3261E | Errors, destructive actions only | White on Brick 6.5:1 |

Status is never shown by colour alone: errors also carry an icon and words.

**Typography.** Headings: a sturdy grotesque with a licence covering web, app and email (licence file in the asset store). Body: the same family at 16px minimum on web, 15px in app. Email falls back to Arial. Line height 1.5 for body.

**Imagery.** Real customers in real vans, kitchens and plant rooms, with signed release forms on file. Natural light, hands at work, mess allowed. No stock models in hard hats, no synthetic photos of customers or staff, no invented product screens: UI images are real screenshots from the current release with dummy data. Illustrations, if used, are flat and labelled like a map.

**Iconography.** Single 2px stroke set on a 24px grid. One meaning per icon across product and marketing.

**Layout.** 8px spacing scale, 12 column web grid, mobile first because owners read on phones in the van. One primary action per screen or email.

### Applications

| Channel | Rule | Owner |
|---|---|---|
| Website | Chalk background, Fern buttons, real screenshots, price and VAT shown together | Head of growth |
| Product UI | Design system is source of truth; copy follows voice principles | Product lead |
| Email | One action per email; service emails carry no promotional content | Head of growth (marketing), CX lead (service) |
| Social | Customer stories with consent; no memes at customers' expense | Head of growth |
| Sales materials | Deck template v3; proof only from approved claims register entries | Inside sales lead |

### Dos and don'ts

Do show a real engineer's day on a real phone. Do lead with the job, not the feature. Don't use gradients, glow effects or 3D blobs. Don't write "seamless". Don't use Hi-vis for text backgrounds with white type. Don't show a customer logo without written permission.

### Governance

Owner: founder. Approvals: head of growth approves routine applications within this book; new creative for live channels needs exact approval (T2); changes to foundations, palette or logo need founder sign-off; claims go through the claims register approver. Change process: proposal in the brand channel, reviewed monthly, version and change log in the book. Asset storage: the private brand folder named in the business profile; agents read from it and never from downloaded copies. Next review: October 2027 or on any positioning change.

## Common mistakes

- **Designing before discovery.** Picking colours and a font first, then writing foundations to fit. The result is generic and untestable.
- **Aspirational promises.** A promise the product or support team cannot keep today becomes a complaint generator.
- **Personality as adjectives only.** "Friendly, innovative, trusted" with no examples gives writers nothing to work with.
- **Ignoring support and incident tone.** The brand is tested most when something goes wrong.
- **Contrast by eye.** Pairings that look fine on a designer's monitor fail outdoors on a phone. Measure them.
- **Claims living in the brand book.** Proof points drift out of date there. Reference claims register IDs only.
- **Synthetic people and invented UI.** These mislead customers and breach the playbook's asset rules.
- **No owner or change log.** Without governance, every team forks its own version within months.
