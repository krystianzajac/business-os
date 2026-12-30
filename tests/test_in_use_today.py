"""The front page and the first page of every long-standing playbook say that the playbooks are in use, and the limits pages say what "Not run" means.

Run: python3 -I -B -m unittest discover -s tests -p test_in_use_today.py
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
IDS = ("coding", "gtm", "customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance",
       "operations", "people-culture", "project-management", "quality-management")
USE = ("**In use today.**", "The Coding playbook is at the core of all of that work")
FRIENDS = ("in businesses of friends", "who have deployed them successfully in their businesses")  # the second wording replaces the first with each playbook's next release
NOT_RUN = 'lists a check as "Not run", there is no recorded result for that check on'


def flat(path):
    return " ".join((ROOT / path).read_text(encoding="utf-8").split())


class InUseToday(unittest.TestCase):
    def test_every_first_page_says_it_once(self):
        for path in ["README.md"] + [f"playbooks/{i}/START_HERE.md" for i in IDS]:
            for words in USE:
                with self.subTest(path=path, words=words):
                    self.assertEqual(flat(path).count(words), 1)
            with self.subTest(path=path, words="friends"):
                self.assertEqual(sum(flat(path).count(w) for w in FRIENDS), 1)

    def test_the_front_page_names_the_founder_once_and_explains_elevated_mode(self):
        readme = flat("README.md")
        for path in ("README.md", "KNOWN_LIMITS.md"):
            self.assertIn(FRIENDS[1], flat(path))
            self.assertNotIn("Krystian's", flat(path))
        for words in ("## Elevated mode: more power for your agents", "(#elevated-mode-more-power-for-your-agents)",
                      "(playbooks/coding/OPERATIONS/ELEVATED_MODE.md)", "The owner switches it on, never the agent.",
                      "which the agent's working access does not reach", "checks before every elevated action", "low- and medium-risk variants (T1 and T2)",
                      "Another agent challenges and checks new work first."):
            with self.subTest(words=words):
                self.assertEqual(readme.count(words), 1)

    def test_every_limits_page_says_what_not_run_means(self):
        for path in ["KNOWN_LIMITS.md"] + [f"playbooks/{i}/KNOWN_LIMITS.md" for i in IDS]:
            with self.subTest(path=path):
                self.assertEqual(flat(path).count(NOT_RUN), 1)


if __name__ == "__main__":
    unittest.main()
