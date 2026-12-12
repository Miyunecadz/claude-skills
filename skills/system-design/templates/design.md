# DESIGN template

Copy the structure below exactly. Keep every heading and label as written; the checker, build-planner, and the next session rely on them. Fill in only what the spec, the decision records, SCREENS.md, and the brief say, what the person said or accepted, and your own design proposals, which carry `Suggestion (your call):` until the person accepts them. Write "Not decided yet" for gaps. Never fill a field with a guess.

## Fill rules

- `Design status:` is `Draft` or `Final`. Use `Final` only after the readiness check in SKILL.md passed and the person accepted the design.
- The title uses the spec's title: `# DESIGN: <idea name>`.
- `Source spec:` names the spec file and its status. `Source screens:` names SCREENS.md and its status, or `none`. `Builder:` copies the spec's "Who builds it".
- IDs: components `### C1. <name>`, interfaces `### I1. <name>`, data entities `### D1. <name>`. Number each kind from 1. IDs never repeat and are never reused, even after removal, so tasks and later files can point at them.
- Components: one job each. `Covers:` lists spec IDs (`F1`, `S1.1`, `AC1.1`, `E1.1`) separated by commas. `Talks to:` names the C and I IDs it uses, outside systems by name, or `None`. `Built with:` comes from the spec's "How it will be built" or a decision record, tagged `(from spec)` or `(record: decisions/<file>)`; a library or pattern the developer brings is `(you said)`. `Screens:` is optional: the SC IDs this component shows, only when SCREENS.md exists.
- Interfaces: `Between:` names at least one C ID, and may name an outside system (`C2 and outside: payment provider`). `Kind:` is one of HTTP endpoint, event, queue, function call, file, or outside API. `Contract:` lists inputs and outputs as bullets, with every field typed (string, integer, date, timestamp, UUID, boolean, a fixed set like `"open" or "done"`, `list of { ... }`, or a D ID). Write path parameters as `{id}`. `Errors:` lists one condition per bullet with its response; each cites the spec `E` ID it handles, or is marked `(technical)` when the spec has no edge case for it (not signed in, malformed input, a dependency down). Write `None` only when the interface cannot fail in a way the caller sees.
- Data model: `Fields:` lists one field per bullet as `- name: type, required` or `- name: type, optional`. `Relations:` names D IDs, or `None`. `Owned by:` names exactly one C ID: the component that writes this entity. `Kept for:` comes from the spec's "Data it keeps" or from the person, with its tag.
- "Access and security" and "Limits and operations": every line, and every role bullet, carries a source tag, `Unknown:`, or `Not needed: <reason>`. Roles are the spec's roles; don't add new ones.
- Coverage: one line per spec `F` and `AC` ID, as `- F1: C1, C2, I1` and `- AC1.1: C1, I2`, naming at least one C ID. Anything not served yet goes under `Not covered:`, which is `None` in a Final design.
- Open questions: `Waiting on tech-picker:` names hard build choices sent to tech-picker. `Spec changes needed:` lists what the spec must change before the design can be Final (a missing edge case, a role, a number), for the person to take to brief-to-spec. All but `Still to research:` are `None` in a Final design.
- Decision log: every design choice the person made, one bullet each, with its tag and the options weighed. "Rejected or replaced" keeps every option turned down, so it does not come back by mistake.
- Mermaid diagrams are allowed in fenced `mermaid` blocks, usually one in "Overview" and optionally one in "Data model". No other fenced blocks: no code, SQL, configuration, commands, or file trees.
- When the person accepts a suggestion, replace its label with `(you accepted my suggestion)`. When they bring their own solution, record it with `(you said)`. A Final design holds no `Suggestion (your call):` labels.

## Structure

````
# DESIGN: <idea name, as in the spec title>

Design status: Draft
Source spec: <file name or "pasted spec">, status <Final / Draft>
Source screens: <file name and status, or "none">
Builder: <from the spec's "Who builds it">
Last updated: <date if known, otherwise "not recorded">

## Overview

<the shape of the system in two to five lines: the parts, how they talk, where data lives>

```mermaid
flowchart LR
  C1[C1 Name] -- I1 --> C2[C2 Name]
```

## Components

### C1. <component name>

Job: <its one job, in one sentence>
Covers: <spec IDs, separated by commas>
Talks to: <C and I IDs, outside systems by name, or None>
Built with: <from the spec or a decision record, with its tag>

## Interfaces

### I1. <interface name>

Between: <C ID and C ID or outside system>
Kind: <HTTP endpoint, event, queue, function call, file, or outside API>
Contract:
- Request: <method and path, or the input>, body { <field>: <type> }
- Response: <status and shape with types>
Errors:
- <spec E ID or "(technical)">: <condition> -> <response>

## Data model

### D1. <entity name>

Fields:
- <field>: <type>, <required or optional>
Relations: <D IDs and how they relate, or None>
Owned by: <C ID>
Kept for: <how long, with its tag>

## Access and security

Roles:
- <spec role>: <what it may do> (tag)
Sign-in: ...
Secrets: ...
Personal data: ...

## Limits and operations

Volumes: ...
Speed: ...
Backups: ...
Uptime: ...
Logging: ...

## Coverage

- F1: <C and I IDs>
- AC1.1: <C and I IDs>
Not covered: None

## Open questions

Open decisions: None
Suggestions not yet accepted: None
Waiting on tech-picker: None
Spec changes needed: None
Still to research: None

## Decision log

Choices:
- <choice>: <what was chosen> (tag). Weighed: <the other options>
Rejected or replaced: None
````

## After the first draft

Show only what changed and the next open choice. Show the whole design again when a large part changes, when the person asks, when they pause, and before Final.
