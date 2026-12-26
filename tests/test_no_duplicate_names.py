"""Two tests, helpers or classes with the same name in one place: Python keeps only the last, so the earlier one never runs and nothing says so.

Run: python3 -I -m unittest discover -s tests -p test_no_duplicate_names.py
"""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def duplicates(source: str) -> list:
    """(place, name, first line, later line) for each name defined twice directly in a module or a class."""
    tree, found = ast.parse(source), []
    for place in [tree] + [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        seen = {}
        for node in place.body:
            if isinstance(node, DEFINITIONS) and not getattr(node, "decorator_list", None):
                if node.name in seen:
                    found.append((getattr(place, "name", "module"), node.name, seen[node.name], node.lineno))
                seen[node.name] = node.lineno
    return found


class NoDuplicateNames(unittest.TestCase):
    def test_no_test_file_defines_a_name_twice(self):
        files = sorted(p for top in ("tests", "playbooks", "candidates", "recipes", "blueprint-contract") for p in (ROOT / top).rglob("test_*.py"))
        self.assertGreater(len(files), 50)
        self.assertEqual({str(p.relative_to(ROOT)): d for p in files for d in [duplicates(p.read_text(encoding="utf-8"))] if d}, {})

    def test_it_finds_a_second_method_function_and_class(self):
        self.assertEqual(duplicates("class A:\n def test_x(self): pass\n def test_x(self): pass\n"), [("A", "test_x", 2, 3)])
        self.assertEqual(duplicates("def f(): pass\nclass C: pass\ndef f(): pass\nclass C: pass\n"), [("module", "f", 1, 3), ("module", "C", 2, 4)])

    def test_the_same_name_in_two_places_is_fine(self):
        self.assertEqual(duplicates("class A:\n def test_x(self): pass\nclass B:\n def test_x(self): pass\n"), [])


if __name__ == "__main__":
    unittest.main()
