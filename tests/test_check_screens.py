"""Tests for skills/screen-flow/scripts/check_screens.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "screen-flow"
SCRIPT = SKILL / "scripts" / "check_screens.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GOOD = FIXTURES / "screens_good_final.md"
# Written in the v2.3 shape (Navigation after Screens, every field and section present). Still accepted.
LEGACY = FIXTURES / "screens_legacy_final.md"
BAD = FIXTURES / "screens_bad_many_faults.md"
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


def legacy():
    return LEGACY.read_text(encoding="utf-8")


def as_draft(text):
    return text.replace("Screens status: Final", "Screens status: Draft")


class GoodInputTests(unittest.TestCase):
    def test_good_final_passes_clean(self):
        r = run(str(GOOD))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_good_final_with_spec_passes_clean(self):
        r = run(str(GOOD), "--spec", str(SPEC))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_legacy_final_still_passes_with_nudges(self):
        r = run(str(LEGACY), "--spec", str(SPEC))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: no 'Next:' line", r.stdout)
        self.assertIn("WARN: 8 line(s) say only 'None' or 'Not needed'", r.stdout)
        self.assertIn("WARN: 4 screens and no map", r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 3 warnings)", r.stdout)

    def test_stdin_input(self):
        r = run("-", "--spec", str(SPEC), stdin=legacy())
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_outer_fence_is_allowed(self):
        r = run("-", stdin="```\n" + legacy() + "```\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_draft_may_hold_open_items(self):
        text = as_draft(legacy()).replace(
            "Open decisions: None", "Open decisions: whether the helper may mark orders done"
        ).replace(
            "Suggestions not yet accepted: None", "Suggestions not yet accepted: Suggestion (your call): an order details screen"
        ).replace("Not covered: None", "Not covered: S2.1")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_final_needs_no_spec_changes(self):
        text = legacy().replace("Spec changes needed: None", "Spec changes needed: 1. Add a wrong-password edge case under F1.")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("Spec changes needed:", r.stdout)

    def test_open_questions_labels_are_each_optional(self):
        r = run("-", stdin=legacy().replace("Spec changes needed: None\n", ""))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_open_questions_with_no_labels_fails(self):
        text = legacy().replace("Open decisions: None\nSuggestions not yet accepted: None\nSpec changes needed: None\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("'## Open questions' holds none of its labels", r.stdout)

    def test_chat_steps_and_end_screen(self):
        text = legacy().replace(
            "- Go back to all orders -> SC2\n",
            "- Go back to all orders -> SC2\n- Say goodbye -> SC5\n",
        ).replace(
            "## Navigation\n",
            "### SC5. Goodbye\n\nWho sees it: The baker\nCovers: S2.1\nShows: the bot says the day is set.\n"
            "Actions: None\nEmpty state: Not needed: it is one message.\nError states: None\nReached from: SC4\n\n"
            "## Navigation\n",
        ).replace("- SC4 -> SC2: go back to all orders\n", "- SC4 -> SC2: go back to all orders\n- SC4 -> SC5: say goodbye\n"
        ).replace("- S2.1: SC4", "- S2.1: SC4, SC5")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: SC5: no actions", r.stdout)


class ScreenFieldTests(unittest.TestCase):
    def test_missing_label_fails(self):
        text = legacy().replace("Covers: S2.1, AC2.1, AC2.2, E2.1\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC4: missing 'Covers:'", r.stdout)

    def test_empty_and_error_states_and_reached_from_are_optional(self):
        text = legacy().replace("Empty state: E2.1 No orders today: the page says \"No orders for today\".\n", "").replace(
            "Error states: None\nReached from: SC2\n\n## Navigation", "\n## Navigation"
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("SC4: missing", r.stdout)

    def test_empty_actions_fails(self):
        text = legacy().replace("Actions:\n- Sign in -> SC2\n", "Actions:\n")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC1: 'Actions:' is empty", r.stdout)

    def test_action_without_target_fails(self):
        text = legacy().replace("- Choose \"New order\" -> SC3", "- Choose \"New order\"")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC2: action 'Choose \"New order\"' must say where it leads", r.stdout)

    def test_action_to_unknown_screen_fails(self):
        text = legacy().replace("- Choose \"Today\" -> SC4", "- Choose \"Today\" -> SC9")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC2: an action leads to SC9, which does not exist", r.stdout)

    def test_result_naming_unknown_screen_fails(self):
        text = legacy().replace("- Cancel -> SC2: nothing is saved.", "- Cancel -> nothing is saved, back to SC9")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC3: an action names SC9, which does not exist", r.stdout)

    def test_bad_heading_fails(self):
        text = legacy().replace("### SC4. Today", "### Today page")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("screen heading must be '### SC<number>. <name>'", r.stdout)

    def test_duplicate_id_fails(self):
        text = legacy().replace("### SC4. Today", "### SC3. Today")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("duplicate screen ID SC3", r.stdout)

    def test_bad_cover_ref_fails(self):
        text = legacy().replace("Covers: S2.1, AC2.1, AC2.2, E2.1", "Covers: the today page")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC4: 'Covers:' has 'the today page'", r.stdout)

    def test_error_without_e_id_or_label_warns(self):
        text = legacy().replace(
            " and does not save. (you accepted my suggestion)", " and does not save."
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: SC3: error state 'No item entered", r.stdout)

    def test_inline_error_list_fails(self):
        text = legacy().replace("Error states: None\nReached from: SC2\n\n## Navigation", "Error states: it breaks\nReached from: SC2\n\n## Navigation")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC4: put each error on its own line", r.stdout)


class NavigationTests(unittest.TestCase):
    def test_unreachable_screen_fails(self):
        text = legacy().replace("- Choose \"Today\" -> SC4\n", "").replace("- SC2 -> SC4: choose \"Today\"\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC4 cannot be reached from '## Start'", r.stdout)

    def test_navigation_to_unknown_screen_fails(self):
        text = legacy().replace("- SC2 -> SC4: choose \"Today\"", "- SC2 -> SC7: choose \"Today\"")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Navigation: 'SC2 -> SC7' names SC7, which does not exist", r.stdout)

    def test_bad_navigation_line_fails(self):
        text = legacy().replace("- SC1 -> SC2: sign in", "- sign in takes you to the list")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("navigation line must be '- SC1 -> SC2: <action>'", r.stdout)

    def test_action_missing_from_navigation_warns(self):
        text = legacy().replace("- SC2 -> SC4: choose \"Today\"\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: SC2: an action leads to SC4, but '## Navigation' has no 'SC2 -> SC4' line", r.stdout)

    def test_navigation_without_action_warns(self):
        text = legacy().replace("- SC4 -> SC2: go back to all orders", "- SC4 -> SC2: go back to all orders\n- SC1 -> SC4: sign in")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: Navigation: 'SC1 -> SC4' has no matching action on SC1", r.stdout)

    def test_reached_from_mismatch_warns(self):
        text = legacy().replace("Reached from: SC1, SC3, SC4", "Reached from: SC1, SC3")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: SC2: SC4 leads here but is missing from 'Reached from:'", r.stdout)

    def test_start_without_screen_fails(self):
        text = legacy().replace("- The helper: SC1 Sign in, then SC2 Order list", "- The helper: the sign-in page")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Start: 'The helper' names no screen", r.stdout)

    def test_start_unknown_screen_fails(self):
        text = legacy().replace("- The helper: SC1 Sign in", "- The helper: SC8 Sign in")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Start: SC8 does not exist", r.stdout)


class CoverageTests(unittest.TestCase):
    def test_uncovered_story_fails_with_spec(self):
        text = legacy().replace("Covers: S2.1, AC2.1, AC2.2, E2.1", "Covers: AC2.1, AC2.2, E2.1").replace("- S2.1: SC4\n", "")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("spec S2.1 is not served by any screen", r.stdout)

    def test_unserved_story_listed_as_not_covered_warns_in_draft(self):
        text = as_draft(legacy()).replace("Covers: S2.1, AC2.1, AC2.2, E2.1", "Covers: AC2.1, AC2.2, E2.1").replace(
            "- S2.1: SC4\n", ""
        ).replace("Not covered: None", "Not covered: S2.1")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: spec S2.1 is not served by any screen; listed under 'Not covered:'", r.stdout)

    def test_unserved_story_not_listed_fails_in_draft(self):
        text = as_draft(legacy()).replace("Covers: S2.1, AC2.1, AC2.2, E2.1", "Covers: AC2.1, AC2.2, E2.1").replace(
            "- S2.1: SC4\n", ""
        )
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ERROR: spec S2.1 is not served by any screen", r.stdout)

    def test_ref_not_in_spec_fails(self):
        text = legacy().replace("Covers: S2.1, AC2.1, AC2.2, E2.1", "Covers: S2.1, AC2.1, AC2.2, E2.1, AC2.9")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC4: cites AC2.9, which is not in the spec", r.stdout)

    def test_error_state_e_id_not_in_spec_fails(self):
        text = legacy().replace("- E1.1 Pickup date in the past", "- E1.7 Pickup date in the past")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC3: cites E1.7, which is not in the spec", r.stdout)

    def test_coverage_row_not_in_spec_fails(self):
        text = legacy().replace("- S2.1: SC4", "- S2.1: SC4\n- S3.1: SC4")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Coverage: S3.1 is not in the spec", r.stdout)

    def test_uncited_edge_case_warns(self):
        text = legacy().replace("Covers: S1.1, S1.2, AC1.2, AC1.3, E1.2", "Covers: S1.1, S1.2, AC1.2, AC1.3").replace(
            "marked \"no phone\" (E1.2).", "marked \"no phone\"."
        )
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: spec E1.2 is not cited by any screen", r.stdout)

    def test_unknown_role_warns(self):
        text = legacy().replace("Who sees it: The baker, The helper\nCovers: S2.1", "Who sees it: The baker, The driver\nCovers: S2.1")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: SC4: 'Who sees it:' has 'The driver'", r.stdout)

    def test_role_without_start_line_warns(self):
        text = legacy().replace("- The helper: SC1 Sign in, then SC2 Order list\n", "")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: Start: spec role 'The helper' has no start line", r.stdout)

    def test_coverage_names_missing_screen_fails(self):
        text = legacy().replace("- S2.1: SC4", "- S2.1: SC40")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Coverage: S2.1 names SC40, which does not exist", r.stdout)

    def test_coverage_mismatch_warns(self):
        text = legacy().replace("- S2.1: SC4", "- S2.1: SC2, SC4")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: Coverage: S2.1 names SC2", r.stdout)

    def test_missing_coverage_row_fails_in_final(self):
        text = legacy().replace("- S2.1: SC4\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ERROR: Coverage: S2.1 is served by SC4 but missing from '## Coverage'", r.stdout)

    def test_missing_coverage_row_warns_in_draft(self):
        text = as_draft(legacy()).replace("- S2.1: SC4\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: Coverage: S2.1 is served by SC4 but missing from '## Coverage'", r.stdout)

    def test_final_with_draft_spec_fails(self):
        spec = SPEC.read_text(encoding="utf-8").replace("Spec status: Final", "Spec status: Draft")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "SPEC.md"
            path.write_text(spec, encoding="utf-8")
            r = run(str(LEGACY), "--spec", str(path))
            self.assertEqual(r.returncode, 1)
            self.assertIn("a Final screens file needs a Final spec", r.stdout)
            r = run("-", "--spec", str(path), stdin=as_draft(legacy()))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("WARN: the spec is 'Draft'", r.stdout)


class FinalRuleTests(unittest.TestCase):
    def test_suggestion_in_final_fails(self):
        text = legacy().replace("(you accepted my suggestion)\nReached from: Start", "Suggestion (your call):\nReached from: Start")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Final screens file still has 'Suggestion (your call):'", r.stdout)

    def test_not_covered_in_final_fails(self):
        text = legacy().replace("Not covered: None", "Not covered: S1.2")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Not covered:' must be None", r.stdout)

    def test_open_decision_in_final_fails(self):
        text = legacy().replace("Open decisions: None", "Open decisions: whether the helper sees Today")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Open decisions:' must be None", r.stdout)


class StyleTests(unittest.TestCase):
    def test_code_block_fails(self):
        text = legacy().replace("## Coverage", "```\n<button>Save</button>\n```\n\n## Coverage")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("code block found", r.stdout)

    def test_placeholder_fails(self):
        text = legacy().replace("Shows: places for", "Shows: <what is on the screen> places for")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("template placeholder left in", r.stdout)

    def test_em_dash_fails(self):
        text = legacy().replace("Only today's orders, each", "Only today's orders — each")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("em or en dash found", r.stdout)

    def test_visual_design_warns(self):
        text = legacy().replace("Orders marked done are at the bottom", "Orders marked done are grey, in a smaller font, at the bottom")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("looks like visual design or code", r.stdout)


class StructureTests(unittest.TestCase):
    def test_missing_section_fails(self):
        nav = legacy().split("## Navigation")[1].split("## Coverage")[0]
        r = run("-", stdin=legacy().replace("## Navigation" + nav, ""))
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing section '## Navigation'", r.stdout)

    def test_optional_sections_may_be_left_out(self):
        text = legacy().split("## Coverage")[0]
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_sections_out_of_order_fail(self):
        nav = legacy().split("## Navigation")[1].split("## Coverage")[0]
        text = legacy().replace("## Navigation" + nav, "").replace("## Open questions", "## Navigation" + nav + "## Open questions")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("sections are out of order", r.stdout)

    def test_bad_status_value_fails(self):
        text = legacy().replace("Screens status: Final", "Screens status: Done")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Screens status:' must be Draft or Final", r.stdout)

    def test_missing_header_line_fails(self):
        text = legacy().replace("Source brief: IDEA_BRIEF.md, status Final\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing 'Source brief:' line", r.stdout)

    def test_many_faults_fixture_fails(self):
        r = run(str(BAD), "--spec", str(SPEC))
        self.assertEqual(r.returncode, 1)
        for msg in (
            "'Screens status:' must be Draft or Final",
            "SC3 cannot be reached from '## Start'",
            "spec S2.1 is not served by any screen",
            "no 'Next:' line",
        ):
            self.assertIn(msg, r.stdout)


class ReadabilityTests(unittest.TestCase):
    def test_empty_next_line_fails(self):
        text = good().replace("Next: build-planner, to split the spec and these screens into tasks.", "Next:")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("'Next:' is empty", r.stdout)

    def test_missing_next_line_warns(self):
        text = good().replace("Next: build-planner, to split the spec and these screens into tasks.\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: no 'Next:' line", r.stdout)

    def test_long_list_warns(self):
        extra = "".join(f"- Extra detail {n}.\n" for n in range(3))
        text = good().replace("- Orders marked done, at the bottom.\n", "- Orders marked done, at the bottom.\n" + extra)
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("has 5 items", r.stdout)
        text = text.replace("- Extra detail 2.\n", "- Extra detail 2.\n- Extra detail 3.\n")
        r = run("-", stdin=text)
        self.assertIn("WARN: SC4: 'Shows:' has 6 items; keep it to 5", r.stdout)

    def test_long_sentence_warns(self):
        long = "Shows: " + " ".join(["word"] * 26) + "."
        text = good().replace('Shows: places for name, phone, pickup date, and items, with "Save" and "Cancel".', long)
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("a sentence of 27 words; keep each under 25", r.stdout)

    def test_source_tags_do_not_count_toward_sentence_length(self):
        r = run(str(GOOD))
        self.assertNotIn("a sentence of", r.stdout)

    def test_none_only_lines_warn(self):
        text = good().replace("## Decision log", "## Open questions\n\nOpen decisions: None\n\n## Decision log")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: 1 line(s) say only 'None' or 'Not needed'", r.stdout)

    def test_draft_lists_open_items_and_gaps(self):
        text = as_draft(good()).replace(
            "## Decision log",
            "## Coverage\n\nNot covered: S2.1\n\n## Open questions\n\nOpen decisions: whether the helper sees Today\n\n## Decision log",
        ).replace("Covers: S2.1, E2.1", "Covers: E2.1")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("listed under 'Not covered:'", r.stdout)
        r = run("-", "--spec", str(SPEC), stdin=text.replace("Screens status: Draft", "Screens status: Final"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("'Open decisions:' must be None", r.stdout)


class MapTests(unittest.TestCase):
    MAP_EDGE = '  SC2 -->|"choose \'Today\'"| SC4\n'

    def test_map_flag_reproduces_the_fixture_map(self):
        r = run(str(GOOD), "--map")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("```mermaid\nflowchart TD\n"))
        self.assertIn(r.stdout.strip(), good())

    def test_map_flag_works_on_a_file_without_a_map(self):
        r = run(str(LEGACY), "--map")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('start -->|"The baker, The helper"| SC1', r.stdout)
        self.assertIn('SC2 -->|"choose \'New order\'"| SC3', r.stdout)

    def test_map_that_drifts_from_navigation_fails(self):
        r = run("-", stdin=good().replace(self.MAP_EDGE, ""))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("the map does not match '## Start' and '## Navigation' (missing SC2 -> SC4)", r.stdout)
        r = run("-", stdin=good().replace(self.MAP_EDGE, self.MAP_EDGE + "  SC4 --> SC3\n"))
        self.assertIn("extra SC4 -> SC3", r.stdout)

    def test_map_with_old_words_fails(self):
        r = run("-", stdin=good().replace("### SC4. Today", "### SC4. Today's orders"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("the map's words differ from what --map draws", r.stdout)
        r = run("-", stdin=good().replace("- SC1 -> SC2: sign in", "- SC1 -> SC2: sign in with the account"))
        self.assertIn("the map's words differ", r.stdout)

    def test_map_start_must_match(self):
        r = run("-", stdin=good().replace('start -->|"The baker, The helper"| SC1', 'start --> SC2'))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("start screens differ", r.stdout)

    def test_map_outside_navigation_fails(self):
        block = "```mermaid" + good().split("```mermaid")[1].split("```")[0] + "```\n"
        text = good().replace(block, "").replace("## Decision log", block + "\n## Decision log")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("the mermaid map goes under '## Navigation'", r.stdout)

    def test_two_maps_fail(self):
        block = "```mermaid" + good().split("```mermaid")[1].split("```")[0] + "```\n"
        r = run("-", stdin=good().replace(block, block + "\n" + block))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("more than one mermaid block", r.stdout)

    def test_unclosed_map_fails(self):
        text = good().replace("go back to all orders\"| SC2\n```", "go back to all orders\"| SC2\n")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("fenced block is never closed", r.stdout)

    def test_longer_outer_fence_holds_the_map(self):
        for fence in ("````", "~~~"):
            r = run("-", "--spec", str(SPEC), stdin=f"{fence}\n{good()}{fence}\n")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_small_flow_needs_no_map(self):
        text = (SKILL / "references" / "example.md").read_text(encoding="utf-8")
        screens = next(b for b in re.findall(r"```\n(.*?)```", text, re.S) if b.startswith("# SCREENS:"))
        r = run("-", stdin=screens)
        self.assertNotIn("no map", r.stdout)

    def test_map_with_spec_is_bad_usage(self):
        self.assertEqual(run(str(GOOD), "--map", "--spec", str(SPEC)).returncode, 2)


class OpenQuestionListTests(unittest.TestCase):
    LIST = "Spec changes needed:\n1. Add an edge case for a wrong password under F1.\n2. Add a role rule for staff.\n"

    def test_numbered_spec_changes_in_draft_passes(self):
        r = run("-", stdin=as_draft(legacy()).replace("Spec changes needed: None\n", self.LIST))
        self.assertNotIn("'Spec changes needed:' is empty", r.stdout)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_numbered_spec_changes_in_final_fails(self):
        r = run("-", stdin=legacy().replace("Spec changes needed: None\n", self.LIST))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("'Spec changes needed:' must be None", r.stdout)

    def test_label_with_nothing_below_is_empty(self):
        r = run("-", stdin=as_draft(legacy()).replace("Spec changes needed: None\n", "Spec changes needed:\n"))
        self.assertIn("'Spec changes needed:' is empty", r.stdout)


class UsageTests(unittest.TestCase):
    def test_no_args(self):
        self.assertEqual(run().returncode, 2)

    def test_spec_flag_without_value(self):
        self.assertEqual(run(str(LEGACY), "--spec").returncode, 2)

    def test_two_files(self):
        self.assertEqual(run(str(LEGACY), str(GOOD)).returncode, 2)

    def test_missing_file(self):
        self.assertEqual(run("does-not-exist.md").returncode, 2)

    def test_missing_spec_file(self):
        self.assertEqual(run(str(LEGACY), "--spec", "does-not-exist.md").returncode, 2)

    def test_not_a_screens_file(self):
        r = run("-", stdin="# Something else\n")
        self.assertEqual(r.returncode, 2)

    def test_does_not_modify_input(self):
        before = LEGACY.read_bytes()
        run(str(LEGACY), "--spec", str(SPEC))
        self.assertEqual(LEGACY.read_bytes(), before)


class SkillFileTests(unittest.TestCase):
    def test_reference_example_passes(self):
        text = (SKILL / "references" / "example.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```\n(.*?)```", text, re.S)
        spec = next(b for b in blocks if b.startswith("# SPEC:"))
        screens = next(b for b in blocks if b.startswith("# SCREENS:"))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "SPEC.md"
            path.write_text(spec, encoding="utf-8")
            r = run("-", "--spec", str(path), stdin=screens)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_template_structure_is_recognised(self):
        text = (SKILL / "templates" / "screens.md").read_text(encoding="utf-8")
        block = text.split("````\n", 1)[1].split("````", 1)[0]
        r = run("-", stdin=block)
        self.assertEqual(r.returncode, 1)
        self.assertIn("template placeholder left in", r.stdout)
        self.assertNotIn("missing section", r.stdout)
        self.assertNotIn("missing '", r.stdout)

    def test_description_length(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        desc = re.search(r"^description: (.*)$", text, re.M).group(1)
        self.assertLess(len(desc), 1536)
        self.assertLess(len(text.splitlines()), 500)


if __name__ == "__main__":
    unittest.main()
