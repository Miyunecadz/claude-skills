"""Tests for skills/idea-check/scripts/check_idea_check.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "idea-check"
SCRIPT = SKILL / "scripts" / "check_idea_check.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GOOD = FIXTURES / "idea_check_good_final.md"
DRAFT = FIXTURES / "idea_check_good_draft.md"
BAD = FIXTURES / "idea_check_bad_many_faults.md"

ACCEPTED = "Recommendation: Adapt an existing tool (A2) (you accepted my suggestion)"
SUGGESTED = "Recommendation: Suggestion (your call): Adapt an existing tool (A2)"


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
    return text.replace("Check status: Final", "Check status: Draft").replace(ACCEPTED, SUGGESTED)


def replace_line(text, prefix, new):
    return "\n".join(new if ln.startswith(prefix) else ln for ln in text.splitlines()) + "\n"


def drop_alternatives(text):
    start = text.index("### A1.")
    end = text.index("## Signs of demand")
    return text[:start] + "None found: nothing close turned up.\n\n" + text[end:]


class GoodInputTests(unittest.TestCase):
    def test_good_final_passes_clean(self):
        r = run(str(GOOD))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_good_draft_passes_clean(self):
        r = run(str(DRAFT))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_stdin_input(self):
        r = run("-", stdin=good())
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_outer_fence_is_allowed(self):
        r = run("-", stdin="```\n" + good() + "```\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_draft_with_suggestion_passes(self):
        r = run("-", stdin=as_draft(good()))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_draft_not_decided_yet_passes(self):
        text = replace_line(as_draft(good()), "Recommendation:", "Recommendation: Not decided yet")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_build_it_needs_no_alternative_reference(self):
        text = replace_line(good(), "Recommendation:", "Recommendation: Build it (you said)")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_none_found_alternatives_pass(self):
        text = replace_line(drop_alternatives(good()), "Recommendation:", "Recommendation: Build it (you said)")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_id_gaps_pass(self):
        r = run("-", stdin=good().replace("### A3.", "### A5."))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_unknown_cost_passes(self):
        text = re.sub(r"^Cost: .*$", "Cost: Unknown: check the pricing page", good(), count=1, flags=re.M)
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_not_checked_with_no_assumption_passes(self):
        text = replace_line(good(), "Riskiest assumption:", "Riskiest assumption: None found (you accepted my suggestion)")
        text = replace_line(text, "Assumption holds:", "Assumption holds: Not checked. No assumption needed checking.")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_changes_no_passes(self):
        r = run("-", stdin=replace_line(good(), "Goal or first version changes:", "Goal or first version changes: No"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_draft_rethink_not_decided_passes(self):
        text = replace_line(as_draft(good()), "Recommendation:", "Recommendation: Suggestion (your call): Rethink first")
        text = replace_line(text, "Goal or first version changes:", "Goal or first version changes: Not decided yet")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("must be Yes", r.stdout)

    def test_draft_use_existing_not_decided_does_not_warn(self):
        text = replace_line(as_draft(good()), "Recommendation:", "Recommendation: Suggestion (your call): Use an existing tool (A1)")
        text = replace_line(text, "Goal or first version changes:", "Goal or first version changes: Not decided yet")
        r = run("-", stdin=text)
        self.assertNotIn("usually changes the first version", r.stdout)

    def test_example_in_skill_matches_fixture(self):
        example = (SKILL / "references" / "example.md").read_text(encoding="utf-8")
        body = re.search(r"^```\n(.*?)^```$", example, re.S | re.M).group(1)
        self.assertEqual(body, good())

    def test_does_not_modify_input(self):
        before = GOOD.read_bytes()
        run(str(GOOD))
        self.assertEqual(GOOD.read_bytes(), before)


class FailingInputTests(unittest.TestCase):
    def assertFails(self, text, fragment):
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(fragment, r.stdout)

    def test_bad_fixture_fails(self):
        r = run(str(BAD))
        self.assertEqual(r.returncode, 1, r.stdout)
        for fragment in (
            "missing 'Searched:'",
            "A1 is used more than once",
            "'Cost:' needs",
            "demand item has no source tag",
            "'Assumption holds:' must start",
            "names A4",
            "use the brief's label",
            "Final file still holds a 'Suggestion (your call):'",
            "open decision",
            "em or en dash",
        ):
            self.assertIn(fragment, r.stdout)

    def test_template_fails(self):
        tpl = (SKILL / "templates" / "idea-check.md").read_text(encoding="utf-8")
        body = re.search(r"^```\n(.*?)^```$", tpl, re.S | re.M).group(1)
        self.assertFails(body, "template placeholder left in")

    def test_bad_status(self):
        self.assertFails(good().replace("Check status: Final", "Check status: Done"), "must be Draft or Final")

    def test_missing_status(self):
        self.assertFails(good().replace("Check status: Final\n", ""), "missing 'Check status:'")

    def test_missing_source_brief(self):
        self.assertFails(good().replace("Source brief: IDEA_BRIEF.md, status Final\n", ""), "missing 'Source brief:'")

    def test_missing_section(self):
        self.assertFails(good().replace("## Signs of demand", "## Demand"), "missing section '## Signs of demand'")

    def test_sections_out_of_order(self):
        text = good()
        demand = text[text.index("## Signs of demand"):text.index("## Verdict")]
        text = text.replace(demand, "")
        text = text.replace("## For IDEA_BRIEF.md", demand + "## For IDEA_BRIEF.md")
        self.assertFails(text, "out of order")

    def test_bad_alternative_heading(self):
        self.assertFails(good().replace("### A2. SignupBoard", "### Option 2: SignupBoard"), "must look like '### A1. <name>'")

    def test_duplicate_id(self):
        self.assertFails(good().replace("### A3.", "### A2."), "A2 is used more than once")

    def test_missing_alternative_label(self):
        self.assertFails(good().replace("Missing for you: reminders go", "Gaps: reminders go"), "A2: missing 'Missing for you:'")

    def test_unsourced_cost(self):
        text = good().replace(
            "Cost: free for up to 50 slots a month (checked: signupboard.example/pricing, 2026-12-12)",
            "Cost: free for up to 50 slots a month",
        )
        self.assertFails(text, "A2: 'Cost:' needs")

    def test_no_alternatives_and_no_none_found(self):
        text = good()
        text = text[:text.index("### A1.")] + text[text.index("## Signs of demand"):]
        self.assertFails(text, "no 'None found:' line")

    def test_untagged_demand(self):
        self.assertFails(good().replace("phoning members (from brief)", "phoning members"), "demand item has no source tag")

    def test_untagged_assumption(self):
        self.assertFails(good().replace("asked one by one (from brief)", "asked one by one"), "'Riskiest assumption:' needs a source tag")

    def test_not_checked_with_an_assumption_fails(self):
        text = replace_line(good(), "Assumption holds:", "Assumption holds: Not checked. Skipped.")
        self.assertFails(text, "only for a check whose 'Riskiest assumption:' is 'None found'")

    def test_bad_verdict_value(self):
        self.assertFails(replace_line(good(), "Recommendation:", "Recommendation: Go for it (you said)"), "'Recommendation:' must be one of")

    def test_final_with_suggested_verdict(self):
        self.assertFails(good().replace(ACCEPTED, SUGGESTED), "Final file: 'Recommendation:' is still a suggestion")

    def test_final_with_not_decided_yet(self):
        self.assertFails(replace_line(good(), "Recommendation:", "Recommendation: Not decided yet"), "still 'Not decided yet'")

    def test_verdict_without_person_tag(self):
        self.assertFails(replace_line(good(), "Recommendation:", "Recommendation: Adapt an existing tool (A2)"), "needs 'Suggestion (your call):' before it")

    def test_suggestion_with_person_tag(self):
        text = replace_line(as_draft(good()), "Recommendation:", SUGGESTED + " (you said)")
        self.assertFails(text, "carries a person's tag")

    def test_tool_verdict_without_reference(self):
        text = replace_line(good(), "Recommendation:", "Recommendation: Use an existing tool (you said)")
        self.assertFails(text, "must name the alternative")

    def test_tool_verdict_with_unknown_reference(self):
        self.assertFails(good().replace("Adapt an existing tool (A2)", "Adapt an existing tool (A9)"), "names A9")

    def test_note_label_instead_of_brief_label(self):
        self.assertFails(good().replace("Assumptions you agreed to:", "Assumptions agreed:"), "use the brief's label 'Assumptions you agreed to:'")

    def test_verified_fact_without_check(self):
        text = good().replace(
            "emails a reminder the day before (checked: signupboard.example/pricing, 2026-12-12)",
            "emails a reminder the day before",
        )
        self.assertFails(text, "a verified fact needs '(checked: source, date)'")

    def test_untagged_main_risk(self):
        self.assertFails(good().replace("watering day is missed. (you accepted my suggestion)", "watering day is missed."), "'Main risk' needs")

    def test_missing_changes_line(self):
        text = "\n".join(ln for ln in good().splitlines() if not ln.startswith("Goal or first version changes:")) + "\n"
        self.assertFails(text, "missing 'Goal or first version changes:'")

    def test_rethink_first_needs_changes_yes(self):
        text = replace_line(good(), "Recommendation:", "Recommendation: Rethink first (you said)")
        text = replace_line(text, "Goal or first version changes:", "Goal or first version changes: No")
        self.assertFails(text, "must be Yes")

    def test_code_block(self):
        self.assertFails(good() + "\n```\nnpm install signupboard\n```\n", "code block found")

    def test_emoji(self):
        self.assertFails(good().replace("Why: SignupBoard", "Why: \U0001F600 SignupBoard"), "emoji found")


class ChangesAnswerTests(unittest.TestCase):
    def test_changes_none_fails(self):
        r = run("-", stdin=replace_line(good(), "Goal or first version changes:", "Goal or first version changes: None"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("must start with Yes or No", r.stdout)


class WarningTests(unittest.TestCase):
    def assertWarns(self, text, fragment):
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn(fragment, r.stdout)

    def test_checked_without_date_warns(self):
        text = good().replace("(checked: rotapal.example/pricing, 2026-12-12)", "(checked: rotapal.example/pricing)")
        self.assertWarns(text, "without a date")

    def test_searched_without_date_warns(self):
        self.assertWarns(replace_line(good(), "Searched:", "Searched: rota tools on the web"), "'Searched:' has no date")

    def test_ids_out_of_order_warn(self):
        text = good().replace("### A1. RotaPal", "### A4. RotaPal")
        self.assertWarns(text, "not in order")

    def test_exclamation_warns(self):
        self.assertWarns(good().replace("with nothing to install.", "with nothing to install!"), "exclamation mark")

    def test_sales_word_warns(self):
        self.assertWarns(good().replace("Why: SignupBoard already", "Why: SignupBoard is a game-changer and already"), "avoid 'game-changer'")

    def test_use_existing_tool_with_no_change_warns(self):
        text = good().replace("Adapt an existing tool (A2)", "Use an existing tool (A2)")
        text = replace_line(text, "Goal or first version changes:", "Goal or first version changes: No")
        self.assertWarns(text, "usually changes the first version")

    def test_long_file_warns(self):
        self.assertWarns(good() + "\n" * 60, "keep it short")


class UsageTests(unittest.TestCase):
    def test_no_args(self):
        self.assertEqual(run().returncode, 2)

    def test_too_many_args(self):
        self.assertEqual(run(str(GOOD), str(DRAFT)).returncode, 2)

    def test_missing_file(self):
        self.assertEqual(run(str(FIXTURES / "nope.md")).returncode, 2)

    def test_not_an_idea_check(self):
        r = run("-", stdin="# SPEC: something\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("no '# IDEA CHECK:' title", r.stderr)


if __name__ == "__main__":
    unittest.main()
