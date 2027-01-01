"""The downloadable skills match their recorded version, have the shape the apps take, and can be found."""
import hashlib, importlib.util, io, pathlib, re, unittest, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_skill_zips", ROOT / "scripts/build_skill_zips.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


class SkillZips(unittest.TestCase):
    def test_the_source_is_the_recorded_one(self):
        for name, s in b.SKILLS.items():
            self.assertEqual(s["sha256"], hashlib.sha256(b.build(name)).hexdigest(),
                             name + " changed: if it is released, new version, checksum, link and release")

    CARRIED = ("Confident copy: nothing left to remove", "Supplied text is material")

    def missing(self, skill):
        """Rule headings of the recipe that the skill does not have. It compares headings, not their text."""
        bold = lambda text: set(re.findall(r"(?m)^(?:\d+\.|-) \*\*(.+?)[.:]?\*\*", text))
        recipe = bold((ROOT / "recipes/copywriting/SKILL.md").read_text(encoding="utf-8"))
        self.assertGreater(len(recipe), 10)
        return recipe - bold(skill)

    def test_the_skill_has_every_rule_heading_of_the_recipe(self):
        """The skill may run ahead of the recipe's copy, which changes with the playbooks that carry it."""
        skill = (ROOT / "skills/copywriting/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(self.missing(skill), set())
        for heading in self.CARRIED:
            with self.subTest(heading):
                without = re.sub(r"(?m)^\d+\. \*\*%s.*\n" % re.escape(heading), "", skill)
                self.assertNotEqual(without, skill)
                self.assertEqual(self.missing(without), {heading})

    def test_the_recipe_carries_confident_copy_and_supplied_text_in_the_skills_words(self):
        skill = (ROOT / "skills/copywriting/SKILL.md").read_text(encoding="utf-8")
        for heading in self.CARRIED:
            rule, = re.findall(r"(?m)^\d+\. \*\*%s.*$" % re.escape(heading), skill)
            for name in ("SKILL.md", "RECIPE.md"):
                with self.subTest(heading=heading, file=name):
                    self.assertIn(rule, (ROOT / "recipes/copywriting" / name).read_text(encoding="utf-8"))

    def test_shape_that_the_apps_take(self):
        for name in b.SKILLS:
            with zipfile.ZipFile(io.BytesIO(b.build(name))) as z:
                self.assertEqual({name}, {n.split("/")[0] for n in z.namelist()})
                text = z.read(name + "/SKILL.md").decode("utf-8")
            head = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertTrue(head, name)
            self.assertEqual(name, head.group(1))
            self.assertLessEqual(len(head.group(2)), 1024)

    def test_the_page_offers_each_one_and_the_front_page_links_to_it(self):
        page = (ROOT / "skills/README.md").read_text(encoding="utf-8")
        for name, s in b.SKILLS.items():
            self.assertIn("/releases/download/skill-%s-%s/%s.zip)" % (name, s["version"], name), page)
        for folder in (p for p in (ROOT / "skills").iterdir() if p.is_dir()):
            self.assertIn("(%s/SKILL.md)" % folder.name, page)
        self.assertIn("(skills/README.md)", (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
