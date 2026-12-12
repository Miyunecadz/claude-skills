"""Tests for skills/build-planner/scripts/export_tasks.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import csv
import io
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "build-planner" / "scripts" / "export_tasks.py"
GOOD = Path(__file__).resolve().parent / "fixtures" / "tasks_good_final.md"


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
    )


def rows(out):
    return list(csv.DictReader(io.StringIO(out)))


class JiraTests(unittest.TestCase):
    def setUp(self):
        r = run(str(GOOD), "--format", "jira")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.rows = rows(r.stdout)

    def test_epics_first_then_tasks(self):
        epics = [r for r in self.rows if r["Issue Type"] == "Epic"]
        self.assertEqual([e["Summary"] for e in epics], ["Setup", "F1. Take an order in one place", "F2. See what to bake each day"])
        self.assertEqual(self.rows[:3], epics)
        self.assertEqual(len(self.rows), 3 + 11)

    def test_tasks_point_at_their_epic(self):
        ids = {r["Summary"]: r["Issue Id"] for r in self.rows}
        t4 = next(r for r in self.rows if r["Summary"].startswith("T4 "))
        self.assertEqual(t4["Parent"], ids["F1. Take an order in one place"])
        self.assertEqual(t4["Issue Type"], "Story")
        self.assertEqual(t4["Labels"], "F1")

    def test_estimate_in_seconds(self):
        t5 = next(r for r in self.rows if r["Summary"].startswith("T5 "))
        self.assertEqual(t5["Original Estimate"], "1200")

    def test_description_holds_done_check_and_dependencies(self):
        t7 = next(r for r in self.rows if r["Summary"].startswith("T7 "))
        self.assertIn("Depends on: T3, T4", t7["Description"])
        self.assertIn("Done check: Given the helper is signed in", t7["Description"])


class DesignLineTests(unittest.TestCase):
    def test_design_line_goes_into_the_description(self):
        text = GOOD.read_text(encoding="utf-8").replace(
            "Covers: Setup: a hosted database\n", "Covers: Setup: a hosted database\nDesign: C2, D1\n", 1)
        r = run("-", "--format", "jira", stdin=text)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(any("Design: C2, D1" in row["Description"] for row in rows(r.stdout)))

    def test_no_design_line_without_design(self):
        r = run(str(GOOD), "--format", "jira")
        self.assertFalse(any("Design:" in row["Description"] for row in rows(r.stdout)))


class AsanaTests(unittest.TestCase):
    def test_columns_and_sections(self):
        r = run(str(GOOD), "--format", "asana")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("Name,Description,Section,Type,Estimate (minutes)"))
        data = rows(r.stdout)
        self.assertEqual(len(data), 11)
        self.assertEqual(data[0]["Name"], "T1 Put an empty starting page online")
        self.assertEqual(data[0]["Section"], "Setup")
        self.assertEqual(data[0]["Estimate (minutes)"], "45")

    def test_stdin_and_dropped_tasks_left_out(self):
        text = GOOD.read_text(encoding="utf-8").replace(
            "Covers: F2\nDepends on: T8, T10\nEstimate: 20 min\nDo: On a baking morning, use only the Today page to see what to bake, and go through AC2.1, AC2.2, and E2.1.\nDone check: The baker can say what to bake today from the Today page alone, and each check for F2 gives the result the spec says.\nStatus: To do",
            "Covers: F2\nDepends on: T8, T10\nEstimate: 20 min\nDo: On a baking morning, use only the Today page to see what to bake, and go through AC2.1, AC2.2, and E2.1.\nDone check: The baker can say what to bake today from the Today page alone, and each check for F2 gives the result the spec says.\nStatus: Dropped: merged into T10",
        )
        r = run("-", "--format", "asana", stdin=text)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(rows(r.stdout)), 10)


class FailureTests(unittest.TestCase):
    def test_bad_estimate_fails(self):
        text = GOOD.read_text(encoding="utf-8").replace("Estimate: 45 min\nDo: Create", "Estimate: an hour\nDo: Create")
        r = run("-", "--format", "jira", stdin=text)
        self.assertEqual(r.returncode, 1)
        self.assertIn("T1: estimate 'an hour'", r.stderr)

    def test_no_tasks_fails(self):
        r = run("-", "--format", "jira", stdin="# TASKS: x\n\n## Tasks\n\n## Coverage\n")
        self.assertEqual(r.returncode, 1)

    def test_bad_usage(self):
        self.assertEqual(run(str(GOOD)).returncode, 2)
        self.assertEqual(run(str(GOOD), "--format", "trello").returncode, 2)
        self.assertEqual(run("does-not-exist.md", "--format", "jira").returncode, 2)


if __name__ == "__main__":
    unittest.main()
