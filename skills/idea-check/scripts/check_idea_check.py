#!/usr/bin/env python3
"""Lint an IDEA_CHECK.md produced by the idea-check skill.

Checks only the mechanical rules. Meaning (is every alternative real and
fairly described? does the verdict follow from the evidence?) still needs
the manual check in SKILL.md.

Usage:
    python3 check_idea_check.py <file>      # or "-" to read stdin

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

TITLE = "# IDEA CHECK:"
SUGGESTION = "Suggestion (your call):"
NOT_DECIDED = "Not decided yet"
PERSON_TAGS = ("(you said)", "(you accepted my suggestion)")
SOURCE_TAGS = ("(from brief)", "(you said)", "(you accepted my suggestion)", "(checked:")
COST_SOURCES = ("(checked:", "(you said)", "Unknown:")
DEMAND_SOURCES = SOURCE_TAGS + ("Unknown:",)
STATUSES = ("Draft", "Final")
HEADER_LABELS = ("Check status:", "Source brief:", "Last updated:")
SECTIONS = [
    "What we checked",
    "Existing alternatives",
    "Signs of demand",
    "Verdict",
    "For IDEA_BRIEF.md",
]
CHECKED_LABELS = ("Goal:", "Riskiest assumption:", "Question:")
ALT_LABELS = ("What it does:", "Cost:", "Fits the goal:", "Missing for you:")
VERDICT_LABELS = ("Assumption holds:", "Recommendation:", "Why:", "What would change this:")
HOLDS = ("Yes", "Partly", "No", "Not known yet", "Not checked")
VERDICTS = ("Build it", "Use an existing tool", "Adapt an existing tool", "Rethink first")
TOOL_VERDICTS = ("Use an existing tool", "Adapt an existing tool")

# Labels exactly as in the idea-clarifier Idea Brief template, so each line
# can be pasted into the matching field of IDEA_BRIEF.md.
B_VERIFIED = "Verified facts / sources (only if you checked any):"
B_ASSUME = "Assumptions you agreed to:"
B_RISK = "Main risk (what could stop the first version, and how the plan checks it):"
B_REJECTED = "Rejected or replaced (don't bring back):"
BRIEF_LABELS = (B_VERIFIED, B_ASSUME, B_RISK, B_REJECTED)
CHANGES = "Goal or first version changes:"
# Short labels from the Resume Note; written in the brief form instead.
NOTE_LABELS = {
    "Verified facts / sources:": B_VERIFIED,
    "Assumptions agreed:": B_ASSUME,
    "Main risk:": B_RISK,
    "Rejected or replaced:": B_REJECTED,
}

ALT_RE = re.compile(r"^###\s+A(\d+)\.\s+\S")
REF_RE = re.compile(r"\(A(\d+)\)")
DATE_RE = re.compile(r"\b(19|20)\d\d\b|date not known")
PLACEHOLDER_RE = re.compile(
    r"<(idea[^>]*|date[^>]*|Draft or Final|the goal[^>]*|the assumption[^>]*|the question[^>]*|"
    r"what you searched[^>]*|name|one plain sentence|price[^>]*|source|how it[^>]*|what it[^>]*|"
    r"evidence[^>]*|what the person[^>]*|Yes / Partly[^>]*|one of[^>]*|reason[^>]*|"
    r"the point[^>]*|fact[^>]*|assumption[^>]*|risk[^>]*|item[^>]*|No, or[^>]*|\.\.\.)>"
)
BANNED = re.compile(
    r"\b(pivotal|crucial(?:ly)?|robust(?:ly|ness)?|seamless(?:ly)?|leverag(?:e|es|ed|ing)|"
    r"delv(?:e|es|ed|ing)|showcas(?:e|es|ed|ing)|vibrant|testament|game[- ]changer|"
    r"revolutionary|cutting[- ]edge|world[- ]class|best[- ]in[- ]class|supercharge[sd]?)\b",
    re.I,
)
EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\U0001F900-\U0001F9FF\uFE0F]"
)
MAX_LINES = 100
MAX_ALTERNATIVES = 5
EMPTY = ("", "...")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def strip_outer_fence(text: str) -> str:
    """Remove one fence wrapping the whole file, as when it is shown in chat."""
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


def check_header(lines: list[str], rep: Report) -> str | None:
    first_section = next((i for i, ln in enumerate(lines) if ln.startswith("## ")), len(lines))
    status = None
    for label in HEADER_LABELS:
        value = label_value(lines, 0, first_section, label)
        if value is None:
            rep.error(f"missing '{label}' line above the first section")
        elif value in EMPTY:
            rep.error(f"'{label}' is empty")
        elif label == "Check status:":
            if value not in STATUSES:
                rep.error(f"'Check status:' must be Draft or Final, got '{value}'")
            else:
                status = value
    title = next(ln for ln in lines if ln.startswith(TITLE))
    if title[len(TITLE):].strip() in EMPTY:
        rep.error("title has no idea name after '# IDEA CHECK:'")
    return status


def check_sections(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for name in SECTIONS:
        if name not in secs:
            rep.error(f"missing section '## {name}'")
    order = [n for n in (ln[3:].strip() for ln in lines if ln.startswith("## ")) if n in SECTIONS]
    if order != [n for n in SECTIONS if n in order]:
        rep.error("sections are out of order; follow templates/idea-check.md")


def check_what_we_checked(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    if "What we checked" not in secs:
        return
    s, e = secs["What we checked"]
    for label in CHECKED_LABELS:
        value = label_value(lines, s, e, label)
        if value is None:
            rep.error(f"'## What we checked': missing '{label}'")
        elif value in EMPTY:
            rep.error(f"'## What we checked': '{label}' is empty")
        elif label != "Question:" and not (any(t in value for t in SOURCE_TAGS) or SUGGESTION in value
                                           or value.startswith(NOT_DECIDED)):
            rep.error(f"'## What we checked': '{label}' needs a source tag or '{SUGGESTION}'")


def check_alternatives(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> set[int]:
    if "Existing alternatives" not in secs:
        return set()
    s, e = secs["Existing alternatives"]
    searched = label_value(lines, s, e, "Searched:")
    if searched is None:
        rep.error("'## Existing alternatives': missing 'Searched:' line (what you searched, where, and when)")
    elif searched in EMPTY:
        rep.error("'## Existing alternatives': 'Searched:' is empty")
    elif not DATE_RE.search(searched) and "Unknown:" not in searched:
        rep.warn("'## Existing alternatives': 'Searched:' has no date; add the date, or 'Unknown:' if nothing was searched")
    alts: list[tuple[int, int]] = []
    for i in range(s + 1, e):
        ln = lines[i]
        if ln.startswith("###"):
            m = ALT_RE.match(ln)
            if m:
                alts.append((i, int(m.group(1))))
            else:
                rep.error(f"line {i + 1}: alternative heading must look like '### A1. <name>': {ln.strip()}")
    ids = [n for _, n in alts]
    if not alts:
        if label_value(lines, s, e, "None found:") is None:
            rep.error("'## Existing alternatives' lists no '### A1.' entry and no 'None found:' line")
    else:
        if 0 in ids:
            rep.error("alternative IDs start at A1")
        dupes = sorted({n for n in ids if ids.count(n) > 1})
        for n in dupes:
            rep.error(f"alternative ID A{n} is used more than once; IDs are never reused")
        if not dupes and ids != sorted(ids):
            rep.warn(f"alternative IDs are not in order ({', '.join('A%d' % n for n in ids)}); list them by number")
        if len(alts) > MAX_ALTERNATIVES:
            rep.warn(f"{len(alts)} alternatives listed; keep the closest {MAX_ALTERNATIVES} or fewer")
    for k, (start, n) in enumerate(alts):
        end = alts[k + 1][0] if k + 1 < len(alts) else e
        for label in ALT_LABELS:
            value = label_value(lines, start, end, label)
            if value is None:
                rep.error(f"A{n}: missing '{label}'")
            elif value in EMPTY:
                rep.error(f"A{n}: '{label}' is empty")
            elif label == "Cost:" and not any(t in value for t in COST_SOURCES):
                rep.error(f"A{n}: 'Cost:' needs '(checked: source, date)', '(you said)', or 'Unknown:'")
    return set(ids)


def check_demand(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    if "Signs of demand" not in secs:
        return
    s, e = secs["Signs of demand"]
    items = [ln for ln in lines[s + 1:e] if ln.startswith("- ")]
    if not items and label_value(lines, s, e, "None found:") is None:
        rep.error("'## Signs of demand' lists no evidence and no 'None found:' line")
    for ln in items:
        if not any(t in ln for t in DEMAND_SOURCES):
            rep.error(f"demand item has no source tag or 'Unknown:': {ln.strip()}")


def parse_recommendation(value: str) -> tuple[bool, str | None, str]:
    """Return (is_suggestion, verdict or None, rest of the line)."""
    rest = value
    suggestion = rest.startswith(SUGGESTION)
    if suggestion:
        rest = rest[len(SUGGESTION):].strip()
    for v in (NOT_DECIDED,) + VERDICTS:
        if rest.startswith(v):
            return suggestion, v, rest[len(v):]
    return suggestion, None, rest


def check_verdict(lines: list[str], secs: dict[str, tuple[int, int]], status: str | None,
                  ids: set[int], rep: Report) -> str | None:
    if "Verdict" not in secs:
        return None
    s, e = secs["Verdict"]
    values = {}
    for label in VERDICT_LABELS:
        value = label_value(lines, s, e, label)
        if value is None:
            rep.error(f"'## Verdict': missing '{label}'")
        elif value in EMPTY:
            rep.error(f"'## Verdict': '{label}' is empty")
        values[label] = value
    holds = values.get("Assumption holds:")
    if holds and holds not in EMPTY and not any(holds.startswith(h) for h in HOLDS):
        rep.error(f"'Assumption holds:' must start with one of: {', '.join(HOLDS)}")
    elif holds and holds.startswith("Not checked"):
        risky = label_value(lines, 0, len(lines), "Riskiest assumption:") or ""
        if not risky.startswith("None found"):
            rep.error("'Assumption holds: Not checked' is only for a check whose 'Riskiest assumption:' is 'None found'")
    rec = values.get("Recommendation:")
    if not rec or rec in EMPTY:
        return None
    suggestion, verdict, rest = parse_recommendation(rec)
    if verdict is None:
        rep.error(f"'Recommendation:' must be one of: {', '.join(VERDICTS)} (or '{NOT_DECIDED}' in a Draft)")
        return None
    person = any(t in rest for t in PERSON_TAGS)
    if verdict == NOT_DECIDED:
        if status == "Final":
            rep.error("Final file: 'Recommendation:' is still 'Not decided yet'")
        return verdict
    if suggestion and person:
        rep.error("'Recommendation:' is labelled a suggestion but carries a person's tag; keep one")
    if not suggestion and not person:
        rep.error(f"'Recommendation:' needs '{SUGGESTION}' before it, or '(you said)' or '(you accepted my suggestion)' after it")
    if status == "Final" and suggestion:
        rep.error("Final file: 'Recommendation:' is still a suggestion; the person must accept or change it first")
    if verdict in TOOL_VERDICTS:
        refs = [int(n) for n in REF_RE.findall(rest)]
        if not refs:
            rep.error(f"'Recommendation: {verdict}' must name the alternative, for example '{verdict} (A1)'")
        for n in refs:
            if n not in ids:
                rep.error(f"'Recommendation:' names A{n}, which is not in '## Existing alternatives'")
    return verdict


def check_for_brief(lines: list[str], secs: dict[str, tuple[int, int]], status: str | None,
                    verdict: str | None, rep: Report) -> None:
    if "For IDEA_BRIEF.md" not in secs:
        return
    s, e = secs["For IDEA_BRIEF.md"]
    pasted = 0
    changes = None
    for i in range(s + 1, e):
        ln = lines[i]
        if not ln.strip():
            continue
        if ln.startswith(CHANGES):
            changes = ln[len(CHANGES):].strip()
            continue
        label = next((b for b in BRIEF_LABELS if ln.startswith(b)), None)
        if label is None:
            short = next((n for n in NOTE_LABELS if ln.startswith(n)), None)
            if short:
                rep.error(f"line {i + 1}: use the brief's label '{NOTE_LABELS[short]}' instead of '{short}'")
            else:
                rep.warn(f"line {i + 1}: not a brief field this skill fills; paste lines start with a brief label: {ln.strip()}")
            continue
        pasted += 1
        value = ln[len(label):].strip()
        if value in EMPTY:
            rep.error(f"line {i + 1}: '{label}' is empty; leave the line out instead")
        elif label == B_VERIFIED and "(checked:" not in value:
            rep.error(f"line {i + 1}: a verified fact needs '(checked: source, date)'")
        elif label in (B_ASSUME, B_RISK) and not (any(t in value for t in PERSON_TAGS) or SUGGESTION in value):
            rep.error(f"line {i + 1}: '{label.split(' (')[0]}' needs '(you said)', '(you accepted my suggestion)', or '{SUGGESTION}'")
    if pasted == 0:
        rep.warn("'## For IDEA_BRIEF.md' holds no lines to paste; add the facts checked, or say why none apply")
    if changes is None:
        rep.error(f"'## For IDEA_BRIEF.md': missing '{CHANGES}' line (No, or Yes with what changes)")
        return
    if changes in EMPTY:
        rep.error(f"'{CHANGES}' is empty; write No, or Yes with what changes")
        return
    # The whole word only: "Not decided yet" and "None" must not count as No.
    answer = m.group(1) if (m := re.match(r"(Yes|No)\b", changes)) else None
    if answer is None and not changes.startswith(NOT_DECIDED):
        rep.error(f"'{CHANGES}' must start with Yes or No")
    if answer == "Yes" and "idea-clarifier" not in changes:
        rep.warn(f"'{CHANGES}' is Yes but does not point to idea-clarifier")
    if verdict == "Rethink first" and answer == "No":
        rep.error(f"'Rethink first' changes the goal or first version; '{CHANGES}' must be Yes")
    if verdict == "Use an existing tool" and answer == "No":
        rep.warn(f"'Use an existing tool' usually changes the first version; check '{CHANGES}'")


def check_final(lines: list[str], status: str | None, rep: Report) -> None:
    if status != "Final":
        return
    for i, ln in enumerate(lines, 1):
        if SUGGESTION in ln:
            rep.error(f"line {i}: Final file still holds a '{SUGGESTION}' label")
        if NOT_DECIDED in ln:
            rep.error(f"line {i}: Final file still holds an open decision ('{NOT_DECIDED}')")


def check_style(lines: list[str], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```"):
            rep.error(f"line {i}: code block found; IDEA_CHECK.md holds no code, commands, or configuration")
        if PLACEHOLDER_RE.search(ln):
            rep.error(f"line {i}: template placeholder left in: {ln.strip()}")
        if "\u2014" in ln or "\u2013" in ln:
            rep.error(f"line {i}: em or en dash found; use a period, comma, colon, or parentheses")
        if EMOJI_RE.search(ln):
            rep.error(f"line {i}: emoji found")
        if "!" in ln:
            rep.warn(f"line {i}: exclamation mark found (fine only inside a product name or a quote)")
        m = BANNED.search(ln)
        if m:
            rep.warn(f"line {i}: avoid '{m.group(0)}'; use a plain word")
        if "(checked:" in ln and not DATE_RE.search(ln):
            rep.warn(f"line {i}: '(checked: ...)' without a date")
    if len(lines) > MAX_LINES:
        rep.warn(f"file is {len(lines)} lines; keep it short (under {MAX_LINES})")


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
    if not any(ln.startswith(TITLE) for ln in lines):
        print(f"ERROR: no '{TITLE}' title found; nothing to check", file=sys.stderr)
        return 2

    rep = Report()
    status = check_header(lines, rep)
    secs = split_sections(lines)
    check_sections(lines, secs, rep)
    check_what_we_checked(lines, secs, rep)
    ids = check_alternatives(lines, secs, rep)
    check_demand(lines, secs, rep)
    verdict = check_verdict(lines, secs, status, ids, rep)
    check_for_brief(lines, secs, status, verdict, rep)
    check_final(lines, status, rep)
    check_style(lines, rep)

    for w in rep.warnings:
        print(f"WARN: {w}")
    for e in rep.errors:
        print(f"ERROR: {e}")
    print(f"RESULT: {'FAIL' if rep.errors else 'PASS'} ({len(rep.errors)} errors, {len(rep.warnings)} warnings)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
