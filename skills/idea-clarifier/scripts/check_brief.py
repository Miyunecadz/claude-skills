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
TAGS = ("(you said)", "(you accepted my suggestion)", "(checked:", "(later:")
STATUSES = ("Draft", "Final", "Parked", "Dropped")

# --- Idea Brief labels (templates/idea-brief.md) ---------------------------

B_IDEA = "The idea (in your words):"
B_WHY = "Why it matters to you:"
B_WHO = "Who it is for:"
B_DONE = "Done looks like:"
B_REQS = "Requirements (what it must do, include, or achieve, each tagged):"
B_CONSTRAINTS = "Constraints:"
B_SIZE = "Size:"
B_FIRST = "First version includes (up to 3 outcomes unless you chose more, each with its supporting requirements and how you'll know it's done):"
B_LATER = "Later, not now (with when to revisit):"
B_NOTDOING = "Not doing (and why):"
B_STEP = "YOUR FIRST STEP (60 minutes or less):"
B_STEP_DONE = "You will know it is done when:"
B_PLAN = "PLAN"
B_RISK = "Main risk (what could stop the first version, and how the plan checks it):"
B_OPEN = "Open decisions (decide now):"
B_PENDING = "Suggestions not yet accepted:"
B_VERIFIED = "Verified facts / sources (only if you checked any):"
B_RESEARCH = "Still to research (first version only, each with the plan step that resolves it):"
B_ASSUME = "Assumptions you agreed to:"
B_REJECTED = "Rejected or replaced (don't bring back):"

BRIEF_REQUIRED = [
    B_IDEA, B_WHY, B_WHO, B_DONE, B_REQS, B_CONSTRAINTS, B_SIZE, B_FIRST,
    B_STEP, B_STEP_DONE, B_PLAN, B_RISK, B_OPEN, B_PENDING, B_RESEARCH, B_ASSUME, B_REJECTED,
]
BRIEF_OPTIONAL = [B_LATER, B_NOTDOING, B_VERIFIED]
BRIEF_LABELS = BRIEF_REQUIRED + BRIEF_OPTIONAL + ["RESUME NOTE"]

# Labels from the earlier version of the templates. The skill maps them on read
# (SKILL.md Step 0) but must never write them.
LEGACY = {
    "Requirements (what it must do, include, or achieve, in your words):": f"'{B_REQS}'",
    "First version includes:": f"'{B_FIRST}'",
    "Still unknown / to research:": f"'{B_OPEN}', '{B_RESEARCH}', or 'Later, not now'",
    "Open proposals / decisions:": "'Open decisions:' and 'Suggestions not yet accepted:'",
}

# --- Resume Note labels (templates/resume-note.md) -------------------------

NOTE_HEADER = "RESUME NOTE (paste this at the start of your next chat)"
N_STATUS = "Brief status:"
N_IDEA = "Idea:"
N_GOAL = "Goal:"
N_WHO = "Who it is for:"
N_REQS = "Key requirements:"
N_CONSTRAINTS = "Constraints:"
N_SIZE = "Size:"
N_FIRST = "First version:"
N_LATER = "Later, not now:"
N_NOTDOING = "Not doing:"
N_STEP = "First step agreed:"
N_PLAN = "Plan:"
N_RISK = "Main risk:"
N_PROGRESS = "Progress so far:"
N_OPEN = "Open decisions:"
N_PENDING = "Suggestions not yet accepted:"
N_RESEARCH = "Still to research:"
N_VERIFIED = "Verified facts / sources:"
N_ASSUME = "Assumptions agreed:"
N_REJECTED = "Rejected or replaced:"
N_DATE = "Date of this note:"

NOTE_REQUIRED = [N_STATUS, N_IDEA, N_GOAL, N_STEP, N_DATE]
# Step 0: core fields a complete (Final) note must hold.
NOTE_CORE = [N_WHO, N_REQS, N_SIZE, N_FIRST, N_RISK, N_PLAN]
NOTE_LABELS = [
    N_STATUS, N_IDEA, N_GOAL, N_WHO, N_REQS, N_CONSTRAINTS, N_SIZE, N_FIRST, N_LATER,
    N_NOTDOING, N_STEP, N_PLAN, N_RISK, N_PROGRESS, N_OPEN, N_PENDING, N_RESEARCH, N_VERIFIED, N_ASSUME,
    N_REJECTED, N_DATE,
] + list(LEGACY)
BRIEF_LABELS += list(LEGACY)

