"""The downloadable skills match their recorded version, have the shape the apps take, and can be found."""
import hashlib, importlib.util, io, pathlib, re, unittest, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_skill_zips", ROOT / "scripts/build_skill_zips.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


class SkillZips(unittest.TestCase):
    def test_a_changed_source_needs_a_new_version(self):
        for name, s in b.SKILLS.items():
            self.assertEqual(s["sha256"], hashlib.sha256(b.build(name)).hexdigest(),
                             name + " changed: new version and checksum in scripts/build_skill_zips.py, new link, new release")

    def test_the_copywriting_skill_is_the_one_in_the_recipe(self):
        for f in ("SKILL.md", "NOTICE.md"):
            self.assertEqual((ROOT / "recipes/copywriting" / f).read_bytes(), (ROOT / "skills/copywriting" / f).read_bytes(), f)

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
