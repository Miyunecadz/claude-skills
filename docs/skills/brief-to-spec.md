# brief-to-spec

A requirements writer for the step after planning. It takes a finished Idea Brief, usually from [idea-clarifier](idea-clarifier.md), and turns it into `SPEC.md`: a specification a builder, human or AI, can work from without guessing.

It specifies. It does not build. It writes no code, database schemas, configuration, or file trees.

## What you get

A `SPEC.md` with:

- the goal, your limits (time, deadline, money, people), and the people who use it, carried over from the brief,
- for each first-version item (F1, F2, F3): user stories, a flow when the order of steps matters, acceptance criteria written as "Given ..., when ..., then ...", and edge cases with the expected behaviour,
- rules that apply everywhere (who can see what, devices, privacy),
- how it will be built: who builds it, platform, sign-in and access, the data it keeps, integrations, stack, hosting, and running cost per month,
- build rules for whoever builds it: what to always do, what to ask about first, and what never to do,
- out of scope, copied from the brief's "Later, not now" and "Not doing" lists,
- assumptions, the main risk, open questions, and a log of rejected options.

Every story, criterion, and build choice has a stable ID (`S1.1`, `AC1.1`, `E1.1`) so later build tasks can point at it.

## Starting a session

```
/miyunecadz-skills:brief-to-spec IDEA_BRIEF.md
```

You can also paste a brief or Resume Note and ask for a spec. Claude starts the skill on its own when you say something like "I finished my brief, what's next before building?" or "turn my brief into requirements". For a single hard build choice, such as which host or database to use, with prices checked online, use [tech-picker](tech-picker.md); this skill reads its decision records from `decisions/` and updates every part of the spec a record says it affects.

## What a session looks like

1. It reads the brief and checks that it is Final. If the brief still has open decisions or suggestions you haven't accepted, it lists them and asks whether to finish them first or decide them here.
2. It restates the goal and the first-version items in the brief's words.
3. It asks the technical questions the planning step skipped, at most 3 at a time, in this order: who builds it, where people use it, sign-in and access, data, integrations, stack, hosting and costs. Each choice comes with plain explanations, 2 or 3 options, and a recommendation you can accept or change.
4. It shows a draft spec by its third reply and keeps refining it.
5. The spec becomes Final only after a readiness check: every first-version item is covered, every criterion can be checked by using the thing, every build area is decided, the choices fit your time and money, and you accepted it.
6. It offers to save `SPEC.md`. It asks before overwriting a spec for a different idea.

The brief's decisions stay yours. It doesn't reopen them, and it doesn't add features. If a technical fact puts one in doubt (for example, reminders by text message cost money and the brief has no budget), it says so once and lets you decide.

## Shortcuts

| You say | What happens |
|---|---|
| "just use your recommendations" | It writes the full draft with suggested defaults, labeled, and asks you to approve or change them. |
| "I already use X" | It records X as decided and fits the rest around it. |
| "I want to stop for now" | It gives the current spec as a Draft and lists what is still open. |

## Labels and tags

It uses the same labels as idea-clarifier: `Suggestion (your call):`, `Example only:`, and `Unknown:`. Each item shows where it came from:

| Tag | Meaning |
|---|---|
| (from brief) | Carried over from the brief |
| (you said) | You stated it in this conversation |
| (you accepted my suggestion) | You accepted Claude's proposal |
| (checked: source) | A fact Claude checked, with its source |

Prices, free-plan limits, and what a service can do are checked with a search tool when one is available, or marked `Unknown:` and listed under research.

## The spec checker

Before showing a full spec, the skill runs `scripts/check_spec.py`. It checks the status, the section headings, at least one story, criterion, and edge case per item, a source tag on every story and edge case, unique IDs, Given/when/then wording, no code blocks, and, for a Final spec, no open decisions, suggestions, or "Not decided yet". You can run it yourself:

```bash
python3 skills/brief-to-spec/scripts/check_spec.py SPEC.md
```

It needs Python 3 and nothing else. If Python is missing, the skill does the checks by hand.

## Limits

- It does not split the spec into build tasks or write code. That is the next step, with [build-planner](build-planner.md). Before it, [screen-flow](screen-flow.md) and [system-design](system-design.md) can describe the screens and the technical design; both are optional and send back a `Spec changes needed:` list when the spec is missing something.
- It cannot verify prices or service limits without a search tool; those become research items.
- For ideas that aren't software, "How it will be built" covers tools, materials, and channels instead of platform and stack.
