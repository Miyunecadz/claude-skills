#!/usr/bin/env python3
"""Lint an Idea Brief and/or Resume Note produced by the idea-clarifier skill.

Checks only the mechanical rules. Meaning (is every fact from the person?
was this suggestion accepted?) still needs the manual checklist in SKILL.md.

Usage:
    python3 check_brief.py <file>      # or "-" to read stdin

Exit codes:
    0  no errors (warnings may still be printed)
    1  one or more errors
    2  usage or input problem

Standard library only. Read-only: never modifies the input.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SUGGESTION = "Suggestion (your call):"

BRIEF_REQUIRED = [
    "The idea (in your words):",
    "Why it matters to you:",
    "Who it is for:",
    "Done looks like:",
    "Requirements (what it must do, include, or achieve, in your words):",
    "Constraints:",
    "Size:",
    "First version includes:",
    "YOUR FIRST STEP (60 minutes or less):",
    "You will know it is done when:",
    "PLAN",
    "Still unknown / to research:",
    "Assumptions you agreed to:",
]

# Labels that start a new brief section; used to find where a list ends.
BRIEF_SECTION_STARTS = BRIEF_REQUIRED + [
    "Later, not now:",
    "Verified facts / sources",
    "RESUME NOTE",
]

NOTE_HEADER = "RESUME NOTE (paste this at the start of your next chat)"
NOTE_REQUIRED = [
    "Brief status:",
    "Idea:",
    "Goal:",
    "First step agreed:",
    "Date of this note:",
]
NOTE_KNOWN = NOTE_REQUIRED + [
    "Who it is for:",
    "Key requirements:",
    "Constraints:",
    "Size:",
    "First version:",
    "Later, not now:",
    "Plan:",
    "Open proposals / decisions:",
    "Still unknown / to research:",
    "Verified facts / sources:",
    "Assumptions agreed:",
]

BANNED = [
    r"pivotal",
    r"crucial(?:ly)?",
    r"robust(?:ly|ness)?",
    r"seamless(?:ly)?",
    r"leverag(?:e|es|ed|ing)",
    r"delv(?:e|es|ed|ing)",
    r"showcas(?:e|es|ed|ing)",
    r"vibrant",
    r"testament",
]
SOFT_BANNED = [r"serves as", r"serve as", r"boasts?"]
FILLER = [r"great question", r"certainly!?", r"i hope this helps", r"let'?s dive in", r"here'?s the thing"]

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\U0001F900-\U0001F9FF️]"
)
LIST_ITEM_RE = re.compile(r"^\s*(?:\d+[.)]|[-*]|\[[ xX]\])\s+\S")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def strip_fences(text: str) -> str:
    return "\n".join(l for l in text.splitlines() if not l.strip().startswith("```"))


def find_line(lines: list[str], label: str, start: int = 0, end: int | None = None) -> int:
    end = len(lines) if end is None else end
    for i in range(start, end):
        if lines[i].strip().startswith(label):
            return i
    return -1


def value_of(line: str, label: str) -> str:
    return line.strip()[len(label):].strip()


def count_items(lines: list[str], start: int, end: int, stop_labels: list[str]) -> int:
    """Count list items after line `start` until a section label or `end`."""
    n = 0
    for i in range(start + 1, end):
        s = lines[i].strip()
        if any(s.startswith(lbl) for lbl in stop_labels):
            break
        if LIST_ITEM_RE.match(lines[i]):
            n += 1
    return n


def check_style(text: str, rep: Report) -> None:
    for i, line in enumerate(text.splitlines(), 1):
        if "—" in line or "–" in line:
            rep.error(f"line {i}: em or en dash found; use a period, comma, colon, or parentheses")
        if "!" in line:
            rep.warn(f"line {i}: exclamation mark found (fine only inside the person's own quoted words)")
        if EMOJI_RE.search(line):
            rep.error(f"line {i}: emoji found")
        low = line.lower()
        for pat in BANNED:
            m = re.search(rf"\b{pat}\b", low)
            if m:
                rep.warn(f"line {i}: avoided word '{m.group(0)}' (fine only inside the person's own quoted words)")
        for pat in SOFT_BANNED:
            m = re.search(rf"\b{pat}\b", low)
            if m:
                rep.warn(f"line {i}: '{m.group(0)}'; prefer 'is' or 'has'")
        for pat in FILLER:
            m = re.search(rf"\b{pat}", low)
            if m:
                rep.warn(f"line {i}: chatbot filler '{m.group(0)}'")
        if re.search(r"(?<!\()\bSuggestion:", line) or re.search(r"Suggestion \(your call\)(?!:)", line):
            rep.error(f"line {i}: suggestion label must be exactly '{SUGGESTION}'")
        if re.search(r"\bExample:", line) or re.search(r"Example only(?!:)", line):
            rep.warn(f"line {i}: example label should be exactly 'Example only:'")


def check_brief(lines: list[str], start: int, end: int, status: str | None, rep: Report) -> None:
    for label in BRIEF_REQUIRED:
        if find_line(lines, label, start, end) < 0:
            rep.error(f"Idea Brief: missing label '{label}'")

    block = lines[max(0, start - 2):end]
    has_draft_mark = any(l.strip().upper().startswith("DRAFT") or "(DRAFT)" in l.upper() for l in block)
    if status == "Draft" and not has_draft_mark:
        rep.error("Idea Brief: Resume Note says Draft but the brief is not marked DRAFT")
    if status == "Final" and has_draft_mark:
        rep.error("Idea Brief: Resume Note says Final but the brief is still marked DRAFT")
    if status == "Final":
        for i in range(start, end):
            if SUGGESTION in lines[i]:
                rep.error(
                    f"line {i + 1}: final brief still holds an unaccepted '{SUGGESTION}'; "
                    "a brief is final only when every proposal is accepted or replaced"
                )

    size_i = find_line(lines, "Size:", start, end)
    size_val = ""
    if size_i >= 0:
        size_val = value_of(lines[size_i], "Size:").replace(SUGGESTION, "").strip()
        if size_val.startswith("Small / Medium / Large"):
            rep.error("Idea Brief: Size still shows the template choices; pick one or write 'Not decided yet'")
        elif not re.match(r"(Small|Medium|Large|Not decided yet)\b", size_val, re.I):
            rep.error(f"Idea Brief: Size must be Small, Medium, Large, or 'Not decided yet' (got '{size_val}')")

    fv_i = find_line(lines, "First version includes:", start, end)
    if fv_i >= 0:
        n = count_items(lines, fv_i, end, BRIEF_SECTION_STARTS)
        if n > 3:
            rep.error(f"Idea Brief: first version has {n} items; the limit is 3")

    plan_i = find_line(lines, "PLAN", start, end)
    if plan_i >= 0:
        plan_body = " ".join(lines[plan_i:end])
        if "(one of these, by size)" in lines[plan_i] or plan_body.count("- Small:") and plan_body.count("- Medium:"):
            rep.error("Idea Brief: PLAN still shows the template options; include only the plan for the chosen size")
        n = count_items(lines, plan_i, end, ["Verified facts / sources", "Still unknown / to research:", "Assumptions you agreed to:", "RESUME NOTE"])
        if n > 5:
            rep.error(f"Idea Brief: plan has {n} items; the limit is 5")
        if size_val.lower().startswith("medium") and 0 < n < 3:
            rep.warn(f"Idea Brief: Medium size usually has 3 to 5 milestones (found {n})")

    for label in ("Assumptions you agreed to:",):
        i = find_line(lines, label, start, end)
        if i >= 0 and (SUGGESTION in lines[i] or "Unknown:" in lines[i]):
            rep.error(f"line {i + 1}: '{label}' may hold only assumptions the person accepted")

    for i in range(start, end):
        if "..." in lines[i] and lines[i].strip() not in ("...",):
            rep.warn(f"line {i + 1}: placeholder '...' left in the brief")


def check_note(lines: list[str], start: int, end: int, rep: Report) -> str | None:
    if lines[start].strip() != NOTE_HEADER:
        rep.error(f"Resume Note: header must be exactly '{NOTE_HEADER}'")
    for label in NOTE_REQUIRED:
        if find_line(lines, label, start, end) < 0:
            rep.error(f"Resume Note: missing label '{label}'")

    status = None
    si = find_line(lines, "Brief status:", start, end)
    if si >= 0:
        val = value_of(lines[si], "Brief status:")
        if val in ("Draft", "Final"):
            status = val
        else:
            rep.error(f"Resume Note: Brief status must be 'Draft' or 'Final' (got '{val}')")

    fi = find_line(lines, "First step agreed:", start, end)
    if fi >= 0:
        val = value_of(lines[fi], "First step agreed:")
        if SUGGESTION in val or "Unknown:" in val:
            rep.error("Resume Note: 'First step agreed' holds a suggestion or unknown; record only an accepted step or 'Not decided yet'")
        if not val:
            rep.error("Resume Note: 'First step agreed' is empty; write the accepted step or 'Not decided yet'")

    ai = find_line(lines, "Assumptions agreed:", start, end)
    if ai >= 0:
        val = value_of(lines[ai], "Assumptions agreed:")
        if SUGGESTION in val or "Unknown:" in val:
            rep.error("Resume Note: 'Assumptions agreed' may hold only assumptions the person accepted")

    # These fields hold only agreed content by definition of the template.
    for label in ("Key requirements:", "First version:"):
        i = find_line(lines, label, start, end)
        if i >= 0 and SUGGESTION in lines[i]:
            rep.error(f"Resume Note: '{label}' holds a suggestion; it may hold only agreed items")
    # Allowed when labeled, but the template prefers 'Open proposals / decisions'.
    for label in ("Goal:", "Size:"):
        i = find_line(lines, label, start, end)
        if i >= 0 and SUGGESTION in lines[i]:
            rep.warn(f"Resume Note: '{label}' holds a labeled suggestion; prefer listing it under 'Open proposals / decisions'")

    for i in range(start + 1, end):
        s = lines[i].strip()
        if not s:
            continue
        if re.match(r"<[^>]+>$", s.split(":", 1)[-1].strip() or "x"):
            rep.error(f"line {i + 1}: template placeholder left unfilled: '{s}'")
    return status


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    src = argv[1]
    try:
        raw = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 2

    text = strip_fences(raw)
    lines = text.splitlines()
    rep = Report()

    brief_i = find_line(lines, "IDEA BRIEF")
    note_i = find_line(lines, "RESUME NOTE")
    if brief_i < 0 and note_i < 0:
        print("ERROR: found neither 'IDEA BRIEF' nor 'RESUME NOTE'; nothing to check", file=sys.stderr)
        return 2

    status = None
    if note_i >= 0:
        note_end = brief_i if brief_i > note_i else len(lines)
        status = check_note(lines, note_i, note_end, rep)
    if brief_i >= 0:
        brief_end = note_i if note_i > brief_i else len(lines)
        check_brief(lines, brief_i, brief_end, status, rep)

    check_style(text, rep)

    for w in rep.warnings:
        print(f"WARN: {w}")
    for e in rep.errors:
        print(f"ERROR: {e}")
    print(f"RESULT: {'FAIL' if rep.errors else 'PASS'} ({len(rep.errors)} errors, {len(rep.warnings)} warnings)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
