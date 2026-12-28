"""Project management: route PM02 says that the weekly order is decided with the recipe weekly-grooming and what PM02 adds, and the cookbook lists the recipe."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAYBOOK = ROOT / "playbooks" / "project-management"
LINK = "(../../recipes/weekly-grooming/RECIPE.md)"


def flat(rel):
    return " ".join((PLAYBOOK / rel).read_text(encoding="utf-8").split())


def pm02():
    page = flat("ROUTES.md")
    return page[page.index("### PM02 "):page.index("### PM03 ")]


class GroomingLink(unittest.TestCase):
    def test_the_recipe_exists_where_the_links_point(self):
        self.assertTrue((ROOT / "recipes" / "weekly-grooming" / "RECIPE.md").is_file())

    def test_pm02_says_the_weekly_order_is_decided_with_the_recipe_and_what_it_adds(self):
        text = pm02()
        for words in ("The weekly order is decided with the recipe [weekly-grooming]" + LINK, "PM02 adds to it the choice to merge",
                      "what happens after a decision", "a do goes to Intake/charter"):
            self.assertIn(words, text)

    def test_the_route_index_names_the_recipe_for_pm02(self):
        row = next(l for l in (PLAYBOOK / "ROUTES.md").read_text(encoding="utf-8").splitlines() if l.startswith("| PM02 |"))
        self.assertIn("weekly-grooming" + "](../../recipes/weekly-grooming/RECIPE.md)", row)

    def test_the_cookbook_has_a_row_for_it_in_the_form_of_the_others_and_no_longer_calls_it_a_gap(self):
        page = flat("COOKBOOK.md")
        self.assertIn("| [weekly-grooming]" + LINK + " | PM02 |", page)
        rows = [l for l in (PLAYBOOK / "COOKBOOK.md").read_text(encoding="utf-8").splitlines() if l.startswith("| [weekly-grooming]")]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].count("|"), 4)
        self.assertIn("A draft recipe: prepare and show", rows[0])
        self.assertNotIn("Backlog grooming (PM02) is a method for every function", page)


if __name__ == "__main__":
    unittest.main()
