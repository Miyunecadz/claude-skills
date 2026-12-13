#!/usr/bin/env python3
"""Lint a SCREENS file produced by the screen-flow skill.

Checks only the mechanical rules, including the readability ones: a Next: line,
lists of at most 5, sentences under 25 words, no lines that say only None.
Meaning (does each screen show what the spec needs? is each action plain
enough for a beginner?) still needs the manual checklist in SKILL.md.

Usage:
    python3 check_screens.py <file> [--spec SPEC.md]    # <file> may be "-" for stdin
    python3 check_screens.py <file> --map               # print the screen map

--map prints a Mermaid flowchart drawn from "## Start" and "## Navigation",
ready to paste under the Navigation lines. The checker fails a map that no
longer matches those lines, so the picture never drifts from the text.

With --spec, it also checks that every spec ID the screens cite exists in the
spec, that every user story (S ID) in the spec is served by at least one
screen, and that the roles named match the spec's "People and roles".

Exit codes:
    0  no errors (warnings may still be printed)
    1  one or more errors
    2  usage or input problem

Standard library only. Read-only: never modifies its inputs.
"""

from __future__ import annotations

import re
import sys
from collections import deque
from pathlib import Path

SUGGESTION = "Suggestion (your call):"
STATUSES = ("Draft", "Final")

HEADER_LABELS = ["Screens status:", "Source spec:", "Source brief:", "Last updated:"]
NEXT_LABEL = "Next:"

# The map (Start, Navigation) comes before the screen details. Files written before
# v2.4 put Navigation after Screens; both orders pass.
SECTIONS = ["Start", "Navigation", "Screens", "Coverage", "Open questions", "Decision log"]
LEGACY_SECTIONS = ["Start", "Screens", "Navigation", "Coverage", "Open questions", "Decision log"]
REQUIRED_SECTIONS = ["Start", "Screens", "Navigation"]

SECTION_LABELS = {
    "Coverage": ["Not covered:"],
    "Open questions": ["Open decisions:", "Suggestions not yet accepted:", "Spec changes needed:"],
    "Decision log": ["Rejected or replaced:"],
}

SCREEN_LABELS = ["Who sees it:", "Covers:", "Shows:", "Actions:", "Empty state:", "Error states:", "Reached from:"]
# A field with nothing to say is left out. "Reached from:" is optional because
# "## Navigation" already says how each screen is reached.
REQUIRED_SCREEN_LABELS = ["Who sees it:", "Covers:", "Shows:", "Actions:"]
MAX_LIST_ITEMS = 5
MAX_SENTENCE_WORDS = 25
# From this many screens up, a picture of the map helps more than it costs.
MAP_MIN_SCREENS = 4

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*([\w-]*)")
MAP_EDGE_RE = re.compile(r"^\s*(start|SC\d+)\s*-->\s*(?:\|[^|]*\|\s*)?(SC\d+)\b")
LIST_LABELS = {"Shows:", "Actions:", "Error states:"}
NONE_OK = {"Actions:", "Error states:"}

TAGS = ("(you said)", "(you accepted my suggestion)", "(from spec)", "(from brief)", SUGGESTION)

SCREEN_RE = re.compile(r"^###\s+SC(\d+)\.\s+(\S.*)$")
SC_ID_RE = re.compile(r"\bSC\d+\b")
SC_ONLY_RE = re.compile(r"^SC\d+$")
SPEC_REF_RE = re.compile(r"^(F\d+|S\d+\.\d+|AC\d+\.\d+|E\d+\.\d+)$")
ANY_SPEC_REF_RE = re.compile(r"\b(F\d+|S\d+\.\d+|AC\d+\.\d+|E\d+\.\d+)\b")
E_REF_RE = re.compile(r"\bE\d+\.\d+\b")
ACTION_RE = re.compile(r"^-\s+(.*?)\s*->\s*(.*)$")
ACTION_TARGET_RE = re.compile(r"^(SC\d+)\b")
NAV_RE = re.compile(r"^(?:-\s+)?(SC\d+)\s*->\s*(SC\d+)\s*:\s*(\S.*)$")
COVERAGE_RE = re.compile(r"^-\s+(S\d+\.\d+):\s*(.*)$")
START_RE = re.compile(r"^-\s+([^:]+):\s*(.*)$")
PLACEHOLDER_RE = re.compile(r"<[a-z][a-z ,\-/'\"]*>")
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF]")
VISUAL_RE = re.compile(
    r"\b(colou?rs?|fonts?|typeface|pixels?|\d+\s?px|hex|css|html|tailwind|bootstrap|material ui|"
    r"shadcn|figma|bold|italic|rounded|drop shadow)\b",
    re.I,
)

