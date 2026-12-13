# SCREENS template

Copy the structure below. Keep every heading and label as written; the checker, the next skills, and the next session rely on them. Fill in only what the spec and brief say, what the person said or accepted, and your own proposals, which carry `Suggestion (your call):` until accepted. Never fill a field with a guess.

## How the file reads

A reader opens SCREENS.md to answer three questions: what do I do next, how do the screens connect, and what is on each one. The order of the file follows those questions.

1. `Next:` sits under the status line. One step, naming the skill or person who does it.
2. The map comes first: "Start" and "Navigation", with a drawn map when there are 4 or more screens. Screen details come after.
3. Leave out what has nothing in it. No `None`, no `Not needed:`. A screen with no empty state has no `Empty state:` line. A Final file has no "Coverage" or "Open questions" section. "Decision log" appears only when something was turned down.
4. One sentence per line where you can. Keep sentences under 25 words.
5. At most 5 lines under `Shows:`, `Actions:`, or `Error states:`. More means the screen does too much: group items or split the screen.

## Fill rules

- `Screens status:` is `Draft` or `Final`. `Final` only after the readiness check in SKILL.md passed and the person accepted the file.
- `Next:` in a Draft names what unblocks Final ("answer the 2 open questions below"). In a Final file it names the next skill: system-design, or build-planner.
- Screen headings are `### SC1. <name>`. Names say what the screen is for, in the spec's words ("Order list"), not how it looks. IDs never repeat and are never reused. A removed screen goes in the Decision log with its ID and the reason.
- "Start" has one line per spec role: `- <role>: SC1 <name>`, and `then SC2 <name>` when sign-in comes first.
- "Navigation" has one line per move, `- SC1 -> SC2: <action>`, matching the actions that lead to another screen. Write `None` only for a product with one screen.
- With 4 or more screens, put the drawn map under the Navigation lines: the `mermaid` block that `check_screens.py --map` prints, pasted unchanged. Never draw it by hand. After any change to "Start", "Navigation", or a screen name, print it again; the checker fails a map that no longer matches. It is the only fenced block allowed.
- For a chat bot or voice app, each `SC` entry is one step of the conversation. `Shows:` is what the bot says; `Actions:` are the answers the person can give.
- `Who sees it:` lists spec roles exactly as "People and roles" names them. `Everyone` only when the spec has no sign-in.
- `Covers:` lists the story and edge case IDs the screen serves (`S1.1, E1.2`), or `From spec: <spec line>` for a screen only a spec line asks for, such as sign-in. Acceptance criteria IDs are not needed here.
- `Shows:` says what is on the screen in the spec's words. One line, or a list below. No colours, fonts, sizes, layout, or component names.
- `Actions:` is a list, one action per line: `- <what the person does> -> SC2`, or `-> stays here: <what changes>`. Say who may do it when only some roles can. `Actions: None` only for a screen that ends the path.
- `Empty state:` only for a screen that lists things. Cite the spec's `E` ID when it has one.
- `Error states:` only for a screen that can fail. One line per error, citing the spec's `E` ID: `- E1.1 <situation>: <what the screen shows>`. An error the spec lacks is a `Suggestion (your call):`, and once accepted also goes under `Spec changes needed:`.
- "Coverage" appears only in a Draft with a gap: `Not covered:` lists the `S` IDs no screen serves yet.
- "Open questions" appears only in a Draft, with only the labels that hold something: `Open decisions:`, `Suggestions not yet accepted:`, `Spec changes needed:` (a numbered list for brief-to-spec; the same label is used in DESIGN.md).
- When the person accepts a suggestion, replace its label with `(you accepted my suggestion)`. When they change it, record their version with `(you said)`.
- No code, code blocks (other than the map), markup, product file names, or visual design anywhere.

## Structure

The optional sections are shown so you know their labels. Leave out each one that has nothing in it. The outer fence has four backticks so the map's fence fits inside; use the same when you show the file in chat.

````
# SCREENS: <idea name, as in the spec title>

Screens status: Draft
Next: <the one next step>
Source spec: <file name or "pasted spec">, status <Final / Draft>
Source brief: <file name or "pasted brief">, status <Final / Draft>, or "not given"
Last updated: <date if known, otherwise "not recorded">

## Start

- <role>: SC1 <name>, then SC2 <name>

## Navigation

- SC1 -> SC2: <action>
- SC2 -> SC3: <action>

```mermaid
<the output of check_screens.py --map, unchanged>
```

## Screens

### SC1. <name>

Who sees it: <roles>
Covers: From spec: <the spec line it serves>
Shows: <what is on the screen, in plain words>
Actions:
- <what the person does> -> SC2
Error states:
- Suggestion (your call): <situation>: <what the screen shows>.

### SC2. <name>

Who sees it: <roles>
Covers: S1.1, E1.1
Shows:
- <one piece of information or choice>
- <another>
Actions:
- <what the person does> -> SC3
- <what the person does> -> stays here: <what changes>
Empty state: E1.1 <what the screen says when there is nothing yet>

## Coverage

Not covered: <S IDs no screen serves yet>

## Open questions

Open decisions: <what the person still has to decide>
Spec changes needed:
1. <what the spec must gain, for brief-to-spec>

## Decision log

Rejected or replaced: <what the person turned down or changed, and why>
````

## After the first draft

Show only what changed. Show the whole file again when a large part changes, when the person asks, when they pause, and before Final.
