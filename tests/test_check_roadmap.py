"""Tests for skills/roadmap/scripts/check_roadmap.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "roadmap" / "scripts" / "check_roadmap.py"
EXAMPLE = ROOT / "skills" / "roadmap" / "references" / "example.md"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GOOD = FIXTURES / "roadmap_good_final.md"
BAD = FIXTURES / "roadmap_bad_many_faults.md"
# Fixtures from other skills, used read-only as the files in a project folder.
BRIEF = FIXTURES / "brief_build_progress.md"
DRAFT_BRIEF = FIXTURES / "good_draft.md"
PARKED_BRIEF = FIXTURES / "good_parked.md"
SPEC = FIXTURES / "spec_good_final.md"
TASKS = FIXTURES / "tasks_good_final.md"
DECISION = FIXTURES / "decision_good_decided.md"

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


def as_draft(text):
    return text.replace("Roadmap status: Final", "Roadmap status: Draft")


def where_section(output):
    """The pasteable part of --where output: from '## Where you are' to the 'Next:' line."""
    return output.split("\nAlso found:", 1)[0].rstrip() + "\n"


def example_roadmap():
    text = EXAMPLE.read_text(encoding="utf-8")
    blocks = re.findall(r"```\n(.*?)```", text, re.S)
    return next(b for b in blocks if b.startswith("# ROADMAP:"))


class Folder:
    """A temporary project folder filled from fixtures."""

    def __init__(self, brief=BRIEF, spec=SPEC, tasks=TASKS, decisions=(DECISION,), extra=None):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)
        if brief:
            self.write("IDEA_BRIEF.md", Path(brief).read_text(encoding="utf-8") if isinstance(brief, Path) else brief)
        if spec:
            self.write("SPEC.md", Path(spec).read_text(encoding="utf-8") if isinstance(spec, Path) else spec)
        if tasks:
            self.write("TASKS.md", Path(tasks).read_text(encoding="utf-8") if isinstance(tasks, Path) else tasks)
        for n, dec in enumerate(decisions, 1):
            text = Path(dec).read_text(encoding="utf-8") if isinstance(dec, Path) else dec
            self.write(f"decisions/{n:04d}-choice.md", text)
        for name, text in (extra or {}).items():
            self.write(name, text)

    def write(self, name, text):
        p = self.path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def where(self):
        return run("--where", str(self.path))

    def snapshot(self):
        return {str(p.relative_to(self.path)): p.read_bytes() for p in sorted(self.path.rglob("*")) if p.is_file()}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.tmp.cleanup()


def next_line(output):
    return next(ln for ln in output.splitlines() if ln.startswith("Next:"))


class GoodInputTests(unittest.TestCase):
    def test_good_final_passes_clean(self):
        r = run(str(GOOD))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_good_final_with_brief_passes_clean(self):
        r = run(str(GOOD), "--brief", str(BRIEF))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_stdin_input(self):
        r = run("-", "--brief", str(BRIEF), stdin=good())
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_outer_fence_is_allowed(self):
        r = run("-", stdin="```\n" + good() + "```\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_draft_may_hold_suggestions(self):
        text = as_draft(good()).replace(
            "Why this order: payments matter",
            "Why this order: Suggestion (your call): payments matter",
        ).replace("Revisit when: after one month of use (from brief)", "Revisit when: Not decided yet")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_first_version_only_passes(self):
        text = good().split("### P2.")[0] + "## Not doing\n\nNone\n"
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_example_roadmap_passes(self):
        r = run("-", stdin=example_roadmap())
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)

    def test_example_roadmap_matches_its_brief(self):
        brief = BRIEF.read_text(encoding="utf-8").replace(
            "- a text message when an order is ready",
            "- monthly sales totals (later: revisit after one month of use)\n"
            "- orders for the second shop (later: revisit when the second shop opens in spring)\n"
            "- a text message when an order is ready",
        )
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "IDEA_BRIEF.md"
            path.write_text(brief, encoding="utf-8")
            r = run("-", "--brief", str(path), stdin=example_roadmap())
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)


class ManyFaultsTests(unittest.TestCase):
    def test_bad_fixture_reports_each_fault(self):
        r = run(str(BAD), "--brief", str(BRIEF))
        self.assertEqual(r.returncode, 1)
        for msg in (
            "2 'Next:' lines found",
            "idea-check is optional",
            "no line for step 7 (build-planner)",
            "duplicate phase ID P2",
            "'Current phase:' is P4, which is not a phase",
            "every P1 item ends with its build mark",
            "P2 holds more than its labels and items",
            "P2: missing 'Revisit when:'",
            "comes after the current phase, so its items carry no build marks",
            "Final roadmap still has 'Suggestion (your call):'",
            "em or en dash found",
        ):
            self.assertIn(msg, r.stdout)


class StructureTests(unittest.TestCase):
    def test_missing_section_fails(self):
        text = good().split("## Not doing")[0]
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing section '## Not doing'", r.stdout)

    def test_sections_out_of_order_fail(self):
        head, rest = good().split("## Phases", 1)
        phases, notdoing = rest.split("## Not doing", 1)
        text = head + "## Not doing" + notdoing + "\n## Phases" + phases
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("sections are out of order", r.stdout)

    def test_bad_status_value_fails(self):
        r = run("-", stdin=good().replace("Roadmap status: Final", "Roadmap status: Done"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Roadmap status:' must be Draft or Final", r.stdout)

    def test_missing_current_phase_fails(self):
        r = run("-", stdin=good().replace("Current phase: P1\n", ""))
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing 'Current phase:' line", r.stdout)

    def test_bad_current_phase_fails(self):
        r = run("-", stdin=good().replace("Current phase: P1", "Current phase: first"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Current phase:' must be a phase ID", r.stdout)

    def test_first_phase_must_be_first_version(self):
        r = run("-", stdin=good().replace("### P1. First version", "### P1. Start"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("the first phase must be '### P1. First version'", r.stdout)

    def test_bad_phase_heading_fails(self):
        r = run("-", stdin=good().replace("### P3. Take payments", "### Phase 3: Take payments"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("phase heading must be '### P<number>. <name>'", r.stdout)

    def test_phase_number_gap_warns(self):
        r = run("-", stdin=good().replace("### P3. Take payments", "### P5. Take payments"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: phase numbers [1, 2, 5] have gaps", r.stdout)

    def test_not_doing_must_list_or_say_none(self):
        text = good().replace("- a customer-facing order page (from brief: orders stay by phone and in person)", "nothing much")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'## Not doing' must list", r.stdout)


class WhereSectionTests(unittest.TestCase):
    def test_no_next_line_fails(self):
        text = re.sub(r"\nNext: .*\n", "\n", good())
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no 'Next:' line", r.stdout)

    def test_next_must_name_a_skill(self):
        text = good().replace("Next: mvp-builder,", "Next: keep going,")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Next:' must start with one skill name", r.stdout)

    def test_next_without_reason_warns(self):
        text = re.sub(r"\nNext: .*\n", "\nNext: mvp-builder\n", good())
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: line", r.stdout)
        self.assertIn("should say why", r.stdout)

    def test_next_outside_where_section_fails(self):
        line = next_line(good())
        text = good().replace(line + "\n", "").replace("## Not doing\n", "## Not doing\n\n" + line + "\n")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("belongs under '## Where you are'", r.stdout)

    def test_wrong_skill_for_step_fails(self):
        text = good().replace("(brief-to-spec): SPEC.md", "(build-planner): SPEC.md")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("step 3 is brief-to-spec, not build-planner", r.stdout)

    def test_bad_step_line_fails(self):
        text = good().replace("- 3. Write the spec (brief-to-spec): SPEC.md, Final", "- spec done")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("step line must be", r.stdout)

    def test_steps_out_of_order_fail(self):
        a = "- 3. Write the spec (brief-to-spec): SPEC.md, Final\n"
        b = "- 4. Pick the build tools, optional (tech-picker): decisions/, 1 Decided\n"
        r = run("-", stdin=good().replace(a + b, b + a))
        self.assertEqual(r.returncode, 1)
        self.assertIn("steps are out of order", r.stdout)

    def test_unknown_status_warns(self):
        text = good().replace("SPEC.md, Final", "SPEC.md, mostly done")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: line 12: status 'mostly done'", r.stdout)


class RepeatedStepTests(unittest.TestCase):
    def test_step_listed_twice_fails(self):
        line = "- 3. Write the spec (brief-to-spec): SPEC.md, Final\n"
        r = run("-", stdin=good().replace(line, line + line.replace("Final", "Draft")))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("step 3 is listed twice", r.stdout)


class PhaseTests(unittest.TestCase):
    def test_later_phase_missing_why_fails(self):
        text = re.sub(r"Why this order: payments.*\n", "", good())
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("P3: missing 'Why this order:'", r.stdout)

    def test_later_phase_missing_items_fails(self):
        text = good().replace("Items:\n- taking payments\n", "")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("P3: missing 'Items:'", r.stdout)

    def test_later_phase_with_spec_detail_fails(self):
        text = good().replace(
            "Revisit when: after one month of use (from brief)",
            "Revisit when: after one month of use (from brief)\nAcceptance criteria: the card is charged",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("P3 holds more than its labels and items", r.stdout)

    def test_p1_item_without_mark_fails(self):
        text = good().replace("- See what to bake each day (not built yet)", "- See what to bake each day")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("every P1 item ends with its build mark", r.stdout)

    def test_loose_build_mark_fails(self):
        text = good().replace("(built: 2026-12-08)", "(built on 8 Dec)")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("build mark must be one '(built: YYYY-MM-DD)'", r.stdout)

    def test_later_phase_with_build_mark_fails(self):
        text = good().replace("- taking payments\n", "- taking payments (built: 2026-12-09)\n")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("P3 comes after the current phase", r.stdout)

    def test_current_later_phase_may_have_build_marks(self):
        text = good().replace("Current phase: P1", "Current phase: P2").replace(
            "- a text message when an order is ready\n", "- a text message when an order is ready (not built yet)\n"
        ).replace("- See what to bake each day (not built yet)", "- See what to bake each day (built: 2026-12-11)")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_current_later_phase_without_build_marks_fails(self):
        text = good().replace("Current phase: P1", "Current phase: P2").replace(
            "- See what to bake each day (not built yet)", "- See what to bake each day (built: 2026-12-11)"
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("P2 has started, so every item ends with its build mark", r.stdout)

    def test_current_phase_past_unbuilt_p1_fails(self):
        text = good().replace("Current phase: P1", "Current phase: P2").replace(
            "- a text message when an order is ready\n", "- a text message when an order is ready (not built yet)\n"
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("'See what to bake each day' in P1 is not built, but 'Current phase:' is P2", r.stdout)

    def test_more_than_three_p1_items_warns(self):
        text = good().replace(
            "- See what to bake each day (not built yet)\n",
            "- See what to bake each day (not built yet)\n- Print the list (not built yet)\n- Count the cakes (not built yet)\n",
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: P1 has 4 items; mvp-builder builds at most 3 per round", r.stdout)


class FinalAndStyleTests(unittest.TestCase):
    def test_suggestion_in_final_fails(self):
        text = good().replace("Why this order: payments", "Why this order: Suggestion (your call): payments")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Final roadmap still has 'Suggestion (your call):'", r.stdout)

    def test_not_decided_in_final_fails(self):
        text = good().replace("Revisit when: after one month of use (from brief)", "Revisit when: Not decided yet")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Final roadmap still has 'Not decided yet'", r.stdout)

    def test_code_block_fails(self):
        text = good().replace("## Not doing", "```\nnpm start\n```\n\n## Not doing")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("code block found", r.stdout)

    def test_placeholder_fails(self):
        text = good().replace("### P3. Take payments", "### P3. <short name for what this phase adds>")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("template placeholder left in", r.stdout)

    def test_exclamation_warns(self):
        text = good().replace("needs no money handling.", "needs no money handling!")
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("exclamation mark found", r.stdout)


class AgainstBriefTests(unittest.TestCase):
    def check(self, text, brief=BRIEF):
        return run("-", "--brief", str(brief), stdin=text)

    def test_later_item_missing_fails(self):
        text = good().split("### P3.")[0] + "## Not doing" + good().split("## Not doing", 1)[1]
        r = self.check(text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Later, not now' item 'taking payments' from the brief is in no phase", r.stdout)

    def test_inline_later_list_passes(self):
        brief = BRIEF.read_text(encoding="utf-8").replace(
            "Later, not now (with when to revisit):\n"
            "- taking payments (later: revisit after one month of use)\n"
            "- a text message when an order is ready (later: asked for during the build on 2026-12-08; revisit after the first version is done)\n",
            "Later, not now (with when to revisit): taking payments (later: revisit after one month of use), "
            "a text message when an order is ready (later: asked for during the build on 2026-12-08, revisit after the first version is done)\n",
        )
        self.assertIn("Later, not now (with when to revisit): taking", brief)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "IDEA_BRIEF.md"
            path.write_text(brief, encoding="utf-8")
            r = self.check(good(), brief=path)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("in no phase", r.stdout)

    def test_inline_item_with_comma_in_wording_stays_one_item(self):
        brief = BRIEF.read_text(encoding="utf-8").replace(
            "Not doing (and why): a customer-facing order page (you said: orders stay by phone and in person)",
            "Not doing (and why): a customer-facing order page, because orders stay by phone and in person",
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "IDEA_BRIEF.md"
            path.write_text(brief, encoding="utf-8")
            text = good().replace(
                "- a customer-facing order page (from brief: orders stay by phone and in person)",
                "- a customer-facing order page, because orders stay by phone and in person",
            )
            r = self.check(text, brief=path)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("'## Not doing' has an item the brief does not", r.stdout)

    def test_later_item_in_current_later_phase_fails(self):
        text = good().replace("Current phase: P1", "Current phase: P2").replace(
            "- a text message when an order is ready\n", "- a text message when an order is ready\n- taking payments\n"
        )
        text = text.split("### P3.")[0] + "## Not doing" + text.split("## Not doing", 1)[1]
        r = self.check(text)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("'taking payments' is under 'Later, not now' in the brief but sits in P2", r.stdout)

    def test_first_version_item_missing_fails(self):
        r = self.check(good().replace("- See what to bake each day (not built yet)\n", ""))
        self.assertEqual(r.returncode, 1)
        self.assertIn("first-version item 'See what to bake each day", r.stdout)

    def test_item_not_in_brief_fails(self):
        r = self.check(good().replace("- taking payments\n", "- taking payments\n- a loyalty card\n"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("'a loyalty card' is not in the brief's first version or 'Later, not now'", r.stdout)

    def test_later_item_in_p1_fails(self):
        text = good().replace(
            "- See what to bake each day (not built yet)\n",
            "- See what to bake each day (not built yet)\n- taking payments (not built yet)\n",
        ).replace("Items:\n- taking payments\n", "Items:\n- monthly totals\n")
        r = self.check(text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("sits in P1; moving it into the first version goes through idea-clarifier", r.stdout)

    def test_first_version_item_in_later_phase_fails(self):
        text = good().replace("- See what to bake each day (not built yet)\n", "").replace(
            "- taking payments\n", "- taking payments\n- See what to bake each day\n"
        )
        r = self.check(text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("is a first-version item in the brief but sits in P3", r.stdout)

    def test_build_mark_differs_from_brief_fails(self):
        r = self.check(good().replace("(not built yet)", "(built: 2026-12-09)"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("build mark differs from the brief; copy it from the brief: (not built yet)", r.stdout)

    def test_not_doing_item_in_phase_fails(self):
        r = self.check(good().replace("- taking payments\n", "- taking payments\n- a customer-facing order page\n"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("is under 'Not doing' in the brief; it is in no phase", r.stdout)

    def test_item_in_two_phases_fails(self):
        r = self.check(good().replace("- taking payments\n", "- taking payments\n- a text message when an order is ready\n"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("is in P2 and P3; an item belongs to one phase", r.stdout)

    def test_third_phase_current_passes(self):
        # P1 and P2 are built and kept as the record; the check-in brought P3's item into the first version.
        brief = BRIEF.read_text(encoding="utf-8").replace(
            ITEM2,
            ITEM2 + " (built: 2026-12-10)\n3. a text message when an order is ready (you said) (built: 2026-12-20)\n"
            "   Done when: a customer gets a text when I mark the order ready\n"
            "4. taking payments (you said)\n   Done when: a customer can pay when they pick up",
            1,
        ).replace("- taking payments (later: revisit after one month of use)\n", "").replace(
            "- a text message when an order is ready (later: asked for during the build on 2026-12-08; "
            "revisit after the first version is done)\n",
            "None\n",
        )
        text = good().replace("Current phase: P1", "Current phase: P3").replace(
            "(not built yet)", "(built: 2026-12-10)"
        ).replace(
            "- a text message when an order is ready\n", "- a text message when an order is ready (built: 2026-12-20)\n"
        ).replace("- taking payments\n", "- taking payments (not built yet)\n")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "IDEA_BRIEF.md"
            path.write_text(brief, encoding="utf-8")
            r = self.check(text, path)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("ERROR", r.stdout)

    def test_phase_after_current_with_build_mark_fails(self):
        text = good().replace("Current phase: P1", "Current phase: P2").replace(
            "- taking payments\n", "- taking payments (not built yet)\n"
        )
        r = run("-", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("P3 comes after the current phase", r.stdout)

    def test_not_doing_missing_warns(self):
        text = good().replace("- a customer-facing order page (from brief: orders stay by phone and in person)", "None")
        r = self.check(text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN: 'Not doing' item from the brief is missing", r.stdout)

    def test_final_roadmap_needs_final_brief(self):
        brief = "DRAFT\n" + BRIEF.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "IDEA_BRIEF.md"
            path.write_text(brief, encoding="utf-8")
            r = self.check(good(), path)
            self.assertEqual(r.returncode, 1)
            self.assertIn("a Final roadmap needs a Final brief; the brief is Draft", r.stdout)
            r = self.check(as_draft(good()), path)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("WARN: the brief is Draft, not Final", r.stdout)


class WhereModeTests(unittest.TestCase):
    def test_full_folder(self):
        with Folder() as f:
            r = f.where()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = r.stdout
        self.assertIn("- 1. Shape the idea (idea-clarifier): IDEA_BRIEF.md, Final", out)
        self.assertIn("- 2. Check it is worth building, optional (idea-check): IDEA_CHECK.md, not used (optional)", out)
        self.assertIn("- 3. Write the spec (brief-to-spec): SPEC.md, Final", out)
        self.assertIn("- 4. Pick the build tools, optional (tech-picker): decisions/, 1 Decided", out)
        self.assertIn("- 7. Split into tasks (build-planner): TASKS.md, Final", out)
        self.assertIn("build marks in IDEA_BRIEF.md, 1 of 2 built", out)
        self.assertTrue(next_line(out).startswith("Next: mvp-builder, because 1 of 2"))
        self.assertIn("Roadmap: ROADMAP.md, not started", out)
        self.assertIn("  - See what to bake each day (not built yet)", out)
        self.assertNotIn("WARN", out)

    def test_round_trip_output_passes_mode_one(self):
        with Folder() as f:
            section = where_section(f.where().stdout)
        head, rest = good().split("## Where you are", 1)
        tail = "## Phases" + rest.split("## Phases", 1)[1]
        text = head + section + "\n" + tail
        r = run("-", "--brief", str(BRIEF), stdin=text)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT: PASS (0 errors, 0 warnings)", r.stdout)
        self.assertEqual(text, good())

    def test_does_not_modify_folder(self):
        with Folder(extra={"ROADMAP.md": good()}) as f:
            before = f.snapshot()
            r = f.where()
            self.assertEqual(r.returncode, 0)
            self.assertEqual(f.snapshot(), before)
        self.assertIn("Roadmap: ROADMAP.md, Final, current phase P1", r.stdout)

    def test_empty_folder(self):
        with Folder(brief=None, spec=None, tasks=None, decisions=()) as f:
            r = f.where()
        self.assertEqual(r.returncode, 0)
        self.assertIn("IDEA_BRIEF.md, not started", r.stdout)
        self.assertIn("IDEA_CHECK.md, not started (optional)", r.stdout)
        self.assertTrue(next_line(r.stdout).startswith("Next: idea-clarifier, because there is no Idea Brief yet"))

    def test_brief_only_shows_optional_steps_as_optional(self):
        brief = BRIEF.read_text(encoding="utf-8").replace(" (built: 2026-12-08)", "")
        with Folder(brief=brief, spec=None, tasks=None, decisions=()) as f:
            r = f.where()
        out = r.stdout
        self.assertIn("SPEC.md, not started", out)
        for name in ("IDEA_CHECK.md", "decisions/", "SCREENS.md", "DESIGN.md"):
            self.assertIn(f"{name}, not started (optional)", out)
        self.assertIn("0 of 2 built", out)
        self.assertTrue(next_line(out).startswith("Next: brief-to-spec"))

    def test_draft_brief(self):
        with Folder(brief=DRAFT_BRIEF, spec=None, tasks=None, decisions=()) as f:
            r = f.where()
        self.assertIn("IDEA_BRIEF.md, Draft", r.stdout)
        self.assertTrue(next_line(r.stdout).startswith("Next: idea-clarifier, because the brief is still a Draft"))

    def test_parked_note(self):
        with Folder(brief=PARKED_BRIEF, spec=None, tasks=None, decisions=()) as f:
            r = f.where()
        self.assertIn("IDEA_BRIEF.md, Parked", r.stdout)
        self.assertTrue(next_line(r.stdout).startswith("Next: idea-clarifier, because the idea is parked"))

    def test_all_built_points_to_check_in(self):
        brief = BRIEF.read_text(encoding="utf-8").replace(ITEM2, ITEM2 + " (built: 2026-12-10)")
        with Folder(brief=brief) as f:
            r = f.where()
        self.assertIn("2 of 2 built", r.stdout)
        self.assertTrue(next_line(r.stdout).startswith("Next: idea-clarifier, for a check-in"))

    def test_idea_check_draft_comes_before_spec(self):
        brief = BRIEF.read_text(encoding="utf-8").replace(" (built: 2026-12-08)", "")
        with Folder(brief=brief, spec=None, tasks=None, decisions=(), extra={"IDEA_CHECK.md": "# IDEA CHECK: x\n\nCheck status: Draft\n"}) as f:
            r = f.where()
        self.assertIn("IDEA_CHECK.md, Draft", r.stdout)
        self.assertTrue(next_line(r.stdout).startswith("Next: idea-check"))

    def test_draft_spec_with_proposed_decision_points_to_tech_picker(self):
        spec = SPEC.read_text(encoding="utf-8").replace("Spec status: Final", "Spec status: Draft")
        proposed = DECISION.read_text(encoding="utf-8").replace("Decision status: Decided", "Decision status: Proposed")
        with Folder(spec=spec, tasks=None, decisions=(DECISION, proposed)) as f:
            r = f.where()
        self.assertIn("decisions/, 1 Decided, 1 Proposed", r.stdout)
        self.assertTrue(next_line(r.stdout).startswith("Next: tech-picker"))

    def test_draft_spec_points_to_brief_to_spec(self):
        spec = SPEC.read_text(encoding="utf-8").replace("Spec status: Final", "Spec status: Draft")
        with Folder(spec=spec, tasks=None) as f:
            r = f.where()
        self.assertTrue(next_line(r.stdout).startswith("Next: brief-to-spec, because the spec is not Final"))

    def test_new_phase_item_missing_from_spec_points_to_brief_to_spec(self):
        brief = BRIEF.read_text(encoding="utf-8").replace(
            ITEM2, ITEM2 + " (built: 2026-12-10)\n3. Tell customers their order is ready (you said)\n   Done when: a customer gets a text when I mark the order ready",
            1,
        )
        with Folder(brief=brief) as f:
            r = f.where()
        self.assertIn("2 of 3 built", r.stdout)
        self.assertTrue(next_line(r.stdout).startswith("Next: brief-to-spec, because the spec does not cover 'Tell customers"))
        self.assertNotIn("(you said)", next_line(r.stdout))

    def test_reworded_spec_heading_still_counts(self):
        spec = SPEC.read_text(encoding="utf-8").replace("### F2. See what to bake each day", "### F2. See what to bake today")
        with Folder(spec=spec) as f:
            r = f.where()
        self.assertTrue(next_line(r.stdout).startswith("Next: mvp-builder"), r.stdout)

    def test_reworded_spec_heading_without_tasks_points_to_build_planner(self):
        spec = SPEC.read_text(encoding="utf-8").replace("### F2. See what to bake each day", "### F2. See what to bake today")
        tasks = TASKS.read_text(encoding="utf-8").replace("Epic: F2. See what to bake each day", "Epic: F1. Take an order in one place")
        with Folder(spec=spec, tasks=tasks) as f:
            r = f.where()
        self.assertTrue(next_line(r.stdout).startswith("Next: build-planner, because TASKS.md has no tasks for F2"), r.stdout)

    def test_dropped_item_does_not_shift_spec_ids(self):
        # The spec keeps F3 for a brief item that moved up when item 2 was dropped;
        # the new item at position 3 is not covered by F3.
        spec = SPEC.read_text(encoding="utf-8") + "\n### F3. Print a daily list\n"
        brief = BRIEF.read_text(encoding="utf-8").replace(
            ITEM2, "2. Print a daily list (you said)\n3. Send a text when an order is ready (you said)", 1
        )
        with Folder(brief=brief, spec=spec) as f:
            r = f.where()
        self.assertTrue(next_line(r.stdout).startswith("Next: brief-to-spec, because the spec does not cover 'Send a text"), r.stdout)

    def test_spec_item_without_tasks_points_to_build_planner(self):
        tasks = TASKS.read_text(encoding="utf-8").replace("Epic: F2. See what to bake each day", "Epic: F1. Take an order in one place")
        with Folder(tasks=tasks) as f:
            r = f.where()
        self.assertTrue(next_line(r.stdout).startswith("Next: build-planner, because TASKS.md has no tasks for F2"))

    def test_final_spec_without_tasks_points_to_build_planner(self):
        brief = BRIEF.read_text(encoding="utf-8").replace(" (built: 2026-12-08)", "")
        with Folder(brief=brief, tasks=None) as f:
            r = f.where()
        out = r.stdout
        self.assertIn("SCREENS.md, not started (optional)", out)
        self.assertIn("TASKS.md, not started", out)
        self.assertTrue(next_line(out).startswith("Next: build-planner"))
        self.assertIn("optional before it", next_line(out))

    def test_draft_screens_point_to_screen_flow(self):
        with Folder(extra={"SCREENS.md": "# SCREENS: x\n\nScreens status: Draft\n"}) as f:
            r = f.where()
        self.assertIn("SCREENS.md, Draft", r.stdout)
        self.assertTrue(next_line(r.stdout).startswith("Next: screen-flow"))

    def test_bad_status_value_warns(self):
        with Folder(extra={"DESIGN.md": "# DESIGN: x\n\nDesign status: Done\n"}) as f:
            r = f.where()
        self.assertEqual(r.returncode, 0)
        self.assertIn("DESIGN.md, no status line", r.stdout)
        self.assertIn("WARN: DESIGN.md: 'Design status:' is 'Done'", r.stdout)

    def test_other_brief_warns(self):
        with Folder(extra={"IDEA_BRIEF-other.md": "IDEA BRIEF\n"}) as f:
            r = f.where()
        self.assertIn("WARN: only IDEA_BRIEF.md is read; also found IDEA_BRIEF-other.md", r.stdout)


class UsageTests(unittest.TestCase):
    def test_no_args(self):
        self.assertEqual(run().returncode, 2)

    def test_brief_flag_without_value(self):
        self.assertEqual(run(str(GOOD), "--brief").returncode, 2)

    def test_missing_file(self):
        self.assertEqual(run("does-not-exist.md").returncode, 2)

    def test_missing_brief_file(self):
        self.assertEqual(run(str(GOOD), "--brief", "does-not-exist.md").returncode, 2)

    def test_brief_that_is_not_a_brief(self):
        self.assertEqual(run(str(GOOD), "--brief", str(SPEC)).returncode, 2)

    def test_not_a_roadmap(self):
        self.assertEqual(run("-", stdin="# Something else\n").returncode, 2)

    def test_where_missing_folder(self):
        self.assertEqual(run("--where", "does-not-exist").returncode, 2)

    def test_where_without_folder(self):
        self.assertEqual(run("--where").returncode, 2)

    def test_where_with_extra_args(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run("--where", d, str(GOOD)).returncode, 2)

    def test_does_not_modify_input(self):
        before = GOOD.read_bytes()
        brief_before = BRIEF.read_bytes()
        run(str(GOOD), "--brief", str(BRIEF))
        self.assertEqual(GOOD.read_bytes(), before)
        self.assertEqual(BRIEF.read_bytes(), brief_before)


if __name__ == "__main__":
    unittest.main()
