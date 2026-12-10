# SPEC template

Copy the structure below exactly. Keep every heading and label as written; the checker and the next session rely on them. Fill in only what the brief says, what the person said or accepted, or a source you checked. Your own proposals appear only with the `Suggestion (your call):` label. Write "Not decided yet" for gaps. Never fill a field with a guess.

## Fill rules

- `Spec status:` is `Draft` or `Final`. Use `Final` only after the readiness check in SKILL.md passed and the person accepted the spec.
- First-version items keep the brief's numbering and words: `### F1. <item>`, `### F2. <item>`. Inside item F1, number stories `S1.1`, `S1.2`, criteria `AC1.1`, `AC1.2`, and edge cases `E1.1`, `E1.2`. IDs never repeat, and a removed ID is not reused, so references in later build tasks stay valid.
- Each story line ends with its source tag. Each acceptance criterion starts with `Given`, contains `when` and `then`, and describes something a person can see or do. Each edge case says the situation, then a colon, then the expected behaviour, and ends with its source tag (or holds `Unknown:` while its behaviour is still an open decision).
- `Constraints:` copies the brief's time, deadline, money, and people unchanged, so tech-picker and build-planner can read them from the spec alone. A limit the person changes in this conversation is tagged `(you said)`. If the brief has none, write `Not decided yet` and ask.
- Leave out `Flow:` for an item with a single action.
- `Covers brief "Done when":` repeats the brief's line for that item, so a reader can check the criteria cover it.
- In "How it will be built", every line has a decision with its tag, `Suggestion (your call):`, `Not decided yet`, or `Not needed: <reason>`. Write data in plain words: the things it keeps and what each one has. No schemas, code, or file trees.
- "Running cost per month" gives a number or range only with `(checked: source, date)` or from the person; otherwise `Unknown:`.
- Build rules have three lines (Always, Ask first, Never), each holding a short list.
- "Later, not now" and "Not doing" copy the brief's lists, with their revisit points and reasons. Write `None` for an empty list.
- "Open decisions" and "Suggestions not yet accepted" are `None` in a Final spec. "Still to research" says what to find out and which item it affects.
- "Rejected or replaced" keeps every option the person turned down or changed, so it never returns by mistake.
- When the person accepts a suggestion, replace its label with `(you accepted my suggestion)`. When they change it, record their version with `(you said)`. A Final spec holds no `Suggestion (your call):` labels.

## Structure

```
# SPEC: <idea name in the person's words>

Spec status: Draft
Source brief: <file name, or "pasted brief" / "pasted Resume Note">, status <Final / Draft>
Last updated: <date if known, otherwise "not recorded">

## Goal

<the goal from the brief, unchanged> (from brief)
Done looks like: <from the brief> (from brief)
Constraints: <time, deadline, money, and people, from the brief> (from brief)

## People and roles

- <role>: <what they need to do and see> (tag)

## First version

### F1. <first-version item, in the brief's words>

Covers brief "Done when": <the brief's line>

User stories:
- S1.1 As <role>, I want <action>, so that <reason>. (tag)

Flow:
1. <step>
2. <step>

Acceptance criteria:
- AC1.1 Given <situation>, when <action>, then <visible result>.

Edge cases:
- E1.1 <situation>: <expected behaviour>. (tag)

### F2. <next item>

...

## Rules that apply everywhere

- <rules across all items: who can see what, devices, languages, privacy, volumes from the brief> (tag)

## How it will be built

Who builds it: ...
Platform: ...
Sign-in and access: ...
Data it keeps: ...
Integrations: ...
Stack: ...
Hosting: ...
Running cost per month: ...

## Build rules

Always: ...
Ask first: ...
Never: ...

## Out of scope

Later, not now: ...
Not doing: ...

## Assumptions and main risk

Assumptions: ...
Main risk: ...

## Open questions

Open decisions: None
Suggestions not yet accepted: None
Still to research: None

## Decision log

Rejected or replaced: None
```

## After the first draft

Show only what changed and the next open item. Show the whole spec again when a large part changes, when the person asks, when they pause, and before Final.
