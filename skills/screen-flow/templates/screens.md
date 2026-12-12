# SCREENS template

Copy the structure below exactly. Keep every heading and label as written; the checker, the next skills, and the next session rely on them. Fill in only what the spec and brief say, what the person said or accepted, and your own proposals, which carry the `Suggestion (your call):` label until the person accepts them. Write "Not decided yet" for gaps. Never fill a field with a guess.

## Fill rules

- `Screens status:` is `Draft` or `Final`. Use `Final` only after the readiness check in SKILL.md passed and the person accepted the file.
- Screen headings are `### SC1. <name>`, `### SC2. <name>`. Names say what the screen is for in the spec's words ("Order list", "New order"), not how it looks. IDs never repeat and are never reused, even for removed screens. A removed screen is deleted from "Screens" and recorded in the Decision log with its ID and the reason.
- For a chat bot or voice app, each `SC` entry is one step of the conversation ("Ask for the pickup date"). `Shows:` is what the bot says or asks, and `Actions:` are the answers the person can give.
- "Start" has one line per spec role: `- <role>: SC1 <name>`, and, when sign-in comes first, `then SC2 <name>`. Every screen must be reachable from a screen named here.
- `Who sees it:` lists spec roles exactly as the spec's "People and roles" names them, separated by commas. Use `Everyone` only when the spec has no sign-in.
- `Covers:` lists the spec IDs the screen serves (`F1`, `S1.1`, `AC1.1`, `E1.2`) separated by commas, or `From spec: <the spec line it serves>` for a screen that only a spec line asks for, such as sign-in from "Sign-in and access".
- `Shows:` says in plain words what is on the screen: the information and the choices, in the spec's words. Either on the same line, or as a list below it. No colours, fonts, sizes, layout, or component names.
- `Actions:` is a list below the label, one action per line: `- <what the person does> -> SC2` when it leads to another screen, or `- <what the person does> -> stays here: <what changes>` or `-> <stated result>` when it does not. Say who may do it when only some roles can. Write `Actions: None` only for a screen that truly ends the path, and say so in `Shows:`.
- `Empty state:` says what the screen shows when there is nothing to show yet, citing the spec's `E` ID when the spec has one, or `Not needed: <reason>` (a form is never empty).
- `Error states:` is a list below the label, one line per error: `- E1.1 <situation>: <what the screen shows and what the person can do>`. Cite the spec's `E` ID. An error the spec does not list is a `Suggestion (your call):` and, once accepted, also goes to the spec through brief-to-spec. Write `Error states: None` when the screen cannot fail.
- `Reached from:` lists `Start` and the `SC` IDs of every screen with an action that leads here, separated by commas.
- "Navigation" has one line per move, `- SC1 -> SC2: <action>`, matching the `Actions:` lines that lead to another screen. Write `None` for a product with one screen.
- "Coverage" lists every spec `S` ID, one per line, with the screens that serve it. `Not covered:` lists the `S` IDs no screen serves yet, or `None`. It is `None` in a Final file.
- "Open questions" holds `Open decisions:`, `Suggestions not yet accepted:`, and `Spec changes needed:`, all `None` in a Final file. `Spec changes needed:` lists, as a numbered list, what the spec must gain before these screens can be Final (an accepted error state with no `E` ID, a story a screen needs), for the person to take to brief-to-spec. The same label is used in DESIGN.md.
- "Decision log" holds `Rejected or replaced:`: every screen, action, or flow the person turned down or changed, and removed screens with their IDs, so they never return by mistake.
- When the person accepts a suggestion, replace its label with `(you accepted my suggestion)`. When they change it, record their version with `(you said)`. A Final file holds no `Suggestion (your call):` labels.
- No code, code blocks, markup, file names of the product, or visual design anywhere.

## Structure

```
# SCREENS: <idea name, as in the spec title>

Screens status: Draft
Source spec: <file name or "pasted spec">, status <Final / Draft>
Source brief: <file name or "pasted brief">, status <Final / Draft>, or "not given"
Last updated: <date if known, otherwise "not recorded">

## Start

- <role>: SC1 <name>, then SC2 <name>

## Screens

### SC1. <name>

Who sees it: <roles>
Covers: From spec: <the spec line it serves>
Shows: <what is on the screen, in plain words>
Actions:
- <what the person does> -> SC2
Empty state: Not needed: <reason>
Error states:
- Suggestion (your call): <situation>: <what the screen shows>.
Reached from: Start

### SC2. <name>

Who sees it: <roles>
Covers: S1.1, AC1.1
Shows:
- <one piece of information or choice>
- <another>
Actions:
- <what the person does> -> SC3
- <what the person does> -> stays here: <what changes>
Empty state: E1.1 <what the screen says when there is nothing yet>
Error states: None
Reached from: SC1

## Navigation

- SC1 -> SC2: <action>
- SC2 -> SC3: <action>

## Coverage

- S1.1: SC2
Not covered: None

## Open questions

Open decisions: None
Suggestions not yet accepted: None
Spec changes needed: None

## Decision log

Rejected or replaced: None
```

## After the first draft

Show only what changed. Show the whole file again when a large part changes, when the person asks, when they pause, and before Final.
