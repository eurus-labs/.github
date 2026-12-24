"""Tests for check_layout.py."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import check_layout

FORM = "name: {name}\ndescription: A form.\nbody:\n  - type: textarea\n    id: goal\n"
BUG = ".github/ISSUE_TEMPLATE/bug_report.yml"


class CheckLayoutTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for path in check_layout.REQUIRED:
            self.write(path, "text\n")
        for path in check_layout.FORMS:
            self.write(path, FORM.format(name=Path(path).stem))
        self.write("renovate-config.json", "{}\n")

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def run_main(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return check_layout.main(["check", str(self.root)])

    def assertProblem(self, expected):
        problems = check_layout.check(self.root)
        self.assertTrue(any(expected in p for p in problems), problems)
        self.assertEqual(self.run_main(), 1)

    def test_good_layout(self):
        self.assertEqual(check_layout.check(self.root), [])
        self.assertEqual(self.run_main(), 0)

    def test_form_in_the_root_folder(self):
        (self.root / "ISSUE_TEMPLATE").mkdir()
        (self.root / BUG).rename(self.root / "ISSUE_TEMPLATE/bug_report.yml")
        self.assertProblem(f"{BUG}: missing")
        self.assertProblem("ISSUE_TEMPLATE/: GitHub reads it only from")

    def test_missing_file(self):
        (self.root / "SECURITY.md").unlink()
        self.assertProblem("SECURITY.md: missing")

    def test_broken_json(self):
        self.write("renovate-config.json", "{,\n")
        self.assertProblem("renovate-config.json: not JSON")

    def test_broken_yaml(self):
        self.write(BUG, "name: [\n")
        self.assertProblem(f"{BUG}: not YAML")

    def test_form_without_body(self):
        self.write(BUG, "name: Bug\ndescription: A form.\nbody: []\n")
        self.assertProblem(f"{BUG}: no body")

    def test_duplicate_name_and_id(self):
        item = "  - type: input\n    id: goal\n"
        self.write(BUG, FORM.format(name="agent_task") + item)
        self.assertProblem("same name as")
        self.assertProblem("id used twice: goal")


if __name__ == "__main__":
    unittest.main()
