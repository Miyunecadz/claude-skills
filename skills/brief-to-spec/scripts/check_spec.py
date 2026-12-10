#!/usr/bin/env python3
"""Lint a SPEC produced by the brief-to-spec skill.

Checks only the mechanical rules. Meaning (does every story serve a brief
item? is each criterion really checkable?) still needs the manual checklist
in SKILL.md.

Usage:
    python3 check_spec.py <file>      # or "-" to read stdin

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
TAGS = ("(from brief)", "(you said)", "(you accepted my suggestion)", "(checked:")
STATUSES = ("Draft", "Final")

SECTIONS = [
    "Goal",
    "People and roles",
    "First version",
    "Rules that apply everywhere",
    "How it will be built",
    "Build rules",
    "Out of scope",
    "Assumptions and main risk",
    "Open questions",
    "Decision log",
]

SECTION_LABELS = {
    "Goal": ["Done looks like:", "Constraints:"],
    "How it will be built": [
        "Who builds it:",
        "Platform:",
        "Sign-in and access:",
        "Data it keeps:",
        "Integrations:",
        "Stack:",
        "Hosting:",
        "Running cost per month:",
    ],
    "Build rules": ["Always:", "Ask first:", "Never:"],
    "Out of scope": ["Later, not now:", "Not doing:"],
    "Assumptions and main risk": ["Assumptions:", "Main risk:"],
    "Open questions": ["Open decisions:", "Suggestions not yet accepted:", "Still to research:"],
    "Decision log": ["Rejected or replaced:"],
}

# Sections where "Unknown:" may remain in a Final spec.
UNKNOWN_OK = {"Assumptions and main risk", "Open questions", "Decision log"}

ITEM_RE = re.compile(r"^###\s+F(\d+)\.\s+\S")
ID_RE = re.compile(r"^-\s+(S|AC|E)(\d+)\.(\d+)\s+(.*)$")
PLACEHOLDER_RE = re.compile(r"<(role|situation|action|step|item|reason|visible result|expected behaviour|the [^>]+|first-version item[^>]*|next item|idea name[^>]*|time, deadline[^>]*|file name[^>]*|date[^>]*)>")
COST_RE = re.compile(r"\d")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def strip_outer_fence(text: str) -> str:
    """Remove one fence wrapping the whole spec, as when it is shown in chat."""
    lines = text.strip("\n").splitlines()
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```":
        return "\n".join(lines[1:-1])
    return text


def has_tag(line: str) -> bool:
    return any(t in line for t in TAGS) or SUGGESTION in line


def split_sections(lines: list[str]) -> dict[str, tuple[int, int]]:
    """Map each '## Name' heading to its (start, end) line range."""
    heads = [(i, ln[3:].strip()) for i, ln in enumerate(lines) if ln.startswith("## ")]
    out: dict[str, tuple[int, int]] = {}
    for n, (i, name) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        out.setdefault(name, (i, end))
    return out


def label_value(lines: list[str], start: int, end: int, label: str) -> str | None:
    for ln in lines[start:end]:
        if ln.startswith(label):
            return ln[len(label):].strip()
    return None


def check_header(lines: list[str], rep: Report) -> str | None:
    status = None
    for ln in lines:
        if ln.startswith("Spec status:"):
            value = ln.split(":", 1)[1].strip()
            if value not in STATUSES:
                rep.error(f"'Spec status:' must be Draft or Final, got '{value}'")
            else:
                status = value
            break
    else:
        rep.error("missing 'Spec status:' line")
    for label in ("Source brief:", "Last updated:"):
        if not any(ln.startswith(label) for ln in lines):
            rep.error(f"missing '{label}' line")
    return status


def check_sections(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    found = [ln[3:].strip() for ln in lines if ln.startswith("## ")]
    for name in SECTIONS:
        if name not in secs:
            rep.error(f"missing section '## {name}'")
    order = [n for n in found if n in SECTIONS]
    expected = [n for n in SECTIONS if n in order]
    if order != expected:
        rep.error("sections are out of order; follow templates/spec.md")
    for name, labels in SECTION_LABELS.items():
        if name not in secs:
            continue
        s, e = secs[name]
        for label in labels:
            value = label_value(lines, s, e, label)
            if value is None:
                rep.error(f"'## {name}': missing '{label}'")
            elif value in ("", "..."):
                rep.error(f"'## {name}': '{label}' is empty; write a value, 'Not decided yet', or 'None'")


def check_items(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    if "First version" not in secs:
        return
    s, e = secs["First version"]
    items = [(i, int(m.group(1))) for i in range(s, e) if (m := ITEM_RE.match(lines[i]))]
    if not items:
        rep.error("'## First version' has no items; use '### F1. <item>'")
        return
    nums = [n for _, n in items]
    if nums != list(range(1, len(nums) + 1)):
        rep.warn(f"item numbers are {nums}; expected F1, F2, ... in order")

    seen: set[str] = set()
    for k, (start, num) in enumerate(items):
        end = items[k + 1][0] if k + 1 < len(items) else e
        block = lines[start:end]
        if not any(ln.startswith('Covers brief "Done when":') for ln in block):
            rep.error(f"F{num}: missing 'Covers brief \"Done when\":' line")
        for label in ("User stories:", "Acceptance criteria:", "Edge cases:"):
            if not any(ln.strip() == label for ln in block):
                rep.error(f"F{num}: missing '{label}'")
        counts = {"S": 0, "AC": 0, "E": 0}
        for ln in block:
            m = ID_RE.match(ln)
            if not m:
                continue
            kind, item_no, _, body = m.groups()
            ident = f"{kind}{item_no}.{m.group(3)}"
            counts[kind] += 1
            if int(item_no) != num:
                rep.error(f"F{num}: {ident} belongs to F{item_no}; number it {kind}{num}.x")
            if ident in seen:
                rep.error(f"duplicate ID {ident}")
            seen.add(ident)
            if kind == "S":
                if not re.match(r"As\s", body) or "so that" not in body:
                    rep.warn(f"{ident}: write stories as 'As <role>, I want <action>, so that <reason>.'")
                if not has_tag(body):
                    rep.error(f"{ident}: story has no source tag")
            elif kind == "AC":
                low = body.lower()
                if not body.startswith("Given") or " when " not in low or " then " not in low:
                    rep.warn(f"{ident}: write criteria as 'Given ..., when ..., then ...'")
            elif kind == "E":
                if ":" not in body:
                    rep.warn(f"{ident}: write edge cases as '<situation>: <expected behaviour>'")
                if not has_tag(body) and "Unknown:" not in body:
                    rep.error(f"{ident}: edge case has no source tag")
        names = {"S": "user story", "AC": "acceptance criterion", "E": "edge case"}
        for kind, count in counts.items():
            if count == 0:
                rep.error(f"F{num}: needs at least one {names[kind]} ({kind}{num}.1)")


def check_final(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        if SUGGESTION in ln:
            rep.error(f"line {i}: Final spec still holds a '{SUGGESTION}' label")
        if "Not decided yet" in ln:
            rep.error(f"line {i}: Final spec still has 'Not decided yet'")
    for name, (s, e) in secs.items():
        if name in UNKNOWN_OK:
            continue
        for i in range(s, e):
            if "Unknown:" in lines[i]:
                rep.error(f"line {i + 1}: Final spec has 'Unknown:' in '## {name}'; decide it or move it to research")
    if "Open questions" in secs:
        s, e = secs["Open questions"]
        for label in ("Open decisions:", "Suggestions not yet accepted:"):
            value = label_value(lines, s, e, label)
            if value is not None and value != "None":
                rep.error(f"Final spec: '{label}' must be None")


def check_cost(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    if "How it will be built" not in secs:
        return
    s, e = secs["How it will be built"]
    value = label_value(lines, s, e, "Running cost per month:")
    if value and COST_RE.search(value) and not any(t in value for t in ("(checked:", "(you said)", "(from brief)")):
        rep.warn("'Running cost per month:' gives a number without '(checked: source)' or '(you said)'")


def check_style(lines: list[str], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```"):
            rep.error(f"line {i}: code block found; a spec holds no code, schemas, or configuration")
        if PLACEHOLDER_RE.search(ln):
            rep.error(f"line {i}: template placeholder left in: {ln.strip()}")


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

    lines = strip_outer_fence(raw).splitlines()
    if not any(ln.startswith("# SPEC:") for ln in lines):
        print("ERROR: no '# SPEC:' title found; nothing to check", file=sys.stderr)
        return 2

    rep = Report()
    status = check_header(lines, rep)
    secs = split_sections(lines)
    check_sections(lines, secs, rep)
    check_items(lines, secs, rep)
    if status == "Final":
        check_final(lines, secs, rep)
    check_cost(lines, secs, rep)
    check_style(lines, rep)

    for w in rep.warnings:
        print(f"WARN: {w}")
    for e in rep.errors:
        print(f"ERROR: {e}")
    print(f"RESULT: {'FAIL' if rep.errors else 'PASS'} ({len(rep.errors)} errors, {len(rep.warnings)} warnings)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
