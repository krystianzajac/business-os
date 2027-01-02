"""GTM: the front door for a business with little or no revenue from marketing and sales: reachable at once, three paths,
one approval, and nothing on the way to a first offer that the start sheet does not cover.

Run: python3 -I -m unittest discover -s tests -p test_gtm_first_customers.py
"""
import re
import unittest
from pathlib import Path

G = Path(__file__).resolve().parents[1] / "playbooks/gtm"
PATHS = ("## A. ", "## B. ", "## C. ")


def read(name):
    return (G / name).read_text(encoding="utf-8")


def section(text, start):
    return text.split("\n" + start, 1)[1].split("\n## ", 1)[0]


def rows(block):
    return [[c.strip() for c in line.strip("|").split("|")] for line in block.splitlines() if line.startswith("|")]


def page_faults(page):
    faults = []
    start = section(page, "## Every path starts here")
    for need in ("1. **Who buys.", "(FORMS/IDEAL_CUSTOMER_PROFILE.md)", "2. **How they buy.", "(FORMS/CUSTOMER_JOURNEY_MAP.md)"):
        if need not in start:
            faults.append(need)
    for path in PATHS:
        table = rows(section(page, path))
        if table[0] != ["Step", "Who and hours", "Watch", "Change or stop"]:
            faults.append(path + "columns")
        faults += [path + row[0] for row in table[2:] if len(row) != 4 or not all(row)]
        block = " ".join(section(page, path).split()).lower()
        if "price" not in block and "offer" not in block:
            faults.append(path + "no offer")
    every = section(page, "## Every path\n")
    for need in ("Ask for the sale, with the price and the way to pay", "Take the money", "Follow up to a clear yes or no"):
        if need not in every:
            faults.append(need)
    return faults


