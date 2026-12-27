"""House style (CONTRIBUTING.md, "Writing"): no en or em dash in any text of this repository, file names included. Code that must name one writes the escape.

Run: python3 -I -m unittest discover -s tests -p test_no_long_dashes.py
"""
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LONG = {"\u2013": "en dash", "\u2014": "em dash"}
# A quoted or licence text that must stay as it is: its path and why. Its file name is still checked. Empty on purpose; add one only with its reason.
KEPT_AS_WRITTEN = {}


def scan(root: Path, names, kept=()) -> tuple:
    """(what is wrong, how many texts were read). Every name is checked, whatever the file holds. A file with a zero byte is binary; any other file must be UTF-8, because a
    text in another encoding cannot be checked and would otherwise pass unseen."""
    wrong, read = [], 0
    for name in names:
        wrong += [f"{name}: {LONG[c]} in the file name" for c in name if c in LONG]
        path = root / name
        if name in kept or path.is_symlink() or not path.is_file():
            continue
        raw = path.read_bytes()
        if b"\0" in raw:
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            wrong.append(f"{name}: neither UTF-8 text nor a binary file, so it cannot be checked")
            continue
        read += 1
        wrong += [f"{name}:{n}: {LONG[c]}" for n, line in enumerate(text.split("\n"), 1) for c in line if c in LONG]
    return wrong, read


class NoLongDashes(unittest.TestCase):
    def test_no_text_and_no_file_name_in_the_repository_has_one(self):
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout.decode("utf-8")
        wrong, read = scan(ROOT, [n for n in listed.split("\0") if n], KEPT_AS_WRITTEN)
        self.assertGreater(read, 1000)
        self.assertEqual(wrong, [], "use a full stop, a comma, a colon, brackets or `to` instead")

    def found(self, name: str, content: bytes, kept=()) -> list:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / name).write_bytes(content)
            return scan(Path(tmp), [name], kept)[0]

    def test_each_one_is_found_with_its_place(self):
        for char, kind in LONG.items():
            self.assertEqual(self.found("a.md", f"one\ntwo {char} three".encode("utf-8")), [f"a.md:2: {kind}"])

    def test_the_name_is_checked_whatever_the_file_holds(self):
        picture = b"GIF89a\x01\0\x01\0\x80\0\0"
        for name, content in (("a\u2013b.md", b"fine"), ("a\u2014b.gif", picture), ("a\u2014b.txt", b"kept")):
            self.assertEqual(len(self.found(name, content, kept=[name])), 1, ascii(name))  # an exemption covers the content only
            self.assertEqual(len(self.found(name, content)), 1, ascii(name))
        self.assertEqual(self.found("a.gif", picture), [])

    def test_a_text_in_another_encoding_fails_instead_of_passing_unseen(self):
        for encoding in ("cp1252", "latin-1"):
            text = "caf\u00e9 " + ("\u2014" if encoding == "cp1252" else "")
            self.assertEqual(self.found("old.txt", text.encode(encoding)), ["old.txt: neither UTF-8 text nor a binary file, so it cannot be checked"])

    def test_a_text_kept_as_written_is_exempt_and_nothing_else_is(self):
        quoted = "a quotation \u2014 as written".encode("utf-8")
        self.assertEqual(self.found("quote.md", quoted, kept=["quote.md"]), [])
        self.assertEqual(self.found("quote.md", quoted, kept=["other.md"]), ["quote.md:1: em dash"])
        for name, reason in KEPT_AS_WRITTEN.items():
            self.assertTrue((ROOT / name).is_file() and reason.strip(), name)

    def test_hyphens_other_dashes_minus_signs_and_escapes_are_fine(self):
        self.assertEqual(self.found("well-known.md", "a 9-day rule, \u22125, \u2012, \u2015, and the escape \\u2014".encode("utf-8")), [])


if __name__ == "__main__":
    unittest.main()