# --- Style -----------------------------------------------------------------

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
LIST_ITEM_RE = re.compile(r"^\s*(?:\d+[.)]|[-*]|\[[ xX]\]|[-*]\s+\[[ xX]\])\s+\S")
TOP_ITEM_RE = re.compile(r"^(?:\d+[.)]|[-*]|[-*]\s+\[[ xX]\])\s+\S")
EMPTY_VALUES = {"", "none", "nothing", "n/a"}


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


def section_end(lines: list[str], start: int, end: int, labels: list[str]) -> int:
    """Index of the first line after `start` that begins another section."""
    for i in range(start + 1, end):
        s = lines[i].strip()
        if any(s.startswith(lbl) for lbl in labels):
            return i
    return end


def section_text(lines: list[str], i: int, end: int, label: str, labels: list[str]) -> str:
    stop = section_end(lines, i, end, labels)
    parts = [value_of(lines[i], label)] + [lines[j].strip() for j in range(i + 1, stop)]
    return " ".join(p for p in parts if p).strip()


def is_empty(value: str) -> bool:
    return value.strip().strip(".").strip().lower() in EMPTY_VALUES


def is_not_decided(value: str) -> bool:
    return value.strip().strip(".").strip().lower() == "not decided yet"


def has_tag(text: str) -> bool:
    return any(t in text for t in TAGS)


def check_style(text: str, rep: Report) -> None:
    for i, line in enumerate(text.splitlines(), 1):
        if "—" in line or "–" in line:
            rep.error(f"line {i}: em or en dash found; use a period, comma, colon, or parentheses")
        if "!" in line:
            rep.warn(f"line {i}: exclamation mark found (fine only inside the person's own quoted words)")
        if EMOJI_RE.search(line):
            rep.error(f"line {i}: emoji found")
        if "**" in line:
            rep.warn(f"line {i}: bold text found; don't bold words for decoration")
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


def check_legacy(lines: list[str], rep: Report) -> None:
    for i, line in enumerate(lines):
        s = line.strip()
        for old, new in LEGACY.items():
            if s.startswith(old):
                rep.error(f"line {i + 1}: old template label '{old}'; use {new}")


