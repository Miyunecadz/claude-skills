#!/usr/bin/env python3
"""Write plain-language release notes with the Groq API.

Usage:
    release_notes.py --changes FILE --tag TAG [--previous TAG] [--repo OWNER/NAME]
                     [--marketplace NAME]

Environment:
    GROQ_API_KEY   required; the workflow reads it from the repository secret
    GROQ_MODEL     optional; defaults to openai/gpt-oss-120b

Prints Markdown to stdout.

Exit codes:
    0  notes written
    1  configuration or API failure (the workflow then falls back to
       GitHub's generated notes, so a release is never blocked)
    2  usage problem

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b"
# Keep the request well under small per-minute token limits.
MAX_INPUT_CHARS = 12_000
TIMEOUT_SECONDS = 90

SYSTEM_PROMPT = """You write release notes for a public collection of Claude Code skills.
Readers are people who use the skills, many of them not programmers. They want
to know what changed for them and whether they need to do anything.

Rules:
- Use only the facts in the change list. Never invent features, fixes, numbers, or reasons.
- Describe each change by what it means for the user, in plain words. Name the skill it affects.
- Leave out changes that do not affect users (CI, tests, repository housekeeping), unless
  nothing else changed; then say in one sentence that this release has maintenance changes only.
- Use these Markdown sections, in this order, and only the ones that have content:
  "## New", "## Improved", "## Fixed", "## Before you update".
  "Before you update" is only for changes that need the user to act or that change behaviour
  they rely on.
- One short bullet per change. Mix short and longer sentences.
- No title, no greeting, no closing line, no summary that repeats the bullets.
- No hype, no exclamation marks, no emoji, no em dashes or en dashes.
- Avoid these words: pivotal, crucial, robust, seamless, leverage, delve, showcase,
  vibrant, testament, exciting, powerful, game-changer.
- Keep it under 250 words.
Output only the Markdown."""


def truncate(text: str, limit: int = MAX_INPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + "\n\n[Change list cut here because it was long.]"


def build_messages(tag: str, changes: str) -> list[dict]:
    user = (
        f"Release: {tag}\n\n"
        "Change list (squash-merged pull requests: title, then description; then changed files):\n\n"
        f"{truncate(changes)}"
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def call_groq(messages: list[dict], model: str, api_key: str) -> str:
    body = json.dumps(
        {
            "model": model,
            "messages": messages,
            "temperature": 0.3,
            "max_completion_tokens": 4096,
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            # Python's default User-Agent is sometimes refused by the API's proxy.
            "User-Agent": "claude-skills-release-notes/1.0",
        },
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        payload = json.load(response)
    return payload["choices"][0]["message"]["content"] or ""


def clean(text: str) -> str:
    """Remove model artefacts and enforce the no-dash rule."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    text = text.strip()
    fenced = re.fullmatch(r"```(?:markdown|md)?\s*\n(.*)\n```", text, flags=re.S)
    if fenced:
        text = fenced.group(1).strip()
    text = re.sub(r"\s*[—–]\s*", ", ", text)
    return text


def footer(tag: str, previous: str, repo: str, marketplace: str) -> str:
    lines = ["", "---", ""]
    lines.append(
        f"To update: run `/plugin marketplace update {marketplace}` in Claude Code."
    )
    if repo and previous:
        lines.append(
            f"Full list of changes: https://github.com/{repo}/compare/{previous}...{tag}"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--changes", required=True, help="file with the change list")
    parser.add_argument("--tag", required=True)
    parser.add_argument("--previous", default="")
    parser.add_argument("--repo", default="")
    parser.add_argument("--marketplace", default="miyunecadz-skills")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0

    try:
        changes = Path(args.changes).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"error: cannot read change list: {exc}", file=sys.stderr)
        return 2

    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        print("error: GROQ_API_KEY is not set", file=sys.stderr)
        return 1
    model = os.environ.get("GROQ_MODEL", "").strip() or DEFAULT_MODEL

    try:
        notes = clean(call_groq(build_messages(args.tag, changes), model, api_key))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        print(f"error: Groq API returned HTTP {exc.code}: {detail}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"error: could not reach Groq API: {exc}", file=sys.stderr)
        return 1
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        print(f"error: unexpected Groq API response: {exc}", file=sys.stderr)
        return 1

    if not notes:
        print("error: Groq API returned empty notes", file=sys.stderr)
        return 1

    sys.stdout.write(notes + "\n" + footer(args.tag, args.previous, args.repo, args.marketplace))
    print(f"release notes written with {model}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
