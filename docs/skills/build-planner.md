# build-planner

A task planner for the step after the spec. It takes `SPEC.md`, usually from [brief-to-spec](brief-to-spec.md), and the Idea Brief behind it, usually from [idea-clarifier](idea-clarifier.md), and turns them into build tasks you can pick up one at a time.

It plans. It does not build. It writes no code, commands, or configuration, and it doesn't start the first task.

## What you get

A `TASKS.md` with:

- tasks of 60 minutes or less, each with a verb-first title, what to make in plain words, and a done check you can carry out by using the result,
- every task tied to the spec: the user stories, acceptance criteria, and edge cases it covers (`S1.1`, `AC1.1`, `E1.2`), or the build decision it sets up,
- tasks in dependency order, with `Depends on` for each,
- an Epic for each task (one per first-version item, plus `Setup`) and a type (Story or Task),
- the order at a glance, the total time, and what that means against the time the brief says you have,
- a coverage list showing which task checks each acceptance criterion and edge case,
- when `SCREENS.md` (from [screen-flow](screen-flow.md)) or `DESIGN.md` (from [system-design](system-design.md)) exists, a `Design:` line on each task naming the screens, components, interfaces, and data it builds (`SC2, C1, I1, D1`). Tracker exports carry it into each issue's description.

On request it also puts the tasks in your tracker:

| Tracker | How |
|---|---|
| GitHub issues | with the `gh` command-line tool: one parent issue and label per Epic, one issue per task |
| Jira | with a connected Jira tool, or a CSV file for Jira's importer: Epics, issue types, estimates, and each task under its Epic |
| Asana | with a connected Asana tool, or a CSV file for Asana's importer: one section per Epic |

It always shows what it will create and asks first. It never asks for passwords or tokens.

## Why 60 minutes

A task that fits in one sitting gets started and finished. Bigger tasks stall and hide unknowns. When a task can't be sized, the skill splits it, or makes the unknown its own short "Find out ..." task.

## Starting a session

```
/miyunecadz-skills:build-planner SPEC.md
```

Claude also starts the skill on its own when you say something like "the spec is done, what do I build first?", "break this spec into tickets", or "put this into Jira with epics".

## What a session looks like

1. It reads the spec and the brief. If the spec is still a Draft, it lists what is open and asks whether to finish it first or decide it here.
2. It restates the goal, the first-version items, who builds it, and the time available, and asks at most 3 questions (usually where the tasks should go).
3. It shows a draft task list by its second reply.
4. The list becomes Final only after a readiness check: every task is 60 minutes or less with a done check, dependencies point upward, every acceptance criterion and edge case is covered, nothing is out of scope, and you accepted it.
5. It offers to save `TASKS.md`, then, if you asked, creates the issues or tickets or makes an import file.

Spec decisions stay yours. If the tasks add up to more time than the brief allows, it says so with the numbers and lets you choose: fewer items now, more time, or a simpler build.

## Updating the list

Paste or point at an existing `TASKS.md`. Done tasks keep their IDs. If the spec changed, new tasks are added and tasks for removed items are marked `Dropped` with the reason. If a task turned out bigger than an hour, what is left is split into new tasks. Task IDs never change and are never reused, so tracker links stay valid.

## The checker and the export

Before showing a full list, the skill runs `scripts/check_tasks.py`. It checks the sections, every task's fields, estimates of 60 minutes or less, dependencies (known, not circular, listed above), unique IDs, no code blocks, the Final rules, and, given the spec, that every acceptance criterion and edge case is covered. You can run it yourself:

```bash
python3 skills/build-planner/scripts/check_tasks.py TASKS.md --spec SPEC.md
```

`scripts/export_tasks.py` writes the CSV import files:

```bash
python3 skills/build-planner/scripts/export_tasks.py TASKS.md --format jira > tasks-jira.csv
python3 skills/build-planner/scripts/export_tasks.py TASKS.md --format asana > tasks-asana.csv
```

The Jira file gives estimates in seconds, which is what Jira's importer reads; map `Issue Id` and `Parent` in the importer so tasks land under their Epics. Both scripts need Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Limits

- It needs a spec. With only a brief it points you to brief-to-spec; with only an idea, to idea-clarifier.
- Estimates are its own judgement for the builder the spec names. You accept them with the list, and the update flow splits any task that ran long.
- Tracker importers change. If a field doesn't map, it says so and you still have `TASKS.md`.
- It doesn't plan work in an existing codebase without a spec; use a general planning tool for that.
