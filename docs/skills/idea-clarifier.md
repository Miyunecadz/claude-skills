# idea-clarifier

A planning partner for when you have an idea but are unsure of the goal or where to start. It works for any kind of idea: an app, a design, a product, a tool, a piece of writing, or anything else.

It plans. It does not build. It will not write code, make designs, write your story or content, or create project files. It may suggest things you do yourself to explore the idea, such as a paper sketch, collecting examples, or a quick manual try-out.

## What you get

By the end of a first session you have:

- the goal, in your own words,
- the decisions that shape your first version, made by you, with help where you were unsure,
- a size for the idea (Small, Medium, or Large) and a plan that matches it,
- a first version of at most 3 outcomes, each with what it needs and how you'll know it's done, with everything else kept on a "Later, not now" list,
- a short "Not doing" list for anything you decided to leave out for good, with your reason,
- the assumptions your first version depends on, each either accepted by you or checked by a plan step,
- the main risk to your first version, said plainly, with how the plan checks it,
- one first step that takes 60 minutes or less and that you can start today or in your next work session,
- an Idea Brief (the full plan) and a Resume Note (a short summary to paste into your next chat).

## Starting a session

```
/miyunecadz-skills:idea-clarifier I want to make something to help my mum keep track of her medications
```

You can also describe a vague idea in a normal message. Claude starts the skill on its own when you say something like "I have this idea but don't know where to start".

## What a session looks like

1. It reflects your idea back: "What I heard", "What is already clear", and "What is still open", then a check question and a few short questions. "Not sure" is always a fine answer.
2. It finds the goal: why you want to do it, who it is for (and what each group needs, if there are several), what "done" looks like, and the limits that matter.
3. It shows a draft brief by its third reply, with three lines on top: what is decided, what needs your attention now, and what can wait. You correct what is wrong instead of confirming every piece.
4. It keeps clarifying after the draft, at most 2 questions a reply, and shows only what changed.
5. When you are unsure about a decision, it explains the choice, gives 2 or 3 options with their benefit and drawback, and recommends one. You decide.
6. The brief becomes Final only after a readiness check: no open decisions, no suggestions waiting, an accepted main risk, the parts fit together and fit your time and money, and you accepted the first step and the brief.

If it gets to be too much, say so. It keeps only the most important decision, offers safe defaults for the rest, and offers to pause.

## Shortcuts

| You say | What happens |
|---|---|
| "just tell me what to do" | It writes the brief from what it has, with suggested defaults, and asks about the two most important gaps. |
| "just pick for me" | It picks defaults for every open decision and asks you to approve the set in one answer. |
| "no recommendations" | It gives options and trade-offs without picking one. |
| "I want to stop for now" | It gives the Resume Note and tells you what is still open. |

## Labels and tags

Anything that came from Claude, not from you, is labeled:

| Label | Meaning |
|---|---|
| `Suggestion (your call):` | A proposal you can accept, reject, change, or replace |
| `Example only:` | Sample answers to help you think, not a recommendation |
| `Unknown:` | Something neither of you has confirmed |

Each requirement and decision in the brief also shows where it came from:

| Tag | Meaning |
|---|---|
| (you said) | You stated it |
| (you accepted my suggestion) | You accepted Claude's proposal |
| (checked: source) | A fact Claude checked, with its source |
| (later: why, and when to revisit) | Deliberately deferred |

Saying "I accept this plan" accepts all suggestions in the brief. Saying "looks good" does not; it asks once whether you also accept its suggestions. Suggestions you turn down go to "Rejected or replaced" and don't come back.

## Facts

It never makes up facts. For things that can be checked publicly (rules, prices, what a product can do) it asks which country or market first. Then it checks them with a search tool if it has one, naming the source and how current it is, or lists them as research tied to a plan step. Facts about your own situation come only from you or files you share; it never searches the web for them.

## Coming back later

Paste the Resume Note at the start of a new chat, or point the skill at a saved file:

```
/miyunecadz-skills:idea-clarifier IDEA_BRIEF.md
```

- Brief status Final: it checks in with "How did the first step go?" It never asks why you did not do something. If you have not started, it offers a smaller step of 15 minutes or less. Whatever you report goes under "Progress so far". When the plan says it is time to build, it points you to brief-to-spec. When every first-version item is built, it helps you start the next phase: you pick which "Later, not now" items come in, the built items keep their marks, and the brief goes back to Draft until it is ready again.
- Brief status Draft: it picks up the unfinished planning.
- Brief status Parked or Dropped: it asks whether you want to pick the idea up again. Parking or dropping an idea is a valid outcome.
- A note from the earlier version of this skill (with "Open proposals / decisions" or "Still unknown / to research"): it keeps everything, moves it into the new fields, and confirms a few items before the brief can be Final again.

Claude only knows what is in the current chat or the files you point it to. It cannot see earlier conversations, so keep the Resume Note.

## After the brief

When your plan reaches the point of building, the next step is a spec that decides how it will be built: [brief-to-spec](brief-to-spec.md) turns the Final brief into `SPEC.md`. If you paste a Final Resume Note and ask for a spec, idea-clarifier points you there instead of starting a check-in.

If you want to know first whether something already does the job, or whether the brief's riskiest assumption holds, [idea-check](idea-check.md) tests it and writes `IDEA_CHECK.md` with lines to paste into the brief. idea-clarifier reads that file next to the brief and offers only the lines the brief doesn't hold yet. [roadmap](roadmap.md) shows where you are on the whole path at any point.

## Saving the brief

When the brief is Final, it asks whether to save the brief and note to `IDEA_BRIEF.md` in the current folder. It saves only if you agree, and asks before overwriting a brief for a different idea.

## The brief checker

Before showing you a full brief or note, the skill runs `scripts/check_brief.py`. It checks the mechanical rules: exact labels, the Brief status (Draft, Final, Parked, Dropped), the DRAFT mark, the Final readiness fields, at most 3 first-version outcomes with a "Done when:" line each, at most 5 plan items, source tags, no dashes, no hype words, no decorative bold, and no suggestion recorded as agreed. You can run it yourself:

```bash
python3 skills/idea-clarifier/scripts/check_brief.py IDEA_BRIEF.md
```

It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Tips

- The skill keeps its calm, plain tone even if your session uses a terse output style, but turning such styles off before you start gives the best results.
- Fragments, lists, and rambling are all fine ways to describe an idea.
- If you have several ideas, it asks you to pick one. Each idea gets its own brief.
- If you ask it to start building, it explains that building happens separately and offers to finish the brief first.

## Limits

- It does not ask how something will be built (languages, frameworks, tools). That belongs to the build step. If you mention technical choices, it records them as your preferences.
- It cannot verify facts without a search tool; those become research items.

## For maintainers

- [Source instruction](idea-clarifier-source.md): the platform-neutral text this skill was converted from.
- [Traceability matrix](idea-clarifier-traceability.md): where each requirement lives, checked by `tests/test_traceability.py`.
