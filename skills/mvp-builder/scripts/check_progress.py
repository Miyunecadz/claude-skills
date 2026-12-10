#!/usr/bin/env python3
"""Show build progress in an Idea Brief and check the marks mvp-builder writes.

Prints the brief's status, each first-version item with its build mark, the
"Later, not now" and "Not doing" lists, and the items still to build. Then
checks the mechanical rules for build marks:

- a built item ends with exactly one "(built: YYYY-MM-DD)" mark,
- build marks appear only on first-version items,
- no first-version item that is still a suggestion or "Not decided yet" is
  marked built,
- with --spec, the spec's F items match the brief's first-version items in
  number and wording (a mismatch is a warning: the brief decides scope).

It does not count build marks against the 3-items-per-round limit: ticks from
earlier rounds stay in the brief, so the person enforces that limit when they
choose the items for each round.

Meaning (did the person confirm the "Done when" check?) still needs the
checklist in SKILL.md.

Usage:
    python3 check_progress.py <brief-file>            # or "-" to read stdin
    python3 check_progress.py <brief-file> --spec SPEC.md

Exit codes:
    0  no errors (warnings may still be printed)
    1  one or more errors
    2  usage or input problem

Standard library only. Read-only: never modifies its input.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SUGGESTION = "Suggestion (your call):"
NOT_DECIDED = "not decided yet"

# Labels from skills/idea-clarifier/templates/idea-brief.md
B_FIRST = "First version includes"
B_LATER = "Later, not now"
B_NOTDOING = "Not doing"
BRIEF_LABELS = [
    "The idea (in your words):",
    "Why it matters to you:",
    "Who it is for:",
    "Done looks like:",
    "Requirements (",
    "Constraints:",
    "Size:",
    B_FIRST,
    B_LATER,
    B_NOTDOING,
    "YOUR FIRST STEP",
    "You will know it is done when:",
    "PLAN",
    "Main risk",
    "Open decisions",
    "Suggestions not yet accepted:",
    "Verified facts / sources",
    "Still to research",
    "Assumptions you agreed to:",
    "Rejected or replaced",
    "RESUME NOTE",
    "```",
]

BUILT_RE = re.compile(r"\(built: (\d{4})-(\d{2})-(\d{2})\)")
LOOSE_BUILT_RE = re.compile(r"\(\s*built\b[^)]*\)", re.I)
TOP_ITEM_RE = re.compile(r"^(?:\d+[.)]|[-*]|[-*]\s+\[[ xX]\])\s+\S")
LIST_ITEM_RE = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+\S")
MARKER_RE = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+(?:\[[ xX]\]\s+)?")
SPEC_ITEM_RE = re.compile(r"^###\s+F(\d+)\.\s+(.*\S)")
EMPTY_VALUES = {"", "none", "nothing", "n/a"}
MAX_ITEMS = 3


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def starts_with_label(line: str) -> str | None:
    s = line.strip()
    for label in BRIEF_LABELS:
        if s.startswith(label):
            return label
    return None


def find_label(lines: list[str], label: str, start: int = 0) -> int:
    for i in range(start, len(lines)):
        if lines[i].strip().startswith(label):
            return i
    return -1


def section(lines: list[str], i: int, label: str) -> tuple[str, list[str], int]:
    """Return (inline value after the label's colon, following lines, end index)."""
    head = lines[i].strip()
    inline = head.split(":", 1)[1].strip() if ":" in head else ""
    end = i + 1
    while end < len(lines) and starts_with_label(lines[end]) is None:
        end += 1
    return inline, lines[i + 1:end], end


def list_items(inline: str, body: list[str]) -> list[str]:
    items = [ln.strip() for ln in body if LIST_ITEM_RE.match(ln)]
    if not items and inline.lower().rstrip(".") not in EMPTY_VALUES:
        items = [inline]
    return items


def brief_status(lines: list[str], header: int) -> str:
    for ln in lines:
        m = re.match(r"\s*Brief status:\s*(\w+)", ln)
        if m:
            return m.group(1)
    above = lines[max(0, header - 2):header + 1]
    if any(ln.strip().upper().startswith("DRAFT") or "(DRAFT)" in ln.upper() for ln in above):
        return "Draft"
    return "Final (no DRAFT mark)"


def first_version(lines: list[str], fv: int, rep: Report) -> list[dict]:
    _, body, _ = section(lines, fv, B_FIRST)
    items: list[dict] = []
    for offset, ln in enumerate(body):
        lineno = fv + 2 + offset
        if TOP_ITEM_RE.match(ln):
            items.append({"line": lineno, "text": ln.strip(), "done_when": False, "sub": []})
        elif items:
            if "Done when:" in ln:
                items[-1]["done_when"] = True
            items[-1]["sub"].append((lineno, ln))

    for it in items:
        text = it["text"]
        marks = BUILT_RE.findall(text)
        loose = LOOSE_BUILT_RE.findall(text)
        it["built"] = "-".join(marks[0]) if len(marks) == 1 else None
        agreed = SUGGESTION not in text and NOT_DECIDED not in text.lower()
        it["agreed"] = agreed
        if len(marks) > 1:
            rep.error(f"line {it['line']}: item has {len(marks)} build marks; keep one '(built: YYYY-MM-DD)'")
        if len(loose) > len(marks):
            rep.error(
                f"line {it['line']}: build mark is not in the form '(built: YYYY-MM-DD)': {', '.join(loose)}"
            )
        for d in marks:
            y, m, day = (int(x) for x in d)
            if not (1 <= m <= 12 and 1 <= day <= 31):
                rep.error(f"line {it['line']}: build mark has an impossible date {'-'.join(d)}")
        if marks and not agreed:
            rep.error(
                f"line {it['line']}: item is marked built but is still a suggestion or 'Not decided yet'; "
                "only agreed first-version items are built"
            )
        if not agreed:
            rep.warn(f"line {it['line']}: first-version item is not agreed yet; settle it before building it")
        if agreed and not it["done_when"]:
            rep.warn(f"line {it['line']}: item has no 'Done when:' line, so there is no check for the person to try")
        for lineno, sub in it["sub"]:
            if LOOSE_BUILT_RE.search(sub):
                rep.error(f"line {lineno}: build mark belongs on the numbered item line, not on a supporting line")
    return items


def check_stray_marks(lines: list[str], start: int, fv: int, fv_end: int, rep: Report) -> None:
    """Build marks belong only on first-version items. The Resume Note, if any, is not checked."""
    for i in range(start, len(lines)):
        if lines[i].strip().startswith("RESUME NOTE"):
            break
        if fv <= i < fv_end or not LOOSE_BUILT_RE.search(lines[i]):
            continue
        label = next((lb for j in range(i, -1, -1) if (lb := starts_with_label(lines[j]))), None)
        where = f" (under '{label}')" if label else ""
        hint = "; plan items take '(done)'" if label == "PLAN" else ""
        rep.error(f"line {i + 1}: build mark outside the first-version list{where}{hint}")


def check_later(lines: list[str], rep: Report) -> tuple[list[str], list[str]]:
    later: list[str] = []
    notdoing: list[str] = []
    i = find_label(lines, B_LATER)
    if i >= 0:
        inline, body, _ = section(lines, i, B_LATER)
        later = list_items(inline, body)
        for item in later:
            if "(later:" not in item and "revisit" not in item.lower():
                rep.warn(f"'Later, not now' item has no revisit point: {bare(item)[:70]}")
    i = find_label(lines, B_NOTDOING)
    if i >= 0:
        inline, body, _ = section(lines, i, B_NOTDOING)
        notdoing = list_items(inline, body)
    return later, notdoing


def check_spec(path: str, items: list[dict], rep: Report) -> list[str]:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"cannot read spec: {exc}") from exc
    out: list[str] = []
    status = re.search(r"^Spec status:\s*(\w+)", text, re.M)
    out.append(f"Spec status: {status.group(1) if status else 'not found'}")
    if status and status.group(1) != "Final":
        rep.warn("spec is not Final; items it still leaves open can't be built yet")
    spec_items = [m.groups() for m in map(SPEC_ITEM_RE.match, text.splitlines()) if m]
    out.append(f"Spec items: {len(spec_items)}")
    for num, title in spec_items:
        out.append(f"  F{num}. {title}")
    if spec_items and len(spec_items) != len(items):
        rep.warn(
            f"spec has {len(spec_items)} first-version items and the brief has {len(items)}; "
            "the brief decides scope, so ask which is current"
        )
    # brief-to-spec keeps the brief's numbering and words, so F<n> should name brief item n.
    for num, title in spec_items:
        n = int(num)
        if not 1 <= n <= len(items):
            continue
        brief_title = items[n - 1]["text"]
        if normalise_title(title) != normalise_title(brief_title):
            rep.warn(
                f"spec F{n} is '{title}' but brief item {n} is '{normalise_title(brief_title, keep_case=True)}'; "
                "the brief decides scope, so ask which is current"
            )
    return out


