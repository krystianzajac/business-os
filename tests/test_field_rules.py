"""Rules added to the GTM and Finance playbooks and the shared recipes: each sentence is in its page,
and the two new draft recipes are complete, registered and indexed. Removing a rule makes a test fail.

Run: python3 -I -m unittest discover -s tests -p test_field_rules.py -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEW = ("update-local-overlay", "screen-and-enrich-contact-list")


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def recipe(name: str) -> str:
    return read("recipes/%s/RECIPE.md" % name)


def step(name: str, number: int) -> str:
    return re.search(r"^%d\. (.*?)(?=^\d+\. |^\*\*|^## )" % number, recipe(name), re.M | re.S).group(1)


# Each condition is checked as one whole sentence, so removing it or reversing it fails the test.
CONDITIONS = (
    ("playbooks/gtm/BOOTSTRAP/FIRST_HOUR.md", "with one named decision owner for each tool or service: when people's instructions about it conflict, that owner decides"),
    ("playbooks/gtm/OPERATIONS/WORK_ENGINE.md", "An ideas list, a content library or a backlog is not a commission. Nothing in it is READY, and nothing is drafted from it, until the owner asks for that item or an approved plan or standing mandate names it: the deliverable, or the recurring trigger and what it produces. An idea that only fits a goal or theme stays an owner decision (core rule 24)."),
    ("playbooks/gtm/OPERATIONS/REVIEW_AND_APPROVALS.md", "When a review removes a claim from a piece, sweep the unpublished source article and every companion (graphics, video end cards) the same day. Check every link description, framework boundary and rule trigger against the live primary page, not an earlier summary."),
    ("playbooks/gtm/ROUTES/market-research.md", "When a source supports a claim to a particular buyer, a source about another buyer is not used for that claim; evidence about other segments stays available for comparisons, labelled with its segment."),
    ("playbooks/gtm/FORMS/PRICING_AND_PACKAGING.md", "Record the shape each takes (per job, subscription, one-off or service) and mark the shape you choose a hypothesis until buyers confirm it."),
    ("playbooks/finance/ROUTES.md", "The authorised queue owner first confirms the hold or cancellation of each queued item; only then rewrite superseded wording and move later-round targets out of the current batch. The revised text and recipients need fresh approval before release."),
    ("playbooks/finance/ROUTES.md", "Open with the tier the record shows, not the tone the owner last asked for: a live thread is answered in the thread; a stale thread starts afresh and says when you last spoke; a person who never spoke to the owner gets a plain introduction, a subject that names the company and the round, and no pretended familiarity. \"Write warmly\" applies to verified relationships unless the owner says otherwise."),
    ("playbooks/finance/ROUTES.md", "Before a draft names a past role, project, introduction or right, read it in a primary record; if you cannot, leave it out."),
    ("playbooks/finance/ROUTES.md", "do-not-contact entries are removed first, and the owner sees the funnel before any bulk write."),
    ("recipes/choose-follow-up-route/RECIPE.md", "The authorised queue owner first confirms the hold or cancellation of each queued item; only then rewrite superseded wording and move later-round targets out of the current batch. The revised text and recipients need fresh approval before release."),
    ("recipes/choose-follow-up-route/RECIPE.md", "a message already scheduled with a provider is held or cancelled by its queue owner before its replacement is written, and the replacement is not released until it is approved again."),
    ("recipes/verify-contact-and-pipeline-history/RECIPE.md", "Before a draft names a party's past role, project, introduction or right, read it in a primary record; if you cannot, leave it out."),
    ("recipes/register-recurring-responsibility/RECIPE.md", "(where a specialist role owns that kind of work, it owns the responsibility, not the lead)"),
    ("recipes/cold-email-send-watch-and-resume/RECIPE.md", "Plan each day's capacity from the number of sends the tool really made in each window, not from the configured gap."),
    ("recipes/cold-email-send-watch-and-resume/RECIPE.md", "Read the status of every campaign too, and log it: a campaign the tool paused goes to step 12."),
    ("recipes/cold-email-send-watch-and-resume/RECIPE.md", "Record, beside our limit, what the tool counts towards its own automatic pause."),
    ("recipes/cold-email-send-watch-and-resume/RECIPE.md", "A person decides every restart, also when the tool paused by itself."),
    ("recipes/cold-email-send-watch-and-resume/RECIPE.md", "The same day, match existing CRM records first, check each operation (the contact, the deal at the first stage, dated from the reply) against its own permission and remaining allowance, do what is allowed, and send the rest to a named person."),
    ("recipes/cold-email-send-watch-and-resume/RECIPE.md", "When the owner stops the programme, first confirm that queued sends and resumes have stopped."),
    ("recipes/cold-email-send-watch-and-resume/RECIPE.md", "Close only with a receipt from whoever keeps reading those mailboxes and handling replies and opt-outs: an opt-out has no end date, and step 10 still applies."),
    ("recipes/update-local-overlay/RECIPE.md", "A reviewer who did not write the new overlay, given both pinned bases, compares the effective rules before and after (approvals, conditions, limits), including rules the overlay only inherited from the old base. Where the new base is weaker, the old, stronger rule is written into the draft as a local variance and stays in force until the owner explicitly authorises a change; a proposal to relax it goes on the owner's open list and changes nothing by itself, open or closed."),
    ("recipes/update-local-overlay/RECIPE.md", "the reviewer confirms that the final text still requires every old approval, condition and limit, unless the owner has explicitly authorised that change under the existing rules."),
    ("recipes/update-local-overlay/RECIPE.md", "keep read-only copies of both bases and of the overlay as it is now."),
    ("recipes/update-local-overlay/RECIPE.md", "A safeguard, an approval, a consent or suppression rule, or a limit is never removed because it looks long, old or repeated; if the base is weaker, it stays as a local variance."),
    ("recipes/screen-and-enrich-contact-list/RECIPE.md", "Remove every do-not-contact, opt-out and suppression entry before enriching or staging, warm contacts included, and log how many were removed. A row whose identity cannot be established is held, not enriched."),
    ("recipes/screen-and-enrich-contact-list/RECIPE.md", "A blank title, firm or thesis is never a reason to drop a warm contact."),
    ("recipes/screen-and-enrich-contact-list/RECIPE.md", "A person-level merge needs two signals that identify the same person; a shared domain or team does not count, because colleagues share both."),
    ("recipes/screen-and-enrich-contact-list/RECIPE.md", "Just before each merge, recheck current suppression for every newly linked identity (an alias found in enrichment, the destination CRM record, a fresh opt-out). If either side is suppressed, the surviving record is suppressed."),
    ("recipes/screen-and-enrich-contact-list/RECIPE.md", "Recheck current suppression, then stage the approved records with a tag, where the mandate allows it. Send nothing."),
    ("recipes/screen-and-enrich-contact-list/RECIPE.md", "Before any bulk CRM write, show the funnel: every distinct record, by outcome and exact reason."),
    # The next rows check wording only, not behaviour: they show a rule is in its page, not that an agent keeps it.
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'A person approves each ask and sends it. An agent never sends it.'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'and asks one thing: would they ask a friend or colleague whether that person would like to hear from us?'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'Nobody is encouraged to forward anything promotional.'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'Only their own yes, recorded with how and when, lets anyone contact them; then the contact rules and the `outbound` route apply as for any first contact.'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'It says plainly that no is fine, offers nothing in return and contains no wording for the customer to pass on.'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'The log is never a send list.'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'Log the business, not a person.'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'A sole trader who trades under their own name is left out by default;'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'If none did, the owner decides whether to change the triggers or stop the log (*owner decides*).'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'Signing up to attend is not agreement to marketing: offer that as a separate choice, unticked, and follow [DATA_AND_CHANNELS.md](../SECURITY/DATA_AND_CHANNELS.md).'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', 'Share a replay only if the owner has approved that recording for a named audience and use, checked against the notice people were given. If the notice does not cover that audience or use, first remove anything that identifies an attendee (voice, face, name, question); if that cannot be done, it is not shared. The owner approves the version that is shared.'),
    ('playbooks/gtm/OPERATIONS/SALES_METHODS.md', "only as far as each person's sign-up choice allows."),
    ('playbooks/gtm/ROUTES/website-search.md', 'The web-search role prepares it and a person approves going live.'),
    ('playbooks/gtm/ROUTES/website-search.md', 'On staging, with test recipients only, make a test booking'),
    ('playbooks/gtm/ROUTES/website-search.md', 'A promised reminder must arrive, and where none is promised none may be sent'),
    ('playbooks/gtm/ROUTES/website-search.md', 'Never report the page as working without this read-back (core rule 13).'),
    ('playbooks/gtm/ROUTES/website-search.md', 'One wrong time, link or notice keeps the page off.'),
    ('playbooks/gtm/OPERATIONS/MARKETING_METHODS.md', "Before every marketing email, check that person's current choice and suppression through the `newsletter-lifecycle` route, and compare the email with the recorded promise."),
    ('playbooks/gtm/OPERATIONS/MARKETING_METHODS.md', "and each person's own marketing choice against that version."),
    ('playbooks/gtm/OPERATIONS/MARKETING_METHODS.md', 'One outside it needs their own further agreement.'),
    ('playbooks/gtm/OPERATIONS/MARKETING_METHODS.md', 'A person approves publishing the form and the page.'),
    ('playbooks/gtm/OPERATIONS/MARKETING_METHODS.md', 'At the stop date the owner decides to keep, change or stop (*owner decides*).'),
    ('playbooks/gtm/OPERATIONS/MARKETING_METHODS.md', "Read only public review pages, without logging in, without a false account and within the site's terms;"),
    ('playbooks/gtm/OPERATIONS/MARKETING_METHODS.md', 'Keep a quotation only where it cannot identify the reviewer (a distinctive phrase can), and check it for rights and permission ([CLAIMS_AND_BRAND.md](../SECURITY/CLAIMS_AND_BRAND.md)) before any use outside.'),
    ('playbooks/gtm/OPERATIONS/MARKETING_METHODS.md', 'A person decides what is used.'),
)


class Present(unittest.TestCase):
    def test_every_condition_is_there_as_one_whole_sentence(self):
        for path, sentence in CONDITIONS:
            self.assertIn(sentence, read(path), "%s: %s" % (path, sentence[:70]))

    def test_the_review_page_still_keeps_its_first_five_rules(self):
        text = read("playbooks/gtm/OPERATIONS/REVIEW_AND_APPROVALS.md")
        for number, words in ((1, "Claims, word for word."), (2, "One gate per request."), (3, "Look at what the audience will see."),
                              (4, "Checks first, then the challenge, then the approver."), (5, "`PASS_WITH_CONDITIONS` counts as a fail.")):
            self.assertIn("%d. **%s" % (number, words), text)
        self.assertIn("6. **Sweep the parent, and check the live page.**", text)

    def test_finance_links_the_screening_recipe(self):
        self.assertIn("recipes/screen-and-enrich-contact-list/RECIPE.md", read("playbooks/finance/ROUTES.md"))


class ColdEmail(unittest.TestCase):
    n = "cold-email-send-watch-and-resume"

    def test_the_sentences_sit_in_the_right_steps(self):
        self.assertIn("Plan each day's capacity", step(self.n, 4))
        self.assertIn("Read the status of every campaign", step(self.n, 7))
        self.assertIn("own automatic pause", step(self.n, 11))
        self.assertIn("A person decides every restart", step(self.n, 12))
        self.assertIn("match existing CRM records first", step(self.n, 13))
        closing = step(self.n, 18)
        self.assertIn("first confirm that queued sends and resumes have stopped", closing)
        self.assertTrue(closing.startswith("[agent, person decides]"))

    def test_the_safeguards_they_sit_beside_are_unchanged(self):
        self.assertIn("They start again only if a person says so", step(self.n, 13))
        self.assertIn("never switch to a personal mailbox", recipe(self.n))

    def test_acceptance_evidence_checks_them(self):
        evidence = recipe(self.n).split("## Acceptance evidence")[1].split("\n## ")[0]
        for words in ("every day's log shows each campaign's status", "or a named person holding what the agent could not do, the same day",
                      "an opt-out that arrives the morning after closing is suppressed the same day"):
            self.assertIn(words, evidence)


class NewRecipes(unittest.TestCase):
    def test_complete_registered_and_indexed(self):
        packages = {p["id"]: p for p in json.loads(read("packages.json"))["packages"]}
        index = read("recipes/README.md")
        for name in NEW:
            text = recipe(name)
            for head in ("Outcome", "When to use, and not", "Steps", "Human touchpoints", "Authority and limits", "Chain",
                         "Private configuration", "Acceptance evidence", "Evidence level"):
                self.assertIn("\n## %s\n" % head, text, (name, head))
            self.assertIn("| Status | draft-only |", text)
            self.assertIn("**Authority, here:** none from this recipe.", text)
            self.assertIn("\nSPECIFIED. Not yet tested in use.", text)
            body = text.split("## Steps")[1].split("\n## ")[0]
            tags = re.findall(r"^(\d+)\. \[(agent|agent, person decides|person)\] ", body, re.M)
            self.assertEqual([int(n) for n, _ in tags], list(range(1, len(re.findall(r"^\d+\. ", body, re.M)) + 1)), name)
            version = re.search(r"`%s`, v([\d.]+-rc\.\d+), candidate" % name, text).group(1)
            self.assertEqual(packages[name]["version"], version)
            self.assertEqual(packages[name]["status"], "candidate")
            self.assertEqual(index.count("(%s/RECIPE.md)" % name), 1)
            for link in re.findall(r"\]\(([^)#]+)\)", text):
                self.assertTrue((ROOT / "recipes" / name / link).resolve().exists(), (name, link))
            self.assertTrue((ROOT / "recipes" / name / "NOTICE.md").exists())

    def test_steps_carry_who_acts(self):
        self.assertTrue(step("update-local-overlay", 6).startswith("[agent, person decides]"))
        self.assertTrue(step("screen-and-enrich-contact-list", 5).startswith("[agent, person decides]"))
        self.assertTrue(step("screen-and-enrich-contact-list", 7).startswith("[agent, person decides]"))

    def test_acceptance_examples_cover_the_review_cases(self):
        o = recipe("update-local-overlay").split("## Acceptance evidence")[1]
        self.assertIn("an invented old base that needs two approvers and a new base that needs one, with an overlay that only inherited the rule, is found, and the draft still requires two approvers until the owner explicitly authorises a change;", o)
        s = recipe("screen-and-enrich-contact-list").split("## Acceptance evidence")[1]
        for words in ("two colleagues who share a domain and team are not merged as one person", "a row whose identity is unknown is held",
                      "an opt-out that arrives after step 3, stops the merge or the staging", "a merge with a suppressed record leaves the survivor suppressed"):
            self.assertIn(words, s)
        self.assertIn("a message already scheduled with a provider is held or cancelled", recipe("choose-follow-up-route").split("## Acceptance evidence")[1])

    def test_finance_declares_and_lists_the_screening_recipe(self):
        packages = {p["id"]: p for p in json.loads(read("packages.json"))["packages"]}
        self.assertIn("screen-and-enrich-contact-list", packages["finance"]["recipes"])
        for page in ("COOKBOOK.md", "START_HERE.md"):
            self.assertIn("recipes/screen-and-enrich-contact-list/RECIPE.md", read("playbooks/finance/" + page))


if __name__ == "__main__":
    unittest.main()
