#!/usr/bin/env python3
"""Lint a TASKS list produced by the build-planner skill.

Checks only the mechanical rules. Meaning (is each done check really
checkable? is each estimate honest?) still needs the manual checklist in
SKILL.md.

Usage:
    python3 check_tasks.py <file> [--spec SPEC.md]    # <file> may be "-" for stdin

With --spec, it also checks that every spec ID a task covers exists in the
spec, and that every first-version item, acceptance criterion, and edge case
in the spec is covered by at least one task.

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
MAX_MINUTES = 60

HEADER_LABELS = ["Tasks status:", "Source spec:", "Source brief:", "Builder:", "Time available:", "Last updated:"]

SECTIONS = ["Order at a glance", "Tasks", "Coverage", "Open questions", "Tracker"]

SECTION_LABELS = {
    "Order at a glance": ["Total:", "First task:", "Main risk checked by:"],
    "Coverage": ["Not covered:"],
    "Open questions": ["Open decisions:", "Suggestions not yet accepted:"],
    "Tracker": ["Destination:", "Created:"],
}

TASK_LABELS = ["Epic:", "Type:", "Covers:", "Depends on:", "Estimate:", "Do:", "Done check:", "Status:"]
KNOWN_TYPES = {"Story", "Task"}

TASK_RE = re.compile(r"^###\s+T(\d+)\.\s+(\S.*)$")
TASK_ID_RE = re.compile(r"^T(\d+)$")
SPEC_REF_RE = re.compile(r"^(F\d+|S\d+\.\d+|AC\d+\.\d+|E\d+\.\d+)$")
DESIGN_REF_RE = re.compile(r"^(SC|C|I|D)\d+$")
EPIC_RE = re.compile(r"^(Setup|F\d+\.\s+\S.*)$")
ESTIMATE_RE = re.compile(r"^(\d+)\s*min$")
STATUS_RE = re.compile(r"^(To do|Done|Dropped:\s*\S.*)$")
COVERAGE_RE = re.compile(r"^-\s+((?:AC|E)\d+\.\d+):\s*(.*)$")
PLACEHOLDER_RE = re.compile(r"<[a-z][a-z ,\-/'\"]*>")

SPEC_ITEM_RE = re.compile(r"^###\s+(F\d+)\.\s+\S")
SPEC_ID_RE = re.compile(r"^-\s+((?:S|AC|E)\d+\.\d+)\s")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


class Task:
    def __init__(self, num: int, title: str, line: int) -> None:
        self.num = num
        self.ident = f"T{num}"
        self.title = title
        self.line = line
        self.fields: dict[str, str] = {}

    @property
    def dropped(self) -> bool:
        return self.fields.get("Status:", "").startswith("Dropped")


def strip_outer_fence(text: str) -> str:
    """Remove one fence wrapping the whole list, as when it is shown in chat."""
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
        elif label == "Tasks status:":
            if value not in STATUSES:
                rep.error(f"'Tasks status:' must be Draft or Final, got '{value}'")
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
        rep.error("sections are out of order; follow templates/tasks.md")
    for name, labels in SECTION_LABELS.items():
        if name not in secs:
            continue
        s, e = secs[name]
        for label in labels:
            value = label_value(lines, s, e, label)
            if value is None:
                rep.error(f"'## {name}': missing '{label}'")
            elif value in ("", "..."):
                rep.error(f"'## {name}': '{label}' is empty; write a value or 'None'")


def parse_tasks(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> list[Task]:
    if "Tasks" not in secs:
        return []
    s, e = secs["Tasks"]
    heads = [i for i in range(s, e) if lines[i].startswith("### ")]
    tasks: list[Task] = []
    for k, i in enumerate(heads):
        m = TASK_RE.match(lines[i])
        if not m:
            rep.error(f"line {i + 1}: task heading must be '### T<number>. <title>'")
            continue
        task = Task(int(m.group(1)), m.group(2).strip(), i + 1)
        end = heads[k + 1] if k + 1 < len(heads) else e
        for ln in lines[i + 1:end]:
            for label in TASK_LABELS + ["Owner:", "Design:"]:
                if ln.startswith(label) and label not in task.fields:
                    task.fields[label] = ln[len(label):].strip()
        tasks.append(task)
    if not tasks:
        rep.error("'## Tasks' has no tasks; use '### T1. <title>'")
    return tasks


def check_tasks(tasks: list[Task], rep: Report) -> None:
    seen: dict[str, int] = {}
    for pos, t in enumerate(tasks):
        if t.ident in seen:
            rep.error(f"duplicate task ID {t.ident}")
        seen.setdefault(t.ident, pos)

        for label in TASK_LABELS:
            value = t.fields.get(label)
            if value is None:
                rep.error(f"{t.ident}: missing '{label}'")
            elif value in ("", "..."):
                rep.error(f"{t.ident}: '{label}' is empty")

        epic = t.fields.get("Epic:")
        if epic and not EPIC_RE.match(epic):
            rep.error(f"{t.ident}: 'Epic:' must be 'Setup' or 'F<n>. <item>', got '{epic}'")

        ttype = t.fields.get("Type:")
        if ttype and ttype not in KNOWN_TYPES:
            rep.warn(f"{t.ident}: type '{ttype}' is not Story or Task; fine only if the person's tracker uses it")

        covers = t.fields.get("Covers:")
        if covers and not covers.startswith("Setup:"):
            for ref in split_list(covers):
                if not SPEC_REF_RE.match(ref):
                    rep.error(f"{t.ident}: 'Covers:' has '{ref}'; use spec IDs (F1, S1.1, AC1.1, E1.1) or 'Setup: <decision>'")

        design = t.fields.get("Design:")
        if design is not None and design != "None":
            for ref in split_list(design):
                if not DESIGN_REF_RE.match(ref):
                    rep.error(f"{t.ident}: 'Design:' has '{ref}'; use SCREENS.md and DESIGN.md IDs (SC1, C1, I1, D1) or 'None'")

        est = t.fields.get("Estimate:")
        if est:
            m = ESTIMATE_RE.match(est)
            if not m:
                rep.error(f"{t.ident}: 'Estimate:' must be whole minutes like '45 min', got '{est}'")
            else:
                minutes = int(m.group(1))
                if minutes > MAX_MINUTES:
                    rep.error(f"{t.ident}: estimate {minutes} min is over {MAX_MINUTES}; split the task")
                elif minutes <= 0:
                    rep.error(f"{t.ident}: estimate must be more than 0 min")

        status = t.fields.get("Status:")
        if status and not STATUS_RE.match(status):
            rep.error(f"{t.ident}: 'Status:' must be 'To do', 'Done', or 'Dropped: <reason>', got '{status}'")

    # Dependencies: known, not self, listed above.
    for pos, t in enumerate(tasks):
        deps = t.fields.get("Depends on:")
        if not deps or deps == "None":
            continue
        for dep in split_list(deps):
            if not TASK_ID_RE.match(dep):
                rep.error(f"{t.ident}: 'Depends on:' has '{dep}'; use task IDs like T1, or 'None'")
                continue
            if dep == t.ident:
                rep.error(f"{t.ident}: depends on itself")
            elif dep not in seen:
                rep.error(f"{t.ident}: depends on {dep}, which does not exist")
            elif seen[dep] > pos:
                rep.error(f"{t.ident}: depends on {dep}, which is listed below it; move {t.ident} after {dep}")
            elif tasks[seen[dep]].dropped and not t.dropped:
                rep.warn(f"{t.ident}: depends on {dep}, which is dropped")

    nums = [t.num for t in tasks]
    if sorted(nums) != list(range(1, len(nums) + 1)) and len(set(nums)) == len(nums):
        rep.warn(f"task numbers {sorted(nums)} have gaps; fine only if tasks were removed after an update")


def covered_ids(tasks: list[Task]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for t in tasks:
        if t.dropped:
            continue
        covers = t.fields.get("Covers:", "")
        if covers.startswith("Setup:"):
            continue
        for ref in split_list(covers):
            out.setdefault(ref, []).append(t.ident)
    return out


def check_coverage_section(lines: list[str], secs: dict[str, tuple[int, int]], tasks: list[Task], status: str | None, rep: Report) -> None:
    if "Coverage" not in secs:
        return
    s, e = secs["Coverage"]
    ids = {t.ident for t in tasks}
    actual = covered_ids(tasks)
    listed: set[str] = set()
    for i in range(s, e):
        m = COVERAGE_RE.match(lines[i])
        if not m:
            continue
        ref, value = m.group(1), m.group(2).strip()
        listed.add(ref)
        if not value or value == "None":
            rep.error(f"Coverage: {ref} has no task")
            continue
        for tid in split_list(value):
            if tid not in ids:
                rep.error(f"Coverage: {ref} names {tid}, which does not exist")
            elif tid not in actual.get(ref, []):
                rep.warn(f"Coverage: {ref} names {tid}, but {tid}'s 'Covers:' does not list {ref}")
    for ref in actual:
        if ref.startswith(("AC", "E")) and ref not in listed:
            msg = f"Coverage: {ref} is covered by {', '.join(actual[ref])} but missing from '## Coverage'"
            # A Final list needs a complete coverage index (readiness check); a Draft may still be filling it in.
            if status == "Final":
                rep.error(msg)
            else:
                rep.warn(msg)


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


def check_against_spec(tasks: list[Task], spec_status: str | None, spec_ids: list[str], status: str | None, rep: Report) -> None:
    if not spec_ids:
        return
    known = set(spec_ids)
    for t in tasks:
        covers = t.fields.get("Covers:", "")
        if covers.startswith("Setup:"):
            continue
        for ref in split_list(covers):
            if SPEC_REF_RE.match(ref) and ref not in known:
                rep.error(f"{t.ident}: covers {ref}, which is not in the spec")
    actual = covered_ids(tasks)
    items_with_tasks = {t.fields.get("Epic:", "").split(".", 1)[0] for t in tasks if not t.dropped}
    for ref in spec_ids:
        if ref.startswith("F"):
            if ref not in items_with_tasks and ref not in actual:
                rep.error(f"spec item {ref} has no task")
        elif ref.startswith(("AC", "E")) and ref not in actual:
            rep.error(f"spec {ref} is not covered by any task")
    if spec_status != "Final":
        msg = f"the spec is '{spec_status or 'without a status'}', not Final"
        if status == "Final":
            rep.error(f"{msg}; a Final task list needs a Final spec")
        else:
            rep.warn(msg)


def check_final(lines: list[str], secs: dict[str, tuple[int, int]], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        for word in (SUGGESTION, "Not decided yet", "Unknown:"):
            if word in ln:
                rep.error(f"line {i}: Final task list still has '{word}'")
    for name, label in (("Open questions", "Open decisions:"), ("Open questions", "Suggestions not yet accepted:"), ("Coverage", "Not covered:")):
        if name in secs:
            s, e = secs[name]
            value = label_value(lines, s, e, label)
            if value is not None and value != "None":
                rep.error(f"Final task list: '{label}' must be None")


def check_style(lines: list[str], rep: Report) -> None:
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```"):
            rep.error(f"line {i}: code block found; a task list holds no code, commands, or configuration")
        if PLACEHOLDER_RE.search(ln):
            rep.error(f"line {i}: template placeholder left in: {ln.strip()}")


def parse_args(argv: list[str]) -> tuple[str, str | None] | None:
    args = argv[1:]
    spec = None
    if "--spec" in args:
        k = args.index("--spec")
        if k + 1 >= len(args):
            return None
        spec = args[k + 1]
        del args[k:k + 2]
    if len(args) != 1:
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

    lines = strip_outer_fence(raw).splitlines()
    if not any(ln.startswith("# TASKS:") for ln in lines):
        print("ERROR: no '# TASKS:' title found; nothing to check", file=sys.stderr)
        return 2

    rep = Report()
    spec = None
    if spec_path:
        spec = read_spec(spec_path, rep)
        if spec is None:
            return 2

    status = check_header(lines, rep)
    secs = split_sections(lines)
    check_sections(lines, secs, rep)
    tasks = parse_tasks(lines, secs, rep)
    check_tasks(tasks, rep)
    check_coverage_section(lines, secs, tasks, status, rep)
    if spec is not None:
        check_against_spec(tasks, spec[0], spec[1], status, rep)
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
