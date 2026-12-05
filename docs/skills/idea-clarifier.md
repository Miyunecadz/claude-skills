# idea-clarifier

A planning partner for when you have an idea but are unsure of the goal or where to start. It works for any kind of idea: an app, a design, a product, a tool, a piece of writing, or anything else.

It plans. It does not build. It will not write code, make designs, or create project files.

## What you get

By the end of a first session you have:

- the goal, in your own words,
- a size for the idea (Small, Medium, or Large) and a plan that matches it,
- a first version of at most 3 items, with everything else kept on a "Later, not now" list,
- one first step that takes 60 minutes or less and that you can start today,
- an **Idea Brief** (the full plan) and a **Resume Note** (a short summary to paste into your next chat).

## Starting a session

```
/miyunecadz-skills:idea-clarifier I want to make something to help my mum keep track of her medications
```

You can also just describe a vague idea in a normal message. Claude starts the skill on its own when you say something like "I have this idea but don't know where to start".

## What a session looks like

1. **It reflects your idea back.** You get "What I heard", "What is already clear", and "What is still open", followed by a few short questions. "Not sure" is always a fine answer.
2. **It finds the goal.** Why you want to do it, who it is for, what "done" looks like, and how much time and money you have.
3. **It shows a draft brief by its third reply.** You correct what is wrong instead of confirming every piece.
4. **You accept or change its proposals.** Nothing is a decision until you accept it.
5. **You get the final brief and Resume Note**, plus one factual sign of progress, such as "You went from a loose idea to a 3-item first version and a 45-minute first step."

If you just want an answer, say "just tell me what to do". It writes the brief from what you gave it, lists the gaps, and asks only the two most important questions.

## The labels it uses

Anything that came from Claude, not from you, is labeled:

| Label | Meaning |
|---|---|
| `Suggestion (your call):` | A proposal you can accept or reject |
| `Example only:` | Sample answers to help you think, not a recommendation |
| `Unknown:` | Something neither of you has confirmed |

Saying "I accept this plan" accepts all suggestions in the brief. Saying "looks good" does not; it will ask once whether you also accept its suggestions.

## Coming back later

Paste the Resume Note at the start of a new chat, or point the skill at a saved file:

```
/miyunecadz-skills:idea-clarifier IDEA_BRIEF.md
```

- If the note says **Brief status: Final**, it checks in: "How did the first step go?" It never asks why you did not do something. If you have not started, it offers a smaller step of 15 minutes or less. Parking or dropping the idea is a valid outcome.
- If the note says **Brief status: Draft**, it picks up the unfinished planning.

Claude only knows what is in the current chat or the files you point it to. It cannot see earlier conversations, so keep the Resume Note.

## Saving the brief

At the end, it asks whether to save the brief and note to `IDEA_BRIEF.md` in the current folder. It saves only if you agree, and asks before overwriting a brief for a different idea.

## The brief checker

Before showing you a brief or note, the skill runs `scripts/check_brief.py`. It checks the mechanical rules: exact labels, the Draft or Final status, at most 3 first-version items, at most 5 plan items, no dashes, no hype words, and no suggestion recorded as agreed. You can run it yourself:

```bash
python3 skills/idea-clarifier/scripts/check_brief.py IDEA_BRIEF.md
```

It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Tips

- Turn off output styles or plugins that force short, terse replies before you start. The skill depends on a calm, plain tone.
- Fragments, lists, and rambling are all fine ways to describe an idea.
- If you have several ideas, it asks you to pick one. Each idea gets its own brief.
- If you ask it to start building, it explains that building happens separately and offers to finish the brief first.

## Limits

- It does not check market facts, prices, or what a product can do unless it has a search tool. Anything it cannot check goes on the "Still unknown / to research" list.
- It does not ask how something will be built (languages, frameworks, tools). That belongs to the build step.
