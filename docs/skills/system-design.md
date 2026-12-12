# system-design

A technical design step between the spec and the task list. It takes a `SPEC.md`, usually from [brief-to-spec](brief-to-spec.md), and turns it into `DESIGN.md`: the components, how they talk, what data they keep, who may do what, and the limits it must meet. It is written for a developer, or for an AI coding assistant directed by one, to review and accept or replace with their own solution.

It designs. It does not build. It writes no implementation code, SQL, configuration, commands, or file trees.

## Where it fits

| Step | Skill | Produces |
|---|---|---|
| 1 | [idea-clarifier](idea-clarifier.md) | `IDEA_BRIEF.md`: the goal, the first version, the plan |
| 1a | [idea-check](idea-check.md) (optional) | `IDEA_CHECK.md`: existing alternatives, signs of demand, and a verdict |
| 2 | [brief-to-spec](brief-to-spec.md) | `SPEC.md`: stories, acceptance criteria, edge cases, and how it will be built |
| 2a | [tech-picker](tech-picker.md) (optional) | `decisions/0001-<name>.md`: one hard build choice, compared and decided |
| 2b | [screen-flow](screen-flow.md) (optional) | `SCREENS.md`: every screen, what it shows, and where each action leads |
| 2c | system-design (optional) | `DESIGN.md`: components, interfaces, and data model, for a developer to review |
| 3 | [build-planner](build-planner.md) | `TASKS.md`: build tasks of 60 minutes or less, in order |
| 4 | [mvp-builder](mvp-builder.md) | the working first version, with each item ticked in `IDEA_BRIEF.md` |
| Any time | [roadmap](roadmap.md) | `ROADMAP.md`: where you are on this path, the one next step, and the phases after the first version |

The design is optional. build-planner works from the spec alone. A design helps when the system has several parts, more than one person builds it, or a developer wants to review the technical plan before code is written. For a Small idea or a no-code tool, the skill offers to skip and says why; you decide. Called by name, it always runs.

## What you get

A `DESIGN.md` with:

- an overview of the system's shape in a few lines, with a Mermaid diagram,
- components (`C1`, `C2`), each with one job, the spec IDs it serves, what it talks to, and what it is built with, taken from the spec or a decision record,
- interfaces (`I1`, `I2`) between components or with outside systems: the kind (HTTP endpoint, event, queue, function call, file, outside API), the contract with typed request and response shapes, and the errors, each citing the spec edge case (`E1.1`) it handles,
- a data model (`D1`, `D2`): fields with types and whether each is required, relations, the component that owns it, and how long it is kept,
- access and security: the spec's roles and what each may do, sign-in, where secrets live, and how personal data is handled,
- limits and operations: volumes, speed, backups, uptime, and logging, each with its source,
- coverage: every first-version item and acceptance criterion with the components and interfaces that serve it,
- open questions, including choices sent to tech-picker and changes the spec needs, and a decision log with the options weighed.

IDs never change and are never reused, so tasks and later conversations can point at them.

## Starting a session

```
/miyunecadz-skills:system-design SPEC.md
```

Claude also starts it on its own when you have a spec and ask things like "design the API and data model before we build", "what components does this need?", or "can a developer review the architecture first?".

## What a session looks like

1. It reads the spec, the records in `decisions/`, `SCREENS.md` if there is one, and the brief. If the spec is still a Draft, it lists what is open and asks whether to finish it first.
2. For a Small idea or a no-code build, it offers to skip, unless you called it by name.
3. It asks at most 3 questions: who reviews or builds from the design, whether there is existing code or a pattern to fit, and anything the shape depends on that the spec does not say (volumes, offline use).
4. It shows a draft by its second reply. Each significant choice (the shape of the system, contract style, how changes reach other people, IDs, deleting) comes as 2 or 3 options with what each gives and costs, and a recommendation you can accept, change, or replace with your own.
5. The design becomes Final only after a readiness check: every item and acceptance criterion is covered, every reference points at a real ID, every build choice comes from the spec or a decision record, nothing is waiting on the spec or tech-picker, and you accepted it.
6. It offers to save `DESIGN.md`, then gives you a list of changes the spec needs, to take to brief-to-spec. It never edits the spec itself.

## Your solution or its suggestion

The skill assumes you know your trade. Its suggestions are labelled `Suggestion (your call):` and give a reason tied to the spec. If you bring your own solution, it is recorded as yours with `(you said)`. The skill checks it only against the spec (an acceptance criterion, an edge case, a role rule, a build choice) and says once if something breaks. It does not argue for its own option after that.

Build choices stay where they were made. The database product, the host, the framework, and paid outside services come from the spec and `decisions/`. If the design needs one that is still open, it is listed under "Waiting on tech-picker" and you can settle it with [tech-picker](tech-picker.md).

## Labels and tags

| Tag | Meaning |
|---|---|
| (from spec) | Taken from SPEC.md |
| (from brief) | Taken from the Idea Brief |
| (record: decisions/...) | Taken from a decision record |
| (you said) | You stated it, or it is your own solution |
| (you accepted my suggestion) | You accepted Claude's proposal |
| (checked: source, date) | A fact Claude checked |
| (technical) | An error the spec has no edge case for, such as not signed in |

## The design checker

Before showing a full design, the skill runs `scripts/check_design.py`. It checks the header and status, the sections in order, every component, interface, and entity with its labels, unique IDs, that references between them point at IDs that exist, that errors cite spec edge cases or are marked technical, source tags on access and limits lines, that only Mermaid diagrams appear in fenced blocks, and, for a Final design, that nothing is left open. With `--spec`, it also checks that every spec ID the design cites exists and that every item and acceptance criterion is covered. You can run it yourself:

```bash
python3 skills/system-design/scripts/check_design.py DESIGN.md --spec SPEC.md
```

It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Limits

- It does not write code, SQL, configuration, or commands. Building is [mvp-builder](mvp-builder.md), task by task, after [build-planner](build-planner.md).
- It does not choose the database, host, framework, or paid services. That is [tech-picker](tech-picker.md).
- It does not describe screens or what users see. That is screen-flow, which writes `SCREENS.md`; the design reads it when it exists.
- It does not review the architecture of an existing codebase that has no spec.
- It cannot verify rate limits, quotas, or backup policies without a search tool; those become research items.