# Copied from skills/build-planner/scripts/check_tasks.py so this skill stays self-contained.
SPEC_ITEM_RE = re.compile(r"^###\s+(F\d+)\.\s+\S")
SPEC_ID_RE = re.compile(r"^-\s+((?:S|AC|E)\d+\.\d+)\s")
SPEC_ROLE_RE = re.compile(r"^-\s+([^:]+):")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


class Screen:
    def __init__(self, num: int, name: str, line: int) -> None:
        self.num = num
        self.ident = f"SC{num}"
        self.name = name
        self.line = line
        self.fields: dict[str, str] = {}
        self.items: dict[str, list[str]] = {}

    def cited_text(self) -> list[str]:
        out = [self.fields.get("Covers:", ""), self.fields.get("Empty state:", "")]
        out += self.items.get("Error states:", [])
        if self.fields.get("Error states:"):
            out.append(self.fields["Error states:"])
        return out


class Spec:
    def __init__(self) -> None:
        self.status: str | None = None
        self.ids: list[str] = []
        self.roles: list[str] = []


def strip_outer_fence(text: str) -> str:
    """Remove one fence wrapping the whole file, as when it is shown in chat.

    The wrapper may use three or more backticks or tildes, so a file that
    holds a Mermaid map can be shown inside a longer fence.
    """
    lines = text.strip("\n").splitlines()
    if len(lines) < 2:
        return text
    m = FENCE_RE.match(lines[0])
    if m and not m.group(2) and lines[-1].strip() == m.group(1):
        return "\n".join(lines[1:-1])
    return text


def mask_fences(lines: list[str], rep: Report) -> tuple[list[str], list[tuple[int, list[str]]]]:
    """Blank out fenced blocks so their contents are not read as labels.

    Returns the masked lines and each Mermaid block as (opening line index,
    its lines). Any other fence is an error: a screens file holds no code.
    """
    out = list(lines)
    blocks: list[tuple[int, list[str]]] = []
    opener: str | None = None
    start = 0
    body: list[str] = []
    for i, ln in enumerate(lines):
        m = FENCE_RE.match(ln)
        if opener is None:
            if m:
                opener, start, body = m.group(1), i, []
                if m.group(2).lower() != "mermaid":
                    rep.error(f"line {i + 1}: code block found; a screens file holds no code, markup, or configuration (only the mermaid map)")
                    opener = opener + "\0"  # not a map: mask it but keep no body
                out[i] = ""
        else:
            out[i] = ""
            if ln.strip() == opener.rstrip("\0"):
                if not opener.endswith("\0"):
                    blocks.append((start, body))
                opener = None
            else:
                body.append(ln)
    if opener is not None:
        rep.error(f"line {start + 1}: fenced block is never closed")
    return out, blocks


def split_sections(lines: list[str]) -> dict[str, tuple[int, int]]:
    heads = [(i, ln[3:].strip()) for i, ln in enumerate(lines) if ln.startswith("## ")]
    out: dict[str, tuple[int, int]] = {}
    for n, (i, name) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        out.setdefault(name, (i, end))
    return out


# Open questions labels whose value may be a list on the lines below (the template
# asks for "Spec changes needed:" as a numbered list).
OPEN_LIST_LABELS = {"Open decisions:", "Suggestions not yet accepted:", "Spec changes needed:"}
LIST_LINE_RE = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+\S")


def label_value(lines: list[str], start: int, end: int, label: str) -> str | None:
    for i in range(start, end):
        ln = lines[i]
        if ln.startswith(label):
            value = ln[len(label):].strip()
            if label in OPEN_LIST_LABELS and not value:
                items = []
                for nxt in lines[i + 1:end]:
                    if LIST_LINE_RE.match(nxt):
                        items.append(nxt.strip())
                    elif nxt.strip():
                        break
                value = "\n".join(items)
            return value
    return None


