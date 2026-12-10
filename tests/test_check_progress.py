"""Tests for skills/mvp-builder/scripts/check_progress.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "mvp-builder" / "scripts" / "check_progress.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GOOD = FIXTURES / "brief_build_progress.md"
SPEC = FIXTURES / "spec_good_final.md"

ITEM1 = "1. Take an order in one place (you said) (built: 2026-12-08)"
ITEM2 = "2. See what to bake each day (you said)"


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
    )


def good():
    return GOOD.read_text(encoding="utf-8")


def with_third_item(text, line="3. Print the list (you said)\n   Done when: I can print this week's orders\n"):
    return text.replace("\nLater, not now", "\n" + line + "\nLater, not now", 1)


class GoodInputTests(unittest.TestCase):
    def test_good_brief_passes_clean(self):
        r = run(str(GOOD))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_summary_lists_items_and_lists(self):
        out = run(str(GOOD)).stdout
        self.assertIn("First version: 2 items, 1 built", out)
        self.assertIn("[built 2026-12-08] Take an order in one place", out)
        self.assertIn("[to build] See what to bake each day", out)
        self.assertIn("Still to build: 2", out)
        self.assertIn("Later, not now: 2 items", out)
        self.assertIn("Not doing: 1 item\n", out)

    def test_stdin_input(self):
        r = run("-", stdin=good())
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("1 built", r.stdout)

    def test_fenced_brief_is_read(self):
        r = run("-", stdin="Decided: all.\n\n```\n" + good() + "```\n")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Not doing: 1 item", r.stdout)

    def test_matching_spec_passes(self):
        r = run(str(GOOD), "--spec", str(SPEC))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Spec status: Final", r.stdout)
        self.assertIn("F2. See what to bake each day", r.stdout)
        self.assertIn("0 warnings", r.stdout)

    def test_nothing_built_yet(self):
        r = run("-", stdin=good().replace(" (built: 2026-12-08)", ""))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("2 items, 0 built", r.stdout)
        self.assertIn("Still to build: 1, 2", r.stdout)

    def test_all_built(self):
        r = run("-", stdin=good().replace(ITEM2, ITEM2 + " (built: 2026-12-10)"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Still to build: None", r.stdout)

    def test_mark_in_resume_note_is_ignored(self):
        note = "\nRESUME NOTE (paste this at the start of your next chat)\nBrief status: Final\nFirst version: orders (built: 2026-12-08)\n"
        r = run("-", stdin=good() + note)
        self.assertEqual(r.returncode, 0, r.stdout)


class BuildMarkTests(unittest.TestCase):
    def test_malformed_mark(self):
        r = run("-", stdin=good().replace("(built: 2026-12-08)", "(built yesterday)"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("not in the form '(built: YYYY-MM-DD)'", r.stdout)

    def test_mark_without_date(self):
        r = run("-", stdin=good().replace("(built: 2026-12-08)", "(built)"))
        self.assertEqual(r.returncode, 1)

    def test_impossible_date(self):
        r = run("-", stdin=good().replace("(built: 2026-12-08)", "(built: 2026-13-40)"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("impossible date", r.stdout)

    def test_two_marks_on_one_item(self):
        r = run("-", stdin=good().replace(ITEM1, ITEM1 + " (built: 2026-12-09)"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("2 build marks", r.stdout)

    def test_mark_on_suggested_item(self):
        text = good().replace(ITEM2, "2. Suggestion (your call): See what to bake each day (built: 2026-12-10)")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("still a suggestion", r.stdout)

    def test_unagreed_item_warns(self):
        r = run("-", stdin=good().replace(ITEM2, "2. Not decided yet"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("not agreed yet", r.stdout)
        self.assertIn("[not agreed]", r.stdout)

    def test_mark_on_supporting_line(self):
        text = good().replace("   - name, phone, pickup date", "   - (built: 2026-12-08) name, phone, pickup date")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("numbered item line", r.stdout)

    def test_mark_in_later(self):
        text = good().replace("- taking payments (later:", "- taking payments (built: 2026-12-08) (later:")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("outside the first-version list (under 'Later, not now", r.stdout)

    def test_mark_in_plan(self):
        text = good().replace("3. Add the daily bake totals.", "3. Add the daily bake totals. (built: 2026-12-10)")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("plan items take '(done)'", r.stdout)

    def test_ticks_from_earlier_rounds_are_kept(self):
        # A person who chose 5 items builds 3 in round one and more later; old ticks stay valid.
        text = good().replace(ITEM2, ITEM2 + " (built: 2026-12-09)")
        for n in (3, 4, 5):
            text = with_third_item(
                text, f"{n}. Extra item {n} (you said){' (built: 2026-12-10)' if n < 5 else ''}\n   Done when: it works\n"
            )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("First version: 5 items, 4 built", r.stdout)
        self.assertIn("Still to build: 5", r.stdout)
        self.assertNotIn("ERROR", r.stdout)


class WarningTests(unittest.TestCase):
    def test_more_than_three_items_warns(self):
        text = with_third_item(good())
        text = with_third_item(text, "4. Email a weekly summary (you said)\n   Done when: I get it on Monday\n")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("first version has 4 items", r.stdout)

    def test_draft_brief_warns(self):
        r = run("-", stdin="DRAFT\n" + good())
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Brief status: Draft", r.stdout)
        self.assertIn("brief status is Draft", r.stdout)

    def test_note_status_wins(self):
        r = run("-", stdin=good() + "\nRESUME NOTE (paste this at the start of your next chat)\nBrief status: Parked\n")
        self.assertIn("Brief status: Parked", r.stdout)

    def test_item_without_done_when_warns(self):
        text = good().replace("   Done when: each morning I can see today's orders and their items\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("no 'Done when:' line", r.stdout)

    def test_later_without_revisit_warns(self):
        text = good().replace("- taking payments (later: revisit after one month of use)", "- taking payments")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("no revisit point: taking payments", r.stdout)

    def test_spec_item_count_mismatch_warns(self):
        r = run("-", "--spec", str(SPEC), stdin=with_third_item(good()))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("spec has 2 first-version items and the brief has 3", r.stdout)

    def test_spec_item_title_mismatch_warns(self):
        # Same count, different wording: F2 in the spec names something the brief doesn't.
        text = good().replace(ITEM2, "2. Print a weekly sales report (you said)")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("spec F2 is 'See what to bake each day' but brief item 2 is 'Print a weekly sales report'", r.stdout)
        self.assertNotIn("spec F1 is", r.stdout)

    def test_spec_titles_ignore_tags_case_and_punctuation(self):
        text = good().replace(ITEM2, "2. Suggestion (your call): see what to bake, each day. (built: 2026-12-10)")
        text = text.replace("Suggestion (your call): see", "see")
        r = run("-", "--spec", str(SPEC), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("spec F2 is", r.stdout)

    def test_draft_spec_warns(self):
        import tempfile

        with tempfile.TemporaryDirectory() as d:
            spec = Path(d) / "SPEC.md"
            spec.write_text(SPEC.read_text(encoding="utf-8").replace("Spec status: Final", "Spec status: Draft"))
            r = run(str(GOOD), "--spec", str(spec))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("spec is not Final", r.stdout)


class FailureTests(unittest.TestCase):
    def test_empty_first_version(self):
        start = good().index("1. Take an order")
        end = good().index("\nLater, not now")
        r = run("-", stdin=good()[:start] + good()[end:])
        self.assertEqual(r.returncode, 1)
        self.assertIn("nothing to build", r.stdout)

    def test_not_a_brief(self):
        r = run("-", stdin="# Some notes\n\nNothing here.\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("does not look like an Idea Brief", r.stderr)

    def test_missing_file(self):
        r = run(str(FIXTURES / "no_such_brief.md"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("cannot read input", r.stderr)

    def test_missing_spec_file(self):
        r = run(str(GOOD), "--spec", str(FIXTURES / "no_such_spec.md"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("cannot read spec", r.stderr)

    def test_no_arguments(self):
        self.assertEqual(run().returncode, 2)

    def test_spec_flag_without_value(self):
        self.assertEqual(run(str(GOOD), "--spec").returncode, 2)

    def test_too_many_arguments(self):
        self.assertEqual(run(str(GOOD), str(SPEC)).returncode, 2)

    def test_input_not_modified(self):
        before = GOOD.read_bytes()
        run(str(GOOD), "--spec", str(SPEC))
        self.assertEqual(GOOD.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
