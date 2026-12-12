# mvp-builder

The build step. It takes the first version you planned in your Idea Brief and builds it, one item at a time, at most 3 items. After each item it runs what it built, shows you how to try it, and ticks the item in your brief once you confirm it works.

It builds only the first version. Anything else you ask for along the way is politely refused and added to "Later, not now" in your brief, so the idea isn't lost and the first version still gets finished.

## Where it fits

| Step | Skill | Produces |
|---|---|---|
| 1 | [idea-clarifier](idea-clarifier.md) | `IDEA_BRIEF.md`: the goal, the first version, the plan |
| 1a | [idea-check](idea-check.md) (optional) | `IDEA_CHECK.md`: existing alternatives, signs of demand, and a verdict |
| 2 | [brief-to-spec](brief-to-spec.md) | `SPEC.md`: stories, acceptance criteria, edge cases, and how it will be built |
| 2a | [tech-picker](tech-picker.md) (optional) | `decisions/0001-<name>.md`: one hard build choice, compared and decided |
| 2b | [screen-flow](screen-flow.md) (optional) | `SCREENS.md`: every screen, what it shows, and where each action leads |
| 2c | [system-design](system-design.md) (optional) | `DESIGN.md`: components, interfaces, and data model, for a developer to review |
| 3 | [build-planner](build-planner.md) | `TASKS.md`: build tasks of 60 minutes or less, in order |
| 4 | mvp-builder | the working first version, with each item ticked in `IDEA_BRIEF.md` |
| Any time | [roadmap](roadmap.md) | `ROADMAP.md`: where you are on this path, the one next step, and the phases after the first version |

Only the brief is required. If `SPEC.md`, `decisions/`, `SCREENS.md`, `DESIGN.md`, or `TASKS.md` exist, mvp-builder uses them: the spec for how each item behaves and how it is built, the decision records for build choices, the screens for what each screen shows, the design for components, contracts, and data, and the task list for the order of work inside an item. Without a spec, it suggests the simplest way to build that fits your brief's time and money, and asks before using it.

## What a session looks like

1. It reads your brief (and the spec, decision records, and task list if they exist) and shows the first-version items, marked built or not yet.
2. It suggests the most valuable item to build next, with the reason: an item already started, an item the others depend on, an item that checks your main risk, or the item that gets you closest to your goal. You can pick another.
3. It says in a few lines what it will make, then builds the smallest version you can try, then the rest of the item.
4. It runs it and checks it before showing you anything. If something fails, it says so plainly.
5. It shows you how to try it, step by step, and ends with the item's "Done when" line as a check for you to do.
6. When you say it works, it ticks the item in your brief and tells you what is left.

It never ticks an item on its own checks alone. Your confirmation is the tick.

## The scope line

The first version was decided when you could see the whole idea and your limits. Adding things in the middle of building is the most common reason a first version never gets finished. So:

| You ask for | It does |
|---|---|
| Something an item needs to meet its "Done when" line, a fix, or a change to a screen an item already has | Builds it |
| Something new, however small | Says no kindly, adds it to "Later, not now" in your brief (and in the spec's Out of scope) with when to revisit it, and goes back to the current item |
| Something already in "Later, not now" | Reminds you it is there and when you planned to revisit it |
| Something in "Not doing" | Reminds you that you chose to leave it out, and your reason |

If something new really matters more than an item not yet built, you can swap them in your brief (idea-clarifier can help). Then mvp-builder builds what the brief says.

## How items are ticked

A built item gets a mark at the end of its line in "First version includes", with the date:

```
1. Take an order in one place (you said) (built: 2026-12-08)
```

The plan items it finished get `(done)`, and tasks in `TASKS.md` get `Status: Done`. Those marks, and the lines added to "Later, not now", are the only changes it makes to your brief, spec, and task list. Because the ticks live in the brief, you can stop at any time and start the skill again later: it picks up from the first unticked item.

## Starting a session

```
/miyunecadz-skills:mvp-builder IDEA_BRIEF.md
```

Claude also starts it on its own when you have a brief and say things like "let's build it", "build the first version", "make the MVP", "what should I build next?", or "continue the build".

## The progress checker

At the start and after every tick, the skill runs `scripts/check_progress.py`. It lists each item as built, to build, or not agreed, plus the Later and Not doing lists, and checks that build marks have the form `(built: YYYY-MM-DD)`, sit only on agreed first-version items, and that the spec's items match the brief's in number and wording. You can run it yourself:

```bash
python3 skills/mvp-builder/scripts/check_progress.py IDEA_BRIEF.md --spec SPEC.md
```

It needs Python 3 and nothing else, and never changes the file. If Python is missing, the skill does the checks by hand.

## Limits

- It needs a brief with an agreed first version. With only an idea, it points you to idea-clarifier.
- It asks before anything that costs money, creates an account, publishes something others can see, sends messages to real people, or deletes your files. It never puts passwords or keys in the code.
- For an idea that isn't software (a newsletter, an event), it builds what can be made as files, such as templates, spreadsheets, or drafts, and says which parts need you in the physical world.
- It doesn't start "Later, not now" items, even after the first version is done. Planning the next round is idea-clarifier's check-in.
