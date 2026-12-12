"""Check every skill's frontmatter against the limits in docs/authoring-skills.md.

The description limit is 1,024 characters, from the Agent Skills specification and the
Claude API Skills docs. Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise AssertionError(f"{path}: no frontmatter")
    fields = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class FrontmatterTests(unittest.TestCase):
    def test_there_are_skills(self):
        self.assertGreaterEqual(len(SKILLS), 9)

    def test_fields(self):
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                fields = frontmatter(skill / "SKILL.md")
                self.assertEqual(fields.get("name"), skill.name)
                self.assertLessEqual(set(fields), ALLOWED)

    def test_description_length(self):
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                desc = frontmatter(skill / "SKILL.md")["description"]
                if desc[:1] in "'\"" and desc[-1:] == desc[:1]:
                    desc = desc[1:-1]
                self.assertTrue(desc, "empty description")
                self.assertLessEqual(len(desc), 1024, f"{len(desc)} characters")

    def test_skill_md_length(self):
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                lines = (skill / "SKILL.md").read_text(encoding="utf-8").count("\n")
                self.assertLess(lines, 500)


if __name__ == "__main__":
    unittest.main()
