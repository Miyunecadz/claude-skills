# Contract for the planning, analysis, and design skills

The four skills it describes (idea-check, screen-flow, system-design, roadmap) are built and connected to the other five. Keep this file as the reference for the files, status lines, and IDs the skills share; a new skill on the same path should follow it, and a change to a shared label belongs here first.

It was written first so the four skills could be built in parallel and still fit the existing five. Each skill owns its own folder, test file, fixtures, and docs page.

## The path after these skills

```
idea-clarifier -> idea-check (optional) -> brief-to-spec + tech-picker (optional) -> screen-flow (optional) -> system-design (optional) -> build-planner -> mvp-builder
                       roadmap shows where you are on this path at any point
```

| Skill | Phase | Audience | Writes | Reads |
|---|---|---|---|---|
| idea-check | Analysis | Plain words | `IDEA_CHECK.md` | `IDEA_BRIEF.md` (Draft or Final) |
| screen-flow | Design | Plain words | `SCREENS.md` | `SPEC.md` (required), `IDEA_BRIEF.md` |
| system-design | Design | Technical | `DESIGN.md` | `SPEC.md` (required), `decisions/`, `SCREENS.md`, `IDEA_BRIEF.md` |
| roadmap | Planning | Plain words | `ROADMAP.md` | the status line of every file in this table and of `IDEA_BRIEF.md`, `SPEC.md`, `decisions/`, `TASKS.md` |

## Rules every new skill follows

- Follow [readable-output.md](readable-output.md) for how files and replies read: a `Next:` line at the top, empty fields left out, lists of at most 5.
- Follow `docs/authoring-skills.md`: frontmatter only `name` and `description` (1,024 characters or fewer), `SKILL.md` under 500 lines, `references/` for long material, `${CLAUDE_SKILL_DIR}` for bundled paths.
- Mirror the existing skills' structure: "Your role", "Rules for every reply", "How the conversation goes" with numbered steps, "Before you show a full <file>, check it", "Special cases". Ship `templates/<file>.md`, `references/example.md`, and a checker named after the file it checks (underscores, never hyphens, so `unittest discover` finds the test module): `scripts/check_idea_check.py`, `scripts/check_screens.py`, `scripts/check_design.py`, `scripts/check_roadmap.py`.
- Each skill is self-contained: `${CLAUDE_SKILL_DIR}` reaches only its own folder, so never point at another skill's files at run time. Copy what you need (idea-check ships its own fact-checking reference; the screens and design checkers copy the spec ID patterns and take `--spec SPEC.md`, as `check_tasks.py` does).
- Never write code that implements the product. Each skill writes only its own file, and only after the person agrees, the same way the existing skills ask before saving.
- Same labels and tags as the existing skills: `(you said)`, `(you accepted my suggestion)`, `(from brief)`, `(from spec)`, `(checked: <source>, <date>)`, `Suggestion (your call):`, `Unknown:`, `Not decided yet`, `None`. A Final file holds no `Suggestion (your call):` labels and no open decisions.
- Status line values are `Draft` or `Final`. `Final` only after the skill's readiness check passed and the person accepted the file.
- IDs never repeat and are never reused, even after removal, so later files can point at them.
- Each file's header is `# <FILE KIND>: <idea name as in the spec title, or the brief's idea>`, then the status line, then `Source ...:` lines, then `Last updated: <date, or "not recorded">`.
- Checker scripts: Python standard library only, no network, input from a file or `-`, never modify input, exit 0 / 1 / 2, print `ERROR:` and `WARN:` lines like `skills/build-planner/scripts/check_tasks.py`. The skill says what to do if the script cannot run.
- Tests in `tests/test_check_idea_check.py`, `tests/test_check_screens.py`, `tests/test_check_design.py`, `tests/test_check_roadmap.py`. Fixtures in `tests/fixtures/` with the prefix `idea_check_`, `screens_`, `design_`, or `roadmap_`, so the four skills never collide.
- "Not for" lines in the description name the neighbouring skills by these names, including the new ones.

## Status lines (roadmap reads these exact labels)

| File | Status line | Values |
|---|---|---|
| `IDEA_BRIEF.md` | `Brief status:` in its Resume Note if present; otherwise a `DRAFT` line above `IDEA BRIEF` means Draft and no mark means Final (see `skills/idea-clarifier/scripts/check_brief.py`) | `Draft`, `Final`, `Parked`, `Dropped` |
| `IDEA_CHECK.md` | `Check status:` | `Draft`, `Final` |
| `SPEC.md` | `Spec status:` | `Draft`, `Final` |
| `decisions/NNNN-<name>.md` | `Decision status:` | `Proposed`, `Decided` |
| `SCREENS.md` | `Screens status:` | `Draft`, `Final` |
| `DESIGN.md` | `Design status:` | `Draft`, `Final` |
| `TASKS.md` | `Tasks status:` | `Draft`, `Final` |
| `ROADMAP.md` | `Roadmap status:` | `Draft`, `Final` |
| build progress | `(built: YYYY-MM-DD)` at the end of a line in the brief's "First version includes" | |

## ID formats

Existing, owned by the spec and task list: `F1`, `S1.1`, `AC1.1`, `E1.1`, `T1`.

New:

| ID | Owner | Meaning |
|---|---|---|
| `A1`, `A2` | IDEA_CHECK.md | an existing alternative that was checked |
| `SC1`, `SC2` | SCREENS.md | a screen (or, for a chat bot or voice app, one step of the conversation) |
| `C1`, `C2` | DESIGN.md | a component: a part of the system with one job |
| `I1`, `I2` | DESIGN.md | an interface between components, or with an outside system |
| `D1`, `D2` | DESIGN.md | a data entity |
| `P1`, `P2` | ROADMAP.md | a phase; `P1` is always the first version |

build-planner accepts an optional `Design:` line on a task listing `SC`, `C`, `I`, or `D` IDs; `check_tasks.py` checks the format and `export_tasks.py` carries it into tracker descriptions. Coverage still counts spec IDs only.

## Per-skill content

### idea-check -> IDEA_CHECK.md

Answers "should this be built, and is the main assumption true?" before the spec. Plain words. Checks facts online, the way `skills/tech-picker/references/checking-facts.md` describes, and never invents competitors, prices, or demand.

Header: `Check status:`, `Source brief:`, `Last updated:`.
Sections: `## What we checked` (the riskiest assumption from the brief and the question it raises), `## Existing alternatives` (`### A1. <name>` with `What it does:`, `Cost:` (checked or Unknown), `Fits the goal:`, `Missing for you:`), `## Signs of demand` (evidence with sources, or what the person knows, tagged), `## Verdict` (`Recommendation:` one of `Build it`, `Use an existing tool`, `Adapt an existing tool`, `Rethink first`, as `Suggestion (your call):` until accepted), `## For IDEA_BRIEF.md` (ready-to-paste lines for "Verified facts / sources", "Assumptions you agreed to", "Main risk", or "Rejected or replaced"). idea-check never edits the brief itself; it offers those lines and points to idea-clarifier if the verdict changes the goal or first version.

