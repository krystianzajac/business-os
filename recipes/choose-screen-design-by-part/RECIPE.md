# Recipe: choose a screen design part by part, from real working versions (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `choose-screen-design-by-part`, v0.1.0-rc.1, candidate |
| Classification | write, sensitive, repeat |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The person who owns the screen chooses every part; the app's owner approves the merge of the chosen code and the final set of styles |
| Capabilities | `workspace.write` for a branch and a preview of the app; `browser.preview` on this machine or a stated preview address |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1; the project's own design system, accessibility rules and test route, which win where they differ |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## In plain words

**What you get.** A screen that works well, chosen by using it, not by judging pictures or setting fonts and spacings. For each part of the screen (a list, a filter, a question box) you try four to six working versions in the real app and pick one.

**What you need.** The app running in a preview, invented data, a phone and a computer, and about ten minutes for each part.

**Try first.** One part of one screen. Open the sample (step "Try it") to see how it feels.

## Outcome

Each part of one screen has one chosen version, built in the real app, that works with the keyboard, on a small screen and in every state. The unchosen versions and the switch are gone. The screen uses a small, written set of text styles, spacings and corner rules.

## When to use, and not

Use when a screen is new or is being redone, and the person who will use it is not a designer. Not for a text change, a colour change or a fix. Not where the business has an approved design system for that screen: use its parts. Not for a legal form, a payment page or a consent page, where the wording and the layout are set by rules. Not for a whole product at once: one screen, three to six parts.

## Steps

1. [agent, person decides] Split the screen into three to six parts with the person, in their words ("the list of orders", "the way to find one", "the box to ask a question"). The person agrees the list.
2. [agent] For each part write one line: what it must do, and what must not change (the data it shows, what it can do, who may use it, accessibility). Show the lines. A version that breaks one is never shown.
3. [agent] Build four to six versions of one part in the real app, in a branch, behind a version switch that exists only outside production (see "Authority and limits"). Versions must really differ in layout or in the way of using them, not in colour or font. Each version has a short name (a, b, c, d).
4. [agent] Test every version before it is shown: keyboard only, contrast, small screen, an empty list, loading, an error, and a very long text. A version that fails is repaired or dropped, and is not shown.
5. [agent] Show the person the preview, with the [picker page](scripts/picker.html) if you use it, or a list of addresses (`?v_list=b`). Say how to try it: do the real task, on the phone and on the computer, with invented data.
6. [person decides] The person tries each version with the real task, then picks one, or takes a piece of one and asks for a change in one short sentence ("like b, but the buttons of c"). The agent builds that, as a new version, and repeats step 4. The person decides; the agent never picks for them.
7. [agent] Record the choice in one line with a screenshot: part, version, the person's note, the date. Delete the other versions and the switch code for this part the same day. Go to the next part (step 3).
8. [agent] After the last part, make one pass over the whole screen. Count the text styles, the spacings and the corner rules in use, and reduce them to a small written set (for example four text sizes, five spacings, two corner rules). Add a check that compares every page with that set and fails on anything outside it.
9. [agent, person decides] Show the whole screen once, on phone and computer. The person agrees, or names one part to redo. The app's owner approves the merge through the project's normal route.

## What the person decides, and what the agent decides

The person decides: the parts, which version is used, what a piece is taken from which, when it is done. The agent decides: how a version is built, the technical way it keeps the rules, and the final set of styles in step 8 (the person may change it). Nobody decides to skip step 4.

## Human touchpoints

Steps 1, 6 and 9. A person tries every version before choosing; a screenshot alone is not trying.

## Authority and limits

**Authority, here:** none from this recipe. It changes no data, sends nothing and publishes nothing. Last point to stop: step 9.

**The switch is not in production.** It is read only where the build is not a production build, and the code that reads it is left out of a production build. A test builds for production and fails if a version name or the switch parameter is in the output, and if the address with the parameter still shows the default. In the sample the switch is read only on this machine, tested in `tests/test_choose_screen_design_by_part.py`.

