"""Tests for .github/scripts/next_version.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".github" / "scripts" / "next_version.py"

spec = importlib.util.spec_from_file_location("next_version", SCRIPT)
nv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nv)


class PureFunctionTests(unittest.TestCase):
    def test_bump_version(self):
        self.assertEqual(nv.bump_version("2.3.0", "patch"), "2.3.1")
        self.assertEqual(nv.bump_version("2.3.4", "minor"), "2.4.0")
        self.assertEqual(nv.bump_version("2.3.4", "major"), "3.0.0")
        self.assertEqual(nv.bump_version("v1.0.9", "patch"), "1.0.10")

    def test_bad_version_is_refused(self):
        with self.assertRaises(nv.ReleaseError):
            nv.bump_version("2.3", "patch")

    def test_skills_in_only_counts_skill_md_one_level_down(self):
        paths = [
            "skills/a/SKILL.md",
            "skills/a/scripts/x.py",
            "skills/b/references/SKILL.md",
            "skills/c/SKILL.md",
            "docs/SKILL.md",
        ]
        self.assertEqual(nv.skills_in(paths), {"a", "c"})

    def test_removed_skill_is_major(self):
        bump, reason = nv.decide({"a", "b"}, {"a"}, [])
        self.assertEqual(bump, "major")
        self.assertIn("b", reason)

    def test_renamed_skill_is_major(self):
        self.assertEqual(nv.decide({"a", "b"}, {"a", "c"}, [])[0], "major")

    def test_new_skill_is_minor(self):
        bump, reason = nv.decide({"a"}, {"a", "b"}, [])
        self.assertEqual(bump, "minor")
        self.assertIn("new skill: b", reason)

    def test_no_skill_change_is_patch(self):
        self.assertEqual(nv.decide({"a"}, {"a"}, [])[0], "patch")

    def test_label_raises_bump(self):
        bump, reason = nv.decide({"a"}, {"a"}, ["documentation", "release: minor"])
        self.assertEqual(bump, "minor")
        self.assertIn("labelled", reason)
        self.assertEqual(nv.decide({"a"}, {"a", "b"}, ["release: major"])[0], "major")

    def test_label_never_lowers_bump(self):
        self.assertEqual(nv.decide({"a", "b"}, {"a"}, ["release: minor"])[0], "major")


def run(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True)


class GitRepoTests(unittest.TestCase):
    """main() against a throwaway Git repository."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        run(self.repo, "git", "init", "-q", "-b", "main")
        run(self.repo, "git", "config", "user.email", "test@example.com")
        run(self.repo, "git", "config", "user.name", "Test")
        run(self.repo, "git", "config", "commit.gpgsign", "false")
        run(self.repo, "git", "config", "tag.gpgsign", "false")
        self.write("skills/one/SKILL.md", "one")
        self.write(".claude-plugin/plugin.json", json.dumps({"version": "1.2.0"}))
        self.commit("first")
        run(self.repo, "git", "tag", "v1.2.0")
        self.cwd = os.getcwd()
        os.chdir(self.repo)

    def tearDown(self):
        os.chdir(self.cwd)
        self.tmp.cleanup()

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message):
        run(self.repo, "git", "add", "-A")
        run(self.repo, "git", "commit", "-q", "-m", message)

    def main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = nv.main(["--previous", "v1.2.0", *args])
        lines = dict(l.split("=", 1) for l in out.getvalue().splitlines())
        return code, lines, err.getvalue()

    def test_fix_only_is_patch(self):
        self.write("skills/one/SKILL.md", "one, fixed")
        self.commit("fix")
        code, out, _ = self.main()
        self.assertEqual(code, 0)
        self.assertEqual(out["version"], "1.2.1")
        self.assertEqual(out["tag"], "v1.2.1")
        self.assertEqual(out["previous"], "v1.2.0")

    def test_new_skill_is_minor(self):
        self.write("skills/two/SKILL.md", "two")
        self.commit("add two")
        code, out, _ = self.main()
        self.assertEqual((code, out["bump"], out["version"]), (0, "minor", "1.3.0"))

    def test_renamed_skill_is_major(self):
        run(self.repo, "git", "mv", "skills/one", "skills/uno")
        self.commit("rename")
        code, out, _ = self.main()
        self.assertEqual((code, out["bump"], out["version"]), (0, "major", "2.0.0"))

    def test_label_and_override(self):
        self.write("README.md", "docs")
        self.commit("docs")
        self.assertEqual(self.main("--label", "release: minor")[1]["version"], "1.3.0")
        code, out, _ = self.main("--bump", "major")
        self.assertEqual(out["version"], "2.0.0")
        self.assertIn("chosen", out["reason"])

    def test_nothing_to_release(self):
        code, _, err = self.main()
        self.assertEqual(code, 1)
        self.assertIn("nothing to release", err)

    def test_plugin_version_must_match_previous_tag(self):
        self.write(".claude-plugin/plugin.json", json.dumps({"version": "1.3.0"}))
        self.commit("bump by hand")
        code, _, err = self.main()
        self.assertEqual(code, 1)
        self.assertIn("merged but not tagged", err)

    def test_unknown_tag_fails(self):
        self.write("README.md", "docs")
        self.commit("docs")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = nv.main(["--previous", "v9.9.9"])
        self.assertEqual(code, 1)

    def test_bad_bump_is_usage_error(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(nv.main(["--previous", "v1.2.0", "--bump", "huge"]), 2)


if __name__ == "__main__":
    unittest.main()
