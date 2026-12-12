#!/usr/bin/env python3
"""Check a ROADMAP.md from the roadmap skill, or show where a folder is on the path.

Mode 1, check a roadmap (mechanical rules only; meaning still needs the
manual checklist in SKILL.md):

    python3 check_roadmap.py <file> [--brief IDEA_BRIEF.md]   # <file> may be "-" for stdin

It checks the header, the status, "Current phase:", the sections, one line
per step under "## Where you are", a single "Next:" line, "### P1. First
version" with its build marks, "Items:", "Why this order:", and "Revisit
when:" on every later phase, and the Final rules. With --brief, it also
checks that the phases hold exactly the brief's first-version and "Later,
not now" items, with the same build marks, and that "Not doing" matches.

Mode 2, where you are:

    python3 check_roadmap.py --where <folder>

It reads the status lines of IDEA_BRIEF.md, IDEA_CHECK.md, SPEC.md,
decisions/*.md, SCREENS.md, DESIGN.md, TASKS.md, and ROADMAP.md, and the
build marks in the brief, and prints the "## Where you are" section (one line
per step and one "Next:" line) ready to paste into ROADMAP.md, followed by
the brief's lists for the phases.

Exit codes:
    0  no errors (warnings may still be printed); in mode 2, the section was printed
    1  one or more errors
    2  usage or input problem (no roadmap title, missing file or folder)

Standard library only. No network. Read-only: never modifies any file.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SUGGESTION = "Suggestion (your call):"
NOT_DECIDED = "Not decided yet"
STATUSES = ("Draft", "Final")

HEADER_LABELS = ["Roadmap status:", "Source brief:", "Current phase:", "Last updated:"]
SECTIONS = ["Where you are", "Phases", "Not doing"]
LATER_LABELS = ["Items:", "Why this order:", "Revisit when:"]

SKILLS = [
    "idea-clarifier", "idea-check", "brief-to-spec", "tech-picker",
    "screen-flow", "system-design", "build-planner", "mvp-builder",
]

# The path, in order: (number, step name, skill, file shown, optional).
STEPS = [
    (1, "Shape the idea", "idea-clarifier", "IDEA_BRIEF.md", False),
    (2, "Check it is worth building", "idea-check", "IDEA_CHECK.md", True),
    (3, "Write the spec", "brief-to-spec", "SPEC.md", False),
    (4, "Pick the build tools", "tech-picker", "decisions/", True),
    (5, "Plan the screens", "screen-flow", "SCREENS.md", True),
    (6, "Design the system", "system-design", "DESIGN.md", True),
    (7, "Split into tasks", "build-planner", "TASKS.md", False),
    (8, "Build, at most 3 items at a time", "mvp-builder", "build marks in IDEA_BRIEF.md", False),
]

STATUS_LABELS = {
    "IDEA_CHECK.md": ("Check status:", ("Draft", "Final")),
    "SPEC.md": ("Spec status:", ("Draft", "Final")),
    "SCREENS.md": ("Screens status:", ("Draft", "Final")),
    "DESIGN.md": ("Design status:", ("Draft", "Final")),
    "TASKS.md": ("Tasks status:", ("Draft", "Final")),
    "ROADMAP.md": ("Roadmap status:", ("Draft", "Final")),
}
DECISION_LABEL = "Decision status:"
DECISION_VALUES = ("Proposed", "Decided")
BRIEF_STATUSES = ("Draft", "Final", "Parked", "Dropped")

STEP_RE = re.compile(r"^-\s+(\d+)\.\s+(\S.*?)\s+\(([a-z-]+)\):\s+(\S.*?),\s+(\S.*)$")
NEXT_RE = re.compile(r"^Next:\s*(\S.*)$")
PHASE_RE = re.compile(r"^###\s+P(\d+)\.\s+(\S.*)$")
PHASE_ID_RE = re.compile(r"^P\d+$")
ITEM_RE = re.compile(r"^\s*-\s+\S")
NOT_BUILT = "(not built yet)"
PLACEHOLDER_RE = re.compile(r"<[a-z][a-z ,\-/'\"]*>")
EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\U0001F900-\U0001F9FF]"
)
KNOWN_STEP_STATUS = re.compile(
    r"^(Draft|Final|Parked|Dropped|not started|not started \(optional\)|not used \(optional\)"
    r"|no status line|\d+ of \d+ built|\d+ Decided(, \d+ Proposed)?|\d+ Proposed)$"
)

# Copied from skills/mvp-builder/scripts/check_progress.py (labels from the
# idea-clarifier brief template), so this skill stays self-contained.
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
EPIC_RE = re.compile(r"^Epic:\s*F(\d+)\.")
EMPTY_VALUES = {"", "none", "nothing", "n/a"}
MAX_PER_ROUND = 3


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def print(self) -> int:
        for w in self.warnings:
            print(f"WARN: {w}")
        for e in self.errors:
            print(f"ERROR: {e}")
        print(f"RESULT: {'FAIL' if self.errors else 'PASS'} ({len(self.errors)} errors, {len(self.warnings)} warnings)")
        return 1 if self.errors else 0


# --- Shared helpers ----------------------------------------------------------


def strip_outer_fence(text: str) -> str:
    """Remove one fence wrapping the whole text, as when it is shown in chat."""
    lines = text.strip("\n").splitlines()
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```":
        return "\n".join(lines[1:-1])
    return text


def bare(text: str) -> str:
    """Item text without its list markers (a roadmap line may be '- 1. item')."""
    prev = None
    while prev != text:
        prev = text
        text = MARKER_RE.sub("", text, count=1)
    return text.strip()


def normalise(text: str) -> str:
    """Item wording without markers, tags such as '(you said)' or '(built: ...)', or punctuation."""
    text = bare(text).replace(SUGGESTION, " ")
    text = re.sub(r"\([^)]*\)", " ", text)
    return re.sub(r"[^0-9a-z]+", " ", text.lower()).strip()


def build_mark(text: str) -> str | None:
    marks = BUILT_RE.findall(text)
    return "-".join(marks[0]) if len(marks) == 1 else None


# --- Reading an Idea Brief (copied logic from check_progress.py) -----------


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


def brief_section(lines: list[str], i: int) -> tuple[str, list[str]]:
    """Return (inline value after the label's colon, following lines up to the next label)."""
    head = lines[i].strip()
    inline = head.split(":", 1)[1].strip() if ":" in head else ""
    end = i + 1
    while end < len(lines) and starts_with_label(lines[end]) is None:
        end += 1
    return inline, lines[i + 1:end]


def split_top_level(text: str) -> list[str]:
    """Split on commas outside parentheses: 'a (later: x, y), b' -> ['a (later: x, y)', 'b']."""
    parts, depth, cur = [], 0, []
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(depth - 1, 0)
        if ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    return [p.strip() for p in parts if p.strip()]


def list_items(inline: str, body: list[str]) -> list[str]:
    items = [ln.strip() for ln in body if LIST_ITEM_RE.match(ln)]
    if not items and inline.lower().rstrip(".") not in EMPTY_VALUES and inline != NOT_DECIDED:
        # An inline value may hold several items, each ending in its note in parentheses
        # ('a (later: x), b (later: y)'). A comma in one item's wording is not a split.
        parts = split_top_level(inline)
        items = parts if len(parts) > 1 and all(p.rstrip(".;").endswith(")") for p in parts) else [inline]
    return items


def brief_status(lines: list[str]) -> str:
    """Resume Note 'Brief status:' if present; else a DRAFT line above 'IDEA BRIEF' means Draft; else Final."""
    for ln in lines:
        m = re.match(r"\s*Brief status:\s*(\w+)", ln)
        if m:
            return m.group(1)
    header = next((i for i, ln in enumerate(lines) if ln.strip() == "IDEA BRIEF"), -1)
    if header < 0:
        header = max(find_label(lines, B_FIRST), 0)
    above = lines[max(0, header - 2):header + 1]
    if any(ln.strip().upper().startswith("DRAFT") or "(DRAFT)" in ln.upper() for ln in above):
        return "Draft"
    return "Final"


class Brief:
    def __init__(self, text: str) -> None:
        lines = text.splitlines()
        self.status = brief_status(lines)
        self.first: list[dict] = []
        self.later: list[str] = []
        self.notdoing: list[str] = []
        fv = find_label(lines, B_FIRST)
        self.found = fv >= 0
        # A short Resume Note (for example a parked idea) has a status but no item lists.
        self.recognised = self.found or any(ln.strip().startswith(("IDEA BRIEF", "RESUME NOTE")) for ln in lines)
        if fv >= 0:
            _, body = brief_section(lines, fv)
            for ln in body:
                if TOP_ITEM_RE.match(ln):
                    text_ = ln.strip()
                    self.first.append({
                        "num": len(self.first) + 1,
                        "text": text_,
                        "built": build_mark(text_),
                        "agreed": SUGGESTION not in text_ and NOT_DECIDED.lower() not in text_.lower(),
                    })
        i = find_label(lines, B_LATER)
        if i >= 0:
            self.later = list_items(*brief_section(lines, i))
        i = find_label(lines, B_NOTDOING)
        if i >= 0:
            self.notdoing = list_items(*brief_section(lines, i))

    @property
    def agreed(self) -> list[dict]:
        return [it for it in self.first if it["agreed"]]

    @property
    def built(self) -> list[dict]:
        return [it for it in self.agreed if it["built"]]


def read_brief(path: Path) -> Brief | None:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    return Brief(text)


# --- Mode 1: check a ROADMAP.md ---------------------------------------------


class Phase:
    def __init__(self, num: int, name: str, line: int) -> None:
        self.num = num
        self.ident = f"P{num}"
        self.name = name
        self.line = line
        self.fields: dict[str, str] = {}
        self.items: list[tuple[int, str]] = []
        self.other: list[tuple[int, str]] = []


def split_sections(lines: list[str]) -> dict[str, tuple[int, int]]:
    heads = [(i, ln[3:].strip()) for i, ln in enumerate(lines) if ln.startswith("## ")]
    out: dict[str, tuple[int, int]] = {}
    for n, (i, name) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        out.setdefault(name, (i, end))
    return out


def check_header(lines: list[str], rep: Report) -> tuple[str | None, str | None]:
    status = current = None
    for label in HEADER_LABELS:
        value = next((ln[len(label):].strip() for ln in lines if ln.startswith(label)), None)
        if value is None:
            rep.error(f"missing '{label}' line")
        elif value in ("", "..."):
            rep.error(f"'{label}' is empty")
        elif label == "Roadmap status:":
            if value not in STATUSES:
                rep.error(f"'Roadmap status:' must be Draft or Final, got '{value}'")
            else:
                status = value
        elif label == "Current phase:":
            if not PHASE_ID_RE.match(value):
                rep.error(f"'Current phase:' must be a phase ID like P1, got '{value}'")
            else:
                current = value
    return status, current


def check_sections(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for name in SECTIONS:
        if name not in secs:
            rep.error(f"missing section '## {name}'")
    found = [ln[3:].strip() for ln in lines if ln.startswith("## ")]
    order = [n for n in found if n in SECTIONS]
    if order != [n for n in SECTIONS if n in order]:
        rep.error("sections are out of order; follow templates/roadmap.md")


def check_where(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    nexts = [(i, NEXT_RE.match(ln)) for i, ln in enumerate(lines) if ln.startswith("Next:")]
    if not nexts:
        rep.error("no 'Next:' line; name the one skill to run next and why")
    elif len(nexts) > 1:
        rep.error(f"{len(nexts)} 'Next:' lines found (lines {', '.join(str(i + 1) for i, _ in nexts)}); keep exactly one")
    for i, m in nexts:
        value = m.group(1) if m else ""
        skill = re.match(r"([a-z-]+)", value)
        if not skill or skill.group(1) not in SKILLS:
            rep.error(f"line {i + 1}: 'Next:' must start with one skill name ({', '.join(SKILLS)})")
        elif "because" not in value:
            rep.warn(f"line {i + 1}: 'Next:' should say why, as '<skill>, because <reason>'")
        if "Where you are" in secs:
            s, e = secs["Where you are"]
            if not s < i < e:
                rep.error(f"line {i + 1}: the 'Next:' line belongs under '## Where you are'")

    if "Where you are" not in secs:
        return
    s, e = secs["Where you are"]
    seen: dict[int, int] = {}
    for i in range(s + 1, e):
        ln = lines[i]
        if not ln.startswith("- "):
            continue
        m = STEP_RE.match(ln)
        if not m:
            rep.error(f"line {i + 1}: step line must be '- <n>. <step> (<skill>): <file>, <status>'")
            continue
        num, skill, status = int(m.group(1)), m.group(3), m.group(5).strip()
        if num in seen:
            rep.error(f"line {i + 1}: step {num} is listed twice under '## Where you are'; keep one line per step")
            continue
        seen[num] = i
        step = next((st for st in STEPS if st[0] == num), None)
        if step is None:
            rep.error(f"line {i + 1}: there is no step {num}; the path has steps 1 to {len(STEPS)}")
            continue
        if skill != step[2]:
            rep.error(f"line {i + 1}: step {num} is {step[2]}, not {skill}")
        if not KNOWN_STEP_STATUS.match(status):
            rep.warn(f"line {i + 1}: status '{status}' is not one the folder check prints; copy it from 'check_roadmap.py --where'")
        if step[4] and status == "not started":
            rep.error(f"line {i + 1}: {step[2]} is optional; write 'not started (optional)' or 'not used (optional)', not 'not started'")
    for num, _name, skill, _file, _opt in STEPS:
        if num not in seen:
            rep.error(f"'## Where you are' has no line for step {num} ({skill})")
    if list(seen) != sorted(seen):
        rep.error("'## Where you are' steps are out of order; keep the path order 1 to 8")


def parse_phases(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> list[Phase]:
    if "Phases" not in secs:
        return []
    s, e = secs["Phases"]
    heads = [i for i in range(s, e) if lines[i].startswith("### ")]
    phases: list[Phase] = []
    for k, i in enumerate(heads):
        m = PHASE_RE.match(lines[i])
        if not m:
            rep.error(f"line {i + 1}: phase heading must be '### P<number>. <name>'")
            continue
        ph = Phase(int(m.group(1)), m.group(2).strip(), i + 1)
        end = heads[k + 1] if k + 1 < len(heads) else e
        in_items = False
        for j in range(i + 1, end):
            ln = lines[j]
            label = next((lb for lb in LATER_LABELS if ln.startswith(lb)), None)
            if label:
                if label not in ph.fields:
                    ph.fields[label] = ln[len(label):].strip()
                in_items = label == "Items:"
            elif in_items and ITEM_RE.match(ln):
                ph.items.append((j + 1, ln.strip()))
            elif ln.strip():
                ph.other.append((j + 1, ln.strip()))
                in_items = False
        phases.append(ph)
    if not phases:
        rep.error("'## Phases' has no phases; start with '### P1. First version'")
    return phases


def check_phases(phases: list[Phase], current: str | None, status: str | None, rep: Report) -> None:
    if not phases:
        return
    seen: set[str] = set()
    for ph in phases:
        if ph.ident in seen:
            rep.error(f"duplicate phase ID {ph.ident}")
        seen.add(ph.ident)

    p1 = phases[0]
    if p1.ident != "P1" or p1.name.rstrip(".") != "First version":
        rep.error("the first phase must be '### P1. First version'")
    if current and current not in seen:
        rep.error(f"'Current phase:' is {current}, which is not a phase in '## Phases'")

    started = started_phases(phases, current)
    for ph in phases:
        if "Items:" not in ph.fields:
            rep.error(f"{ph.ident}: missing 'Items:'")
        elif not ph.items and ph.fields["Items:"].lower().rstrip(".") in EMPTY_VALUES:
            rep.error(f"{ph.ident}: 'Items:' lists no items; list each item as '- <item>' under it")
        for lineno, item in ph.items:
            loose = LOOSE_BUILT_RE.findall(item)
            marks = BUILT_RE.findall(item)
            if len(loose) > len(marks) or len(marks) > 1:
                rep.error(f"line {lineno}: build mark must be one '(built: YYYY-MM-DD)', copied from the brief")
            for d in marks:
                _y, mo, day = (int(x) for x in d)
                if not (1 <= mo <= 12 and 1 <= day <= 31):
                    rep.error(f"line {lineno}: build mark has an impossible date {'-'.join(d)}")
        for lineno, text in ph.other:
            rep.error(
                f"line {lineno}: {ph.ident} holds more than its labels and items: '{text[:60]}'. "
                "A phase has a name, items, and (after P1) 'Why this order:' and 'Revisit when:', nothing else"
            )

        if ph is p1:
            for lineno, item in ph.items:
                if not BUILT_RE.search(item) and NOT_BUILT not in item:
                    rep.error(f"line {lineno}: every P1 item ends with its build mark '(built: YYYY-MM-DD)' or '{NOT_BUILT}'")
            if len(ph.items) > MAX_PER_ROUND:
                rep.warn(
                    f"P1 has {len(ph.items)} items; mvp-builder builds at most {MAX_PER_ROUND} per round, "
                    "so the person picks which to build first"
                )
            continue

        for label in ("Why this order:", "Revisit when:"):
            value = ph.fields.get(label)
            if value is None:
                rep.error(f"{ph.ident}: missing '{label}'")
            elif value in ("", "...") or value.lower().rstrip(".") in EMPTY_VALUES:
                rep.error(f"{ph.ident}: '{label}' is empty")
        for lineno, item in ph.items:
            if ph.ident not in started and (BUILT_RE.search(item) or NOT_BUILT in item):
                rep.error(
                    f"line {lineno}: {ph.ident} comes after the current phase, so its items carry no build marks; "
                    "they move into the first version only through idea-clarifier"
                )
            elif ph.ident in started and not BUILT_RE.search(item) and NOT_BUILT not in item:
                rep.error(
                    f"line {lineno}: {ph.ident} has started, so every item ends with its build mark "
                    f"'(built: YYYY-MM-DD)' or '{NOT_BUILT}', copied from the brief"
                )

    # 'Current phase:' moves on only once every item in the phases before it is built.
    if current and current in seen and current != "P1":
        for ph in phases:
            if ph.ident == current:
                break
            for lineno, item in ph.items:
                if not BUILT_RE.search(item):
                    rep.error(
                        f"line {lineno}: '{normalise_case(item)[:60]}' in {ph.ident} is not built, but 'Current phase:' is {current}; "
                        "the current phase moves on only when every item before it is built"
                    )

    nums = [ph.num for ph in phases]
    if len(set(nums)) == len(nums) and sorted(nums) != list(range(1, len(nums) + 1)):
        rep.warn(f"phase numbers {sorted(nums)} have gaps; fine only if a phase was removed after an update")


def check_not_doing(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> list[str]:
    if "Not doing" not in secs:
        return []
    s, e = secs["Not doing"]
    body = [ln.strip() for ln in lines[s + 1:e] if ln.strip()]
    items = [ln for ln in body if ITEM_RE.match(ln)]
    if not items and body != ["None"]:
        rep.error("'## Not doing' must list the brief's items as '- <item>', or say 'None'")
    return items


def check_final(lines: list[str], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        for word in (SUGGESTION, NOT_DECIDED):
            if word in ln:
                rep.error(f"line {i}: Final roadmap still has '{word}'")
        if "Unknown:" in ln:
            rep.warn(f"line {i}: Final roadmap has 'Unknown:'; fine only for a revisit point nobody can know yet")


def check_style(lines: list[str], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```"):
            rep.error(f"line {i}: code block found; a roadmap holds no code, commands, or configuration")
        if PLACEHOLDER_RE.search(ln):
            rep.error(f"line {i}: template placeholder left in: {ln.strip()}")
        if "—" in ln or "–" in ln:
            rep.error(f"line {i}: em or en dash found; use a period, comma, colon, or parentheses")
        if EMOJI_RE.search(ln):
            rep.error(f"line {i}: emoji found")
        if "!" in ln:
            rep.warn(f"line {i}: exclamation mark found (fine only inside the person's own quoted words)")


def started_phases(phases: list[Phase], current: str | None) -> set[str]:
    """P1, the current phase, and every phase listed above the current one (list order, not number)."""
    out = {"P1"}
    for ph in phases:
        out.add(ph.ident)
        if ph.ident == current:
            return out
    return {"P1"}


def check_against_brief(phases: list[Phase], notdoing: list[str], current: str | None, brief: Brief, rep: Report) -> None:
    started = started_phases(phases, current)
    first = {normalise(it["text"]): it for it in brief.first}
    later = {normalise(t): t for t in brief.later}
    nd = {normalise(t) for t in brief.notdoing}
    where: dict[str, str] = {}
    for ph in phases:
        for lineno, item in ph.items:
            key = normalise(item)
            if key in where:
                rep.error(f"line {lineno}: '{bare(item)[:60]}' is in {where[key]} and {ph.ident}; an item belongs to one phase")
                continue
            where[key] = ph.ident
            if key in first:
                it = first[key]
                if ph.ident not in started:
                    rep.error(
                        f"line {lineno}: '{bare(item)[:60]}' is a first-version item in the brief but sits in {ph.ident}; "
                        "it belongs in P1, the current phase, or a phase before it"
                    )
                mark = build_mark(item)
                if mark != it["built"]:
                    want = f"(built: {it['built']})" if it["built"] else NOT_BUILT
                    rep.error(f"line {lineno}: build mark differs from the brief; copy it from the brief: {want}")
            elif key in later:
                # Later items go in a phase after the current one; P1 and every started phase hold the first version.
                if ph.ident in started:
                    rep.error(
                        f"line {lineno}: '{bare(item)[:60]}' is under 'Later, not now' in the brief but sits in {ph.ident}; "
                        "moving it into the first version goes through idea-clarifier"
                    )
            elif key in nd:
                rep.error(f"line {lineno}: '{bare(item)[:60]}' is under 'Not doing' in the brief; it is in no phase")
            else:
                rep.error(
                    f"line {lineno}: '{bare(item)[:60]}' is not in the brief's first version or 'Later, not now'; "
                    "the brief is the source of truth, so new items go through idea-clarifier"
                )
    for key, it in first.items():
        if key not in where:
            rep.error(f"first-version item '{normalise_case(it['text'])[:60]}' from the brief is in no phase")
    for key, text in later.items():
        if key not in where:
            rep.error(f"'Later, not now' item '{normalise_case(text)[:60]}' from the brief is in no phase")
    listed = {normalise(t) for t in notdoing}
    for key in nd - listed:
        rep.warn(f"'Not doing' item from the brief is missing from '## Not doing': {key[:60]}")
    for key in listed - nd:
        rep.warn(f"'## Not doing' has an item the brief does not: {key[:60]}")
    if brief.status != "Final":
        rep.warn(f"the brief is {brief.status}, not Final; the roadmap stays Draft until it is")


def check_file(src: str, brief_path: str | None) -> int:
    try:
        raw = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 2
    lines = strip_outer_fence(raw).splitlines()
    if not any(ln.startswith("# ROADMAP:") for ln in lines):
        print("ERROR: no '# ROADMAP:' title found; nothing to check", file=sys.stderr)
        return 2

    brief = None
    if brief_path:
        brief = read_brief(Path(brief_path))
        if brief is None:
            print(f"ERROR: cannot read brief: {brief_path}", file=sys.stderr)
            return 2
        if not brief.found:
            print(f"ERROR: no '{B_FIRST} ...' line in {brief_path}; this does not look like an Idea Brief", file=sys.stderr)
            return 2

    rep = Report()
    status, current = check_header(lines, rep)
    secs = split_sections(lines)
    check_sections(lines, secs, rep)
    check_where(lines, secs, rep)
    phases = parse_phases(lines, secs, rep)
    check_phases(phases, current, status, rep)
    notdoing = check_not_doing(lines, secs, rep)
    if brief is not None:
        check_against_brief(phases, notdoing, current, brief, rep)
        if status == "Final" and brief.status != "Final":
            rep.error(f"a Final roadmap needs a Final brief; the brief is {brief.status}")
    if status == "Final":
        check_final(lines, rep)
    check_style(lines, rep)
    return rep.print()


# --- Mode 2: where you are ----------------------------------------------------


def status_line(path: Path, label: str, values: tuple[str, ...], rep: Report) -> str:
    try:
        text = strip_outer_fence(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        rep.warn(f"cannot read {path.name}: {exc}")
        return "no status line"
    m = re.search(rf"^\s*{re.escape(label)}\s*(\S+)", text, re.M)
    if not m:
        rep.warn(f"{path.name} has no '{label}' line")
        return "no status line"
    value = m.group(1).rstrip(".,")
    if value not in values:
        rep.warn(f"{path.name}: '{label}' is '{value}', expected {' or '.join(values)}")
        return "no status line"
    return value


def read_text(path: Path) -> str:
    try:
        return strip_outer_fence(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return ""


def spec_fids(first: list[dict], spec: str) -> dict[int, int | None]:
    """Map each brief item's position to the spec F number that covers it, or None.

    Wording decides first, since brief-to-spec keeps a built item's F ID and gives a
    new item the next free number, so positions drift when an item is dropped. An
    item whose wording matches no heading falls back to F<position>, so a reworded
    heading still counts, but only when no other brief item's wording claims it.
    Empty when the spec has no F headings.
    """
    heads = {int(m.group(1)): normalise(m.group(2)) for m in map(SPEC_ITEM_RE.match, spec.splitlines()) if m}
    if not heads:
        return {}
    by_words = {words: n for n, words in heads.items()}
    claimed = {by_words[normalise(it["text"])] for it in first if normalise(it["text"]) in by_words}
    out: dict[int, int | None] = {}
    for it in first:
        n = by_words.get(normalise(it["text"]))
        if n is None and it["num"] in heads and it["num"] not in claimed:
            n = it["num"]
        out[it["num"]] = n
    return out


def next_step(st: dict, brief: Brief | None, folder: Path) -> str:
    """The one skill to run next and why. Same order as 'The Next rule' in SKILL.md."""
    if brief is None:
        return "idea-clarifier, because there is no Idea Brief yet and every other step starts from it."
    if brief.status in ("Parked", "Dropped"):
        return (f"idea-clarifier, because the idea is {brief.status.lower()}; "
                "pick it up again there when you want to, or leave it as it is.")
    if brief.status != "Final":
        return "idea-clarifier, because the brief is still a Draft and the first version is not agreed yet."
    agreed = brief.agreed
    if not agreed:
        return "idea-clarifier, because the brief lists no agreed first-version items yet."
    built = brief.built
    if len(built) == len(agreed):
        return ("idea-clarifier, for a check-in, because every first-version item is built; "
                "use it for real, then plan the next phase there.")
    started = bool(built)
    left = f"{len(built)} of {len(agreed)} first-version items built so far"

    if not started and st["IDEA_CHECK.md"] == "Draft" and st["SPEC.md"] == "not started":
        return "idea-check, because the idea check is still a Draft; finish it or set it aside before the spec."
    if st["SPEC.md"] == "not started":
        if started:
            return f"mvp-builder, because {left}; it continues with the next one."
        return ("brief-to-spec, because the brief is Final and the spec comes next. "
                "idea-check is optional before it.")
    if st["SPEC.md"] != "Final":
        if st["decisions"]["Proposed"]:
            return "tech-picker, because a build choice in decisions/ is still Proposed and the spec waits on it."
        return "brief-to-spec, because the spec is not Final yet."

    spec = read_text(folder / "SPEC.md")
    fids = spec_fids(brief.first, spec)
    todo = [it for it in agreed if not it["built"]]
    if fids:
        missing = [it for it in todo if fids[it["num"]] is None]
        if missing:
            return (f"brief-to-spec, because the spec does not cover '{normalise_case(missing[0]['text'])[:50].strip()}' yet; "
                    "the spec is updated for the current phase before it is built.")

    if st["SCREENS.md"] == "Draft":
        return "screen-flow, because SCREENS.md is still a Draft; finish it or set it aside."
    if st["DESIGN.md"] == "Draft":
        return "system-design, because DESIGN.md is still a Draft; finish it or set it aside."

    if st["TASKS.md"] == "not started":
        if started:
            return f"mvp-builder, because {left}; it continues with the next one."
        return ("build-planner, because the spec is Final and the tasks come next. "
                "screen-flow and system-design are optional before it.")
    if st["TASKS.md"] != "Final":
        return "build-planner, because TASKS.md is not Final yet."
    if fids:
        tasks = read_text(folder / "TASKS.md")
        epics = {int(m.group(1)) for m in map(EPIC_RE.match, tasks.splitlines()) if m}
        for it in todo:
            n = fids[it["num"]]
            if n is not None and n not in epics:
                return f"build-planner, because TASKS.md has no tasks for F{n} yet."
    if started:
        return f"mvp-builder, because {left}; it continues with the next one."
    return "mvp-builder, because the plan is ready and nothing is built yet; it starts with the most valuable item."


def where(folder_arg: str) -> int:
    folder = Path(folder_arg)
    if not folder.is_dir():
        print(f"ERROR: not a folder: {folder_arg}", file=sys.stderr)
        return 2
    rep = Report()

    brief = None
    brief_path = folder / "IDEA_BRIEF.md"
    others = sorted(p.name for p in folder.glob("IDEA_BRIEF-*.md"))
    if brief_path.is_file():
        brief = read_brief(brief_path)
        if brief is None:
            rep.warn("cannot read IDEA_BRIEF.md")
        elif not brief.recognised:
            rep.warn("IDEA_BRIEF.md has no 'IDEA BRIEF' or 'RESUME NOTE'; it does not look like an Idea Brief")
            brief = None
        elif not brief.found:
            rep.warn(f"IDEA_BRIEF.md has no '{B_FIRST}' line, so its items and build marks can't be read")
        if brief is not None and brief.status not in BRIEF_STATUSES:
            rep.warn(f"IDEA_BRIEF.md: 'Brief status:' is '{brief.status}', expected one of {', '.join(BRIEF_STATUSES)}")
    if others:
        rep.warn(f"only IDEA_BRIEF.md is read; also found {', '.join(others)}")

    st: dict = {}
    for name, (label, values) in STATUS_LABELS.items():
        path = folder / name
        st[name] = status_line(path, label, values, rep) if path.is_file() else "not started"

    counts = {"Proposed": 0, "Decided": 0}
    dec_dir = folder / "decisions"
    if dec_dir.is_dir():
        for path in sorted(dec_dir.glob("*.md")):
            value = status_line(path, DECISION_LABEL, DECISION_VALUES, rep)
            if value in counts:
                counts[value] += 1
    st["decisions"] = counts

    built_text = "not started"
    if brief is not None and brief.agreed:
        built_text = f"{len(brief.built)} of {len(brief.agreed)} built"

    def started_after(num: int) -> bool:
        for n, _name, _skill, file, _opt in STEPS:
            if n <= num:
                continue
            if n == 8 and brief is not None and brief.built:
                return True
            if n == 4 and sum(counts.values()):
                return True
            if file in st and st[file] != "not started":
                return True
        return False

    print("## Where you are")
    print()
    for num, name, skill, file, optional in STEPS:
        if num == 1:
            value = brief.status if brief is not None else "not started"
        elif num == 4:
            parts = [f"{counts[k]} {k}" for k in ("Decided", "Proposed") if counts[k]]
            value = ", ".join(parts) if parts else "not started"
        elif num == 8:
            value = built_text
        else:
            value = st[file]
        if optional and value == "not started":
            value = "not used (optional)" if started_after(num) else "not started (optional)"
        label = f"{name}, optional" if optional else name
        print(f"- {num}. {label} ({skill}): {file}, {value}")
    print()
    print(f"Next: {next_step(st, brief, folder)}")

    print()
    print("Also found:")
    roadmap = folder / "ROADMAP.md"
    if roadmap.is_file():
        cur = re.search(r"^Current phase:\s*(\S+)", read_text(roadmap), re.M)
        print(f"Roadmap: ROADMAP.md, {st['ROADMAP.md']}, current phase {cur.group(1) if cur else 'not given'}")
    else:
        print("Roadmap: ROADMAP.md, not started")
    if brief is not None:
        print(f"First version (from IDEA_BRIEF.md): {plural(len(brief.first))}")
        for it in brief.first:
            mark = f"(built: {it['built']})" if it["built"] else (NOT_BUILT if it["agreed"] else "(not agreed yet)")
            print(f"  - {normalise_case(it['text'])} {mark}")
        print(f"Later, not now (from IDEA_BRIEF.md): {plural(len(brief.later))}")
        for t in brief.later:
            print(f"  - {bare(t)}")
        print(f"Not doing (from IDEA_BRIEF.md): {plural(len(brief.notdoing))}")
        for t in brief.notdoing:
            print(f"  - {bare(t)}")

    for w in rep.warnings:
        print(f"WARN: {w}")
    return 0


def plural(n: int) -> str:
    return f"{n} item" + ("" if n == 1 else "s")


def normalise_case(text: str) -> str:
    """Item wording in its own case, without markers, tags, or build marks."""
    text = re.sub(r"\([^)]*\)", " ", bare(text).replace(SUGGESTION, " "))
    return re.sub(r"\s+", " ", text).strip()


# --- Entry point ----------------------------------------------------------------


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--where" in args:
        k = args.index("--where")
        if len(args) != 2 or k != 0:
            print(__doc__.strip(), file=sys.stderr)
            return 2
        return where(args[1])
    brief = None
    if "--brief" in args:
        k = args.index("--brief")
        if k + 1 >= len(args):
            print(__doc__.strip(), file=sys.stderr)
            return 2
        brief = args[k + 1]
        del args[k:k + 2]
    if len(args) != 1:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    return check_file(args[0], brief)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