def split_list(value: str) -> list[str]:
    return [p.strip() for p in value.split(",") if p.strip()]


def norm_role(role: str) -> str:
    role = role.strip().lower()
    return role[4:] if role.startswith("the ") else role


def check_header(lines: list[str], rep: Report) -> str | None:
    status = None
    for label in HEADER_LABELS:
        value = next((ln[len(label):].strip() for ln in lines if ln.startswith(label)), None)
        if value is None:
            rep.error(f"missing '{label}' line")
        elif value in ("", "..."):
            rep.error(f"'{label}' is empty")
        elif label == "Screens status:":
            if value not in STATUSES:
                rep.error(f"'Screens status:' must be Draft or Final, got '{value}'")
            else:
                status = value
    nxt = next((ln[len(NEXT_LABEL):].strip() for ln in lines if ln.startswith(NEXT_LABEL)), None)
    if nxt is None:
        rep.warn("no 'Next:' line; under 'Screens status:', write the one next step")
    elif nxt in ("", "..."):
        rep.error("'Next:' is empty; write the one next step")
    return status


def check_sections(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for name in REQUIRED_SECTIONS:
        if name not in secs:
            rep.error(f"missing section '## {name}'")
    found = [ln[3:].strip() for ln in lines if ln.startswith("## ")]
    order = [n for n in found if n in SECTIONS]
    if all(order != [n for n in ref if n in order] for ref in (SECTIONS, LEGACY_SECTIONS)):
        rep.error("sections are out of order; follow templates/screens.md")
    for name, labels in SECTION_LABELS.items():
        if name not in secs:
            continue
        s, e = secs[name]
        present = 0
        for label in labels:
            value = label_value(lines, s, e, label)
            if value is None:
                # In "Open questions" each label is optional: a missing one means nothing is open there.
                if name != "Open questions":
                    rep.error(f"'## {name}': missing '{label}'")
            elif value in ("", "..."):
                rep.error(f"'## {name}': '{label}' is empty; write a value, or leave the line out")
            else:
                present += 1
        if name == "Open questions" and not present:
            rep.error("'## Open questions' holds none of its labels; fill one or leave the section out")


def parse_screens(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> list[Screen]:
    if "Screens" not in secs:
        return []
    s, e = secs["Screens"]
    heads = [i for i in range(s, e) if lines[i].startswith("### ")]
    screens: list[Screen] = []
    for k, i in enumerate(heads):
        m = SCREEN_RE.match(lines[i])
        if not m:
            rep.error(f"line {i + 1}: screen heading must be '### SC<number>. <name>'")
            continue
        sc = Screen(int(m.group(1)), m.group(2).strip(), i + 1)
        end = heads[k + 1] if k + 1 < len(heads) else e
        current: str | None = None
        for ln in lines[i + 1:end]:
            label = next((lb for lb in SCREEN_LABELS if ln.startswith(lb)), None)
            if label is not None:
                if label in sc.fields:
                    rep.warn(f"{sc.ident}: '{label}' appears twice; only the first is read")
                    current = None
                    continue
                sc.fields[label] = ln[len(label):].strip()
                sc.items.setdefault(label, [])
                current = label if label in LIST_LABELS else None
            elif current and ln.startswith("- "):
                sc.items[current].append(ln.strip())
            elif ln.strip() and current:
                # A wrapped continuation of the previous list line.
                if sc.items[current]:
                    sc.items[current][-1] += " " + ln.strip()
        screens.append(sc)
    if not screens:
        rep.error("'## Screens' has no screens; use '### SC1. <name>'")
    return screens


def action_edges(screens: list[Screen], rep: Report) -> tuple[set[tuple[str, str]], set[tuple[str, str]]]:
    """Return moves from actions that start with a screen ID, and screen IDs named later in a result."""
    edges: set[tuple[str, str]] = set()
    mentioned: set[tuple[str, str]] = set()
    for sc in screens:
        for item in sc.items.get("Actions:", []):
            m = ACTION_RE.match(item)
            if not m or not m.group(1):
                rep.error(f"{sc.ident}: action '{item[2:]}' must say where it leads: '- <action> -> SC2' or '- <action> -> <result>'")
                continue
            target = m.group(2).strip()
            if not target:
                rep.error(f"{sc.ident}: action '{m.group(1)}' has nothing after '->'; name a screen or the result")
                continue
            t = ACTION_TARGET_RE.match(target)
            if t:
                edges.add((sc.ident, t.group(1)))
            else:
                mentioned.update((sc.ident, ref) for ref in SC_ID_RE.findall(target))
    return edges, mentioned


def check_screens(screens: list[Screen], rep: Report) -> dict[str, Screen]:
    seen: dict[str, Screen] = {}
    for sc in screens:
        if sc.ident in seen:
            rep.error(f"duplicate screen ID {sc.ident}")
        seen.setdefault(sc.ident, sc)

        for label in SCREEN_LABELS:
            value = sc.fields.get(label)
            if value is None:
                if label in REQUIRED_SCREEN_LABELS:
                    rep.error(f"{sc.ident}: missing '{label}'")
            elif value in ("", "...") and not sc.items.get(label):
                rep.error(f"{sc.ident}: '{label}' is empty")

        for label in LIST_LABELS:
            n = len(sc.items.get(label, []))
            if n > MAX_LIST_ITEMS:
                rep.warn(f"{sc.ident}: '{label}' has {n} items; keep it to {MAX_LIST_ITEMS} by grouping items or splitting the screen")

        covers = sc.fields.get("Covers:")
        if covers and not covers.startswith("From spec:"):
            for ref in split_list(covers):
                if not SPEC_REF_RE.match(ref):
                    rep.error(f"{sc.ident}: 'Covers:' has '{ref}'; use spec IDs (F1, S1.1, AC1.1, E1.1) or 'From spec: <spec line>'")
        elif covers == "From spec:":
            rep.error(f"{sc.ident}: 'Covers: From spec:' needs the spec line it serves")

        actions = sc.fields.get("Actions:")
        if actions == "None":
            rep.warn(f"{sc.ident}: no actions; fine only if this screen truly ends the path")
        elif actions and actions not in ("", "..."):
            rep.error(f"{sc.ident}: put each action on its own line below 'Actions:', as '- <action> -> SC2'")

        errors = sc.fields.get("Error states:")
        if errors not in (None, "", "None"):
            rep.error(f"{sc.ident}: put each error on its own line below 'Error states:', or write 'None'")
        for item in sc.items.get("Error states:", []):
            if not E_REF_RE.search(item) and not any(t in item for t in TAGS):
                rep.warn(f"{sc.ident}: error state '{item[2:]}' cites no spec E ID; cite one, or label it '{SUGGESTION}'")

    nums = [sc.num for sc in screens]
    if sorted(nums) != list(range(1, len(nums) + 1)) and len(set(nums)) == len(nums):
        rep.warn(f"screen numbers {sorted(nums)} have gaps; fine only if screens were removed after an update")
    return seen


def parse_start(lines: list[str], secs: dict[str, tuple[int, int]], ids: dict[str, Screen], rep: Report) -> tuple[list[str], list[str]]:
    roles: list[str] = []
    starts: list[str] = []
    if "Start" not in secs:
        return roles, starts
    s, e = secs["Start"]
    for i in range(s + 1, e):
        ln = lines[i]
        if not ln.strip():
            continue
        m = START_RE.match(ln)
        if not m:
            rep.error(f"line {i + 1}: start line must be '- <role>: SC1 <name>'")
            continue
        roles.append(m.group(1).strip())
        found = SC_ID_RE.findall(m.group(2))
        if not found:
            rep.error(f"Start: '{m.group(1).strip()}' names no screen; write where this role lands, as SC1")
        # The first screen named is where the role lands; later ones ("then SC2") only describe the path.
        for n, ref in enumerate(found):
            if ref not in ids:
                rep.error(f"Start: {ref} does not exist")
            elif n == 0 and ref not in starts:
                starts.append(ref)
    if not roles:
        rep.error("'## Start' is empty; give one line per role, as '- <role>: SC1 <name>'")
    return roles, starts


def parse_navigation(lines: list[str], secs: dict[str, tuple[int, int]], ids: dict[str, Screen], rep: Report,
                     moves: list[tuple[str, str, str]] | None = None) -> set[tuple[str, str]]:
    edges: set[tuple[str, str]] = set()
    if "Navigation" not in secs:
        return edges
    s, e = secs["Navigation"]
    for i in range(s + 1, e):
        ln = lines[i].strip()
        if not ln or ln in ("None", "- None"):
            continue
        m = NAV_RE.match(ln)
        if not m:
            rep.error(f"line {i + 1}: navigation line must be '- SC1 -> SC2: <action>'")
            continue
        a, b = m.group(1), m.group(2)
        for ref in (a, b):
            if ref not in ids:
                rep.error(f"Navigation: '{a} -> {b}' names {ref}, which does not exist")
        edges.add((a, b))
        if moves is not None:
            moves.append((a, b, m.group(3).strip()))
    return edges


def check_links(screens: list[Screen], ids: dict[str, Screen], starts: list[str],
                acts: set[tuple[str, str]], nav: set[tuple[str, str]], rep: Report) -> None:
    for a, b in sorted(acts):
        if b not in ids:
            rep.error(f"{a}: an action leads to {b}, which does not exist")
        elif (a, b) not in nav:
            rep.warn(f"{a}: an action leads to {b}, but '## Navigation' has no '{a} -> {b}' line")
    for a, b in sorted(nav):
        if a in ids and b in ids and (a, b) not in acts:
            rep.warn(f"Navigation: '{a} -> {b}' has no matching action on {a}")

    incoming: dict[str, set[str]] = {}
    for a, b in acts | nav:
        incoming.setdefault(b, set()).add(a)
    for sc in screens:
        value = sc.fields.get("Reached from:")
        if not value:
            continue
        listed = set()
        for ref in split_list(value):
            if ref == "Start":
                if sc.ident not in starts:
                    rep.warn(f"{sc.ident}: 'Reached from:' says Start, but '## Start' does not name {sc.ident}")
                continue
            if not SC_ONLY_RE.match(ref):
                rep.error(f"{sc.ident}: 'Reached from:' has '{ref}'; use 'Start' or screen IDs like SC1")
                continue
            if ref not in ids:
                rep.error(f"{sc.ident}: 'Reached from:' names {ref}, which does not exist")
                continue
            listed.add(ref)
            if ref not in incoming.get(sc.ident, set()):
                rep.warn(f"{sc.ident}: 'Reached from:' names {ref}, but no action on {ref} leads here")
        for ref in sorted(incoming.get(sc.ident, set()) - listed):
            if ref in ids:
                rep.warn(f"{sc.ident}: {ref} leads here but is missing from 'Reached from:'")
        if sc.ident in starts and "Start" not in split_list(value):
            rep.warn(f"{sc.ident}: '## Start' names it, but 'Reached from:' does not say Start")

    # Every screen must be reachable from a start screen.
    if not starts:
        return
    graph: dict[str, set[str]] = {}
    for a, b in acts | nav:
        graph.setdefault(a, set()).add(b)
    seen = set(starts)
    queue = deque(starts)
    while queue:
        cur = queue.popleft()
        for nxt in graph.get(cur, set()):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    for sc in screens:
        if sc.ident not in seen:
            rep.error(f"{sc.ident} cannot be reached from '## Start'; add an action that leads to it or remove it")


def covered_ids(screens: list[Screen]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for sc in screens:
        covers = sc.fields.get("Covers:", "")
        if covers.startswith("From spec:"):
            continue
        for ref in split_list(covers):
            out.setdefault(ref, []).append(sc.ident)
    return out


def check_coverage_section(lines: list[str], secs: dict[str, tuple[int, int]], screens: list[Screen],
                           ids: dict[str, Screen], status: str | None, rep: Report) -> None:
    if "Coverage" not in secs:
        return
    s, e = secs["Coverage"]
    if not any(COVERAGE_RE.match(lines[i]) for i in range(s, e)):
        # Only 'Not covered:' is given; with --spec the checker works out coverage itself.
        return
    actual = covered_ids(screens)
    listed: set[str] = set()
    for i in range(s, e):
        m = COVERAGE_RE.match(lines[i])
        if not m:
            continue
        ref, value = m.group(1), m.group(2).strip()
        listed.add(ref)
        if not value or value == "None":
            rep.error(f"Coverage: {ref} has no screen; serve it or list it under 'Not covered:'")
            continue
        for sid in split_list(value):
            if sid not in ids:
                rep.error(f"Coverage: {ref} names {sid}, which does not exist")
            elif sid not in actual.get(ref, []):
                rep.warn(f"Coverage: {ref} names {sid}, but {sid}'s 'Covers:' does not list {ref}")
    for ref in actual:
        if ref.startswith("S") and ref not in listed:
            msg = f"Coverage: {ref} is served by {', '.join(actual[ref])} but missing from '## Coverage'"
            if status == "Final":
                rep.error(msg)
            else:
                rep.warn(msg)


def read_spec(path: str, rep: Report) -> Spec | None:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read spec: {exc}", file=sys.stderr)
        return None
    spec = Spec()
    in_roles = False
    for ln in strip_outer_fence(text).splitlines():
        if ln.startswith("Spec status:"):
            spec.status = ln.split(":", 1)[1].strip()
        if ln.startswith("## "):
            in_roles = ln[3:].strip() == "People and roles"
            continue
        if in_roles:
            r = SPEC_ROLE_RE.match(ln)
            if r:
                spec.roles.append(r.group(1).strip())
        m = SPEC_ITEM_RE.match(ln) or SPEC_ID_RE.match(ln)
        if m:
            spec.ids.append(m.group(1))
    if not spec.ids:
        rep.warn("--spec: no F, S, AC, or E IDs found in the spec; coverage not checked")
    return spec


def check_against_spec(lines: list[str], secs: dict[str, tuple[int, int]], screens: list[Screen],
                       start_roles: list[str], spec: Spec, status: str | None, rep: Report) -> None:
    if spec.ids:
        known = set(spec.ids)
        for sc in screens:
            for text in sc.cited_text():
                if text.startswith("From spec:"):
                    continue
                for ref in ANY_SPEC_REF_RE.findall(text):
                    if ref not in known:
                        rep.error(f"{sc.ident}: cites {ref}, which is not in the spec")
        if "Coverage" in secs:
            s, e = secs["Coverage"]
            for i in range(s, e):
                m = COVERAGE_RE.match(lines[i])
                if m and m.group(1) not in known:
                    rep.error(f"Coverage: {m.group(1)} is not in the spec")
        actual = covered_ids(screens)
        cited = set()
        for sc in screens:
            for text in sc.cited_text():
                cited.update(E_REF_RE.findall(text))
        waiting: set[str] = set()
        if "Coverage" in secs:
            s, e = secs["Coverage"]
            waiting = set(re.findall(r"\bS\d+\.\d+\b", label_value(lines, s, e, "Not covered:") or ""))
        for ref in spec.ids:
            if ref.startswith("S") and ref not in actual:
                msg = f"spec {ref} is not served by any screen"
                # A Draft may name the gap under 'Not covered:'; Final is blocked by 'Not covered: None'.
                if status != "Final" and ref in waiting:
                    rep.warn(f"{msg}; listed under 'Not covered:'")
                else:
                    rep.error(msg)
            elif ref.startswith("E") and ref not in cited:
                rep.warn(f"spec {ref} is not cited by any screen; fine only if it never shows on a screen")

    if spec.roles:
        spec_roles = {norm_role(r): r for r in spec.roles}
        started = {norm_role(r) for r in start_roles}
        for r in start_roles:
            if norm_role(r) not in spec_roles:
                rep.warn(f"Start: role '{r}' is not in the spec's 'People and roles'")
        for key, r in spec_roles.items():
            if key not in started:
                rep.warn(f"Start: spec role '{r}' has no start line")
        for sc in screens:
            for r in split_list(sc.fields.get("Who sees it:", "")):
                if norm_role(r) not in spec_roles and r != "Everyone":
                    rep.warn(f"{sc.ident}: 'Who sees it:' has '{r}', which is not a role in the spec")

    if spec.status != "Final":
        msg = f"the spec is '{spec.status or 'without a status'}', not Final"
        if status == "Final":
            rep.error(f"{msg}; a Final screens file needs a Final spec")
        else:
            rep.warn(msg)


def map_label(text: str) -> str:
    return text.replace('"', "'").replace("|", "/").strip()


def build_map(screens: list[Screen], lines: list[str], secs: dict[str, tuple[int, int]],
              nav_lines: list[tuple[str, str, str]]) -> str:
    """Draw the screen map as a Mermaid flowchart from Start and Navigation."""
    out = ["```mermaid", "flowchart TD", "  start([Start])"]
    for sc in sorted(screens, key=lambda x: x.num):
        out.append(f'  {sc.ident}["{sc.ident}. {map_label(sc.name)}"]')
    starts: dict[str, list[str]] = {}
    if "Start" in secs:
        s, e = secs["Start"]
        for i in range(s + 1, e):
            m = START_RE.match(lines[i])
            if m:
                found = SC_ID_RE.findall(m.group(2))
                if found:
                    starts.setdefault(found[0], []).append(m.group(1).strip())
    for ref, roles in starts.items():
        out.append(f'  start -->|"{map_label(", ".join(roles))}"| {ref}')
    for a, b, action in nav_lines:
        out.append(f'  {a} -->|"{map_label(action)}"| {b}')
    out.append("```")
    return "\n".join(out)


def check_map(blocks: list[tuple[int, list[str]]], secs: dict[str, tuple[int, int]], screens: list[Screen],
              starts: list[str], nav: set[tuple[str, str]], rep: Report, expected: str = "") -> None:
    if len(blocks) > 1:
        rep.error("more than one mermaid block; keep one screen map, under '## Navigation'")
    if not blocks:
        if len(screens) >= MAP_MIN_SCREENS:
            rep.warn(f"{len(screens)} screens and no map; paste the output of '--map' under the Navigation lines")
        return
    start, body = blocks[0]
    nav_range = secs.get("Navigation")
    if not nav_range or not (nav_range[0] < start < nav_range[1]):
        rep.error(f"line {start + 1}: the mermaid map goes under '## Navigation'")
    edges: set[tuple[str, str]] = set()
    map_starts: set[str] = set()
    for ln in body:
        m = MAP_EDGE_RE.match(ln)
        if not m:
            continue
        if m.group(1) == "start":
            map_starts.add(m.group(2))
        else:
            edges.add((m.group(1), m.group(2)))
    missing = sorted(nav - edges)
    extra = sorted(edges - nav)
    if missing or extra or map_starts != set(starts):
        parts = [f"missing {a} -> {b}" for a, b in missing] + [f"extra {a} -> {b}" for a, b in extra]
        if map_starts != set(starts):
            parts.append("start screens differ from '## Start'")
        rep.error(f"the map does not match '## Start' and '## Navigation' ({'; '.join(parts)}); draw it again with --map")
        return
    # Same arrows, but a screen name, a role, or an action's words may have changed.
    want = [ln.strip() for ln in expected.splitlines()[1:-1] if ln.strip()]
    have = [ln.strip() for ln in body if ln.strip()]
    if expected and have != want:
        rep.error("the map's words differ from what --map draws (a screen name, role, or action changed); draw it again with --map")


def check_final(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        for word in (SUGGESTION, "Not decided yet", "Unknown:"):
            if word in ln:
                rep.error(f"line {i}: Final screens file still has '{word}'")
    for name, label in (("Open questions", "Open decisions:"), ("Open questions", "Suggestions not yet accepted:"),
                        ("Open questions", "Spec changes needed:"),
                        ("Coverage", "Not covered:")):
        if name in secs:
            s, e = secs[name]
            value = label_value(lines, s, e, label)
            if value is not None and value != "None":
                rep.error(f"Final screens file: '{label}' must be None")


SENTENCE_SPLIT_RE = re.compile(r"(?<=[.?!])\s+")
TAG_RE = re.compile(r"\((?:you said|you accepted my suggestion|from spec|from brief)\)|" + re.escape(SUGGESTION))
FILLER_VALUE_RE = re.compile(r"^(?:-\s+)?[A-Z][A-Za-z ]*:\s*(?:None|Not needed\b.*)$")


def check_style(lines: list[str], rep: Report) -> None:
    filler = 0
    for i, ln in enumerate(lines, 1):
        if not ln.startswith("#"):
            for sentence in SENTENCE_SPLIT_RE.split(TAG_RE.sub("", ln.strip(" -"))):
                words = len(sentence.split())
                if words > MAX_SENTENCE_WORDS:
                    rep.warn(f"line {i}: a sentence of {words} words; keep each under {MAX_SENTENCE_WORDS}")
                    break
        if FILLER_VALUE_RE.match(ln.strip()) and not ln.startswith("Actions:"):
            filler += 1
        if PLACEHOLDER_RE.search(ln):
            rep.error(f"line {i}: template placeholder left in: {ln.strip()}")
        if "—" in ln or "–" in ln:
            rep.error(f"line {i}: em or en dash found; use a period, comma, colon, or parentheses")
        if EMOJI_RE.search(ln):
            rep.error(f"line {i}: emoji found")
        if "!" in ln:
            rep.warn(f"line {i}: exclamation mark found (fine only inside the person's own quoted words)")
        m = VISUAL_RE.search(ln)
        if m:
            rep.warn(f"line {i}: '{m.group(0)}' looks like visual design or code; describe what the screen shows and does instead")
    if filler:
        rep.warn(f"{filler} line(s) say only 'None' or 'Not needed'; leave those fields and sections out")


def parse_args(argv: list[str]) -> tuple[str, str | None, bool] | None:
    args = argv[1:]
    spec = None
    want_map = "--map" in args
    args = [a for a in args if a != "--map"]
    if "--spec" in args:
        k = args.index("--spec")
        if k + 1 >= len(args):
            return None
        spec = args[k + 1]
        del args[k:k + 2]
    if len(args) != 1 or (want_map and spec):
        return None
    return args[0], spec, want_map


def main(argv: list[str]) -> int:
    parsed = parse_args(argv)
    if parsed is None:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    src, spec_path, want_map = parsed
    try:
        raw = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 2

    lines = strip_outer_fence(raw).splitlines()
    if not any(ln.startswith("# SCREENS:") for ln in lines):
        print("ERROR: no '# SCREENS:' title found; nothing to check", file=sys.stderr)
        return 2

    rep = Report()
    lines, blocks = mask_fences(lines, rep)

    if want_map:
        secs = split_sections(lines)
        screens = parse_screens(lines, secs, Report())
        moves: list[tuple[str, str, str]] = []
        parse_navigation(lines, secs, {sc.ident: sc for sc in screens}, Report(), moves)
        print(build_map(screens, lines, secs, moves))
        return 0
    spec = None
    if spec_path:
        spec = read_spec(spec_path, rep)
        if spec is None:
            return 2

    status = check_header(lines, rep)
    secs = split_sections(lines)
    check_sections(lines, secs, rep)
    screens = parse_screens(lines, secs, rep)
    ids = check_screens(screens, rep)
    start_roles, starts = parse_start(lines, secs, ids, rep)
    acts, mentioned = action_edges(screens, rep)
    for a, b in sorted(mentioned):
        if b not in ids:
            rep.error(f"{a}: an action names {b}, which does not exist")
    nav = parse_navigation(lines, secs, ids, rep)
    check_links(screens, ids, starts, acts, nav, rep)
    moves: list[tuple[str, str, str]] = []
    parse_navigation(lines, secs, ids, Report(), moves)
    check_map(blocks, secs, screens, starts, nav, rep, build_map(screens, lines, secs, moves))
    check_coverage_section(lines, secs, screens, ids, status, rep)
    if spec is not None:
        check_against_spec(lines, secs, screens, start_roles, spec, status, rep)
    if status == "Final":
        check_final(lines, secs, rep)
    check_style(lines, rep)

    for w in rep.warnings:
        print(f"WARN: {w}")
    for e in rep.errors:
        print(f"ERROR: {e}")
    print(f"RESULT: {'FAIL' if rep.errors else 'PASS'} ({len(rep.errors)} errors, {len(rep.warnings)} warnings)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
