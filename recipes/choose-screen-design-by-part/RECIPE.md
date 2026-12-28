# Recipe: choose a screen design part by part, from real working versions (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `choose-screen-design-by-part`, v0.1.0-rc.1, candidate |
| Classification | write, sensitive, repeat |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The person who owns the screen chooses every part; the app's owner accepts the proposed set of styles and approves the merge of the chosen code |
| Capabilities | `workspace.write` for a branch and a preview of the app; `browser.preview` on this machine or a stated preview address |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1; the project's own design system, accessibility rules and test route, which win where they differ |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## In plain words

**What you do.** Open the link you were given. Try each version of the part you see, with a real task, on your phone and on your computer. Press "Pick this one". After the last part, copy the text and send it back. That is all.

**What you get.** A screen that works well, chosen by using it, not by judging pictures or setting fonts and spacings. For each part of the screen (a list, a filter, a question box) you try four to six working versions in the real app and pick one.

**What the agent needs.** The app running in a preview, invented data, and about ten minutes of your time for each part. The agent's own setup and commands are under "Setup for the agent", further down.

## Outcome

Each part of one agreed screen has one chosen version, built in the real app, that works with the keyboard, on a small screen and in every state. The unchosen versions and the switch are gone. The screen uses a small, written set of text styles, spacings and corner rules.

## When to use, and not

Use when a screen is new or is being redone, and the person who will use it is not a designer. Not for a text change, a colour change or a fix. Not where the business has an approved design system for that screen: use its parts. Not for a legal form, a payment page or a consent page, where the wording and the layout are set by rules. Not for a whole product at once: one screen, three to six parts.

## Steps

1. [agent, person decides] Split the screen into three to six parts with the person, in their words ("the list of orders", "the way to find one", "the box to ask a question"). The person agrees the list.
2. [agent] For each part write one line: what it must do, and what must not change (the data it shows, what it can do, who may use it, accessibility). Show the lines. A version that breaks one is never shown.
3. [agent] Build four to six versions of one part in the real app, in a branch, behind a version switch that exists only outside production (see "Authority and limits"). Versions must really differ in layout or in the way of using them, not in colour or font. Each version has a short name (a, b, c, d).
4. [agent] Test every version before it is shown: keyboard only, contrast, small screen, an empty list, loading, an error, and a very long text. A version that fails is repaired or dropped, and is not shown.
5. [agent] Show the person the preview, with the [picker page](scripts/picker.html) if you use it, or a list of addresses (`?v_list=b`). Say how to try it: do the real task, on the phone and on the computer, with invented data.
6. [person decides] The person tries each version with the real task, then does one of two things. Either picks one, and the agent goes to step 7. Or takes a piece of one and asks for a change in one short sentence ("like b, but the buttons of c"). Then the agent builds that as a new version next to the others, repeats step 4, and the person tries it and decides again: pick, or one more change. After two rounds of changes without a pick, stop and take it to the owner: the line in step 2 is probably wrong. The agent never picks for the person.
7. [agent] Only when the person has accepted one version, record the choice in one line with a screenshot: part, version, the person's note, the date. Then delete the other versions and the switch code for this part, the same day. Go to the next part (step 3).
8. [agent] After the last part, make one pass over the agreed screen only (not the rest of the app). Count its text styles, spacings and corner rules, and propose a small written set (for example four text sizes, five spacings, two corner rules). Add a check that compares the files of this screen with the set and fails on anything outside it.
9. [agent, person decides] Show the whole screen once, on phone and computer. The person agrees, or names one part to redo. The app's owner accepts the proposed style set, and approves the merge through the project's normal route.

## What the person decides, and what the agent decides

The person decides: the parts, which version is used, which piece is taken from which, and when a part is done. The agent decides: how a version is built, and the technical way it keeps the rules. The agent proposes the style set in step 8; the person may change it, and the app's owner accepts it. Nobody decides to skip step 4.

## Human touchpoints

Steps 1, 6 and 9. A person tries every version before choosing; a screenshot alone is not trying.

## Authority and limits

**Authority, here:** none from this recipe. It changes no data, sends nothing and publishes nothing. Last point to stop: step 9.

**The switch is not in production.** It is read only where the build is not a production build, and the code that reads it, with every version that is not the default, is left out of a production build. The production test, run on the built files:

1. Open the shipped build with and without the version parameter. Both show the same normal screen. That is the expected result, not a failure.
2. Search the built files for the version names, the parameter name and the switch's module or entry point. None may be found.
3. As a positive control, build for preview and run the same search. It must find them; otherwise the search proves nothing.

In the sample, a tiny build step in `tests/test_choose_screen_design_by_part.py` writes a production copy of `scripts/sample/app.html` without the switch and without versions b, c and d, and runs steps 2 and 3 on it (and checks that both copies parse). It shows what a build can remove; it does not show what your project's build removes, so run the test on your own build. Step 1 was done by hand for the sample in a browser (see the evidence level).

**No version changes data or sends anything.** A version only shows and filters data it is given. A version that writes, sends or calls a service is not a version of a screen part: it is a feature, and goes through the normal route.

**The preview:** invented data only, no customer data, no real names or numbers. Only the person and the team can open the preview.

## Chain

Reads from: the app's code and design rules, invented data. Writes to: a branch, a preview, the choice log, the style set. Hands to: the app's owner for the merge. Final reader: the people who use the screen.

## Private configuration

