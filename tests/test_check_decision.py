"""Tests for skills/tech-picker/scripts/check_decision.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "tech-picker"
SCRIPT = SKILL / "scripts" / "check_decision.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GOOD = FIXTURES / "decision_good_decided.md"


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
    )


def good():
    return GOOD.read_text(encoding="utf-8")


def as_proposed(text):
    return text.replace("Decision status: Decided", "Decision status: Proposed").replace(
        "Chosen: A. SheetBase (you accepted my suggestion)",
        "Chosen: Suggestion (your call): A. SheetBase",
    )


def drop_option_c(text):
    start = text.index("### C.")
    end = text.index("Left out:")
    return text[:start] + text[end:]


class GoodInputTests(unittest.TestCase):
    def test_good_decided_passes_clean(self):
        r = run(str(GOOD))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_stdin_input(self):
        r = run("-", stdin=good())
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_outer_fence_is_allowed(self):
        r = run("-", stdin="```\n" + good() + "```\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_proposed_with_suggestion_passes(self):
        r = run("-", stdin=as_proposed(good()))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_proposed_not_decided_yet_passes(self):
        text = as_proposed(good()).replace(
            "Chosen: Suggestion (your call): A. SheetBase", "Chosen: Not decided yet"
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_two_options_pass(self):
        r = run("-", stdin=drop_option_c(good()))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_unknown_costs_pass(self):
        text = re.sub(r"^Costs: .*$", "Costs: Unknown: check the pricing page", good(), count=1, flags=re.M)
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_also_affects_none_passes(self):
        text = "\n".join("Also affects: None" if ln.startswith("Also affects:") else ln for ln in good().splitlines()) + "\n"
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_other_area_passes(self):
        text = good().replace("Area: Data it keeps", "Area: Other: label printer").replace(
            "Data it keeps: orders", "Other: orders"
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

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

    def test_template_fails(self):
        tpl = (SKILL / "templates" / "decision-record.md").read_text(encoding="utf-8")
        body = re.search(r"^```\n(.*?)^```$", tpl, re.S | re.M).group(1)
        self.assertFails(body, "template placeholder left in")

    def test_bad_status(self):
        self.assertFails(good().replace("Decision status: Decided", "Decision status: Final"), "must be Proposed or Decided")

    def test_missing_status(self):
        self.assertFails(good().replace("Decision status: Decided\n", ""), "missing 'Decision status:'")

    def test_bad_area(self):
        self.assertFails(good().replace("Area: Data it keeps", "Area: Database"), "'Area:' must be")

    def test_missing_section(self):
        self.assertFails(good().replace("## About you", "## About the person"), "missing section '## About you'")

    def test_one_option(self):
        text = drop_option_c(good())
        start, end = text.index("### B."), text.index("Left out:")
        self.assertFails(text[:start] + text[end:], "compare 2 or 3")

    def test_four_options(self):
        extra = (
            "### D. Paper notebook\n\nWhat it is: a notebook.\nFits: no setup.\n"
            "Costs: 3 USD (you said)\nLimits: one copy only.\nDrawback: Ana can't see it.\n\n"
        )
        self.assertFails(good().replace("Left out:", extra + "Left out:"), "compare 2 or 3")

    def test_option_letters_out_of_order(self):
        self.assertFails(good().replace("### B. TableKit", "### D. TableKit"), "options are lettered")

    def test_unsourced_cost(self):
        text = good().replace(
            "Costs: free for 2 editors (checked: sheetbase.example/pricing, 2026-12-09)",
            "Costs: free for 2 editors",
        )
        self.assertFails(text, "option A: 'Costs:' needs")

    def test_missing_option_label(self):
        self.assertFails(good().replace("Drawback: the free plan fills up", "Downside: the free plan fills up"), "option B: missing 'Drawback:'")

    def test_decided_with_suggestion(self):
        text = good().replace(
            "Chosen: A. SheetBase (you accepted my suggestion)",
            "Chosen: Suggestion (your call): A. SheetBase",
        )
        self.assertFails(text, "Decided record")

    def test_decided_without_person_tag(self):
        text = good().replace("Chosen: A. SheetBase (you accepted my suggestion)", "Chosen: A. SheetBase")
        self.assertFails(text, "must end with '(you said)'")

    def test_decided_without_revisit(self):
        text = re.sub(r"^Revisit when: .*$", "Revisit when: None", good(), flags=re.M)
        self.assertFails(text, "'Revisit when:' needs a real trigger")

    def test_proposed_with_person_tag(self):
        text = good().replace("Decision status: Decided", "Decision status: Proposed")
        self.assertFails(text, "Proposed record")

    def test_chosen_letter_not_an_option(self):
        self.assertFails(good().replace("Chosen: A. SheetBase", "Chosen: E. SheetBase"), "not in '## Options'")

    def test_untagged_need(self):
        self.assertFails(good().replace("About 40 orders a week (from spec)", "About 40 orders a week"), "need has no source tag")

    def test_untagged_profile(self):
        self.assertFails(good().replace("Devices: Windows laptop, Android phone (you said)", "Devices: Windows laptop"), "'Devices:' has no source tag")

    def test_spec_line_wrong_area(self):
        self.assertFails(good().replace("\nData it keeps: orders", "\nStack: orders"), "must start with 'Data it keeps:'")

    def test_missing_also_affects(self):
        text = "\n".join(ln for ln in good().splitlines() if not ln.startswith("Also affects:")) + "\n"
        self.assertFails(text, "missing 'Also affects:'")

    def test_empty_also_affects(self):
        text = "\n".join("Also affects:" if ln.startswith("Also affects:") else ln for ln in good().splitlines()) + "\n"
        self.assertFails(text, "'Also affects:' is empty")

    def test_code_block(self):
        self.assertFails(good() + "\n```\nnpm install sheetbase\n```\n", "code block found")

    def test_missing_still_unknown(self):
        self.assertFails(good().replace("Still unknown: None\n", ""), "missing 'Still unknown:'")


class WarningTests(unittest.TestCase):
    def test_checked_without_date_warns(self):
        text = good().replace("(checked: sheetbase.example/pricing, 2026-12-09)", "(checked: sheetbase.example/pricing)", 1)
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("without a date", r.stdout)

    def test_long_record_warns(self):
        text = good().replace("Still unknown: None", "Still unknown: None\n" + "\n" * 60)
        r = run("-", stdin=text)
        self.assertIn("keep it to about one screen", r.stdout)


class UsageTests(unittest.TestCase):
    def test_no_args(self):
        self.assertEqual(run().returncode, 2)

    def test_missing_file(self):
        self.assertEqual(run(str(FIXTURES / "nope.md")).returncode, 2)

    def test_not_a_record(self):
        r = run("-", stdin="# SPEC: something\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("no '# Decision:' title", r.stderr)


if __name__ == "__main__":
    unittest.main()
