# screen-flow

A screen planner for the step after the spec. It takes `SPEC.md`, usually from [brief-to-spec](brief-to-spec.md), and describes every screen the first version needs, in plain words a beginner can follow.

It describes. It does not draw or build. It writes no code and picks no colours, fonts, layouts, or component libraries.

## What you get

A `SCREENS.md` with:

- where each role in the spec lands first,
- every screen, numbered `SC1`, `SC2`, with who sees it, what it shows, and what you can do there,
- for each action, where it leads: another screen, or what changes on this one,
- what each screen says when it is empty, and what it does when something goes wrong, tied to the spec's edge cases (`E1.1`),
- one line per move between screens, so you can follow every path,
- a coverage list showing which screens serve each user story in the spec (`S1.1`).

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

Before showing a full file, the skill runs `scripts/check_screens.py`. It checks the sections, every screen's fields, that every action says where it leads, that navigation names real screens and matches the actions, that every screen can be reached from the start, the Final rules, and, given the spec, that every cited spec ID exists, every user story is served, and the roles match. It also warns about words that suggest visual design or code. You can run it yourself:

```bash
python3 skills/screen-flow/scripts/check_screens.py SCREENS.md --spec SPEC.md
```

It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Limits

- It needs a spec. With only a brief it points you to brief-to-spec; with only an idea, to idea-clarifier.
- It doesn't decide product behaviour the spec leaves open. Those questions go back to brief-to-spec.
- It doesn't make mockups, visual designs, or screen code.
- A product with no screens gets no `SCREENS.md`.