### screen-flow -> SCREENS.md

What the person sees and does, screen by screen, in plain words a beginner can follow. Text only: no visual design, colours, fonts, component libraries, or code.

Header: `Screens status:`, `Next:`, `Source spec:`, `Source brief:`, `Last updated:`.
Sections: `## Start` (where each role lands first), `## Navigation` (one line per move: `SC1 -> SC2: <action>`, then, with 4 or more screens, the `mermaid` map printed by `check_screens.py --map`), `## Screens` (`### SC1. <name>` with `Who sees it:` (spec roles), `Covers:` (story and edge case IDs), `Shows:`, `Actions:` (each action leads to `SCn` or a stated result), and, only when they hold something, `Empty state:` and `Error states:` (citing spec `E` IDs)). Optional, left out when empty: `## Coverage` (`Not covered:`, Draft only), `## Open questions` (Draft only), `## Decision log`. Files from v2.3 (Navigation after Screens, `Reached from:`, `None` lines) still pass the checker, with warnings. screen-flow is the pilot for [readable-output.md](readable-output.md).
If the product has no screens (a scheduled script, an API only), say so and stop. A chat bot or voice app uses one `SC` entry per conversation step.

### system-design -> DESIGN.md

The technical design a developer can review, accept, or replace with their own. Technical vocabulary is expected: components, endpoints, request and response shapes, schemas, Mermaid diagrams. It still writes no implementation code, configuration, or commands.

When the brief's size is Small or the spec's "Who builds it" is a no-code tool, offer to skip it and say why (build-planner works from the spec alone); the person decides. When invoked explicitly, always run. Build choices come from the spec's "How it will be built" and `decisions/`; a new hard choice (a database, a host) goes to tech-picker, not decided here. Every design choice is offered as options with a labelled recommendation, and a solution the developer brings is recorded as `(you said)`.

