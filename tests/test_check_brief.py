"""Tests for skills/idea-clarifier/scripts/check_brief.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "idea-clarifier" / "scripts" / "check_brief.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
    )


class CheckBriefTests(unittest.TestCase):
    def test_good_draft_passes(self):
        r = run(str(FIXTURES / "good_draft.md"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_good_final_passes(self):
        r = run(str(FIXTURES / "good_final.md"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS", r.stdout)

    def test_stdin_input(self):
        text = (FIXTURES / "good_draft.md").read_text(encoding="utf-8")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_many_faults_all_reported(self):
        r = run(str(FIXTURES / "bad_many_faults.md"))
        self.assertEqual(r.returncode, 1)
        for expected in [
            "missing label 'Goal:'",
            "Brief status must be 'Draft' or 'Final'",
            "'First step agreed' holds a suggestion",
            "template placeholder left unfilled",
            "missing label 'Requirements",
            "Size still shows the template choices",
            "first version has 4 items",
            "PLAN still shows the template options",
            "em or en dash found",
            "suggestion label must be exactly",
        ]:
            self.assertIn(expected, r.stdout)
        self.assertIn("RESULT: FAIL (10 errors, 5 warnings)", r.stdout)

    def test_final_brief_with_draft_mark_and_suggestions_fails(self):
        r = run(str(FIXTURES / "bad_final_still_draft.md"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("says Final but the brief is still marked DRAFT", r.stdout)
        self.assertIn("final brief still holds an unaccepted", r.stdout)

    def test_plan_over_limit_fails(self):
        r = run(str(FIXTURES / "bad_plan_too_long.md"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("plan has 6 items; the limit is 5", r.stdout)

    def test_no_brief_or_note_is_usage_error(self):
        r = run("-", stdin="hello")
        self.assertEqual(r.returncode, 2)

    def test_missing_file_is_usage_error(self):
        r = run(str(FIXTURES / "does_not_exist.md"))
        self.assertEqual(r.returncode, 2)

    def test_no_arguments_is_usage_error(self):
        r = run()
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