def check_brief(lines: list[str], start: int, end: int, status: str | None, rep: Report) -> None:
    for label in BRIEF_REQUIRED:
        if find_line(lines, label, start, end) < 0:
            rep.error(f"Idea Brief: missing label '{label}'")

    block = lines[max(0, start - 2):start + 1]
    has_draft_mark = any(l.strip().upper().startswith("DRAFT") or "(DRAFT)" in l.upper() for l in block)
    if status == "Draft" and not has_draft_mark:
        rep.error("Idea Brief: Resume Note says Draft but the brief is not marked DRAFT")
    if status == "Final" and has_draft_mark:
        rep.error("Idea Brief: Resume Note says Final but the brief is still marked DRAFT")
    # A brief shown without a note and without the DRAFT mark presents itself as Final.
    final = status == "Final" or (status is None and not has_draft_mark)

    if final:
        for i in range(start, end):
            if SUGGESTION in lines[i]:
                rep.error(
                    f"line {i + 1}: final brief still holds '{SUGGESTION}'; "
                    "Final needs every proposal accepted, replaced, or rejected (readiness check)"
                )
        for label, name in ((B_OPEN, "Open decisions"), (B_PENDING, "Suggestions not yet accepted")):
            i = find_line(lines, label, start, end)
            if i >= 0:
                val = section_text(lines, i, end, label, BRIEF_LABELS)
                if not is_empty(val):
                    rep.error(f"Idea Brief: final brief has '{name}' not empty; write 'None' only when nothing is open (readiness check)")
        i = find_line(lines, B_STEP, start, end)
        if i >= 0 and (is_not_decided(value_of(lines[i], B_STEP)) or not value_of(lines[i], B_STEP)):
            rep.error("Idea Brief: final brief has no agreed first step; it stays DRAFT until a step is agreed")
        i = find_line(lines, B_RISK, start, end)
        if i >= 0:
            risk = section_text(lines, i, end, B_RISK, BRIEF_LABELS)
            if not risk or is_not_decided(risk):
                rep.error("Idea Brief: final brief has no accepted main risk; write the risk they accepted or 'None found' (readiness check)")

    size_i = find_line(lines, B_SIZE, start, end)
    size_val = ""
    if size_i >= 0:
        size_val = value_of(lines[size_i], B_SIZE).replace(SUGGESTION, "").strip()
        if size_val.startswith("Small / Medium / Large"):
            rep.error("Idea Brief: Size still shows the template choices; pick one or write 'Not decided yet'")
        elif not re.match(r"(Small|Medium|Large|Not decided yet)\b", size_val, re.I):
            rep.error(f"Idea Brief: Size must be Small, Medium, Large, or 'Not decided yet' (got '{size_val}')")

    req_i = find_line(lines, B_REQS, start, end)
    if req_i >= 0:
        stop = section_end(lines, req_i, end, BRIEF_LABELS)
        for j in range(req_i + 1, stop):
            s = lines[j].strip()
            if LIST_ITEM_RE.match(lines[j]) and not (has_tag(s) or SUGGESTION in s or "Not decided yet" in s):
                msg = f"line {j + 1}: requirement has no source tag ((you said), (you accepted my suggestion), (checked: ...), (later: ...))"
                (rep.error if final else rep.warn)(msg)

    fv_i = find_line(lines, B_FIRST, start, end)
    if fv_i >= 0:
        stop = section_end(lines, fv_i, end, BRIEF_LABELS)
        outcomes = [j for j in range(fv_i + 1, stop) if TOP_ITEM_RE.match(lines[j])]
        # Items built in an earlier round keep their "(built: ...)" mark and don't count toward this round's limit.
        open_outcomes = [j for j in outcomes if "(built:" not in lines[j]]
        if len(open_outcomes) > 3:
            rep.warn(
                f"Idea Brief: first version has {len(open_outcomes)} outcomes not built yet; the limit is 3 unless "
                "the person chose more (Step 3, use Guided decisions)"
            )
        done_lines = sum(1 for j in range(fv_i + 1, stop) if "Done when:" in lines[j])
        decided = [j for j in outcomes if "Not decided yet" not in lines[j]]
        if decided and done_lines < len(decided):
            rep.warn("Idea Brief: each first-version outcome needs a 'Done when:' line (how they'll know it's done)")

    later_i = find_line(lines, B_LATER, start, end)
    if later_i >= 0:
        val = section_text(lines, later_i, end, B_LATER, BRIEF_LABELS)
        if not is_empty(val) and not is_not_decided(val) and "(later:" not in val and "revisit" not in val.lower():
            rep.warn("Idea Brief: 'Later, not now' items should say when to revisit them")

    plan_i = find_line(lines, B_PLAN, start, end)
    if plan_i >= 0:
        stop = section_end(lines, plan_i, end, BRIEF_LABELS)
        plan_body = " ".join(lines[plan_i:stop])
        if "(one of these, by size)" in lines[plan_i] or ("- Small:" in plan_body and "- Medium:" in plan_body):
            rep.error("Idea Brief: PLAN still shows the template options; include only the plan for the chosen size")
        n = sum(1 for j in range(plan_i + 1, stop) if TOP_ITEM_RE.match(lines[j]))
        if n > 5:
            rep.error(f"Idea Brief: plan has {n} items; the limit is 5")
        if size_val.lower().startswith("medium") and 0 < n < 3:
            rep.warn(f"Idea Brief: Medium size has 3 to 5 milestones (found {n})")

    for label in (B_ASSUME, B_NOTDOING):
        i = find_line(lines, label, start, end)
        if i >= 0:
            val = section_text(lines, i, end, label, BRIEF_LABELS)
            if SUGGESTION in val or "Unknown:" in val:
                rep.error(f"line {i + 1}: '{label}' may hold only what the person accepted or chose")

    i = find_line(lines, B_REJECTED, start, end)
    if i >= 0 and SUGGESTION in section_text(lines, i, end, B_REJECTED, BRIEF_LABELS):
        rep.warn(f"line {i + 1}: 'Rejected or replaced' items no longer need the '{SUGGESTION}' label")

    for i in range(start, end):
        if "..." in lines[i]:
            rep.warn(f"line {i + 1}: placeholder '...' left in the brief")


