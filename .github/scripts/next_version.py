#!/usr/bin/env python3
"""Work out the next release version from what changed since the previous tag.

Usage:
    next_version.py --previous TAG [--head REV] [--bump auto|patch|minor|major]
                    [--label NAME ...] [--plugin FILE]

The rules follow docs/releasing.md:
    a skill removed or renamed           major
    a new skill                          minor
    anything else                        patch

A skill is a folder skills/<name>/ that holds a SKILL.md. Git cannot tell
whether a pull request added a feature to an existing skill, so a merged pull
request labelled "release: major" or "release: minor" raises the bump to that
level. --bump other than auto skips all of this and uses the given level.

Prints key=value lines for $GITHUB_OUTPUT: previous, bump, version, tag, reason.

Exit codes:
    0  version worked out
    1  nothing to release, or the repository is not in the expected state
    2  usage problem

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

LEVELS = ("patch", "minor", "major")
LABELS = {"release: major": "major", "release: minor": "minor"}
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
SKILL_RE = re.compile(r"^skills/([^/]+)/SKILL\.md$")


class ReleaseError(Exception):
    """The repository is not in a state that can be released."""


def parse_version(text: str) -> tuple[int, int, int]:
    match = VERSION_RE.match(text.strip().removeprefix("v"))
    if not match:
        raise ReleaseError(f"not a MAJOR.MINOR.PATCH version: {text!r}")
    major, minor, patch = (int(part) for part in match.groups())
    return major, minor, patch


def bump_version(version: str, bump: str) -> str:
    major, minor, patch = parse_version(version)
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    if bump == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise ValueError(f"unknown bump: {bump}")


def skills_in(paths: list[str]) -> set[str]:
    return {m.group(1) for p in paths if (m := SKILL_RE.match(p))}


def decide(
    previous_skills: set[str], current_skills: set[str], labels: list[str]
) -> tuple[str, str]:
    """Return (bump, reason) for the automatic choice."""
    removed = sorted(previous_skills - current_skills)
    added = sorted(current_skills - previous_skills)
    labelled = sorted({LABELS[l] for l in labels if l in LABELS}, key=LEVELS.index)

    if removed:
        bump, reason = "major", "skill removed or renamed: " + ", ".join(removed)
    elif added:
        bump, reason = "minor", "new skill: " + ", ".join(added)
    else:
        bump, reason = "patch", "no skill added or removed"

    if labelled and LEVELS.index(labelled[-1]) > LEVELS.index(bump):
        bump = labelled[-1]
        reason = f'pull request labelled "release: {bump}"; {reason}'
    return bump, reason


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise ReleaseError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def tracked_files(rev: str) -> list[str]:
    return git("ls-tree", "-r", "--name-only", rev, "--", "skills/").splitlines()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--previous", required=True, help="previous release tag, e.g. v2.3.0")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--bump", default="auto", choices=("auto", *LEVELS))
    parser.add_argument("--label", action="append", default=[], help="label of a merged pull request")
    parser.add_argument("--plugin", default=".claude-plugin/plugin.json")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0

    try:
        previous_version = ".".join(str(n) for n in parse_version(args.previous))
        plugin_version = json.loads(Path(args.plugin).read_text(encoding="utf-8"))["version"]
        if plugin_version != previous_version:
            raise ReleaseError(
                f"{args.plugin} has version {plugin_version} but the previous tag is "
                f"{args.previous}. If a Release pull request was merged but not tagged, "
                f"push the tag v{plugin_version} at its merge commit by hand; otherwise "
                f"set the version back to {previous_version}."
            )
        if not git("rev-list", f"{args.previous}..{args.head}").strip():
            raise ReleaseError(f"nothing to release: no commits since {args.previous}")

        if args.bump == "auto":
            bump, reason = decide(
                skills_in(tracked_files(args.previous)),
                skills_in(tracked_files(args.head)),
                args.label,
            )
        else:
            bump, reason = args.bump, "chosen when the workflow was started"
        version = bump_version(previous_version, bump)
    except (ReleaseError, OSError, KeyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"previous={args.previous}")
    print(f"bump={bump}")
    print(f"version={version}")
    print(f"tag=v{version}")
    print(f"reason={reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
