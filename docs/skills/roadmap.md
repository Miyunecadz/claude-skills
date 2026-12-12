# roadmap

A map for the whole idea, in plain words. It reads the planning files in your folder, usually from [idea-clarifier](idea-clarifier.md), [brief-to-spec](brief-to-spec.md), [tech-picker](tech-picker.md), [build-planner](build-planner.md), and [mvp-builder](mvp-builder.md), and tells you where you are and what comes after the first version.

It plans. It does not build. It writes only `ROADMAP.md`, and only after you agree. It never changes your brief, spec, or tasks.

## What you get

A `ROADMAP.md` with:

- "Where you are": one line per step of the path, with its file and status, and one `Next:` line naming the single skill to run next and why,
- `P1. First version`: the first-version items from your brief, each marked built or not built yet,
- later phases (`P2`, `P3`, ...) that group the brief's "Later, not now" items, each with its items, why it comes at that point, and when to revisit it, copied from the brief,
- your "Not doing" list, copied from the brief.

The path it tracks:

```
idea-clarifier -> idea-check (optional) -> brief-to-spec + tech-picker (optional) -> screen-flow (optional) -> system-design (optional) -> build-planner -> mvp-builder
```

Optional steps you skipped show as `not used (optional)`, never as missing.

## Why later phases stay short

A later phase has a name, its items, and a revisit point. Nothing else: no spec, screens, tasks, or dates until the current phase is built. Detail written now goes stale, and it pulls later work into the first version, which is the usual reason a first version never gets finished.

## How phases match the build

mvp-builder builds the first version in rounds of at most 3 items. P1 is that first round. When it is built, the next step is a check-in with idea-clarifier: you use what you built, decide whether the next phase starts, and the brief gets its items. Then that phase becomes the current one and gets its own spec, tasks, and build.

Moving an item between the first version and a later phase is a change to the brief, so it goes through idea-clarifier. The roadmap follows the brief.

## Starting a session

```
/miyunecadz-skills:roadmap
```

Claude also starts the skill on its own when you say something like "where was I with this?", "what step am I on?", "what comes after the first version?", or "give me a roadmap for the whole idea".

## What a session looks like

1. It reads the status line of each planning file in the folder and the build marks in your brief.
2. It shows "Where you are" and the one next step. If that is all you asked, it stops there and offers to save the roadmap.
3. It drafts the phases: P1 from the first version, later phases grouped from "Later, not now", each `Why this order:` labelled as its suggestion.
4. The roadmap becomes Final only after a readiness check: the brief is Final, every Later item is in exactly one phase, every later phase has its three lines and nothing else, no suggestion is left, and you accepted it.
5. It offers to save `ROADMAP.md` next to the brief.

## Updating the roadmap

Run it again any time. It refreshes "Where you are" and the build marks. When the brief changes, it follows the brief and shows what changed. You can reorder later phases here; phase IDs never change and are never reused.

## The checker

Before showing a full roadmap, the skill runs `scripts/check_roadmap.py`. It has two modes. You can run both yourself:

```bash
python3 skills/roadmap/scripts/check_roadmap.py --where .
python3 skills/roadmap/scripts/check_roadmap.py ROADMAP.md --brief IDEA_BRIEF.md
```

`--where` reads the folder and prints the "Where you are" lines and the `Next:` line, then the brief's lists. It never changes a file. The second form checks a roadmap: the header, the status, the current phase, the eight step lines and the single `Next:` line, P1 with a build mark on every item, the three lines on every later phase, the Final rules, and, with `--brief`, that the phases hold exactly the brief's items with the same build marks. It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Limits

- It needs an Idea Brief. With none, it points you to idea-clarifier.
- It reads the standard file names (`IDEA_BRIEF.md`, `SPEC.md`, `TASKS.md`, and so on) in one folder. A second brief such as `IDEA_BRIEF-other.md` is mentioned but not read.
- It gives an order and revisit points, not dates. Build time for the current phase is in `TASKS.md`.
- It is not a product roadmap for an existing product with no Idea Brief.