Header: `Design status:`, `Source spec:`, `Source screens: <file or "none">`, `Builder:`, `Last updated:`.
Sections: `## Overview` (shape of the system in a few lines, optional Mermaid diagram), `## Components` (`### C1. <name>` with `Job:`, `Covers:` (spec IDs), `Talks to:`, `Built with:` (from spec or decision record)), `## Interfaces` (`### I1. <name>` with `Between:`, `Kind:` (HTTP endpoint, event, queue, function call, file, outside API), `Contract:` (inputs, outputs, shapes), `Errors:` (citing spec `E` IDs)), `## Data model` (`### D1. <entity>` with `Fields:` (name, type, required), `Relations:`, `Owned by:` (a `C` ID), `Kept for:`), `## Access and security` (roles from the spec and what each may do, sign-in, secrets, personal data), `## Limits and operations` (volumes, speed, backups, uptime, logging, each from the brief or spec or labelled), `## Coverage` (every spec `F` and `AC` ID with the `C` and `I` IDs that serve it; `Not covered:` is `None` in a Final file), `## Open questions`, `## Decision log`.

### roadmap -> ROADMAP.md

Two jobs, both in plain words: the phases of the whole idea, and where the person is on the path so they never lose track.

Header: `Roadmap status:`, `Source brief:`, `Current phase: P1`, `Last updated:`.
Sections: `## Where you are` (one line per step of the path: the file, its status read from its status line or "not started", then a single `Next:` line naming the one skill to run next and why), `## Phases` (`### P1. First version` lists the brief's first-version items with build marks; `### P2. <name>` and later group the brief's "Later, not now" items, each phase with `Items:`, `Why this order:`, and `Revisit when:` copied from the brief), `## Not doing` (copied from the brief).
The brief stays the source of truth. Later phases get a name, items, and a revisit point only: no spec, screens, design, or tasks until the current phase is built, so the roadmap never pulls work into the first version. Moving an item between the first version and a later phase goes back to idea-clarifier. The checker may also take a folder and print the "Where you are" table from the files it finds.

## Settled after the build

The four skills were written in parallel and then reconciled. These rules now hold for all of them.

- **Handing changes back upstream.** A skill never edits a file another skill owns. SCREENS.md and DESIGN.md list what the spec must gain under `Spec changes needed:` (a numbered list, `None` in a Final file), for the person to take to brief-to-spec. IDEA_CHECK.md ends with `Goal or first version changes: No` or `Yes: <what>; take this to idea-clarifier`, because its target is the brief, not the spec. DESIGN.md also has `Waiting on tech-picker:` for build choices the spec leaves open.
- **Open questions.** SCREENS.md: `Open decisions:`, `Suggestions not yet accepted:`, `Spec changes needed:`. DESIGN.md: those three plus `Waiting on tech-picker:` and `Still to research:`. IDEA_CHECK.md has no such section: a Final check holds no `Suggestion (your call):` and no `Not decided yet` anywhere. ROADMAP.md keeps open choices inside `Why this order:` until accepted.
- **Coverage in a Draft.** A spec ID not served yet goes under `Not covered:`; the checker then warns instead of failing. A Final file needs `Not covered: None`.
- **Lines with no spec ID.** A screen that serves a spec line rather than an ID (sign-in from "Sign-in and access") uses `Covers: From spec: <line>`. An interface error the spec has no edge case for is marked `(technical)`. `Built with:` may cite `(record: decisions/<file>)`.
- **Code blocks.** No fenced blocks in any of the four files, except `mermaid` blocks in DESIGN.md and the one generated `mermaid` map in SCREENS.md.
- **Second idea in one folder.** Each skill offers `<FILE>-<short-name>.md` for a different idea, as the existing skills do. roadmap reads the standard names only and warns when it sees another brief, because one roadmap serves one idea.
- **Optional steps.** idea-check, tech-picker, screen-flow, and system-design are optional. roadmap shows a missing optional file as `not started (optional)` or `not used (optional)` and never names one as the next step just because its file is absent.
- **Where you are.** roadmap prints eight lines, `- <n>. <step> (<skill>): <file>, <status>`, then one `Next:` line. Its order of rules for `Next:` is in `skills/roadmap/SKILL.md` under "The Next rule".
- **Phases and build rounds.** P1 is the brief's first version, which mvp-builder builds in rounds of at most 3 items. A later phase becomes current only when idea-clarifier's check-in brings its items into the brief's first version.

## Shared files

These files are shared by every skill on the path: `README.md`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, this file, and the "Where it fits" table in each `docs/skills/*.md` page. A new skill changes them in one pass after its own files are done, so parallel work never collides on them.
