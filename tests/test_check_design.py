"""Tests for skills/system-design/scripts/check_design.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "system-design" / "scripts" / "check_design.py"
EXAMPLE = ROOT / "skills" / "system-design" / "references" / "example.md"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GOOD = FIXTURES / "design_good_final.md"
BAD = FIXTURES / "design_bad_many_faults.md"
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
    return text.replace("Design status: Final", "Design status: Draft")


def example_design():
    """The DESIGN.md inside references/example.md, between its tilde fences."""
    text = EXAMPLE.read_text(encoding="utf-8")
    start = text.index("~~~~\n# DESIGN:") + len("~~~~\n")
    end = text.index("\n~~~~", start)
    return text[start:end] + "\n"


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
        r = run("-", stdin="````markdown\n" + good() + "````\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_outer_tilde_fence_is_allowed(self):
        r = run("-", stdin="~~~~\n" + good() + "~~~~\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_mermaid_block_is_allowed(self):
        self.assertIn("```mermaid", good())
        r = run(str(GOOD))
        self.assertNotIn("code block found", r.stdout)

    def test_draft_may_hold_open_items(self):
        text = as_draft(good()).replace(
            "Open decisions: None", "Open decisions: whether the list refreshes by itself"
        ).replace(
            "Waiting on tech-picker: None", "Waiting on tech-picker: Hosting"
        ).replace(
            "Kind: HTTP endpoint\nContract:\n- Request: PATCH",
            "Kind: Suggestion (your call): HTTP endpoint\nContract:\n- Request: PATCH",
        ).replace(
            "- AC2.2: C1, C2, I5\nNot covered: None", "Not covered: AC2.2 (waits on the mark-done choice)"
        )
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_example_draft_passes(self):
        r = run("-", stdin=example_design())
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors", r.stdout)


class StructureTests(unittest.TestCase):
    def test_bad_fixture_fails(self):
        r = run(str(BAD))
        self.assertEqual(r.returncode, 1)
        self.assertIn("RESULT: FAIL", r.stdout)

    def test_missing_section_fails(self):
        r = run("-", stdin=good().replace("## Limits and operations", "## Operations"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing section '## Limits and operations'", r.stdout)

    def test_sections_out_of_order_fail(self):
        text = good().replace("## Interfaces", "## TEMP").replace("## Components", "## Interfaces").replace("## TEMP", "## Components")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("out of order", r.stdout)

    def test_bad_status_fails(self):
        r = run("-", stdin=good().replace("Design status: Final", "Design status: Done"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("must be Draft or Final", r.stdout)

    def test_missing_header_label_fails(self):
        r = run("-", stdin=good().replace("Source screens: none\n", ""))
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing 'Source screens:' line", r.stdout)

    def test_duplicate_id_fails(self):
        r = run("-", stdin=good().replace("### I5. Mark an order done", "### I4. Mark an order done"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("duplicate interface ID I4", r.stdout)

    def test_wrong_heading_in_section_fails(self):
        r = run("-", stdin=good().replace("### D4. Order item", "### Order item"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("must be '### D<number>. <name>'", r.stdout)

    def test_missing_entity_label_fails(self):
        r = run("-", stdin=good().replace("Job: keeps accounts, customers, orders, and order items.\n", ""))
        self.assertEqual(r.returncode, 1)
        self.assertIn("C3: missing 'Job:'", r.stdout)

    def test_empty_multiline_label_fails(self):
        text = good().replace(
            "Contract:\n- Request: GET /orders/today\n- Response: 200, body { orders: list of Order as D3 }, open orders first, done orders last\n",
            "Contract:\n",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("I4: 'Contract:' is empty", r.stdout)

    def test_code_block_fails(self):
        text = good().replace("## Data model\n", "## Data model\n\n```sql\nCREATE TABLE orders (id uuid);\n```\n")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("code block found", r.stdout)

    def test_unclosed_fence_fails(self):
        r = run("-", stdin=good() + "\n```mermaid\nflowchart LR\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("never closed", r.stdout)

    def test_placeholder_fails(self):
        r = run("-", stdin=good().replace("### C3. Hosted database", "### C3. <component name>"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("template placeholder left in", r.stdout)

    def test_path_parameter_is_not_a_placeholder(self):
        r = run(str(GOOD))
        self.assertIn("/orders/{id}", good())
        self.assertNotIn("placeholder", r.stdout)


class StyleTests(unittest.TestCase):
    def test_emoji_fails(self):
        r = run("-", stdin=good().replace("## Overview\n", "## Overview\n\nShips fast \U0001F680\n", 1))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("emoji found", r.stdout)

    def test_exclamation_warns(self):
        r = run("-", stdin=good().replace("## Overview\n", "## Overview\n\nThis is simple!\n", 1))
        self.assertIn("exclamation mark found", r.stdout)


class ReferenceTests(unittest.TestCase):
    def test_talks_to_unknown_component_fails(self):
        r = run("-", stdin=good().replace("Talks to: C1, C3 through I6", "Talks to: C1, C4 through I6"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("C2: 'Talks to:' names C4, which does not exist", r.stdout)

    def test_talks_to_unknown_interface_fails(self):
        r = run("-", stdin=good().replace("Talks to: C1, C3 through I6", "Talks to: C1, C3 through I9"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("C2: 'Talks to:' names I9, which does not exist", r.stdout)

    def test_between_unknown_component_fails(self):
        r = run("-", stdin=good().replace("Between: C2 and C3", "Between: C2 and C8"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("I6: 'Between:' names C8, which does not exist", r.stdout)

    def test_between_without_component_fails(self):
        r = run("-", stdin=good().replace("Between: C2 and C3", "Between: the server and the database"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("I6: 'Between:' must name at least one component", r.stdout)

    def test_between_outside_system_by_name_passes(self):
        r = run("-", stdin=good().replace("Between: C2 and C3", "Between: C2 and outside: the database service"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_owned_by_unknown_component_fails(self):
        text = good().replace("Relations: belongs to one D3\nOwned by: C2", "Relations: belongs to one D3\nOwned by: C5")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("D4: 'Owned by:' names C5, which does not exist", r.stdout)

    def test_owned_by_two_components_fails(self):
        text = good().replace("Relations: belongs to one D3\nOwned by: C2", "Relations: belongs to one D3\nOwned by: C2, C3")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("D4: 'Owned by:' must name exactly one component", r.stdout)

    def test_relation_to_unknown_entity_fails(self):
        r = run("-", stdin=good().replace("Relations: belongs to one D3", "Relations: belongs to one D7"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("D4: 'Relations:' names D7, which does not exist", r.stdout)

    def test_errors_without_e_id_fails(self):
        text = good().replace(
            "- E2.1: no orders today -> 200 with an empty list",
            "- no orders today -> 200 with an empty list",
        ).replace("- (technical): not signed in -> 401\n\n### I5.", "\n### I5.")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("I4: 'Errors:' must cite the spec E ID", r.stdout)

    def test_one_uncited_error_bullet_fails(self):
        text = good().replace(
            "- (technical): not signed in -> 401\n\n### I5.",
            "- (technical): not signed in -> 401\n- request takes too long -> 504\n\n### I5.",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("I4: 'Errors:' must cite the spec E ID each error handles, mark it (technical), or be None: - request takes too long -> 504", r.stdout)
        self.assertEqual(r.stdout.count("ERROR:"), 1, r.stdout)

    def test_covers_with_free_text_fails(self):
        r = run("-", stdin=good().replace("Covers: F1, F2\n", "Covers: F1, all the data\n"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("C3: 'Covers:' has 'all the data'", r.stdout)

    def test_built_with_without_source_fails(self):
        r = run("-", stdin=good().replace("Built with: the hosted database chosen in the spec (from spec)", "Built with: a managed database"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("C3: 'Built with:' has no source", r.stdout)

    def test_built_with_decision_record_passes(self):
        text = good().replace(
            "Built with: the hosted database chosen in the spec (from spec)",
            "Built with: HostDB (record: decisions/0002-database.md)",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_untagged_limit_fails(self):
        r = run("-", stdin=good().replace("Volumes: two accounts and about 40 orders a week (you said)", "Volumes: about 40 orders a week"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Volumes:' has no source tag", r.stdout)

    def test_untagged_role_fails(self):
        text = good().replace("- The helper: create and list orders; cannot mark them done (from spec)", "- The helper: create and list orders")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Roles:': line has no source tag", r.stdout)

    def test_untagged_choice_fails(self):
        r = run("-", stdin=good().replace("- \"Today\" means the shop's local date, not the server's (you said).", "- \"Today\" means the shop's local date."))
        self.assertEqual(r.returncode, 1)
        self.assertIn("choice has no tag", r.stdout)

    def test_screen_ids_pass_with_screens_file(self):
        text = good().replace("Source screens: none", "Source screens: SCREENS.md, status Final").replace(
            "Built with: the web framework chosen in the spec, pages rendered on the server (from spec)",
            "Built with: the web framework chosen in the spec, pages rendered on the server (from spec)\nScreens: SC1, SC2, SC3",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("WARN", r.stdout)

    def test_screen_ids_without_screens_file_warn(self):
        text = good().replace(
            "Built with: the web framework chosen in the spec, pages rendered on the server (from spec)",
            "Built with: the web framework chosen in the spec, pages rendered on the server (from spec)\nScreens: SC1",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: C1: 'Screens:' names screens, but 'Source screens:' is none", r.stdout)

    def test_unusual_kind_warns(self):
        r = run("-", stdin=good().replace("Kind: outside API", "Kind: socket"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: I6: 'Kind:' is 'socket'", r.stdout)

    def test_field_without_required_warns(self):
        r = run("-", stdin=good().replace("- phone: string, optional", "- phone: string"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: D2: field should read", r.stdout)


class FinalRuleTests(unittest.TestCase):
    def test_suggestion_in_final_fails(self):
        r = run("-", stdin=good().replace("Kind: outside API", "Kind: Suggestion (your call): outside API"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("Final design still has 'Suggestion (your call):'", r.stdout)

    def test_open_decision_in_final_fails(self):
        r = run("-", stdin=good().replace("Open decisions: None", "Open decisions: refresh or polling"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Open decisions:' must be None", r.stdout)

    def test_waiting_on_tech_picker_in_final_fails(self):
        r = run("-", stdin=good().replace("Waiting on tech-picker: None", "Waiting on tech-picker: Hosting"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Waiting on tech-picker:' must be None", r.stdout)

    def test_spec_change_in_final_fails(self):
        r = run("-", stdin=good().replace("Spec changes needed: None", "Spec changes needed: an edge case for a wrong password"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Spec changes needed:' must be None", r.stdout)

    def test_not_covered_in_final_fails(self):
        r = run("-", stdin=good().replace("Not covered: None", "Not covered: AC2.2"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Not covered:' must be None", r.stdout)

    def test_unknown_in_final_fails(self):
        r = run("-", stdin=good().replace("Uptime: Not needed: used during shop hours only, no target in the spec (you said)", "Uptime: Unknown: no target yet"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("Final design has 'Unknown:' in '## Limits and operations'", r.stdout)

    def test_still_to_research_may_stay_in_final(self):
        r = run("-", stdin=good().replace("Still to research: None", "Still to research: the backup retention period, on the provider's docs page"))
        self.assertEqual(r.returncode, 0, r.stdout)


class CoverageTests(unittest.TestCase):
    def test_uncovered_criterion_fails_with_spec(self):
        r = run("-", "--spec", str(SPEC), stdin=good().replace("- AC2.1: C1, C2, I4\n", ""))
        self.assertEqual(r.returncode, 1)
        self.assertIn("spec AC2.1 is neither in '## Coverage' nor listed under 'Not covered:'", r.stdout)

    def test_uncovered_item_fails_with_spec(self):
        r = run("-", "--spec", str(SPEC), stdin=good().replace("- F2: C1, C2, C3, I4, I5\n", ""))
        self.assertEqual(r.returncode, 1)
        self.assertIn("spec F2 is neither in '## Coverage'", r.stdout)

    def test_gap_listed_under_not_covered_passes_in_draft(self):
        text = as_draft(good()).replace("- AC2.2: C1, C2, I5\nNot covered: None", "Not covered: AC2.2 (waits on the mark-done choice)")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_cited_id_not_in_spec_fails(self):
        r = run("-", "--spec", str(SPEC), stdin=good().replace("Covers: F1, F2\n", "Covers: F1, F2, AC3.1\n"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("C3 'Covers:' cites AC3.1, which is not in the spec", r.stdout)

    def test_cited_edge_case_not_in_spec_fails(self):
        r = run("-", "--spec", str(SPEC), stdin=good().replace("- E1.2: phone empty", "- E1.7: phone empty"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("I2 'Errors:' cites E1.7, which is not in the spec", r.stdout)

    def test_final_design_with_draft_spec_fails(self):
        spec = SPEC.read_text(encoding="utf-8").replace("Spec status: Final", "Spec status: Draft")
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d) / "SPEC.md"
            tmp.write_text(spec, encoding="utf-8")
            r = run(str(GOOD), "--spec", str(tmp))
            self.assertEqual(r.returncode, 1)
            self.assertIn("a Final design needs a Final spec", r.stdout)
            r = run("-", "--spec", str(tmp), stdin=as_draft(good()))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("WARN: the spec is 'Draft', not Final", r.stdout)

    def test_coverage_names_missing_component_fails(self):
        r = run("-", stdin=good().replace("- AC2.2: C1, C2, I5", "- AC2.2: C1, C9, I5"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("Coverage: AC2.2 names C9, which does not exist", r.stdout)

    def test_coverage_without_component_fails(self):
        r = run("-", stdin=good().replace("- AC2.2: C1, C2, I5", "- AC2.2: I5"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("Coverage: AC2.2 names no component", r.stdout)

    def test_coverage_mismatch_warns(self):
        text = good().replace("- AC2.2: C1, C2, I5", "- AC2.2: C1, C2, I4, I5").replace(
            "Covers: F1, F2, S1.1, S1.2, S2.1, AC1.1, AC1.2, AC1.3, AC2.1, AC2.2, E1.1, E1.2\n",
            "Covers: F1, S1.1, S1.2, AC1.1, AC1.2, AC1.3, AC2.1, E1.1, E1.2\n",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: Coverage: AC2.2 names C2, but C2's 'Covers:' lists neither AC2.2 nor F2", r.stdout)


class OpenQuestionListTests(unittest.TestCase):
    LIST = "Spec changes needed:\n1. Add an edge case for a wrong password under F1.\n2. Add a role rule for staff.\n"

    def test_numbered_spec_changes_in_draft_passes(self):
        r = run("-", stdin=as_draft(good()).replace("Spec changes needed: None\n", self.LIST))
        self.assertNotIn("'Spec changes needed:' is empty", r.stdout)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_numbered_spec_changes_in_final_fails(self):
        r = run("-", stdin=good().replace("Spec changes needed: None\n", self.LIST))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("'Spec changes needed:' must be None", r.stdout)

    def test_label_with_nothing_below_is_empty(self):
        r = run("-", stdin=as_draft(good()).replace("Spec changes needed: None\n", "Spec changes needed:\n"))
        self.assertIn("'Spec changes needed:' is empty", r.stdout)


class UsageTests(unittest.TestCase):
    def test_no_arguments(self):
        self.assertEqual(run().returncode, 2)

    def test_spec_flag_without_path(self):
        self.assertEqual(run(str(GOOD), "--spec").returncode, 2)

    def test_too_many_arguments(self):
        self.assertEqual(run(str(GOOD), str(BAD)).returncode, 2)

    def test_missing_file(self):
        self.assertEqual(run(str(FIXTURES / "does_not_exist.md")).returncode, 2)

    def test_missing_spec_file(self):
        self.assertEqual(run(str(GOOD), "--spec", str(FIXTURES / "does_not_exist.md")).returncode, 2)

    def test_not_a_design(self):
        self.assertEqual(run("-", stdin="just some notes\n").returncode, 2)

    def test_input_is_not_modified(self):
        before = GOOD.read_bytes()
        run(str(GOOD), "--spec", str(SPEC))
        self.assertEqual(GOOD.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
