"""Two tests, helpers or classes with the same name in one place: Python keeps only the last, so the earlier one never runs and nothing says so.

Run: python3 -I -m unittest discover -s tests -p test_no_duplicate_names.py
"""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def half_of_a_pair(node) -> bool:
    """`@name.setter`, `@name.getter`, `@name.deleter` (a property in parts) and `@overload`: the same name again on purpose. Any other decorator hides nothing."""
    names = [d.attr if isinstance(d, ast.Attribute) else getattr(d, "id", "") for d in node.decorator_list]
    return any(n in ("setter", "getter", "deleter", "overload") for n in names)


def duplicates(source: str) -> list:
    """(place, name, first line, later line) for each name defined twice directly in a module or a class."""
    tree, found = ast.parse(source), []
    for place in [tree] + [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        seen = {}
        for node in place.body:
            if isinstance(node, DEFINITIONS) and not half_of_a_pair(node):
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

    def test_a_decorator_does_not_hide_a_second_definition(self):
        skipped = "import unittest\nclass A:\n def test_x(self): pass\n @unittest.skip('later')\n def test_x(self): pass\n"
        self.assertEqual(duplicates(skipped), [("A", "test_x", 3, 5)])
        self.assertEqual(duplicates("class A:\n @staticmethod\n def f(): pass\n @staticmethod\n def f(): pass\n"), [("A", "f", 3, 5)])
        pair = "class A:\n @property\n def v(self): pass\n @v.setter\n def v(self, x): pass\n"
        self.assertEqual(duplicates(pair), [])  # a property and its setter are one thing in two halves

    def test_the_same_name_in_two_places_is_fine(self):
        self.assertEqual(duplicates("class A:\n def test_x(self): pass\nclass B:\n def test_x(self): pass\n"), [])


if __name__ == "__main__":
    unittest.main()
