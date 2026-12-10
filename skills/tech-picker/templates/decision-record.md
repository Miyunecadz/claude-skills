# Decision record template

Copy the structure below exactly. Keep every heading and label as written; the checker and brief-to-spec rely on them. Fill in only what the spec or brief says, what the person said or accepted, or a fact you checked. Write "Not decided yet" for gaps. Never fill a field with a guess.

## Fill rules

- `Decision status:` is `Proposed` or `Decided`. Use `Decided` only after the person chose an option or accepted your suggestion.
- `Area:` is the matching "How it will be built" field in SPEC.md: `Who builds it`, `Platform`, `Sign-in and access`, `Data it keeps`, `Integrations`, `Stack`, `Hosting`, or `Running cost per month`. Use `Other: <name>` when the decision fits none of them.
- `Replaces:` is `None`, or the file name of the earlier record this one changes.
- Every line under "What it must do" and "About you" ends with a source tag, or holds `Unknown:`.
- Options are `### A.`, `### B.`, and optionally `### C.`. Two or three, never more. Each option has the five labels shown.
- Every `Costs:` line holds `(checked: source, date)`, `(you said)`, or `Unknown:`. So does every `Limits:` line that states a number. "Free" is a cost and needs a source too.
- In a Proposed record, `Chosen:` holds `Suggestion (your call): <letter>. <name>` or `Not decided yet`.
- In a Decided record, `Chosen:` names one option by its letter and ends with `(you said)` or `(you accepted my suggestion)`, and `Revisit when:` holds a real trigger.
- "Facts checked" lists each checked fact with its source and the date checked. "Still unknown" says what to find out and where, or `None`.
- "For SPEC.md" holds one line, starting with the Area label, ready to paste into "How it will be built", with its tag, then `(record: decisions/<file name>)`.
- `Also affects:` names every other SPEC.md field or ID this choice changes, each with what changes in a few words (for example `Hosting (Not needed: the spreadsheet service hosts it); E1.3 (no-signal entry goes through the phone app)`). Write `None` when the choice changes nothing else. brief-to-spec reads this line to update those parts, so a choice never leaves the spec contradicting itself.
- No code, commands, configuration, or file trees.
- Keep it to about one screen.

## Structure

```
# Decision: <the question, in plain words>

Decision status: Proposed
Area: <SPEC.md field>
For: <idea name in the person's words>
Source: <SPEC.md / IDEA_BRIEF.md / conversation>
Date: <date, or "not recorded">
Replaces: None

## What it must do

- <need, with its F number if there is a spec> (tag)

## About you

Skills: <...> (tag)
Time: <...> (tag)
Money: <...> (tag)
Devices: <...> (tag)

## Options

### A. <option name>

What it is: <one plain sentence>
Fits: <why it suits these needs and this person>
Costs: <at their volume> (checked: <source>, <date>)
Limits: <the ones that matter for the first version>
Drawback: <the main one, for them>

### B. <option name>

What it is: ...
Fits: ...
Costs: ...
Limits: ...
Drawback: ...

Left out: <famous options not compared, with a one-line reason each, or None>

## Choice

Chosen: <letter>. <option name> (tag)
Why: <reason tied to their limits and needs>
Gives up: <what the other options did better>
Revisit when: <the point at which to look again>

## Facts checked

- <fact>: <source>, checked <date>

Still unknown: None

## For SPEC.md

<Area>: <the choice in one line> (tag) (record: decisions/<file name>)
Also affects: <other SPEC.md fields or IDs this choice changes, each with what changes, or None>
```
