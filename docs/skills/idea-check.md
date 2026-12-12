# idea-check

A short reality check for a planned idea, before you write its spec. It answers two questions in plain words: does something already do this job, and is the assumption your first version depends on most actually true?

It checks and reports. It does not build, set anything up, or edit your Idea Brief. It writes one file, `IDEA_CHECK.md`, and gives you lines ready to paste into the brief.

## Where it fits

| Step | Skill | Produces |
|---|---|---|
| 1 | [idea-clarifier](idea-clarifier.md) | `IDEA_BRIEF.md`: the goal, the first version, the plan |
| 1a | idea-check (optional) | `IDEA_CHECK.md`: existing alternatives, signs of demand, and a verdict |
| 2 | [brief-to-spec](brief-to-spec.md) | `SPEC.md`: stories, acceptance criteria, edge cases, and how it will be built |
| 2a | [tech-picker](tech-picker.md) (optional) | `decisions/0001-<name>.md`: one hard build choice, compared and decided |
| 2b | [screen-flow](screen-flow.md) (optional) | `SCREENS.md`: every screen, what it shows, and where each action leads |
| 2c | [system-design](system-design.md) (optional) | `DESIGN.md`: components, interfaces, and data model, for a developer to review |
| 3 | [build-planner](build-planner.md) | `TASKS.md`: build tasks of 60 minutes or less, in order |
| 4 | [mvp-builder](mvp-builder.md) | the working first version, with each item ticked in `IDEA_BRIEF.md` |
| Any time | [roadmap](roadmap.md) | `ROADMAP.md`: where you are on this path, the one next step, and the phases after the first version |

idea-check is worth a few minutes when the idea might already exist, when it costs real time or money to build, or when the brief's main risk is about whether people will use it. It works with a Draft or a Final brief. You can also use it with no brief at all: "Is there already an app for booking the village hall?" works.

## What you get

A short file, about one screen and a half:

- the goal and the riskiest assumption, taken from your brief, and the question they raise,
- what was searched, where, and when,
- the closest existing alternatives (`A1`, `A2`, ...), each with what it does, what it costs, how it fits your goal, and what it lacks for you,
- the signs of demand, each with its source: what you know from your own people, and what turned up online,
- a verdict you accept or change: `Build it`, `Use an existing tool`, `Adapt an existing tool`, or `Rethink first`, with the reason and what would change it,
- lines ready to paste into your brief's "Verified facts / sources", "Assumptions you agreed to", "Main risk", and "Rejected or replaced" fields, and a line that says whether the goal or first version changes.

If nothing close exists, the file says "None found" and what was searched. It never adds a competitor to fill the list.

## Starting a session

```
/miyunecadz-skills:idea-check IDEA_BRIEF.md
```

Claude also starts it on its own when you ask things like "does this already exist?", "is there an app for this?", "would anyone actually use this?", "is this worth building?", or "can you check the main risk in my brief before I write the spec?".

## What a session looks like

1. It reads your brief and picks the riskiest assumption, usually the main risk. If the brief names none, it suggests one.
2. It asks what you already know: whether you asked anyone, what people do about the problem today, and any tool you tried. At most 3 questions at a time.
3. It searches online for existing tools, services, and simple workarounds, and for signs that people want this. It prefers the provider's own pages and notes each source and date.
4. It shows what it found and suggests a verdict. You choose. Building anyway is a valid choice, and your reason is recorded.
5. It checks the file and offers to save it as `IDEA_CHECK.md`. It gives you the lines for the brief and names the next step.

## Labels and tags

It uses the same labels as the other skills: `Suggestion (your call):`, `Example only:`, and `Unknown:`. Each item shows where it came from:

| Tag | Meaning |
|---|---|
| (from brief) | Taken from your Idea Brief |
| (you said) | You stated it in this conversation |
| (you accepted my suggestion) | You accepted Claude's suggestion |
| (checked: source, date) | A fact Claude checked online, with where and when |

A product, price, or number Claude remembers but did not check in the session is marked `Unknown:`, with what to look up and where. Facts about your own people (customers, members, neighbours) come only from you.

## After the check

The skill never edits your brief. Paste the lines from the `For IDEA_BRIEF.md` section into the matching fields yourself. Then:

- If the file says `Goal or first version changes: Yes`, take it to idea-clarifier, which updates the first version and plan and keeps the brief consistent.
- If it says `No` and your brief is Final, go on to brief-to-spec.

## The file checker

Before showing a full file, the skill runs `scripts/check_idea_check.py`. It checks the header and status, the five sections in order, the `Searched:` line, every alternative's four fields, a source or `Unknown:` on every cost and every sign of demand, a verdict from the four values that names the alternative when it points to a tool, the brief's exact labels on the paste lines, and, in a Final file, no open suggestions or decisions. It also flags dashes, emoji, and code. You can run it yourself:

```bash
python3 skills/idea-check/scripts/check_idea_check.py IDEA_CHECK.md
```

It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Limits

- One idea and one main assumption per check. A later check can take the next one.
- It is not a market research report or a business plan. It looks at the closest alternatives and the evidence for one assumption.
- Without a search tool it can't confirm what exists or what it costs; those become `Unknown:` with instructions to check.
- Legal or safety rules are cited from official pages as information, not legal advice.
