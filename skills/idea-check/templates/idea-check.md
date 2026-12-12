# IDEA_CHECK.md template

Copy the structure below exactly. Keep every heading and label as written; the checker, roadmap, and the person pasting lines into the brief rely on them. Fill in only what the brief says, what the person said or accepted, or a fact you checked this session. Write "Not decided yet" for gaps in a Draft. Never fill a field with a guess.

## Fill rules

- The title is `# IDEA CHECK: <idea>`, with the idea's name as the brief's "The idea" or Resume Note "Idea:" line puts it, shortened to a few words.
- `Check status:` is `Draft` or `Final`. Use `Final` only after the readiness check in SKILL.md passed and the person accepted the verdict.
- `Source brief:` is `IDEA_BRIEF.md, status <Draft or Final>`, `pasted brief, status <Draft or Final>`, `pasted Resume Note`, or `none (from the conversation)`.
- `Last updated:` is today's date, or "not recorded" if you can't tell the date.
- "What we checked": `Goal:` and `Riskiest assumption:` end with `(from brief)`, `(you said)`, or `(you accepted my suggestion)`. If the brief names no assumption and you proposed one, label it `Suggestion (your call):` until the person confirms it. `Question:` is the plain question the assumption raises, plus whether something already does the job.
- `Searched:` says what you searched for, where, and the date. Without search tools, write `Searched: Unknown: no search tools in this session` and say what to look up under "Signs of demand" or in the conversation.
- Alternatives are `### A1. <name>`, `### A2. <name>`, and so on, the closest 2 to 4, at most 5. IDs are never reused: when you update the file, a new alternative gets the next number after the highest one ever used, and a removed one's number stays retired. Each has the four labels shown.
- Every `Cost:` line holds `(checked: source, date)`, `(you said)`, or `Unknown:`. "Free" is a cost and needs a source too.
- An alternative can be a product, a service, a shared spreadsheet, a group chat, a paper form, or doing it by hand. If nothing close turned up, write no `###` entries and add a line `None found: <what the searches showed>`. Never add an alternative to fill the section.
- "Signs of demand" lists evidence as `- ` lines. Each ends with `(checked: source, date)`, `(you said)`, or `(from brief)`, or starts with `Unknown:`. Name the kind of source when it is not official (a forum, a review, an article). If there is no evidence at all, write `None found: <what was looked at>`.
- `Assumption holds:` starts with `Yes`, `Partly`, `No`, or `Not known yet`, then one sentence why. Use `Not checked` only when `Riskiest assumption:` is `None found` and the check covered alternatives alone.
- `Recommendation:` is one of `Build it`, `Use an existing tool`, `Adapt an existing tool`, or `Rethink first`. `Use an existing tool` and `Adapt an existing tool` name the alternative in brackets, for example `Adapt an existing tool (A2)`. While the person hasn't chosen, write `Recommendation: Suggestion (your call): <verdict>` or `Recommendation: Not decided yet`. Once they choose, drop the label and end the line with `(you said)` or `(you accepted my suggestion)`.
- `What would change this:` names the point at which to check again: a number of people, a price change, a feature the alternative adds or lacks.
- "For IDEA_BRIEF.md" holds lines ready to paste into the brief. Each starts with the brief's own label, written exactly as below, and is left out when it has nothing to add. A verified fact ends with `(checked: source, date)`. An assumption or a main risk ends with `(you said)` or `(you accepted my suggestion)`, or carries `Suggestion (your call):` in a Draft. A replaced or rejected item says what replaced it.
- `Goal or first version changes:` is `No`, or `Yes: <what changes>; take this to idea-clarifier`. `Rethink first` always means Yes. In a Draft it may be `Not decided yet`.
- A Final file holds no `Suggestion (your call):` labels and no `Not decided yet`.
- No code, commands, configuration, or file trees. No em dashes, en dashes, emoji, or exclamation marks.
- Keep it to about one screen and a half.

## Structure

```
# IDEA CHECK: <idea name as in the brief>

Check status: Draft
Source brief: IDEA_BRIEF.md, status <Draft or Final>
Last updated: <date, or "not recorded">

## What we checked

Goal: <the goal in the person's words> (from brief)
Riskiest assumption: <the assumption the first version depends on most> (from brief)
Question: <the question it raises, in plain words>

## Existing alternatives

Searched: <what you searched for, where, and the date>

### A1. <name>

What it does: <one plain sentence>
Cost: <price at their size> (checked: <source>, <date>)
Fits the goal: <how it does what the goal needs>
Missing for you: <what it lacks for this person, or None>

### A2. <name>

What it does: ...
Cost: ...
Fits the goal: ...
Missing for you: ...

## Signs of demand

- <evidence, with numbers only from the source> (checked: <source>, <date>)
- <what the person knows from their own people> (you said)

## Verdict

Assumption holds: <Yes / Partly / No / Not known yet>. <reason in one sentence>
Recommendation: Suggestion (your call): <one of the four verdicts>
Why: <reason tied to the goal, the evidence, and the person's limits>
What would change this: <the point at which to check again>

## For IDEA_BRIEF.md

Verified facts / sources (only if you checked any): <fact> (checked: <source>, <date>)
Assumptions you agreed to: <assumption> (you accepted my suggestion)
Main risk (what could stop the first version, and how the plan checks it): <risk and how the plan checks it> (you accepted my suggestion)
Rejected or replaced (don't bring back): <item, and what replaced it>
Goal or first version changes: <No, or Yes: what changes; take this to idea-clarifier>
```
