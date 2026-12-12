# ROADMAP template

Copy the structure below exactly. Keep every heading and label as written; the checker and the next session rely on them. Fill in only what the files in the folder say, what the brief says, what the person said or accepted, and your own groupings and order, which stay a Draft until the person accepts them. Write "Not decided yet" for gaps. Never fill a field with a guess.

## Fill rules

- The title is `# ROADMAP: <idea name>`: the spec's title if there is a spec, otherwise the idea from the brief in a few words.
- `Roadmap status:` is `Draft` or `Final`. Use `Final` only after the readiness check in SKILL.md passed and the person accepted the roadmap.
- `Source brief:` is the brief's file name and its status, for example `IDEA_BRIEF.md, status Final`, or `pasted brief, status Draft`.
- `Current phase:` is the phase being planned or built now. It is `P1` until every first-version item is built and the next phase's items are in the brief's first version. The current phase and every phase listed before it carry build marks on their items; phases after it carry none.
- "Where you are" is the output of `check_roadmap.py --where <folder>`, from `## Where you are` down to the `Next:` line, pasted unchanged. If the script can't run, write the same lines by hand (see "Where you are, by hand" in SKILL.md).
- Each step line is `- <n>. <step> (<skill>): <file>, <status>`. The status is the file's status line (`Draft`, `Final`, `Parked`, `Dropped`), a count for `decisions/` (`1 Decided, 1 Proposed`), a count for the build (`1 of 2 built`), `not started`, or, for an optional step, `not started (optional)` or `not used (optional)`. An optional step that was skipped is never shown as missing.
- There is exactly one `Next:` line in the file, written `Next: <one skill>, because <reason>.`
- `### P1. First version` is always the first phase. Under `Items:`, copy each item from the brief's "First version includes" in the brief's words, without its source tags, and end it with its build mark copied from the brief, `(built: YYYY-MM-DD)`, or `(not built yet)`. P1 has no other labels.
- Later phases are `### P2. <name>`, `### P3. <name>`. Each has exactly three labels and nothing else:
  - `Items:` then one `- <item>` line per item, copied from the brief's "Later, not now" in the brief's words, without the `(later: ...)` tag. Every Later item is in exactly one phase.
  - `Why this order:` one or two plain sentences on why this phase comes at this point, tagged `(you said)` or `(you accepted my suggestion)`, or starting with `Suggestion (your call):` while it is your proposal.
  - `Revisit when:` the revisit point copied from the brief's `(later: ...)` tag, tagged `(from brief)`. When a phase groups items with different revisit points, list each item's point.
- If the brief has nothing under "Later, not now", P1 is the only phase.
- Phase names and groupings are your proposals until the person accepts the roadmap. No phase holds a spec, user stories, screens, design, tasks, dates, or estimates.
- Phase IDs never repeat and are never reused, even after a phase is removed. If the order of later phases changes, keep their IDs and change the list order.
- "Not doing" copies the brief's "Not doing" items with their reasons, tagged `(from brief: <reason>)`, or says `None`.
- A Final roadmap holds no `Suggestion (your call):` and no "Not decided yet".

## Structure

```
# ROADMAP: <idea name>

Roadmap status: Draft
Source brief: IDEA_BRIEF.md, status Final
Current phase: P1
Last updated: <date if known, otherwise "not recorded">

## Where you are

- 1. Shape the idea (idea-clarifier): IDEA_BRIEF.md, Final
- 2. Check it is worth building, optional (idea-check): IDEA_CHECK.md, not started (optional)
- 3. Write the spec (brief-to-spec): SPEC.md, not started
- 4. Pick the build tools, optional (tech-picker): decisions/, not started (optional)
- 5. Plan the screens, optional (screen-flow): SCREENS.md, not started (optional)
- 6. Design the system, optional (system-design): DESIGN.md, not started (optional)
- 7. Split into tasks (build-planner): TASKS.md, not started
- 8. Build, at most 3 items at a time (mvp-builder): build marks in IDEA_BRIEF.md, 0 of 2 built

Next: brief-to-spec, because the brief is Final and the spec comes next. idea-check is optional before it.

## Phases

### P1. First version

Items:
- <first-version item 1, in the brief's words> (not built yet)
- <first-version item 2, in the brief's words> (not built yet)

### P2. <short name for what this phase adds>

Items:
- <Later item, in the brief's words>
Why this order: Suggestion (your call): <one or two plain sentences>
Revisit when: <revisit point from the brief> (from brief)

## Not doing

- <item> (from brief: <their reason>)
```

## After the first draft

Show only what changed. Show the whole roadmap again when a large part changes, when the person asks, when they pause, and before Final.
