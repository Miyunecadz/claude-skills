#!/usr/bin/env python3
"""Lint a DESIGN produced by the system-design skill.

Checks only the mechanical rules. Meaning (does each component have one
clear job? does each contract give the builder enough to start? do the
choices fit the spec's limits?) still needs the manual checklist in SKILL.md.

Usage:
    python3 check_design.py <file> [--spec SPEC.md]    # <file> may be "-" for stdin

With --spec, it also checks that every spec ID the design cites exists in
the spec, and that every first-version item (F) and acceptance criterion
(AC) in the spec is either in '## Coverage' or named under 'Not covered:'.

Exit codes:
    0  no errors (warnings may still be printed)
    1  one or more errors
    2  usage or input problem

Standard library only. Read-only: never modifies its inputs.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SUGGESTION = "Suggestion (your call):"
STATUSES = ("Draft", "Final")

HEADER_LABELS = ["Design status:", "Source spec:", "Source screens:", "Builder:", "Last updated:"]

SECTIONS = [
    "Overview",
    "Components",
    "Interfaces",
    "Data model",
    "Access and security",
    "Limits and operations",
    "Coverage",
    "Open questions",
    "Decision log",
]

SECTION_LABELS = {
    "Access and security": ["Roles:", "Sign-in:", "Secrets:", "Personal data:"],
    "Limits and operations": ["Volumes:", "Speed:", "Backups:", "Uptime:", "Logging:"],
    "Coverage": ["Not covered:"],
    "Open questions": [
        "Open decisions:",
        "Suggestions not yet accepted:",
        "Waiting on tech-picker:",
        "Spec changes needed:",
        "Still to research:",
    ],
    "Decision log": ["Choices:", "Rejected or replaced:"],
}
# Labels in these sections must carry a source, because they state facts or limits.
SOURCED_SECTIONS = ("Access and security", "Limits and operations")
# Open questions that must be None in a Final design. "Still to research" may stay.
FINAL_NONE = (
    ("Open questions", "Open decisions:"),
    ("Open questions", "Suggestions not yet accepted:"),
    ("Open questions", "Waiting on tech-picker:"),
    ("Open questions", "Spec changes needed:"),
    ("Coverage", "Not covered:"),
)
# Sections where "Unknown:" may remain in a Final design.
UNKNOWN_OK = {"Open questions", "Decision log"}

ENTITY_LABELS = {
    "C": ["Job:", "Covers:", "Talks to:", "Built with:"],
    "I": ["Between:", "Kind:", "Contract:", "Errors:"],
    "D": ["Fields:", "Relations:", "Owned by:", "Kept for:"],
}
OPTIONAL_LABELS = {"C": ["Screens:"], "I": [], "D": []}
ENTITY_SECTION = {"C": "Components", "I": "Interfaces", "D": "Data model"}
ENTITY_NAME = {"C": "component", "I": "interface", "D": "data entity"}
MULTILINE = {"Contract:", "Errors:", "Fields:", "Roles:", "Choices:"}
# Open questions labels whose value may be a list on the lines below (the template
# asks for "Spec changes needed:" as a numbered list).
OPEN_LIST_LABELS = {"Open decisions:", "Suggestions not yet accepted:", "Waiting on tech-picker:",
               "Spec changes needed:", "Still to research:"}
LIST_LINE_RE = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+\S")

KINDS = ("http endpoint", "event", "queue", "function call", "file", "outside api")

TAGS = (
    "(from spec)",
    "(from brief)",
    "(you said)",
    "(you accepted my suggestion)",
    "(checked:",
    "(record:",
)
SOURCED = TAGS + (SUGGESTION, "Unknown:", "Not decided yet", "Not needed:", "Waiting on tech-picker")

ENTITY_RE = re.compile(r"^###\s+([CID])(\d+)\.\s+(\S.*)$")
COVERAGE_RE = re.compile(r"^-\s+(F\d+|AC\d+\.\d+):\s*(.*)$")
FIELD_RE = re.compile(r"^-\s+\S+:\s+\S.*,\s*(required|optional)\b")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*([\w-]*)")

# Design IDs. The lookbehind keeps "SC1" and "AC1.1" from matching as C IDs.
C_TOKEN = re.compile(r"(?<![A-Za-z0-9])C\d+(?!\d|\.\d)")
I_TOKEN = re.compile(r"(?<![A-Za-z0-9])I\d+(?!\d|\.\d)")
D_TOKEN = re.compile(r"(?<![A-Za-z0-9])D\d+(?!\d|\.\d)")
SC_TOKEN = re.compile(r"(?<![A-Za-z0-9])SC\d+(?!\d|\.\d)")
DESIGN_ID_RE = re.compile(r"^[CID]\d+$")

# Spec IDs, copied from the spec format (see brief-to-spec's SPEC template).
SPEC_TOKEN = re.compile(r"(?<![A-Za-z0-9])(F\d+(?!\d|\.\d)|(?:S|AC|E)\d+\.\d+)")
SPEC_REF_RE = re.compile(r"^(F\d+|S\d+\.\d+|AC\d+\.\d+|E\d+\.\d+)$")
E_TOKEN = re.compile(r"(?<![A-Za-z0-9])E\d+\.\d+")
SPEC_ITEM_RE = re.compile(r"^###\s+(F\d+)\.\s+\S")
SPEC_ID_RE = re.compile(r"^-\s+((?:S|AC|E)\d+\.\d+)\s")

PLACEHOLDER_RE = re.compile(
    r"<(idea name[^>]*|file name[^>]*|Final / Draft|from the spec[^>]*|date[^>]*|the shape[^>]*"
    r"|component name|its one job[^>]*|spec IDs[^>]*|C and I IDs[^>]*|SC IDs[^>]*|interface name"
    r"|C ID[^>]*|HTTP endpoint, event[^>]*|method and path[^>]*|shape with types|status and shape[^>]*"
    r"|spec E ID[^>]*|condition|response|entity name|field|type|required or optional|D IDs[^>]*"
    r"|how long[^>]*|spec role|what it may do|choice|what was chosen|the other options|\.\.\.)>"
)


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


class Entity:
    def __init__(self, kind: str, num: int, name: str, line: int) -> None:
        self.kind = kind
        self.num = num
        self.ident = f"{kind}{num}"
        self.name = name
        self.line = line
        self.fields: dict[str, str] = {}


def strip_outer_fence(text: str) -> str:
    """Remove one fence wrapping the whole design, as when it is shown in chat.

    The wrapper may use three or more backticks or tildes, so a design that
    holds Mermaid blocks can be shown inside a longer fence.
    """
    lines = text.strip("\n").splitlines()
    if len(lines) < 2:
        return text
    m = FENCE_RE.match(lines[0])
    if m and lines[-1].strip() == m.group(1):
        return "\n".join(lines[1:-1])
    return text


def mask_fences(lines: list[str], rep: Report) -> list[str]:
    """Blank out fenced blocks so their contents are not read as labels.

    Mermaid blocks are allowed. Any other fence is an error, because a
    design holds no code, commands, or configuration.
    """
    out = list(lines)
    opener: str | None = None
    start = 0
    for i, ln in enumerate(lines):
        m = FENCE_RE.match(ln)
        if opener is None:
            if m:
                opener = m.group(1)
                start = i
                lang = m.group(2).lower()
                if lang != "mermaid":
                    rep.error(f"line {i + 1}: code block found; a design holds no code, commands, or configuration (only mermaid diagrams)")
                out[i] = ""
        else:
            out[i] = ""
            if ln.strip() == opener:
                opener = None
    if opener is not None:
        rep.error(f"line {start + 1}: fenced block is never closed")
    return out


def split_sections(lines: list[str]) -> dict[str, tuple[int, int]]:
    heads = [(i, ln[3:].strip()) for i, ln in enumerate(lines) if ln.startswith("## ")]
    out: dict[str, tuple[int, int]] = {}
    for n, (i, name) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        out.setdefault(name, (i, end))
    return out


def label_value(lines: list[str], start: int, end: int, label: str) -> str | None:
    """Value of a label. A label may continue on the bullet lines below it."""
    for i in range(start, end):
        if lines[i].startswith(label):
            parts = [lines[i][len(label):].strip()]
            if label in MULTILINE:
                for ln in lines[i + 1:end]:
                    if ln.startswith("- ") or ln.startswith("  "):
                        parts.append(ln.strip())
                    else:
                        break
            elif label in OPEN_LIST_LABELS and not parts[0]:
                for ln in lines[i + 1:end]:
                    if LIST_LINE_RE.match(ln):
                        parts.append(ln.strip())
                    elif ln.strip():
                        break
            return "\n".join(p for p in parts if p)
    return None


def is_empty(value: str | None) -> bool:
    return value is None or value.strip() in ("", "...")


def split_list(value: str) -> list[str]:
    return [p.strip() for p in value.split(",") if p.strip()]


def check_header(lines: list[str], rep: Report) -> str | None:
    status = None
    for label in HEADER_LABELS:
        value = next((ln[len(label):].strip() for ln in lines if ln.startswith(label)), None)
        if value is None:
            rep.error(f"missing '{label}' line")
        elif value in ("", "..."):
            rep.error(f"'{label}' is empty")
        elif label == "Design status:":
            if value not in STATUSES:
                rep.error(f"'Design status:' must be Draft or Final, got '{value}'")
            else:
                status = value
    return status


def check_sections(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for name in SECTIONS:
        if name not in secs:
            rep.error(f"missing section '## {name}'")
    found = [ln[3:].strip() for ln in lines if ln.startswith("## ")]
    order = [n for n in found if n in SECTIONS]
    if order != [n for n in SECTIONS if n in order]:
        rep.error("sections are out of order; follow templates/design.md")
    for name, labels in SECTION_LABELS.items():
        if name not in secs:
            continue
        s, e = secs[name]
        for label in labels:
            value = label_value(lines, s, e, label)
            if value is None:
                rep.error(f"'## {name}': missing '{label}'")
            elif is_empty(value):
                rep.error(f"'## {name}': '{label}' is empty; write a value or 'None'")
            elif name in SOURCED_SECTIONS:
                check_sourced(f"'## {name}': '{label}'", value, label in MULTILINE, rep)
    if "Overview" in secs:
        s, e = secs["Overview"]
        if not any(ln.strip() for ln in lines[s + 1:e]):
            rep.warn("'## Overview' is empty; describe the shape of the system in a few lines")


def check_sourced(where: str, value: str, multiline: bool, rep: Report) -> None:
    rows = value.splitlines()
    bullets = [r for r in rows if r.startswith("- ")]
    if multiline and bullets:
        for b in bullets:
            if not any(t in b for t in SOURCED):
                rep.error(f"{where}: line has no source tag: {b}")
    elif not any(t in value for t in SOURCED):
        rep.error(f"{where} has no source tag; add (from spec), (you said), or another tag, or write 'Unknown:' or 'Not needed: <reason>'")


def parse_entities(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> dict[str, list[Entity]]:
    out: dict[str, list[Entity]] = {"C": [], "I": [], "D": []}
    for kind, section in ENTITY_SECTION.items():
        if section not in secs:
            continue
        s, e = secs[section]
        heads = [i for i in range(s, e) if lines[i].startswith("### ")]
        for k, i in enumerate(heads):
            m = ENTITY_RE.match(lines[i])
            if not m or m.group(1) != kind:
                rep.error(f"line {i + 1}: heading in '## {section}' must be '### {kind}<number>. <name>'")
                continue
            ent = Entity(kind, int(m.group(2)), m.group(3).strip(), i + 1)
            end = heads[k + 1] if k + 1 < len(heads) else e
            for label in ENTITY_LABELS[kind] + OPTIONAL_LABELS[kind]:
                value = label_value(lines, i + 1, end, label)
                if value is not None:
                    ent.fields[label] = value
            out[kind].append(ent)
        if not out[kind]:
            rep.error(f"'## {section}' has no entries; use '### {kind}1. <name>'")
    return out


def check_ids(ents: dict[str, list[Entity]], rep: Report) -> None:
    for kind, items in ents.items():
        seen: set[str] = set()
        for ent in items:
            if ent.ident in seen:
                rep.error(f"duplicate {ENTITY_NAME[kind]} ID {ent.ident}")
            seen.add(ent.ident)
        nums = sorted({ent.num for ent in items})
        if nums and nums != list(range(1, len(nums) + 1)):
            rep.warn(f"{ENTITY_NAME[kind]} numbers {[f'{kind}{n}' for n in nums]} have gaps; fine only if entries were removed (IDs are never reused)")


def refs(pattern: re.Pattern[str], text: str) -> list[str]:
    return pattern.findall(text)


def check_known(owner: str, label: str, text: str, known: set[str], rep: Report) -> None:
    for pat in (C_TOKEN, I_TOKEN, D_TOKEN):
        for ref in refs(pat, text):
            if ref not in known:
                rep.error(f"{owner}: '{label}' names {ref}, which does not exist")


def check_entities(ents: dict[str, list[Entity]], screens_none: bool, rep: Report) -> None:
    known = {e.ident for items in ents.values() for e in items}
    for kind, items in ents.items():
        for ent in items:
            for label in ENTITY_LABELS[kind]:
                value = ent.fields.get(label)
                if value is None:
                    rep.error(f"{ent.ident}: missing '{label}'")
                elif is_empty(value):
                    rep.error(f"{ent.ident}: '{label}' is empty")

    for c in ents["C"]:
        covers = c.fields.get("Covers:")
        if covers and not is_empty(covers):
            for ref in split_list(covers):
                if not SPEC_REF_RE.match(ref):
                    rep.error(f"{c.ident}: 'Covers:' has '{ref}'; use spec IDs (F1, S1.1, AC1.1, E1.1)")
        talks = c.fields.get("Talks to:")
        if talks and not is_empty(talks):
            check_known(c.ident, "Talks to:", talks, known, rep)
            if c.ident in refs(C_TOKEN, talks):
                rep.error(f"{c.ident}: 'Talks to:' names itself")
        built = c.fields.get("Built with:")
        if built and not is_empty(built) and not any(t in built for t in SOURCED):
            rep.error(f"{c.ident}: 'Built with:' has no source; it comes from the spec or a decision record, so tag it (from spec) or (record: decisions/<file>)")
        screens = c.fields.get("Screens:")
        if screens is not None and screens.strip() not in ("", "None"):
            for ref in split_list(screens):
                if not SC_TOKEN.fullmatch(ref):
                    rep.error(f"{c.ident}: 'Screens:' has '{ref}'; use screen IDs like SC1")
            if screens_none:
                rep.warn(f"{c.ident}: 'Screens:' names screens, but 'Source screens:' is none")

    for i in ents["I"]:
        between = i.fields.get("Between:")
        if between and not is_empty(between):
            check_known(i.ident, "Between:", between, known, rep)
            if not refs(C_TOKEN, between):
                rep.error(f"{i.ident}: 'Between:' must name at least one component (C ID)")
        kind = i.fields.get("Kind:")
        if kind and not is_empty(kind):
            bare = kind.replace(SUGGESTION, "").strip().lower()
            if not bare.startswith(KINDS):
                rep.warn(f"{i.ident}: 'Kind:' is '{kind}'; expected HTTP endpoint, event, queue, function call, file, or outside API")
        contract = i.fields.get("Contract:")
        if contract and not is_empty(contract):
            for ref in refs(D_TOKEN, contract) + refs(C_TOKEN, contract) + refs(I_TOKEN, contract):
                if ref not in known:
                    rep.error(f"{i.ident}: 'Contract:' names {ref}, which does not exist")
        errors = i.fields.get("Errors:")
        if errors and not is_empty(errors):
            if not errors.startswith("None"):
                rows = [r for r in errors.splitlines() if r.startswith("- ")] or [errors]
                for r in rows:
                    if not refs(E_TOKEN, r) and "(technical)" not in r:
                        rep.error(f"{i.ident}: 'Errors:' must cite the spec E ID each error handles, mark it (technical), or be None: {r}")

    for d in ents["D"]:
        fields = d.fields.get("Fields:")
        if fields and not is_empty(fields):
            rows = [r for r in fields.splitlines() if r.startswith("- ")]
            if not rows:
                rep.warn(f"{d.ident}: list 'Fields:' as bullets: '- name: type, required'")
            for r in rows:
                if not FIELD_RE.match(r):
                    rep.warn(f"{d.ident}: field should read '- name: type, required' or '..., optional': {r}")
        rel = d.fields.get("Relations:")
        if rel and not is_empty(rel):
            check_known(d.ident, "Relations:", rel, known, rep)
        owner = d.fields.get("Owned by:")
        if owner and not is_empty(owner):
            cs = refs(C_TOKEN, owner)
            if len(cs) != 1:
                rep.error(f"{d.ident}: 'Owned by:' must name exactly one component (C ID)")
            check_known(d.ident, "Owned by:", owner, known, rep)
        kept = d.fields.get("Kept for:")
        if kept and not is_empty(kept) and not any(t in kept for t in SOURCED):
            rep.error(f"{d.ident}: 'Kept for:' has no source tag; retention comes from the spec or the person")


def parse_coverage(lines: list[str], secs: dict[str, tuple[int, int]], ents: dict[str, list[Entity]], rep: Report) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    if "Coverage" not in secs:
        return out
    s, e = secs["Coverage"]
    known = {x.ident for items in ents.values() for x in items}
    comps = {c.ident: c for c in ents["C"]}
    for i in range(s, e):
        m = COVERAGE_RE.match(lines[i])
        if not m:
            continue
        ref, value = m.group(1), m.group(2).strip()
        if ref in out:
            rep.warn(f"Coverage: {ref} is listed twice")
        ids = split_list(value) if value and value != "None" else []
        out[ref] = ids
        if not ids:
            rep.error(f"Coverage: {ref} has no component; list it under 'Not covered:' instead")
            continue
        for x in ids:
            if not DESIGN_ID_RE.match(x):
                rep.error(f"Coverage: {ref} has '{x}'; use C, I, or D IDs")
            elif x not in known:
                rep.error(f"Coverage: {ref} names {x}, which does not exist")
        if not any(x.startswith("C") for x in ids):
            rep.error(f"Coverage: {ref} names no component (C ID)")
        parent = "F" + ref[2:].split(".", 1)[0] if ref.startswith("AC") else ref
        for x in ids:
            c = comps.get(x)
            if c is None:
                continue
            covers = split_list(c.fields.get("Covers:", ""))
            if ref not in covers and parent not in covers:
                rep.warn(f"Coverage: {ref} names {x}, but {x}'s 'Covers:' lists neither {ref} nor {parent}")
    if not out:
        rep.error("'## Coverage' lists no spec IDs; add '- F1: C1, I1' and '- AC1.1: C1, I1' lines")
    return out


def cited_spec_ids(lines: list[str], secs: dict[str, tuple[int, int]], ents: dict[str, list[Entity]]) -> dict[str, str]:
    """Spec IDs the design cites, mapped to where they are cited."""
    out: dict[str, str] = {}
    for c in ents["C"]:
        for ref in refs(SPEC_TOKEN, c.fields.get("Covers:", "")):
            out.setdefault(ref, f"{c.ident} 'Covers:'")
    for i in ents["I"]:
        for ref in refs(SPEC_TOKEN, i.fields.get("Errors:", "")):
            out.setdefault(ref, f"{i.ident} 'Errors:'")
    if "Coverage" in secs:
        s, e = secs["Coverage"]
        for k in range(s, e):
            m = COVERAGE_RE.match(lines[k])
            if m:
                out.setdefault(m.group(1), "'## Coverage'")
    return out


def read_spec(path: str, rep: Report) -> tuple[str | None, list[str]] | None:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read spec: {exc}", file=sys.stderr)
        return None
    status = None
    ids: list[str] = []
    for ln in strip_outer_fence(text).splitlines():
        if ln.startswith("Spec status:"):
            status = ln.split(":", 1)[1].strip()
        m = SPEC_ITEM_RE.match(ln) or SPEC_ID_RE.match(ln)
        if m:
            ids.append(m.group(1))
    if not ids:
        rep.warn("--spec: no F, S, AC, or E IDs found in the spec; coverage not checked")
    return status, ids


def check_against_spec(lines: list[str], secs: dict[str, tuple[int, int]], ents: dict[str, list[Entity]],
                       coverage: dict[str, list[str]], spec: tuple[str | None, list[str]],
                       status: str | None, rep: Report) -> None:
    spec_status, spec_ids = spec
    if not spec_ids:
        return
    known = set(spec_ids)
    for ref, where in sorted(cited_spec_ids(lines, secs, ents).items()):
        if ref not in known:
            rep.error(f"{where} cites {ref}, which is not in the spec")
    not_covered = ""
    if "Coverage" in secs:
        s, e = secs["Coverage"]
        not_covered = label_value(lines, s, e, "Not covered:") or ""
    listed_gaps = set(refs(SPEC_TOKEN, not_covered))
    for ref in spec_ids:
        if not ref.startswith(("F", "AC")):
            continue
        if ref in coverage and coverage[ref]:
            continue
        if ref in listed_gaps:
            continue
        rep.error(f"spec {ref} is neither in '## Coverage' nor listed under 'Not covered:'")
    if spec_status != "Final":
        msg = f"the spec is '{spec_status or 'without a status'}', not Final"
        if status == "Final":
            rep.error(f"{msg}; a Final design needs a Final spec")
        else:
            rep.warn(msg)


def check_final(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        for word in (SUGGESTION, "Not decided yet", "Waiting on tech-picker"):
            if word in ln and not ln.startswith("Waiting on tech-picker:"):
                rep.error(f"line {i}: Final design still has '{word}'")
    for name, (s, e) in secs.items():
        if name in UNKNOWN_OK:
            continue
        for i in range(s, e):
            if "Unknown:" in lines[i]:
                rep.error(f"line {i + 1}: Final design has 'Unknown:' in '## {name}'; decide it or move it to 'Still to research:'")
    for name, label in FINAL_NONE:
        if name in secs:
            s, e = secs[name]
            value = label_value(lines, s, e, label)
            if value is not None and value != "None":
                rep.error(f"Final design: '{label}' must be None")


def check_decision_log(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    if "Decision log" not in secs:
        return
    s, e = secs["Decision log"]
    value = label_value(lines, s, e, "Choices:")
    if not value or value == "None":
        return
    for row in value.splitlines():
        if row.startswith("- ") and not any(t in row for t in TAGS + (SUGGESTION,)):
            rep.error(f"'## Decision log': choice has no tag: {row}")


EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF]")


def check_style(lines: list[str], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        if PLACEHOLDER_RE.search(ln):
            rep.error(f"line {i}: template placeholder left in: {ln.strip()}")
        if "\u2014" in ln or "\u2013" in ln:
            rep.warn(f"line {i}: long dash found; use a comma, a colon, or a new sentence")
        if EMOJI_RE.search(ln):
            rep.error(f"line {i}: emoji found")
        if "!" in ln and not ln.lstrip().startswith(("-->", "%%")) and "!=" not in ln:
            rep.warn(f"line {i}: exclamation mark found (fine only inside quoted words or a diagram)")


def parse_args(argv: list[str]) -> tuple[str, str | None] | None:
    args = argv[1:]
    spec = None
    if "--spec" in args:
        k = args.index("--spec")
        if k + 1 >= len(args):
            return None
        spec = args[k + 1]
        del args[k:k + 2]
    if len(args) != 1 or args[0].startswith("--"):
        return None
    return args[0], spec


def main(argv: list[str]) -> int:
    parsed = parse_args(argv)
    if parsed is None:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    src, spec_path = parsed
    try:
        raw = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 2

    raw_lines = strip_outer_fence(raw).splitlines()
    if not any(ln.startswith("# DESIGN:") for ln in raw_lines):
        print("ERROR: no '# DESIGN:' title found; nothing to check", file=sys.stderr)
        return 2

    rep = Report()
    spec = None
    if spec_path:
        spec = read_spec(spec_path, rep)
        if spec is None:
            return 2

    lines = mask_fences(raw_lines, rep)
    status = check_header(lines, rep)
    secs = split_sections(lines)
    check_sections(lines, secs, rep)
    ents = parse_entities(lines, secs, rep)
    check_ids(ents, rep)
    screens_line = next((ln for ln in lines if ln.startswith("Source screens:")), "")
    screens_none = screens_line.split(":", 1)[-1].strip().lower().startswith("none")
    check_entities(ents, screens_none, rep)
    coverage = parse_coverage(lines, secs, ents, rep)
    check_decision_log(lines, secs, rep)
    if spec is not None:
        check_against_spec(lines, secs, ents, coverage, spec, status, rep)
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
