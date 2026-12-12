"""Tests for skills/build-planner/scripts/check_tasks.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "build-planner" / "scripts" / "check_tasks.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GOOD = FIXTURES / "tasks_good_final.md"
SPEC = FIXTURES / "spec_good_final.md"


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
    )


def good():
    return GOOD.read_text(encoding="utf-8")


def as_draft(text):
    return text.replace("Tasks status: Final", "Tasks status: Draft")


class GoodInputTests(unittest.TestCase):
    def test_good_final_passes_clean(self):
        r = run(str(GOOD))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_good_final_with_spec_passes_clean(self):
        r = run(str(GOOD), "--spec", str(SPEC))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_stdin_input(self):
        r = run("-", "--spec", str(SPEC), stdin=good())
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_outer_fence_is_allowed(self):
        r = run("-", stdin="```\n" + good() + "```\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_draft_may_hold_open_items(self):
        text = as_draft(good()).replace(
            "Open decisions: None", "Open decisions: whether orders must be taken offline"
        ).replace(
            "Suggestions not yet accepted: None", "Suggestions not yet accepted: Suggestion (your call): split T4"
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_dropped_task_is_allowed(self):
        text = good().replace(
            "## Coverage",
            "### T12. Print the Today page\n\nEpic: F2. See what to bake each day\nType: Story\n"
            "Covers: S2.1\nDepends on: T9\nEstimate: 20 min\nDo: Print it.\n"
            "Done check: The printout shows today's orders.\nStatus: Dropped: printing moved to Later\n\n## Coverage",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)


class DesignLineTests(unittest.TestCase):
    def with_design(self, value):
        return good().replace("Covers: Setup: a hosted database\n", f"Covers: Setup: a hosted database\nDesign: {value}\n", 1)

    def test_design_ids_pass(self):
        r = run("-", stdin=self.with_design("SC2, C1, I3, D1"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_design_none_passes(self):
        r = run("-", stdin=self.with_design("None"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_spec_id_in_design_fails(self):
        r = run("-", stdin=self.with_design("AC1.1"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("'Design:' has 'AC1.1'", r.stdout)


class SizeAndOrderTests(unittest.TestCase):
    def test_estimate_over_60_fails(self):
        text = good().replace("Estimate: 60 min\nDo: Add a \"New order\"", "Estimate: 90 min\nDo: Add a \"New order\"")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T4: estimate 90 min is over 60", r.stdout)

    def test_estimate_in_hours_fails(self):
        text = good().replace("Estimate: 45 min\nDo: Create", "Estimate: 1-2 hours\nDo: Create")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T1: 'Estimate:' must be whole minutes", r.stdout)

    def test_dependency_listed_below_fails(self):
        text = good().replace("Covers: Setup: a hosted database\nDepends on: T1", "Covers: Setup: a hosted database\nDepends on: T4")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T2: depends on T4, which is listed below it", r.stdout)

    def test_unknown_dependency_fails(self):
        text = good().replace("Depends on: T3, T4", "Depends on: T3, T40")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T7: depends on T40, which does not exist", r.stdout)

    def test_self_dependency_fails(self):
        text = good().replace("Covers: AC2.2\nDepends on: T9", "Covers: AC2.2\nDepends on: T10")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T10: depends on itself", r.stdout)

    def test_duplicate_id_fails(self):
        text = good().replace("### T11. Check F2", "### T10. Check F2")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("duplicate task ID T10", r.stdout)


class TaskFieldTests(unittest.TestCase):
    def test_missing_done_check_fails(self):
        text = good().replace("Done check: Save an order with no phone: it appears in the list marked \"no phone\".\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T6: missing 'Done check:'", r.stdout)

    def test_bad_epic_fails(self):
        text = good().replace("Epic: F2. See what to bake each day\nType: Story\nCovers: AC2.2", "Epic: Baking\nType: Story\nCovers: AC2.2")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T10: 'Epic:' must be 'Setup' or 'F<n>. <item>'", r.stdout)

    def test_bad_cover_ref_fails(self):
        text = good().replace("Covers: AC2.2", "Covers: the done button")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T10: 'Covers:' has 'the done button'", r.stdout)

    def test_bad_status_fails(self):
        text = good().replace("Status: To do\n\n### T6.", "Status: maybe\n\n### T6.")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T5: 'Status:' must be", r.stdout)

    def test_unusual_type_warns(self):
        text = good().replace("Type: Task\nCovers: F2", "Type: Spike\nCovers: F2")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: T11: type 'Spike'", r.stdout)

    def test_code_block_fails(self):
        text = good().replace("## Coverage", "```\nnpm install\n```\n\n## Coverage")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("code block found", r.stdout)

    def test_placeholder_fails(self):
        text = good().replace(
            "Do: Add a way to mark", "Do: <one to three plain sentences> Add a way to mark"
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("template placeholder left in", r.stdout)


class CoverageTests(unittest.TestCase):
    def test_uncovered_criterion_fails_with_spec(self):
        text = good().replace("Covers: S1.2, AC1.2", "Covers: S1.2").replace("- AC1.2: T7\n", "")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("spec AC1.2 is not covered by any task", r.stdout)

    def test_uncovered_edge_case_fails_with_spec(self):
        text = good().replace("Covers: S2.1, AC2.1, E2.1", "Covers: S2.1, AC2.1").replace("- E2.1: T9\n", "")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("spec E2.1 is not covered by any task", r.stdout)

    def test_ref_not_in_spec_fails(self):
        text = good().replace("Covers: AC2.2", "Covers: AC2.2, AC2.9")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T10: covers AC2.9, which is not in the spec", r.stdout)

    def test_coverage_names_missing_task_fails(self):
        text = good().replace("- AC2.2: T10", "- AC2.2: T99")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Coverage: AC2.2 names T99, which does not exist", r.stdout)

    def test_coverage_mismatch_warns(self):
        text = good().replace("- AC2.2: T10", "- AC2.2: T9, T10")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: Coverage: AC2.2 names T9", r.stdout)

    def test_missing_coverage_row_fails_in_final(self):
        text = good().replace("- AC2.2: T10\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ERROR: Coverage: AC2.2 is covered by T10 but missing from '## Coverage'", r.stdout)

    def test_missing_coverage_row_warns_in_draft(self):
        text = as_draft(good()).replace("- AC2.2: T10\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: Coverage: AC2.2 is covered by T10 but missing from '## Coverage'", r.stdout)

    def test_final_with_draft_spec_fails(self):
        spec = SPEC.read_text(encoding="utf-8").replace("Spec status: Final", "Spec status: Draft")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "SPEC.md"
            path.write_text(spec, encoding="utf-8")
            r = run(str(GOOD), "--spec", str(path))
            self.assertEqual(r.returncode, 1)
            self.assertIn("a Final task list needs a Final spec", r.stdout)
            r = run("-", "--spec", str(path), stdin=as_draft(good()))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("WARN: the spec is 'Draft'", r.stdout)


class FinalRuleTests(unittest.TestCase):
    def test_open_decision_in_final_fails(self):
        text = good().replace("Open decisions: None", "Open decisions: offline or not")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Open decisions:' must be None", r.stdout)

    def test_not_covered_in_final_fails(self):
        text = good().replace("Not covered: None", "Not covered: E1.2")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Not covered:' must be None", r.stdout)

    def test_unknown_in_final_fails(self):
        text = good().replace("Estimate: 30 min\nDo: Add a way", "Estimate: 30 min\nDo: Unknown: how. Add a way")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Final task list still has 'Unknown:'", r.stdout)


class StructureTests(unittest.TestCase):
    def test_missing_section_fails(self):
        text = good().split("## Tracker")[0]
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing section '## Tracker'", r.stdout)

    def test_bad_status_value_fails(self):
        text = good().replace("Tasks status: Final", "Tasks status: Done")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Tasks status:' must be Draft or Final", r.stdout)

    def test_missing_header_line_fails(self):
        text = good().replace("Builder: the baker, with an AI coding assistant\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing 'Builder:' line", r.stdout)


class UsageTests(unittest.TestCase):
    def test_no_args(self):
        self.assertEqual(run().returncode, 2)

    def test_spec_flag_without_value(self):
        self.assertEqual(run(str(GOOD), "--spec").returncode, 2)

    def test_missing_file(self):
        self.assertEqual(run("does-not-exist.md").returncode, 2)

    def test_missing_spec_file(self):
        self.assertEqual(run(str(GOOD), "--spec", "does-not-exist.md").returncode, 2)

    def test_not_a_task_list(self):
        r = run("-", stdin="# Something else\n")
        self.assertEqual(r.returncode, 2)

    def test_does_not_modify_input(self):
        before = GOOD.read_bytes()
        run(str(GOOD), "--spec", str(SPEC))
        self.assertEqual(GOOD.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