class FrontDoor(unittest.TestCase):
    def test_start_here_sends_a_business_without_revenue_there_before_anything_else(self):
        start = read("START_HERE.md")
        self.assertLess(start.index("(FIRST_CUSTOMERS.md)"), start.index("**Version "))
        self.assertIn("and nothing else here", start[:start.index("**Version ")])

    def test_the_page_is_short_and_needs_only_itself_and_the_core_rules(self):
        page = read("FIRST_CUSTOMERS.md")
        self.assertLessEqual(len(page.split()), 1500)
        self.assertIn("You need this page and [CORE_RULES.md](CORE_RULES.md).", page)

    def test_every_path_has_offer_ask_payment_follow_up_and_a_stop_for_every_step(self):
        self.assertEqual(page_faults(read("FIRST_CUSTOMERS.md")), [])

    def test_a_page_without_one_of_them_is_refused(self):
        page = read("FIRST_CUSTOMERS.md")
        for old in ("Ask for the sale, with the price and the way to pay", "Follow up to a clear yes or no", "Take the money",
                    "No traffic until it does", "1. **Who buys.", "(FORMS/CUSTOMER_JOURNEY_MAP.md)"):
            with self.subTest(old):
                self.assertNotEqual(page_faults(page.replace(old, "")), [])

    def test_the_profile_and_the_journey_map_open_with_a_page_that_needs_no_customers(self):
        for name in ("IDEAL_CUSTOMER_PROFILE", "CUSTOMER_JOURNEY_MAP"):
            text = read(f"FORMS/{name}.md")
            with self.subTest(name):
                self.assertLess(text.index("## Quick version: one page, one hour"), text.index("## Purpose"))
                self.assertIn("With no customers", section(text, "## Quick version"))

    def test_the_journey_starts_before_the_website_and_every_stage_has_the_same_columns(self):
        quick = section(read("FORMS/CUSTOMER_JOURNEY_MAP.md"), "## Quick version")
        table = rows(quick)
        self.assertEqual(table[0], ["Stage", "Where they are, who they hear it from", "What they do", "What they feel", "What they ask",
                                    "What we answer", "Answer: satisfying, weak, none", "What validates it", "Loss", "Leak"])
        self.assertEqual([row[0].split(" (")[0] for row in table[2:]], ["Life before us", "First hears of us", "Checks us out", "Decides", "Buys", "Uses", "Comes back", "Recommends"])
        for principle in ("Reciprocity", "Commitment and consistency", "Social proof", "Authority", "Liking", "Scarcity", "Unity"):
            self.assertIn(f"- {principle}:", quick)
        self.assertIn("Robert Cialdini", read("NOTICE.md"))
        profile = section(read("FORMS/IDEAL_CUSTOMER_PROFILE.md"), "## Quick version")
        for line in ("| Who they ask and trust before buying |", "| Where they first hear of firms like us |"):
            self.assertIn(line, profile)
        self.assertIn("starts where the buyer first hears of you", read("FIRST_CUSTOMERS.md"))

    def test_time_kills_deals_comes_first_and_the_four_clocks_run_on_every_path(self):
        principle = "**Time kills deals!** Every hour a buyer waits costs the sale. Whoever holds the next step moves it today."
        for name in ("FIRST_CUSTOMERS.md", "START_HERE.md"):
            with self.subTest(name):
                first = [line for line in read(name).splitlines() if line and not line.startswith(("#", "Template:"))][0]
                self.assertEqual(first, principle)
        core = read("CORE_RULES.md")
        self.assertLess(core.index(principle), core.index("- **1.**"))
        every = section(read("FIRST_CUSTOMERS.md"), "## Every path\n")
        for clock in ("first answer within the hour in working time", "offer with its price the day of the conversation",
                      "way to pay in the same message as the yes", "next step with a name and a date", "oldest money first"):
            self.assertIn(clock, every)
        self.assertIn("Longest wait of an open buyer", read("FORMS/WEEKLY_SCOREBOARD.md"))
        self.assertIn("incidents first; then a waiting buyer;", read("MASTER_PLAYBOOK.md"))

    def test_the_start_sheet_is_one_approval_with_each_gate_on_its_own_line(self):
        sheet = read("FORMS/START_SHEET.md")
        blank = [row[0] for row in rows(sheet.split("## Filled example")[0])]
        self.assertEqual(blank[2:], ["Path", "Buyer", "Biggest leak", "First ten to approach", "Offer", "Price and payment", "Claims and proof: what we say and what we show for it", "Contact", "Money", "Capacity", "The agent may", "Skills it may run",
                                     "Stays with a person", "Yes to the wording", "Yes to publishing", "Yes to sending and spending", "Approved"])
        self.assertEqual(sheet.count("## Filled example"), 2)
        self.assertIn("the one approval, and standing authority", read("FIRST_CUSTOMERS.md"))
        self.assertIn("## Start authority", read("OPERATIONS/AUTHORITY.md"))
        self.assertIn("## Start sheet in a small business", read("OPERATIONS/CONTROL_PLANE.md"))

    def test_the_owners_path_tests_every_enquiry_route_and_never_writes_to_an_opt_out(self):
        table = rows(section(read("FIRST_CUSTOMERS.md"), "## A. "))
        step = {row[0].split(".")[0]: " ".join(row).lower() for row in table}
        self.assertIn("send a test through each", step["3"])
        for number in ("4", "5"):
            self.assertIn("opted out", step[number])

    def test_the_old_stops_before_a_first_offer_stay_gone(self):
        gone = {
            "FORMS/OUTBOUND_SEQUENCES.md": ("no message copy", "does not replace that approval"),
            "FORMS/PRICING_AND_PACKAGING.md": ("- without the Finance unit economics model",),
            "FORMS/IDEAL_CUSTOMER_PROFILE.md": ("run interviews first",),
            "FORMS/GTM_PLAN_ONE_PAGE.md": ("one question per message",),
            "ROUTES/experiment.md": ("hypothesis and baseline.",),
        }
        for name, words in gone.items():
            for old in words:
                with self.subTest(name=name, old=old):
                    self.assertNotIn(old, read(name))
        for name, new in (("MASTER_PLAYBOOK.md", "With few or no customers, new acquisition follows incidents, waiting buyers and promises already made."),
                          ("MASTER_PLAYBOOK.md", "comes first and waits for none of this"),
                          ("BOOTSTRAP/FIRST_HOUR.md", "waits for nothing on this page"),
                          ("AGENTS/README.md", "needs only the owner"),
                          ("OPERATIONS/MEASUREMENT.md", "or the owner where there is no Finance function")):
            with self.subTest(name=name, new=new):
                self.assertIn(new, read(name))


if __name__ == "__main__":
    unittest.main()