**No version changes data or sends anything.** A version only shows and filters data it is given. A version that writes, sends or calls a service is not a version of a screen part: it is a feature, and goes through the normal route.

**The preview:** invented data only, no customer data, no real names or numbers. Only the person and the team can open the preview.

## Chain

Reads from: the app's code and design rules, invented data. Writes to: a branch, a preview, the choice log, the style set. Hands to: the app's owner for the merge. Final reader: the people who use the screen.

## Private configuration

The parts, the version names, the preview address, the project's design rules and style set. Kept by the adopter.

## The picker page, and the sample

[scripts/picker.html](scripts/picker.html) is one file with no dependency and no network, made for the person who chooses. The agent hands over a link. The page opens with the app in a frame and shows one part at a time: "Part 1 of 2: the list of orders", large buttons with the name of each version, Previous and Next (also the arrow keys), a folded note field, and one main button, "Pick this one", which goes on to the next part. Picked parts stay visible and can be changed. At the end it shows "Done" and the choices as text to copy. On a phone the app fills the screen and the choices sit in a bar at the bottom.

**The link.** `picker.html#setup=` followed by the setup as JSON, URL-encoded: `{"app": address, "stated": optional https preview address, "parts": [{"part": "list", "title": "The list of orders", "versions": [{"id": "a", "name": "Table"}, ...]}]}`. A version may also be just its id. Names and titles are short plain text; they are shown as text only. The page checks the link with the same rules as the typed fields in its closed "Setup (for the agent)" section; if anything is wrong it shows a message and loads nothing. The part after `#` is never sent to a server.

**What it refuses.** It loads only an address on this machine, or the one https preview address you state (exact origin). After the first load it narrows its own frame policy to that origin. Messages from the framed app are untrusted: it accepts one only from its own frame and the app's address, and only confirms a version that is on its list. It has no network access of its own.

A picker that is bigger than about 250 lines is not this helper: use the manual way (an address for each version, and a list). Without the picker, give the person the addresses by hand.

**Try it.** In the folder `scripts`, run `python3 -m http.server 8000 --bind 127.0.0.1`, then open `http://127.0.0.1:8000/picker.html` and press Load (the default setup is the sample). [scripts/sample/app.html](scripts/sample/app.html) is a tiny invented app with two parts (a list of orders, a way to find one) and four named versions each. Add `?state=empty`, `loading` or `error` to the app address to see those states. The sample reads and writes nothing.

## Inputs and provenance

Every version comes from the part's line in step 2 and the app's own design rules. The data is invented, and says so.

## Preflight

The preview shows the app as built from the branch. The switch test passes. The data is invented.

## Timeout and stop

A part that has no chosen version after the person's second round is stopped and taken to the owner: the line in step 2 is probably wrong. A version that fails step 4 goes to nobody.

## Idempotency and reconciliation

Each version has its own name. Running step 3 again for the same part replaces its versions; it never adds a second switch. After step 7 search the code: no other version of that part and no switch for it remain.

## Fallback

If the preview or the picker does not work, give the person addresses by hand. If the person cannot try a version on a phone, say so in the record: that part is not checked on a phone.

## Approval before the effect, or standing mandate

The merge needs the app's owner's approval in the project's route. This recipe adds none.

## Acceptance evidence

The part lines (step 2), the test results of step 4 for the chosen version, the choice log with screenshots, the production test of the switch, the style set and its check, and the screenshot of the whole screen on phone and computer.

## Evidence level

SPECIFIED. Not tried with a real person or on a real project. The picker's and the sample's rules are tested offline in node, on invented input, including refusals. The picker and the sample were also opened and clicked through once in one Chromium browser, on invented data, at phone and computer width, in light and dark: versions switch and are confirmed, notes and choices are kept, a foreign address and a damaged link are refused. That check is not repeated by the tests of this repository. What a person picks, and whether the method gives a better screen than another way, is not shown.