def normalise_title(text: str, keep_case: bool = False) -> str:
    """Item wording without list marker, tags such as '(you said)' or '(built: ...)', or punctuation."""
    text = bare(text)
    text = re.sub(r"\([^)]*\)", " ", text)
    text = text.replace(SUGGESTION, " ")
    if keep_case:
        return re.sub(r"\s+", " ", text).strip()
    return re.sub(r"[^0-9a-z]+", " ", text.lower()).strip()


def bare(text: str) -> str:
    return MARKER_RE.sub("", text, count=1)


def count(seq: list) -> str:
    return f"{len(seq)} item" + ("" if len(seq) == 1 else "s")


def main(argv: list[str]) -> int:
    args = argv[1:]
    spec = None
    if "--spec" in args:
        k = args.index("--spec")
        if k + 1 >= len(args):
            print(__doc__.strip(), file=sys.stderr)
            return 2
        spec = args[k + 1]
        del args[k:k + 2]
    if len(args) != 1:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    src = args[0]
    try:
        raw = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 2

    lines = raw.splitlines()
    header = next((i for i, ln in enumerate(lines) if ln.strip() == "IDEA BRIEF"), -1)
    fv = find_label(lines, B_FIRST)
    if fv < 0:
        print(f"ERROR: no '{B_FIRST} ...' line found; this does not look like an Idea Brief", file=sys.stderr)
        return 2

    rep = Report()
    status = brief_status(lines, header if header >= 0 else fv)
    if not status.startswith("Final"):
        rep.warn(f"brief status is {status}; building needs agreed first-version items (SKILL.md Step 1)")

    items = first_version(lines, fv, rep)
    _, _, fv_end = section(lines, fv, B_FIRST)
    if not items:
        rep.error("first version lists no items; there is nothing to build")
    if len(items) > MAX_ITEMS:
        rep.warn(
            f"first version has {len(items)} items; build at most {MAX_ITEMS} in this round, "
            "chosen by the person"
        )
    # The 3-per-round limit is not checked here: ticks from earlier rounds stay in the brief,
    # and the marks carry no round, so the person enforces it when choosing items (SKILL.md rule 3).
    built = [it for it in items if it["built"]]

    check_stray_marks(lines, max(header, 0), fv, fv_end, rep)
    later, notdoing = check_later(lines, rep)

    spec_lines: list[str] = []
    if spec:
        try:
            spec_lines = check_spec(spec, items, rep)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    print(f"Brief status: {status}")
    print(f"First version: {count(items)}, {len(built)} built")
    for n, it in enumerate(items, 1):
        mark = f"built {it['built']}" if it["built"] else ("not agreed" if not it["agreed"] else "to build")
        print(f"  {n}. [{mark}] {bare(it['text'])[:90]}")
    todo = [n for n, it in enumerate(items, 1) if not it["built"] and it["agreed"]]
    print(f"Still to build: {', '.join(map(str, todo)) if todo else 'None'}")
    print(f"Later, not now: {count(later)}")
    for item in later:
        print(f"  - {bare(item)[:90]}")
    print(f"Not doing: {count(notdoing)}")
    for item in notdoing:
        print(f"  - {bare(item)[:90]}")
    for ln in spec_lines:
        print(ln)

    for w in rep.warnings:
        print(f"WARN: {w}")
    for e in rep.errors:
        print(f"ERROR: {e}")
    print(f"RESULT: {'FAIL' if rep.errors else 'PASS'} ({len(rep.errors)} errors, {len(rep.warnings)} warnings)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
