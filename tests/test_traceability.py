"""Check docs/skills/idea-clarifier-traceability.md against the skill files.

Every requirement row must point at text that exists in the skill, and every
section of the source instruction must have at least one row.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "idea-clarifier"
MATRIX = ROOT / "docs" / "skills" / "idea-clarifier-traceability.md"
SOURCE = ROOT / "docs" / "skills" / "idea-clarifier-source.md"
MODES = {"verbatim", "adapted", "script"}


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def rows():
    """Yield (id, file, anchor, mode) from the matrix table."""
    text = MATRIX.read_text(encoding="utf-8")
    section = text.split("## Matrix", 1)[1].split("\n## ", 1)[0]
    for line in section.splitlines():
        if not line.startswith("| R-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) != 5:
            raise AssertionError(f"matrix row does not have 5 cells: {line}")
        rid, _req, path, anchor, mode = cells
        yield rid, path, anchor, mode


class TraceabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(rows())
        cls.source = norm(SOURCE.read_text(encoding="utf-8"))
        cls.cache = {}

    def file_text(self, path):
        if path not in self.cache:
            self.cache[path] = norm((SKILL_DIR / path).read_text(encoding="utf-8"))
        return self.cache[path]

    def test_matrix_has_rows(self):
        self.assertGreater(len(self.rows), 100)

    def test_ids_unique(self):
        ids = [r[0] for r in self.rows]
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        self.assertEqual(dupes, [], f"duplicate IDs: {dupes}")

    def test_modes_valid(self):
        bad = [(r[0], r[3]) for r in self.rows if r[3] not in MODES]
        self.assertEqual(bad, [])

    def test_files_exist(self):
        missing = sorted({r[1] for r in self.rows if not (SKILL_DIR / r[1]).is_file()})
        self.assertEqual(missing, [])

    def test_anchors_found_in_skill(self):
        missing = [(rid, path, anchor) for rid, path, anchor, _ in self.rows
                   if norm(anchor) not in self.file_text(path)]
        self.assertEqual(missing, [], "anchors not found:\n" + "\n".join(map(str, missing)))

    def test_verbatim_anchors_match_source(self):
        drift = [(rid, anchor) for rid, _, anchor, mode in self.rows
                 if mode == "verbatim" and norm(anchor) not in self.source]
        self.assertEqual(drift, [], "verbatim anchors not in source:\n" + "\n".join(map(str, drift)))

    def test_every_source_section_covered(self):
        sections = re.findall(r"<!-- (R-[A-Z0-9]+(?:-[A-Z]+)?)", SOURCE.read_text(encoding="utf-8"))
        self.assertGreater(len(sections), 10)
        ids = [r[0] for r in self.rows]
        uncovered = [s for s in sections if not any(i == s or i.startswith(s + "-") for i in ids)]
        self.assertEqual(uncovered, [], f"source sections with no matrix row: {uncovered}")

    def test_every_skill_file_is_traced(self):
        files = {str(p.relative_to(SKILL_DIR)) for p in SKILL_DIR.rglob("*") if p.is_file()}
        traced = {r[1] for r in self.rows}
        self.assertEqual(sorted(files - traced), [])


if __name__ == "__main__":
    unittest.main()
