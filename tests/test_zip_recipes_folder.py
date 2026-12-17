"""Inside a release ZIP the shared recipes are in RECIPES/, in capitals like the rest of the package. The repository keeps recipes/.

Run: python3 -I -m unittest discover -s tests -p test_zip_recipes_folder.py
"""
import re
import shutil
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import test_department_packages as dp  # noqa: E402

OLD_WORDING = re.compile(r"in the `recipes/` folder beside this file|in `recipes/` beside this file|grep '  recipes/' SOURCE\.txt|\| `recipes/[a-z0-9-]+/RECIPE\.md` \|")


def start_here_problems(text: str) -> list:
    """Wording that sends a reader of the ZIP to a folder that is not there."""
    return [m.group(0) for m in OLD_WORDING.finditer(text)]


def zip_problems(names: list, source: str, top: str) -> list:
    errs = [f"{n} is under recipes/" for n in names if n.startswith(f"{top}/recipes/")]
    if not any(n.startswith(f"{top}/RECIPES/") for n in names):
        errs.append("no RECIPES/ folder")
    errs += [f"SOURCE.txt lists {l.strip()[:60]}" for l in source.splitlines() if re.match(r"\s+[0-9a-f]{64}  recipes/", l)]
    if "  RECIPES/recipe-contract/CONTRACT.md" not in source:
        errs.append("SOURCE.txt does not list the recipe contract under RECIPES/")
    return errs


class Wording(unittest.TestCase):
    def test_every_start_here_names_the_folder_of_the_zip(self):
        for f in sorted(list((ROOT / "playbooks").glob("*/START_HERE.md")) + list((ROOT / "candidates").glob("*/START_HERE.md"))):
            with self.subTest(f=f.parent.name):
                text = f.read_text(encoding="utf-8")
                self.assertEqual(start_here_problems(text), [])
                self.assertIn("`RECIPES/` folder beside this file", text)

    def test_the_old_wording_is_refused(self):
        self.assertTrue(start_here_problems("open a linked recipe in the `recipes/` folder beside this file."))
        self.assertTrue(start_here_problems("| x | y | v | `recipes/versioning/RECIPE.md` | z |"))
        self.assertTrue(start_here_problems("run `grep '  recipes/' SOURCE.txt | sed`"))

    def test_the_check_refuses_a_zip_with_the_old_folder(self):
        self.assertEqual(zip_problems(["T/RECIPES/a/RECIPE.md"], "  " + "0" * 64 + "  RECIPES/recipe-contract/CONTRACT.md", "T"), [])
        self.assertTrue(zip_problems(["T/recipes/a/RECIPE.md", "T/RECIPES/a/RECIPE.md"], "  RECIPES/recipe-contract/CONTRACT.md", "T"))
        self.assertTrue(zip_problems(["T/a.md"], "  RECIPES/recipe-contract/CONTRACT.md", "T"))
        self.assertTrue(zip_problems(["T/RECIPES/a/RECIPE.md"], "    " + "0" * 64 + "  recipes/a/RECIPE.md\n  RECIPES/recipe-contract/CONTRACT.md", "T"))


class Zip(dp.Copy):
    def test_a_built_zip_has_RECIPES_and_no_recipes(self):
        for pid in ("finance", "operations"):
            with self.subTest(id=pid):
                shutil.rmtree(self.out, ignore_errors=True)
                code, out = self.build(pid, "--dry-run")
                self.assertEqual(code, 0, out)
                with zipfile.ZipFile(self.built()) as zf:
                    names = zf.namelist()
                    top = names[0].split("/")[0]
                    source = zf.read(f"{top}/SOURCE.txt").decode("utf-8")
                self.assertEqual(zip_problems(names, source, top), [])
                self.assertIn("a link to ../../recipes/ means the RECIPES folder here", source)
                for rel in (self.root / "recipes" / "versioning").rglob("*"):
                    if rel.is_file():
                        self.assertIn(f"{top}/RECIPES/versioning/{rel.relative_to(self.root / 'recipes' / 'versioning').as_posix()}", names)

    def test_source_txt_lists_every_bundled_file_with_its_hash_for_the_upgrade_comparison(self):
        """recipes/stay-current step 6 compares SOURCE.txt as the second inventory: every file under RECIPES/, scripts included,
        is in it with its SHA-256, and a script is also named as software."""
        import hashlib
        code, out = self.build("coding", "--dry-run")
        self.assertEqual(code, 0, out)
        with zipfile.ZipFile(self.built()) as zf:
            names = zf.namelist()
            top = names[0].split("/")[0]
            source = zf.read(f"{top}/SOURCE.txt").decode("utf-8")
            listed = dict((m.group(2), m.group(1)) for m in re.finditer(r"(?m)^    ([0-9a-f]{64})  (RECIPES/\S+)$", source))
            bundled = [n[len(top) + 1:] for n in names if n.startswith(f"{top}/RECIPES/") and not n.endswith("/")]
            self.assertGreater(len(bundled), 10)
            self.assertEqual(sorted(listed), sorted(bundled))
            for rel in bundled:
                self.assertEqual(hashlib.sha256(zf.read(f"{top}/{rel}")).hexdigest(), listed[rel], rel)
            scripts = [r for r in bundled if r.rsplit(".", 1)[-1] in ("py", "js", "mjs", "cjs", "sh", "yml", "yaml")]
            self.assertTrue(scripts, "the coding ZIP bundles no recipe script, so this check would prove nothing")
            for rel in scripts:
                self.assertIn(f"    {rel}\n", source, f"{rel} is not named as software in SOURCE.txt")
            # None of them is in the package manifest: the manifest alone would miss them.
            manifest = zf.read(f"{top}/MANIFEST.sha256").decode("utf-8")
            self.assertFalse([r for r in bundled if f"  {r}" in manifest])


if __name__ == "__main__":
    unittest.main()
