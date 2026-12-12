# tech-picker

A decision helper for one build choice at a time: the stack, a framework, a database, where it runs, a no-code tool, or whether to code at all. It is made for beginners, who shouldn't need to know the technology to choose well.

It compares and records. It does not build. It installs nothing, creates no accounts, and writes no code or configuration.

## Where it fits

| Step | Skill | Produces |
|---|---|---|
| 1 | [idea-clarifier](idea-clarifier.md) | `IDEA_BRIEF.md`: the goal, the first version, the plan |
| 1a | [idea-check](idea-check.md) (optional) | `IDEA_CHECK.md`: existing alternatives, signs of demand, and a verdict |
| 2 | [brief-to-spec](brief-to-spec.md) | `SPEC.md`: stories, acceptance criteria, edge cases, and how it will be built |
| 2a | tech-picker (optional) | `decisions/0001-<name>.md`: one hard build choice, compared and decided |
| 2b | [screen-flow](screen-flow.md) (optional) | `SCREENS.md`: every screen, what it shows, and where each action leads |
| 2c | [system-design](system-design.md) (optional) | `DESIGN.md`: components, interfaces, and data model, for a developer to review |
| 3 | [build-planner](build-planner.md) | `TASKS.md`: build tasks of 60 minutes or less, in order |
| 4 | [mvp-builder](mvp-builder.md) | the working first version, with each item ticked in `IDEA_BRIEF.md` |
| Any time | [roadmap](roadmap.md) | `ROADMAP.md`: where you are on this path, the one next step, and the phases after the first version |

brief-to-spec covers every build area at a normal depth. When one of them is hard (similar-looking options, a tight budget, or an answer that depends on current prices or on what your devices can build), tech-picker goes deep on it. brief-to-spec reads the records in `decisions/` and fills the matching line of the spec, so you don't answer the same question twice.

You can also use tech-picker on its own, with no brief or spec: "Flutter or React Native for my first app?" works.

## What you get

A short decision record, about one screen long:

- the question, in plain words, and the SPEC.md field it decides,
- what the choice must do, taken from the spec or from you,
- your skills, time, money, and devices,
- 2 or 3 options, each with what it is, why it fits, what it costs at your volume, the limits that matter, and its main drawback,
- the choice, why, what it gives up, and when to look at it again,
- the facts that were checked, with links and dates, and what is still unknown,
- one line ready to paste into SPEC.md, and an "Also affects" line naming the other parts of the spec the choice changes (for example, hosting becomes "Not needed", or an edge case works differently). brief-to-spec updates those parts too, so the spec never contradicts itself.

## Starting a session

```
/miyunecadz-skills:tech-picker SPEC.md
```

Claude also starts it on its own when you ask things like "Supabase or Firebase for my app?", "is the Vercel free plan enough for this?", "what's the cheapest way to host this?", or "can I build an iPhone app on my Windows laptop?".

## What a session looks like

1. It finds the decision and what it must do, from `SPEC.md`, `IDEA_BRIEF.md`, earlier records in `decisions/`, or your message.
2. It asks only for what it is missing about you: skills, time, money, devices. At most 3 questions at a time.
3. It picks 2 or 3 options that differ in ways that matter to you, and says in one line why any well-known option was left out.
4. It checks prices, free-plan limits, card requirements, and device requirements online, preferring the provider's own pages, and notes each source and date.
5. It shows the comparison with a recommendation you can accept or change, and asks you to choose.
6. After you choose, it checks the record and offers to save it as `decisions/NNNN-<name>.md`. A changed decision gets a new record that says which one it replaces.

## Labels and tags

It uses the same labels as the other skills: `Suggestion (your call):`, `Example only:`, and `Unknown:`. Each item shows where it came from:

| Tag | Meaning |
|---|---|
| (from spec) / (from brief) | Taken from your SPEC.md or Idea Brief |
| (you said) | You stated it in this conversation |
| (you accepted my suggestion) | You accepted Claude's recommendation |
| (checked: source, date) | A fact Claude checked online, with where and when |

A price or limit Claude remembers but did not check in the session is marked `Unknown:`, with what to look up and where.

## The record checker

Before showing a full record, the skill runs `scripts/check_decision.py`. It checks the status, headings, 2 or 3 options with all their fields, a source or `Unknown:` on every cost, a tagged choice and a revisit point in a Decided record, a SPEC.md line that matches the decision's area, an "Also affects" line, and no code. You can run it yourself:

```bash
python3 skills/tech-picker/scripts/check_decision.py decisions/0001-hosting.md
```

It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Limits

- One decision per record. Several decisions are taken one after another.
- Without a search tool it can't confirm prices or limits; those become `Unknown:` with instructions to check.
- It never edits `SPEC.md` or `IDEA_BRIEF.md`. brief-to-spec picks up the record, or you paste its line yourself.
