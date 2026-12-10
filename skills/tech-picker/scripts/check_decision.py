#!/usr/bin/env python3
"""Lint a decision record produced by the tech-picker skill.

Checks only the mechanical rules. Meaning (do the options fit the person's
limits? is the reason tied to their situation?) still needs the manual
check in SKILL.md.

Usage:
    python3 check_decision.py <file>      # or "-" to read stdin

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
TAGS = ("(from spec)", "(from brief)", "(you said)", "(you accepted my suggestion)", "(checked:")
PERSON_TAGS = ("(you said)", "(you accepted my suggestion)")
SOURCED = ("(checked:", "(you said)", "(from spec)", "(from brief)", "Unknown:")
STATUSES = ("Proposed", "Decided")
AREAS = (
    "Who builds it",
    "Platform",
    "Sign-in and access",
    "Data it keeps",
    "Integrations",
    "Stack",
    "Hosting",
    "Running cost per month",
)
HEADER_LABELS = ("Area:", "For:", "Source:", "Date:", "Replaces:")
SECTIONS = [
    "What it must do",
    "About you",
    "Options",
    "Choice",
    "Facts checked",
    "For SPEC.md",
]
ABOUT_LABELS = ("Skills:", "Time:", "Money:", "Devices:")
OPTION_LABELS = ("What it is:", "Fits:", "Costs:", "Limits:", "Drawback:")
CHOICE_LABELS = ("Chosen:", "Why:", "Gives up:", "Revisit when:")
EMPTY = ("", "...")

OPTION_RE = re.compile(r"^###\s+([A-Z])\.\s+\S")
CHOSEN_RE = re.compile(r"^\s*(?:" + re.escape(SUGGESTION) + r"\s*)?([A-Z])\.\s")
DATE_RE = re.compile(r"\b(19|20)\d\d\b|date not known")
NUMBER_RE = re.compile(r"\d")
PLACEHOLDER_RE = re.compile(r"<(the question[^>]*|SPEC\.md field|idea name[^>]*|date[^>]*|need[^>]*|option name|one plain sentence|why it suits[^>]*|at their volume|source|fact|letter|Area|\.\.\.|file name|reason tied[^>]*|the point[^>]*|the main one[^>]*|the ones that matter[^>]*|what the other[^>]*|the choice in one line|other SPEC\.md fields[^>]*|famous options[^>]*)>")
MAX_LINES = 90


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def strip_outer_fence(text: str) -> str:
    """Remove one fence wrapping the whole record, as when it is shown in chat."""
    lines = text.strip("\n").splitlines()
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```":
        return "\n".join(lines[1:-1])
    return text


def split_sections(lines: list[str]) -> dict[str, tuple[int, int]]:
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


def check_header(lines: list[str], rep: Report) -> tuple[str | None, str | None]:
    status = None
    for ln in lines:
        if ln.startswith("Decision status:"):
            value = ln.split(":", 1)[1].strip()
            if value not in STATUSES:
                rep.error(f"'Decision status:' must be Proposed or Decided, got '{value}'")
            else:
                status = value
            break
    else:
        rep.error("missing 'Decision status:' line")
    area = None
    for label in HEADER_LABELS:
        value = label_value(lines, 0, len(lines), label)
        if value is None:
            rep.error(f"missing '{label}' line")
        elif value in EMPTY:
            rep.error(f"'{label}' is empty")
        elif label == "Area:":
            area = value
            if value not in AREAS and not value.startswith("Other:"):
                rep.error(f"'Area:' must be a SPEC.md build field ({', '.join(AREAS)}) or 'Other: <name>', got '{value}'")
    return status, area


def check_sections(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for name in SECTIONS:
        if name not in secs:
            rep.error(f"missing section '## {name}'")
    order = [n for n in (ln[3:].strip() for ln in lines if ln.startswith("## ")) if n in SECTIONS]
    if order != [n for n in SECTIONS if n in order]:
        rep.error("sections are out of order; follow templates/decision-record.md")


def check_needs(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    if "What it must do" in secs:
        s, e = secs["What it must do"]
        items = [ln for ln in lines[s + 1:e] if ln.startswith("- ")]
        if not items:
            rep.error("'## What it must do' lists no needs")
        for ln in items:
            if not any(t in ln for t in SOURCED):
                rep.error(f"need has no source tag: {ln.strip()}")
    if "About you" in secs:
        s, e = secs["About you"]
        for label in ABOUT_LABELS:
            value = label_value(lines, s, e, label)
            if value is None:
                rep.error(f"'## About you': missing '{label}'")
            elif value in EMPTY:
                rep.error(f"'## About you': '{label}' is empty; write it or 'Unknown:'")
            elif not any(t in value for t in SOURCED):
                rep.error(f"'## About you': '{label}' has no source tag or 'Unknown:'")


def check_options(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> list[str]:
    if "Options" not in secs:
        return []
    s, e = secs["Options"]
    opts = [(i, m.group(1)) for i in range(s, e) if (m := OPTION_RE.match(lines[i]))]
    letters = [l for _, l in opts]
    if len(opts) < 2:
        rep.error(f"'## Options' has {len(opts)} option(s); compare 2 or 3")
    elif len(opts) > 3:
        rep.error(f"'## Options' has {len(opts)} options; compare 2 or 3 and list the rest under 'Left out:'")
    expected = [chr(ord("A") + k) for k in range(len(letters))]
    if letters != expected:
        rep.error(f"options are lettered {letters}; use {expected}")
    for k, (start, letter) in enumerate(opts):
        end = opts[k + 1][0] if k + 1 < len(opts) else e
        for label in OPTION_LABELS:
            value = label_value(lines, start, end, label)
            if value is None:
                rep.error(f"option {letter}: missing '{label}'")
            elif value in EMPTY:
                rep.error(f"option {letter}: '{label}' is empty")
            elif label == "Costs:" and not any(t in value for t in SOURCED):
                rep.error(f"option {letter}: 'Costs:' needs '(checked: source, date)', '(you said)', or 'Unknown:'")
            elif label == "Limits:" and NUMBER_RE.search(value) and not any(t in value for t in SOURCED):
                rep.warn(f"option {letter}: 'Limits:' states a number without '(checked: source, date)' or 'Unknown:'")
    if label_value(lines, s, e, "Left out:") is None:
        rep.warn("'## Options': missing 'Left out:' line (write None if nothing was left out)")
    return letters


def check_choice(lines: list[str], secs: dict[str, tuple[int, int]], status: str | None,
                 letters: list[str], rep: Report) -> None:
    if "Choice" not in secs:
        return
    s, e = secs["Choice"]
    values = {}
    for label in CHOICE_LABELS:
        value = label_value(lines, s, e, label)
        if value is None:
            rep.error(f"'## Choice': missing '{label}'")
        elif value in EMPTY:
            rep.error(f"'## Choice': '{label}' is empty")
        values[label] = value
    chosen = values.get("Chosen:")
    if not chosen or chosen in EMPTY:
        return
    m = CHOSEN_RE.match(chosen)
    if status == "Decided":
        if SUGGESTION in chosen or "Not decided yet" in chosen:
            rep.error("Decided record: 'Chosen:' still holds a suggestion or 'Not decided yet'")
        if not any(t in chosen for t in PERSON_TAGS):
            rep.error("Decided record: 'Chosen:' must end with '(you said)' or '(you accepted my suggestion)'")
        revisit = values.get("Revisit when:")
        if revisit and revisit in ("Not decided yet", "None"):
            rep.error("Decided record: 'Revisit when:' needs a real trigger")
        for i, ln in enumerate(lines, 1):
            if SUGGESTION in ln:
                rep.error(f"line {i}: Decided record still holds a '{SUGGESTION}' label")
    elif status == "Proposed":
        if not (chosen.startswith(SUGGESTION) or chosen.startswith("Not decided yet")):
            rep.error(f"Proposed record: 'Chosen:' must start with '{SUGGESTION}' or 'Not decided yet'")
        if any(t in chosen for t in PERSON_TAGS):
            rep.error("Proposed record: 'Chosen:' carries a person's tag; set the status to Decided or remove the tag")
    if not chosen.startswith("Not decided yet"):
        if not m:
            rep.error("'Chosen:' must name an option by its letter, for example 'A. <name>'")
        elif letters and m.group(1) not in letters:
            rep.error(f"'Chosen:' names option {m.group(1)}, which is not in '## Options'")


def check_facts(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    checked_inline = any("(checked:" in ln for ln in lines)
    if "Facts checked" not in secs:
        return
    s, e = secs["Facts checked"]
    facts = [ln for ln in lines[s + 1:e] if ln.startswith("- ")]
    if checked_inline and not facts:
        rep.error("options cite '(checked: ...)' but '## Facts checked' lists no facts")
    for ln in facts:
        if not DATE_RE.search(ln):
            rep.warn(f"fact has no date checked: {ln.strip()}")
    for i, ln in enumerate(lines, 1):
        if "(checked:" in ln and not DATE_RE.search(ln):
            rep.warn(f"line {i}: '(checked: ...)' without a date")
    if label_value(lines, s, e, "Still unknown:") is None:
        rep.error("'## Facts checked': missing 'Still unknown:' line (write None if nothing is unknown)")


def check_spec_line(lines: list[str], secs: dict[str, tuple[int, int]], area: str | None, rep: Report) -> None:
    if "For SPEC.md" not in secs:
        return
    s, e = secs["For SPEC.md"]
    body = [ln for ln in lines[s + 1:e] if ln.strip()]
    if not body:
        rep.error("'## For SPEC.md' is empty")
        return
    line = body[0]
    if area and area in AREAS and not line.startswith(f"{area}:"):
        rep.error(f"'## For SPEC.md' line must start with '{area}:' to match 'Area:'")
    # The tag may share its parentheses with the file reference: "(you said; see decisions/...)".
    if not any(t.rstrip(")") in line for t in TAGS) and SUGGESTION not in line and "Not decided yet" not in line:
        rep.error("'## For SPEC.md' line has no source tag")
    also = label_value(lines, s, e, "Also affects:")
    if also is None:
        rep.error("'## For SPEC.md': missing 'Also affects:' line (other SPEC.md fields or IDs this choice changes, or None)")
    elif also in EMPTY:
        rep.error("'## For SPEC.md': 'Also affects:' is empty; name the SPEC.md fields or IDs this choice changes, or write None")


def check_style(lines: list[str], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```"):
            rep.error(f"line {i}: code block found; a decision record holds no code, commands, or configuration")
        if PLACEHOLDER_RE.search(ln):
            rep.error(f"line {i}: template placeholder left in: {ln.strip()}")
    if len(lines) > MAX_LINES:
        rep.warn(f"record is {len(lines)} lines; keep it to about one screen (under {MAX_LINES})")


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
    if not any(ln.startswith("# Decision:") for ln in lines):
        print("ERROR: no '# Decision:' title found; nothing to check", file=sys.stderr)
        return 2

    rep = Report()
    status, area = check_header(lines, rep)
    secs = split_sections(lines)
    check_sections(lines, secs, rep)
    check_needs(lines, secs, rep)
    letters = check_options(lines, secs, rep)
    check_choice(lines, secs, status, letters, rep)
    check_facts(lines, secs, rep)
    check_spec_line(lines, secs, area, rep)
    check_style(lines, rep)

    for w in rep.warnings:
        print(f"WARN: {w}")
    for e in rep.errors:
        print(f"ERROR: {e}")
    print(f"RESULT: {'FAIL' if rep.errors else 'PASS'} ({len(rep.errors)} errors, {len(rep.warnings)} warnings)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