def check_note(lines: list[str], start: int, end: int, rep: Report) -> str | None:
    if lines[start].strip() != NOTE_HEADER:
        rep.error(f"Resume Note: header must be exactly '{NOTE_HEADER}'")
    for label in NOTE_REQUIRED:
        if find_line(lines, label, start, end) < 0:
            rep.error(f"Resume Note: missing label '{label}'")

    status = None
    si = find_line(lines, N_STATUS, start, end)
    if si >= 0:
        val = value_of(lines[si], N_STATUS)
        if val in STATUSES:
            status = val
        else:
            rep.error(f"Resume Note: Brief status must be one of {', '.join(STATUSES)} (got '{val}')")

    def val(label: str) -> str | None:
        i = find_line(lines, label, start, end)
        return None if i < 0 else section_text(lines, i, end, label, NOTE_LABELS)

    step = val(N_STEP)
    if step is not None:
        if SUGGESTION in step or "Unknown:" in step:
            rep.error("Resume Note: 'First step agreed' holds a suggestion or unknown; record only an accepted step or 'Not decided yet'")
        if not step:
            rep.error("Resume Note: 'First step agreed' is empty; write the accepted step or 'Not decided yet'")

    if status == "Final":
        for label in NOTE_CORE:
            if find_line(lines, label, start, end) < 0:
                rep.error(f"Resume Note: Final note is missing core field '{label}'")
        if step is not None and is_not_decided(step):
            rep.error("Resume Note: Final note has no agreed first step; set Brief status to 'Draft'")
        risk = val(N_RISK)
        if risk is not None and (not risk or is_not_decided(risk)):
            rep.error("Resume Note: Final note has no accepted main risk; write the accepted risk or 'None found', or set Brief status to 'Draft'")
        for label, name in ((N_OPEN, "Open decisions"), (N_PENDING, "Suggestions not yet accepted")):
            v = val(label)
            if v is not None and not is_empty(v):
                rep.error(f"Resume Note: Final note has '{name}' not empty; set Brief status to 'Draft' or resolve them")

    v = val(N_ASSUME)
    if v is not None and (SUGGESTION in v or "Unknown:" in v):
        rep.error("Resume Note: 'Assumptions agreed' may hold only assumptions the person accepted")

    # These fields hold only agreed content by definition of the template.
    for label in (N_REQS, N_FIRST, N_RISK, N_NOTDOING):
        v = val(label)
        if v is not None and SUGGESTION in v:
            rep.error(f"Resume Note: '{label}' holds a suggestion; it may hold only agreed items")
    for label in (N_GOAL, N_SIZE):
        v = val(label)
        if v is not None and SUGGESTION in v:
            rep.warn(f"Resume Note: '{label}' holds a labeled suggestion; prefer listing it under 'Suggestions not yet accepted'")

    v = val(N_REQS)
    if v and not is_not_decided(v) and not has_tag(v):
        rep.warn("Resume Note: 'Key requirements' should keep their source tags from the brief")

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

    check_legacy(lines, rep)
    check_style(text, rep)

    for w in rep.warnings:
        print(f"WARN: {w}")
    for e in rep.errors:
        print(f"ERROR: {e}")
    print(f"RESULT: {'FAIL' if rep.errors else 'PASS'} ({len(rep.errors)} errors, {len(rep.warnings)} warnings)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
