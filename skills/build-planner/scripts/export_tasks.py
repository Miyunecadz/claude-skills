#!/usr/bin/env python3
"""Turn a TASKS list from the build-planner skill into a CSV import file.

Usage:
    python3 export_tasks.py <file> --format jira|asana    # <file> may be "-" for stdin

Writes CSV to stdout. Dropped tasks are left out.

  jira   one row per Epic, then one per task, with Issue Id, Parent,
         Issue Type, Summary, Description, Original Estimate (seconds), Labels.
  asana  one row per task with Name, Description, Section, Type,
         Estimate (minutes); Section is the task's Epic.

Run check_tasks.py first: this script only reads the fields it needs.

Exit codes:
    0  CSV written
    1  the list has no usable tasks, or a task is missing a field
    2  usage or input problem

Standard library only. Read-only: never modifies its input.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

TASK_RE = re.compile(r"^###\s+T(\d+)\.\s+(\S.*)$")
ESTIMATE_RE = re.compile(r"^(\d+)\s*min$")
NEEDED = ["Epic:", "Type:", "Covers:", "Depends on:", "Estimate:", "Do:", "Done check:", "Status:"]
FORMATS = ("jira", "asana")


def strip_outer_fence(text: str) -> str:
    lines = text.strip("\n").splitlines()
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```":
        return "\n".join(lines[1:-1])
    return text


def parse(text: str) -> list[dict[str, str]]:
    lines = strip_outer_fence(text).splitlines()
    tasks: list[dict[str, str]] = []
    in_tasks = False
    current: dict[str, str] | None = None
    for ln in lines:
        if ln.startswith("## "):
            in_tasks = ln[3:].strip() == "Tasks"
            current = None
            continue
        if not in_tasks:
            continue
        m = TASK_RE.match(ln)
        if m:
            current = {"id": f"T{m.group(1)}", "title": m.group(2).strip()}
            tasks.append(current)
            continue
        if current is None:
            continue
        for label in NEEDED + ["Design:"]:
            if ln.startswith(label) and label not in current:
                current[label] = ln[len(label):].strip()
    return tasks


def body(task: dict[str, str]) -> str:
    design = task.get("Design:", "None")
    return "\n".join([
        f"Covers: {task['Covers:']}",
        *([f"Design: {design}"] if design != "None" else []),
        f"Depends on: {task['Depends on:']}",
        f"Estimate: {task['Estimate:']}",
        "",
        f"Do: {task['Do:']}",
        "",
        f"Done check: {task['Done check:']}",
        "",
        "From TASKS.md, built from SPEC.md.",
    ])


def epic_label(epic: str) -> str:
    return epic.split(".", 1)[0].strip() if epic != "Setup" else "Setup"


def write_jira(tasks: list[dict[str, str]], minutes: dict[str, int], out) -> None:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["Issue Id", "Parent", "Issue Type", "Summary", "Description", "Original Estimate", "Labels"])
    epics: dict[str, int] = {}
    for t in tasks:
        if t["Epic:"] not in epics:
            epics[t["Epic:"]] = len(epics) + 1
    for name, eid in epics.items():
        w.writerow([eid, "", "Epic", name, f"Tasks for {name}, from TASKS.md.", "", epic_label(name)])
    next_id = len(epics) + 1
    for t in tasks:
        w.writerow([
            next_id,
            epics[t["Epic:"]],
            t["Type:"],
            f"{t['id']} {t['title']}",
            body(t),
            minutes[t["id"]] * 60,
            epic_label(t["Epic:"]),
        ])
        next_id += 1


def write_asana(tasks: list[dict[str, str]], minutes: dict[str, int], out) -> None:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["Name", "Description", "Section", "Type", "Estimate (minutes)"])
    for t in tasks:
        w.writerow([f"{t['id']} {t['title']}", body(t), t["Epic:"], t["Type:"], minutes[t["id"]]])


def main(argv: list[str]) -> int:
    args = argv[1:]
    fmt = None
    if "--format" in args:
        k = args.index("--format")
        if k + 1 < len(args):
            fmt = args[k + 1]
            del args[k:k + 2]
    if len(args) != 1 or fmt not in FORMATS:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    src = args[0]
    try:
        raw = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 2

    tasks = [t for t in parse(raw) if not t.get("Status:", "").startswith("Dropped")]
    if not tasks:
        print("ERROR: no tasks found under '## Tasks'; run check_tasks.py first", file=sys.stderr)
        return 1
    minutes: dict[str, int] = {}
    problems = []
    for t in tasks:
        missing = [label for label in NEEDED if not t.get(label)]
        if missing:
            problems.append(f"{t['id']}: missing {', '.join(missing)}")
            continue
        m = ESTIMATE_RE.match(t["Estimate:"])
        if not m:
            problems.append(f"{t['id']}: estimate '{t['Estimate:']}' is not whole minutes")
            continue
        minutes[t["id"]] = int(m.group(1))
    if problems:
        for p in problems:
            print(f"ERROR: {p}", file=sys.stderr)
        print("ERROR: fix the list (run check_tasks.py) and export again", file=sys.stderr)
        return 1

    if fmt == "jira":
        write_jira(tasks, minutes, sys.stdout)
    else:
        write_asana(tasks, minutes, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
