"""Tests for skills/brief-to-spec/scripts/check_spec.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "brief-to-spec" / "scripts" / "check_spec.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
    )


def good():
    return (FIXTURES / "spec_good_final.md").read_text(encoding="utf-8")


def as_draft(text):
    return text.replace("Spec status: Final", "Spec status: Draft")


class GoodInputTests(unittest.TestCase):
    def test_good_final_passes_clean(self):
        r = run(str(FIXTURES / "spec_good_final.md"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_stdin_input(self):
        r = run("-", stdin=good())
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_outer_fence_is_allowed(self):
        r = run("-", stdin="```\n" + good() + "```\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_draft_may_hold_open_items(self):
        text = as_draft(good()).replace(
            "Open decisions: None",
            "Open decisions: whether orders must be taken offline",
        ).replace(
            "Hosting: a hosting service with a free plan. (you accepted my suggestion)",
            "Hosting: Suggestion (your call): a hosting service with a free plan.",
        ).replace(
            "Integrations: Not needed: no payments or messages in the first version. (you said)",
            "Integrations: Not decided yet",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)


class FinalRuleTests(unittest.TestCase):
    def test_suggestion_in_final_fails(self):
        text = good().replace(
            "Hosting: a hosting service with a free plan. (you accepted my suggestion)",
            "Hosting: Suggestion (your call): a hosting service with a free plan.",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Suggestion (your call):", r.stdout)

    def test_open_decision_in_final_fails(self):
        text = good().replace("Open decisions: None", "Open decisions: offline or not")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Open decisions:' must be None", r.stdout)

    def test_not_decided_in_final_fails(self):
        text = good().replace(
            "Integrations: Not needed: no payments or messages in the first version. (you said)",
            "Integrations: Not decided yet",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Not decided yet", r.stdout)

    def test_unknown_in_first_version_fails_when_final(self):
        text = good().replace(
            "- E2.1 No orders today:",
            "- E2.2 No internet: Unknown: whether it must work offline.\n- E2.1 No orders today:",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Unknown:' in '## First version'", r.stdout)


class StructureTests(unittest.TestCase):
    def test_missing_section_fails(self):
        text = good().replace("## Build rules", "## Rules for builders")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing section '## Build rules'", r.stdout)

    def test_missing_constraints_fails(self):
        text = "\n".join(ln for ln in good().splitlines() if not ln.startswith("Constraints:")) + "\n"
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'## Goal': missing 'Constraints:'", r.stdout)

    def test_template_constraints_placeholder_fails(self):
        text = good().replace(
            "Constraints: time 3 evenings a week",
            "Constraints: <time, deadline, money, and people, from the brief> time 3 evenings a week",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("template placeholder", r.stdout)

    def test_bad_status_fails(self):
        r = run("-", stdin=good().replace("Spec status: Final", "Spec status: Done"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("must be Draft or Final", r.stdout)

    def test_item_without_edge_case_fails(self):
        text = good().replace(
            '- E2.1 No orders today: the page says "No orders for today". (you accepted my suggestion)\n', ""
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("F2: needs at least one edge case", r.stdout)

    def test_duplicate_id_fails(self):
        text = good().replace("- AC1.2 Given the helper", "- AC1.1 Given the helper")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("duplicate ID AC1.1", r.stdout)

    def test_id_from_wrong_item_fails(self):
        text = good().replace("- AC2.2 Given an order", "- AC1.9 Given an order")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("belongs to F1", r.stdout)

    def test_story_without_tag_fails(self):
        text = good().replace("so that I know what to bake. (from brief)", "so that I know what to bake.")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("S2.1: story has no source tag", r.stdout)

    def test_edge_case_without_tag_fails(self):
        text = good().replace('says "No orders for today". (you accepted my suggestion)', 'says "No orders for today".')
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("E2.1: edge case has no source tag", r.stdout)

    def test_edge_case_marked_unknown_passes_in_draft(self):
        text = as_draft(good()).replace(
            "- E2.1 No orders today:",
            "- E2.2 No internet: Unknown: whether it must work offline. Asked as an open decision.\n- E2.1 No orders today:",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("E2.2: edge case has no source tag", r.stdout)

    def test_missing_done_when_fails(self):
        text = good().replace('Covers brief "Done when": each morning', "Covers each morning")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("F2: missing 'Covers brief", r.stdout)

    def test_empty_build_label_fails(self):
        text = good().replace("Stack: a widely used web framework with a hosted database, chosen for its documentation. (you accepted my suggestion)", "Stack:")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Stack:' is empty", r.stdout)

    def test_inner_code_block_fails(self):
        text = good().replace("## Rules that apply everywhere", "```sql\nCREATE TABLE orders;\n```\n\n## Rules that apply everywhere")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("code block found", r.stdout)

    def test_placeholder_left_fails(self):
        text = good().replace("- The helper: adds and views orders. (from brief)", "- <role>: <what they need> (from brief)")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("placeholder", r.stdout)


class WarningTests(unittest.TestCase):
    def test_criterion_not_given_when_then_warns(self):
        text = good().replace(
            "- AC2.1 Given orders for today and tomorrow, when I open \"Today\", then only today's orders are shown.",
            "- AC2.1 Only today's orders are shown.",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: AC2.1", r.stdout)

    def test_unchecked_cost_warns(self):
        text = good().replace(
            "Running cost per month: 0 on the free plan (checked: provider pricing page, 2026-12-09)",
            "Running cost per month: about 5",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: 'Running cost per month:'", r.stdout)


class UsageTests(unittest.TestCase):
    def test_no_arguments(self):
        self.assertEqual(run().returncode, 2)

    def test_missing_file(self):
        self.assertEqual(run(str(FIXTURES / "does_not_exist.md")).returncode, 2)

    def test_not_a_spec(self):
        r = run("-", stdin="just some notes\n")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
