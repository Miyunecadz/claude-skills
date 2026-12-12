# TASKS template

Copy the structure below exactly. Keep every heading and label as written; the checker, the export script, and the next session rely on them. Fill in only what the spec and brief say, what the person said or accepted, and your own estimates and splits, which stay a Draft until the person accepts the list. Write "Not decided yet" for gaps. Never fill a field with a guess.

## Fill rules

- `Tasks status:` is `Draft` or `Final`. Use `Final` only after the readiness check in SKILL.md passed and the person accepted the list.
- Task headings are `### T1. <title>`, `### T2. <title>`. Titles start with a verb and name a visible result ("Show today's orders on one page"), not an activity ("Work on orders"). IDs never repeat and are never reused, even for dropped tasks.
- Tasks appear in dependency order: every ID in `Depends on:` is a task listed above. After an update, list order and number order may differ; that is fine.
- `Epic:` is `Setup` or the spec item exactly as `F1. <item in the spec's words>`.
- `Type:` is `Story` or `Task` unless the person's tracker uses other types.
- `Covers:` lists spec IDs (`F1`, `S1.1`, `AC1.1`, `E1.2`) separated by commas, or `Setup: <the build decision it serves>`.
- `Depends on:` lists task IDs separated by commas, or `None`.
- `Estimate:` is a whole number of minutes, 60 or less, written `45 min`.
- `Do:` is one to three plain sentences. No code, commands, schemas, or file trees.
- `Done check:` says what to do and what you should see. Prefer the spec's acceptance criterion, copied or narrowed.
- `Status:` is `To do`, `Done`, or `Dropped: <reason>`.
- `Owner:` is optional, only when several people build it.
- `Design:` is optional, only when SCREENS.md or DESIGN.md exists: the screen and design IDs the task builds (`SC2, C1, I1, D1`), separated by commas. Coverage still counts spec IDs only, so `Covers:` stays filled.
- "Coverage" lists every AC and E ID in the spec, one per line, with the tasks that cover it. `Not covered:` is `None` in a Final list.
- "Tracker" says where the tasks also live. `Created:` maps task IDs to issue numbers or ticket keys after they exist, or `None`.

## Structure

```
# TASKS: <idea name, as in the spec title>

Tasks status: Draft
Source spec: <file name or "pasted spec">, status <Final / Draft>
Source brief: <file name, "pasted brief", or "not given">
Builder: <from the spec's "Who builds it">
Time available: <from the brief's constraints, e.g. "3 evenings a week, about 2 hours each">
Last updated: <date if known, otherwise "not recorded">

## Order at a glance

1. T1 <title> (30 min)
2. T2 <title> (45 min)

Total: <n> tasks, about <hours> hours. At <time available>, about <weeks or days>.
First task: T1
Main risk checked by: <task ID and how>

## Tasks

### T1. <verb-first title>

Epic: Setup
Type: Task
Covers: Setup: <build decision>
Depends on: None
Estimate: 30 min
Do: <one to three plain sentences>
Done check: <what to do and what you should see>
Status: To do

### T2. <verb-first title>

Epic: F1. <item>
Type: Story
Covers: S1.1, AC1.1
Depends on: T1
Estimate: 45 min
Do: <one to three plain sentences>
Done check: Given <situation>, when <action>, then <visible result>.
Status: To do

## Coverage

- AC1.1: T2
- E1.1: T3
Not covered: None

## Open questions

Open decisions: None
Suggestions not yet accepted: None

## Tracker

Destination: TASKS.md only
Created: None
```

## After the first draft

Show only what changed. Show the whole list again when a large part changes, when the person asks, when they pause, and before Final.
