# screen-flow

A screen planner for the step after the spec. It takes `SPEC.md`, usually from [brief-to-spec](brief-to-spec.md), and describes every screen the first version needs, in plain words a beginner can follow.

It describes. It does not draw or build. It writes no code and picks no colours, fonts, layouts, or component libraries.

## What you get

A `SCREENS.md` that reads top-down:

1. A `Next:` line under the status: the one thing to do next.
2. The map: where each role lands first, and one line per move between screens. With 4 or more screens it also draws the map as a Mermaid flowchart, which GitHub, VS Code, and Obsidian show as a picture.
3. Every screen, numbered `SC1`, `SC2`: who sees it, what it shows, and where each action leads.
4. An empty state for screens that list things, and error states for screens that can fail, tied to the spec's edge cases (`E1.1`).
5. Open questions, only while it is a Draft.

Fields and sections with nothing in them are left out, so no line says only `None`.

For a chat bot or a voice app, each `SC` entry is one step of the conversation: what the bot says, the answers you can give, and where each answer leads.

## Why text only

At this step the question is which screens exist and how they connect. Arguing about colours and layout now hides a missing screen or a dead end. The look comes later, with whoever builds it.

## Starting a session

```
/miyunecadz-skills:screen-flow SPEC.md
```

Claude also starts the skill on its own when you say something like "the spec is done, what screens do I need?", "how does the user get from the list to the form?", or "map the pages of this app".

## What a session looks like

1. It reads the spec and the brief. If the product has no screens (a scheduled script, an API only), it says so and stops. If the spec is still a Draft, it lists what is open and asks whether to finish it first or go ahead.
2. It restates the goal, the roles, the first-version items, and the platform, and asks at most 3 questions.
3. It shows a draft by its second reply.
4. The file becomes Final only after a readiness check: every screen can be reached, every action says where it leads, every user story has a screen, nothing is out of scope, nothing is left as a suggestion, and you accepted it.
5. It offers to save `SCREENS.md` next to the spec, then points to the next step: system-design for the technical design, or build-planner for the tasks.

Spec decisions stay yours. If a screen needs an error message the spec doesn't list, it proposes one as `Suggestion (your call):`, and once you accept it, reminds you to add it to the spec with brief-to-spec.

## Updating the file

Paste or point at an existing `SCREENS.md`. If the spec changed, screens are added or changed to match and the file goes back to Draft. A removed screen is recorded in the Decision log with its ID. Screen IDs never change and are never reused, so the design and the task list can point at them.

## The checker

Before showing a full file, the skill runs `scripts/check_screens.py`. It checks the sections, every screen's fields, that every action says where it leads, that navigation names real screens and matches the actions, that every screen can be reached from the start, the Final rules, and, given the spec, that every cited spec ID exists, every user story is served, and the roles match. It also warns about words that suggest visual design or code, a missing `Next:` line, lists over 5 items, sentences over 25 words, and lines that say only `None`. Files written by v2.3 still pass, with warnings. You can run it yourself:

```bash
python3 skills/screen-flow/scripts/check_screens.py SCREENS.md --spec SPEC.md
python3 skills/screen-flow/scripts/check_screens.py SCREENS.md --map    # print the drawn map
```

The map is drawn by the script from the Navigation lines, never by hand, and the checker fails a map that no longer matches them.

It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Limits

- It needs a spec. With only a brief it points you to brief-to-spec; with only an idea, to idea-clarifier.
- It doesn't decide product behaviour the spec leaves open. Those questions go back to brief-to-spec.
- It doesn't make mockups, visual designs, or screen code.
- A product with no screens gets no `SCREENS.md`.
