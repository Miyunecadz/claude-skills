"""Tests for .github/scripts/release_notes.py. No network access is used.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".github" / "scripts" / "release_notes.py"

spec = importlib.util.spec_from_file_location("release_notes", SCRIPT)
rn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rn)


def fake_response(content):
    body = json.dumps({"choices": [{"message": {"content": content}}]}).encode()
    resp = mock.MagicMock()
    resp.__enter__.return_value = io.BytesIO(body)
    return resp


class PureFunctionTests(unittest.TestCase):
    def test_messages_include_tag_and_changes(self):
        msgs = rn.build_messages("v1.2.0", "### Fix brief label")
        self.assertEqual(msgs[0]["role"], "system")
        self.assertIn("v1.2.0", msgs[1]["content"])
        self.assertIn("Fix brief label", msgs[1]["content"])

    def test_long_change_list_is_cut(self):
        out = rn.truncate("x" * (rn.MAX_INPUT_CHARS + 500))
        self.assertTrue(out.startswith("x" * rn.MAX_INPUT_CHARS))
        self.assertIn("[Change list cut here", out)

    def test_short_change_list_is_unchanged(self):
        self.assertEqual(rn.truncate("short"), "short")

    def test_clean_removes_dashes_think_and_fences(self):
        raw = "<think>plan</think>\n```markdown\n## Fixed\n- Labels — now exact\n```"
        self.assertEqual(rn.clean(raw), "## Fixed\n- Labels, now exact")

    def test_footer_with_and_without_previous(self):
        with_prev = rn.footer("v1.1.0", "v1.0.0", "o/r", "mk")
        self.assertIn("/plugin marketplace update mk", with_prev)
        self.assertIn("https://github.com/o/r/compare/v1.0.0...v1.1.0", with_prev)
        self.assertNotIn("compare", rn.footer("v1.0.0", "", "o/r", "mk"))


class MainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.changes = Path(self.tmp.name) / "changes.txt"
        self.changes.write_text("### Improve idea-clarifier check-in\n\nShorter questions.\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, env):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch("sys.stdout", out), mock.patch("sys.stderr", err):
            code = rn.main(["--changes", str(self.changes), "--tag", "v1.0.1",
                            "--previous", "v1.0.0", "--repo", "o/r"])
        return code, out.getvalue(), err.getvalue()

    def test_missing_key_exits_1(self):
        code, out, err = self.run_main({})
        self.assertEqual(code, 1)
        self.assertIn("GROQ_API_KEY", err)
        self.assertEqual(out, "")

    def test_success_writes_notes_and_footer(self):
        with mock.patch("urllib.request.urlopen", return_value=fake_response("## Improved\n- Shorter check-in questions.")) as urlopen:
            code, out, err = self.run_main({"GROQ_API_KEY": "test"})
        self.assertEqual(code, 0, err)
        self.assertIn("## Improved", out)
        self.assertIn("compare/v1.0.0...v1.0.1", out)
        request = urlopen.call_args[0][0]
        sent = json.loads(request.data)
        self.assertEqual(sent["model"], rn.DEFAULT_MODEL)
        self.assertEqual(request.get_header("Authorization"), "Bearer test")
        self.assertTrue(request.get_header("User-agent"))

    def test_model_override(self):
        with mock.patch("urllib.request.urlopen", return_value=fake_response("## Fixed\n- x")) as urlopen:
            code, _, _ = self.run_main({"GROQ_API_KEY": "k", "GROQ_MODEL": "llama-3.3-70b-versatile"})
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(urlopen.call_args[0][0].data)["model"], "llama-3.3-70b-versatile")

    def test_http_error_exits_1(self):
        err = urllib.error.HTTPError(rn.API_URL, 429, "Too Many Requests", {}, io.BytesIO(b"rate limited"))
        with mock.patch("urllib.request.urlopen", side_effect=err):
            code, out, stderr = self.run_main({"GROQ_API_KEY": "k"})
        self.assertEqual(code, 1)
        self.assertIn("HTTP 429", stderr)
        self.assertEqual(out, "")

    def test_empty_notes_exit_1(self):
        with mock.patch("urllib.request.urlopen", return_value=fake_response("   ")):
            code, out, _ = self.run_main({"GROQ_API_KEY": "k"})
        self.assertEqual(code, 1)
        self.assertEqual(out, "")

    def test_malformed_response_exits_1(self):
        resp = mock.MagicMock()
        resp.__enter__.return_value = io.BytesIO(b'{"unexpected": true}')
        with mock.patch("urllib.request.urlopen", return_value=resp):
            code, _, err = self.run_main({"GROQ_API_KEY": "k"})
        self.assertEqual(code, 1)
        self.assertIn("unexpected Groq API response", err)

    def test_missing_changes_file_exits_2(self):
        r = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--changes", "/nonexistent", "--tag", "v1"],
            capture_output=True, text=True, env={"GROQ_API_KEY": "k"},
        )
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
