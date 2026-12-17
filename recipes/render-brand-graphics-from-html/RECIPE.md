# Recipe: make sharp, word-exact graphics from HTML and check them as rendered (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `render-brand-graphics-from-html`, v0.1.0-rc.1, candidate |
| Classification | write, external, repeat, sources |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The design or brand owner approves adoption and any new claim or brand change |
| Capabilities | `workspace.write` for the render folder |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Share images, banners, diagrams, report figures and carousel pages made from real text, sharp on dense screens, and checked in the form people will see.

## When to use, and not

Any headless browser will do. Use where every word must be exact. Not for photographs. Where a generated picture or video must show readable text, leave that surface blank, make the text here and place it on top.

## Steps

1. [agent] Write the brief: the one thing it should say, the source of every word, the sizes, and the brand rules.
2. [agent] Build it in HTML with fonts and logos from local files and positions from one set of coordinates, so that labels and lines cannot drift apart.
3. [agent] Render at twice the display size or more, after the fonts have loaded. Use a vector file where the destination takes one.
4. [agent] Measure the page: nothing overflows, line counts are as expected, text is inside the safe area, the logo is not under its minimum size. A failure goes back to step 2.
5. [agent] For a smaller file, scale down once. Never scale up. Remove metadata.
6. [agent] For several pages, print to PDF at the exact page size and look at every page.
7. [agent] Look at thumbnail size, phone size and full size. Compare every word with its source. Check colours against the whole approved palette, secondary and data colours included, before calling one wrong.
8. [agent, person decides] A reviewer inspects the rendered files ([drafter-reviewer-owner-loop](../drafter-reviewer-owner-loop/RECIPE.md)). The owner approves a new claim or a changed brand element.

## Human touchpoints

The owner approves at step 8 where it applies.

## Authority and limits

**Authority, here:** none from this recipe. It changes no brand rule and publishes nothing. Last point to stop: step 8.

## Chain

Reads from: the brief, fonts and brand files. Writes to: the render folder. Hands to: the reviewer. Final reader: the audience.

## Private configuration

Fonts, colours, logos, sizes and the safe area. Kept by the adopter.

## Inputs and provenance

Every word has a named source. Fonts and logos come from the brand folder with the right to use them.

## Preflight

Fonts load with the network off. The output folder is not one the host clears.

## Timeout and stop

A file that fails step 4 goes to nobody.

## Idempotency and reconciliation

Each version has its own file name. Compare the uploaded file's hash with the reviewed one.

## Fallback

If the render fails, hold. A screenshot from another tool goes through steps 4 to 8 like any other file.

## Approval before the effect, or standing mandate

Publishing needs its own approval in the route that publishes.

## Acceptance evidence

The measurement report, the files at their stated sizes, the review of the rendered files, and matching hashes.

## Evidence level

SPECIFIED. Not yet tested in use. Sharpness is a judgement by eye. What would show it works: the acceptance check above on each kind of graphic, and a named reviewer's judgement of sharpness.