The parts, the version names, the preview address, the project's design rules and style set. Kept by the adopter.

## Setup for the agent: the picker page and the sample

[scripts/picker.html](scripts/picker.html) is one file with no dependency and no network, made for the person who chooses. The agent hands over a link. The page opens with the app in a frame and shows one part at a time: "Part 1 of 2: the list of orders", large buttons with the name of each version, Previous and Next (also the arrow keys), a folded note field, and one main button, "Pick this one", which goes on to the next part. Picked parts stay visible and can be changed. At the end it shows "Done" and the choices as text to copy. On a phone the app fills the screen and the choices sit in a bar at the bottom.

**Pick only what is on show.** Every load of the app gets its own number, added to the address as `picker_load`. The app must answer with a message `{"type": "shown", "shown": {"<part>": "<version>"}, "load": <that number>}` for the versions that are really on screen. "Pick this one" works only after the answer for the current load names the version selected now; an answer to an earlier load, or for another version, does not count. Until then the button says "Loading ..."; after about five seconds the page says "The app has not shown this version. Try again, or tell the agent.", the button says "Not shown yet" and stays off, and "Try again" appears. The person has no way round it. The sample does this only on this machine. Your own switch must do the same, in preview builds only, and the real app must confirm a part only when that part's own version is really on screen. The sample confirms the list only when it shows at least one order: not while loading, not for an empty list, not for an error, where the versions cannot be told apart. So the person can look at those states without picking in them.

**The link.** `picker.html#setup=` followed by the setup as JSON, URL-encoded: `{"app": address, "parts": [{"part": "list", "title": "The list of orders", "versions": [{"id": "a", "name": "Table"}, ...]}]}`. A version may also be just its id. Names and titles are short plain text, shown as text only. The page checks the link with the same rules as the typed fields in its closed "Setup (for the agent)" section; if anything is wrong, or the link has any other key, it shows a message and loads nothing. A link alone loads only an address on this machine (`localhost` or `127.0.0.1`). The part after `#` is never sent to a server.

**Whose app is on show.** A link cannot vouch for itself. For a remote preview, the agent sets the constant `const PREVIEW = "";` at the top of the picker's script to the project's one https origin (an origin only: scheme, host and port); the page then also accepts exactly that origin. The checked address is always shown next to the controls in plain words ("Showing: 127.0.0.1:8765"), also on a phone, so the person can see whose app it is. After the first load the page narrows its own frame policy to that origin.

**The frame is sandboxed with `allow-scripts` only.** The framed app runs as its own opaque origin, so it cannot read the picker, even when the sample is served from the same machine and port as the picker. Messages from the app are untrusted: the page accepts one only from its own frame (whose origin shows as `null`) and for the current load, and only confirms a version that is on its list. It has no network access of its own. A remote preview should have another origin than the picker. An app that needs more (cookies or storage, form posts, pop-ups) needs more sandbox permissions, and each one lets the app act with more of the picker's or the person's trust: weigh that up, and keep it for that project only.

A picker that is bigger than about 250 lines is not this helper: use the manual way (an address for each version, and a list). Without the picker, give the person the addresses by hand.

**Try it.** In the folder `scripts`, run `python3 -m http.server 8000 --bind 127.0.0.1`, then open `http://127.0.0.1:8000/picker.html` and press Load (the default setup is the sample). [scripts/sample/app.html](scripts/sample/app.html) is a tiny invented app with two parts (a list of orders, a way to find one) and four named versions each. Add `?state=empty`, `loading` or `error` to the app address to see those states. The sample reads and writes nothing.

## Inputs and provenance

Every version comes from the part's line in step 2 and the app's own design rules. The data is invented, and says so.

## Preflight

The preview shows the app as built from the branch. The production test passes. The data is invented.

## Timeout and stop

A part that has no pick after two rounds of changes is stopped and taken to the owner (step 6). A version that fails step 4 goes to nobody.

## Idempotency and reconciliation

Each version has its own name. Running step 3 again for the same part replaces its versions; it never adds a second switch. After step 7 search the code: no other version of that part and no switch for it remain.

## Fallback

If the preview or the picker does not work, give the person addresses by hand. If the person cannot try a version on a phone, say so in the record: that part is not checked on a phone.

## Approval before the effect, or standing mandate

The merge needs the app's owner's approval in the project's route. This recipe adds none.

## Acceptance evidence

The part lines (step 2), the test results of step 4 for the chosen version, the choice log with screenshots, the production test, with its positive control, the style set and its check, and the screenshot of the whole screen on phone and computer.

## Evidence level

SPECIFIED. Not tried with a real person or on a real project. Everything below is reported, unchecked: written and run by the author, with no independent checker, and it is not a claim that the recipe is tested in the sense of the recipe contract.

- Offline checks of the picker and the sample, run by the author on 2026-12-28 with Node 26 and Python 3: invented input, refusals included (`tests/test_choose_screen_design_by_part.py`).
- One browser run by the author on 2026-12-28 in one Chromium browser (headless Chrome 159), on invented data, at 390 x 844 and 1280 x 900, light and dark: versions switch and are confirmed; "Pick this one" stayed off for an app that confirms nothing, confirms late, confirms an earlier load or confirms the wrong version; a foreign address and a damaged link were refused; the frame worked with `allow-scripts` only; the sample's production copy showed the same normal screen with and without the parameter. This run is not repeated by the repository's tests.

What a person picks, and whether the method gives a better screen than another way, is not shown.
