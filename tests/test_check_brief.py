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


def fixture(name):
    return (FIXTURES / name).read_text(encoding="utf-8")


class GoodInputTests(unittest.TestCase):
    def test_good_draft_passes_clean(self):
        r = run(str(FIXTURES / "good_draft.md"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_good_final_passes_clean(self):
        r = run(str(FIXTURES / "good_final.md"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_parked_note_passes(self):
        r = run(str(FIXTURES / "good_parked.md"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_dropped_status_is_valid(self):
        text = fixture("good_parked.md").replace("Brief status: Parked", "Brief status: Dropped")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_stdin_input(self):
        r = run("-", stdin=fixture("good_draft.md"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_draft_may_keep_open_items(self):
        # Open decisions and pending suggestions are fine while the brief is a DRAFT.
        r = run(str(FIXTURES / "good_draft.md"))
        self.assertNotIn("not empty", r.stdout)


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.r = run(str(FIXTURES / "bad_final_not_ready.md"))

    def test_fails(self):
        self.assertEqual(self.r.returncode, 1)

    def test_brief_readiness_errors(self):
        for expected in [
            "final brief still holds 'Suggestion (your call):'",
            "final brief has 'Open decisions' not empty",
            "final brief has 'Suggestions not yet accepted' not empty",
            "final brief has no agreed first step",
            "requirement has no source tag",
        ]:
            self.assertIn(expected, self.r.stdout)

    def test_note_readiness_errors(self):
        for expected in [
            "Final note has no agreed first step",
            "Final note has 'Open decisions' not empty",
            "Final note has 'Suggestions not yet accepted' not empty",
            "Final note is missing core field 'Plan:'",
        ]:
            self.assertIn(expected, self.r.stdout)

    def test_final_with_draft_mark_fails(self):
        text = fixture("good_final.md").replace("```\nIDEA BRIEF", "```\nDRAFT\nIDEA BRIEF", 1)
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("says Final but the brief is still marked DRAFT", r.stdout)

    def test_draft_note_without_draft_mark_fails(self):
        text = fixture("good_final.md").replace("Brief status: Final", "Brief status: Draft")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("says Draft but the brief is not marked DRAFT", r.stdout)

    def test_untagged_requirement_only_warns_in_draft(self):
        text = fixture("good_draft.md").replace("- record each sale (you said)", "- record each sale")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: line", r.stdout)
        self.assertIn("requirement has no source tag", r.stdout)


class FaultTests(unittest.TestCase):
    def test_many_faults_all_reported(self):
        r = run(str(FIXTURES / "bad_many_faults.md"))
        self.assertEqual(r.returncode, 1)
        for expected in [
            "missing label 'Goal:'",
            "Brief status must be one of Draft, Final, Parked, Dropped",
            "'First step agreed' holds a suggestion",
            "template placeholder left unfilled",
            "missing label 'Requirements",
            "Size still shows the template choices",
            "first version has 4 outcomes",
            "PLAN still shows the template options",
            "em or en dash found",
            "suggestion label must be exactly",
        ]:
            self.assertIn(expected, r.stdout)
        self.assertIn("RESULT: FAIL (9 errors, 7 warnings)", r.stdout)

    def test_plan_over_limit_fails(self):
        r = run(str(FIXTURES / "bad_plan_too_long.md"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("plan has 6 items; the limit is 5", r.stdout)

    def test_built_outcomes_do_not_count_toward_the_limit(self):
        # A later phase: three items built in round one, three new ones brought in by a check-in.
        text = fixture("brief_build_progress.md")
        start = text.index("First version includes")
        block_end = text.index("Later, not now", start)
        items = "".join(
            f"{n}. Item {n} (you said){' (built: 2026-12-08)' if n <= 3 else ''}\n   Done when: it works\n"
            for n in range(1, 7)
        )
        head = text[:start] + text[start:].split("\n", 1)[0] + "\n"
        r = run("-", stdin=head + items + "\n" + text[block_end:])
        self.assertNotIn("first version has", r.stdout)

    def test_supporting_requirements_do_not_count_as_outcomes(self):
        # good_draft has 2 outcomes, each with indented sub-items.
        r = run(str(FIXTURES / "good_draft.md"))
        self.assertNotIn("first version has", r.stdout)

    def test_legacy_labels_rejected(self):
        r = run(str(FIXTURES / "bad_legacy_note.md"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("old template label 'Open proposals / decisions:'", r.stdout)
        self.assertIn("old template label 'Still unknown / to research:'", r.stdout)
        # The legacy suggestion on the next line must not leak into 'First step agreed'.
        self.assertNotIn("'First step agreed' holds a suggestion", r.stdout)

    def test_later_without_revisit_warns(self):
        text = fixture("good_draft.md").replace(
            "weekly reports (later: not needed to bake tomorrow's batch, revisit after one month of daily totals)",
            "weekly reports",
        )
        r = run("-", stdin=text)
        self.assertIn("should say when to revisit", r.stdout)

    def test_decorative_bold_warns(self):
        text = fixture("good_draft.md").replace("Can wait: weekly reports.", "Can wait: **weekly reports**.")
        r = run("-", stdin=text)
        self.assertIn("bold text found", r.stdout)


class UsageTests(unittest.TestCase):
    def test_no_brief_or_note_is_usage_error(self):
        r = run("-", stdin="hello")
        self.assertEqual(r.returncode, 2)

    def test_missing_file_is_usage_error(self):
        r = run(str(FIXTURES / "does_not_exist.md"))
        self.assertEqual(r.returncode, 2)

    def test_no_arguments_is_usage_error(self):
        r = run()
        self.assertEqual(r.returncode, 2)


class RiskAndNotDoingTests(unittest.TestCase):
    def test_final_without_main_risk_fails(self):
        r = run(str(FIXTURES / "bad_final_not_ready.md"))
        self.assertIn("final brief has no accepted main risk", r.stdout)

    def test_missing_main_risk_label_fails(self):
        text = "\n".join(l for l in fixture("good_final.md").splitlines() if not l.startswith("Main risk ("))
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing label 'Main risk", r.stdout)

    def test_suggested_main_risk_is_fine_in_draft(self):
        r = run(str(FIXTURES / "good_draft.md"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_not_doing_is_its_own_section(self):
        # 'Not doing' must not be read as part of 'Later, not now' (which needs a revisit note).
        r = run(str(FIXTURES / "good_final.md"))
        self.assertNotIn("should say when to revisit", r.stdout)

    def test_not_doing_with_suggestion_fails(self):
        text = fixture("good_final.md").replace(
            "Not doing (and why): paid subscriptions",
            "Not doing (and why): Suggestion (your call): paid subscriptions",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Not doing (and why):' may hold only what the person accepted or chose", r.stdout)

    def test_note_main_risk_with_suggestion_fails(self):
        text = fixture("good_final.md").replace(
            "Main risk: fewer than half", "Main risk: Suggestion (your call): fewer than half"
        )
        r = run("-", stdin=text)
        self.assertIn("'Main risk:' holds a suggestion", r.stdout)

    def test_final_note_without_main_risk_fails(self):
        note = fixture("good_final.md").split("```")[3]
        text = "\n".join(l for l in note.splitlines() if not l.startswith("Main risk:"))
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Final note is missing core field 'Main risk:'", r.stdout)

    def test_final_note_with_undecided_main_risk_fails(self):
        note = fixture("good_final.md").split("```")[3]
        lines = [("Main risk: Not decided yet" if l.startswith("Main risk:") else l) for l in note.splitlines()]
        r = run("-", stdin="\n".join(lines))
        self.assertEqual(r.returncode, 1)
        self.assertIn("Final note has no accepted main risk", r.stdout)


if __name__ == "__main__":
    unittest.main()
