# Example: where you are and the phases for one idea

This shows the size and wording to aim for. It is an example only; never copy its content into a real roadmap.

## The folder

The baker planned an order list with the other skills and built one item. The folder holds `IDEA_BRIEF.md` (Final), `SPEC.md` (Final), `decisions/0001-data.md` (Decided), and `TASKS.md` (Final). There is no idea check, no screens, no design, and no roadmap yet.

From the brief:

```
First version includes (up to 3 outcomes unless you chose more, each with its supporting requirements and how you'll know it's done):
1. Take an order in one place (you said) (built: 2026-12-08)
   - name, phone, pickup date, and items for each order
   Done when: every order from this week is in one list instead of on paper
2. See what to bake each day (you said)
   - today's orders with their items
   Done when: each morning I can see today's orders and their items

Later, not now (with when to revisit):
- taking payments (later: revisit after one month of use)
- a text message when an order is ready (later: asked for during the build on 2026-12-08; revisit after the first version is done)
- monthly sales totals (later: revisit after one month of use)
- orders for the second shop (later: revisit when the second shop opens in spring)

Not doing (and why): a customer-facing order page (you said: orders stay by phone and in person)
```

## The person asks

"I've been away for two weeks. Where was I with the order list, and what happens after it?"

## The reply

```
Where you are: the spec and tasks are done, and 1 of 2 items is built.
Next: build the second item with mvp-builder.
Needs your answer: does the order of the later phases below suit you?

## Where you are

- 1. Shape the idea (idea-clarifier): IDEA_BRIEF.md, Final
- 2. Check it is worth building, optional (idea-check): IDEA_CHECK.md, not used (optional)
- 3. Write the spec (brief-to-spec): SPEC.md, Final
- 4. Pick the build tools, optional (tech-picker): decisions/, 1 Decided
- 5. Plan the screens, optional (screen-flow): SCREENS.md, not used (optional)
- 6. Design the system, optional (system-design): DESIGN.md, not used (optional)
- 7. Split into tasks (build-planner): TASKS.md, Final
- 8. Build, at most 3 items at a time (mvp-builder): build marks in IDEA_BRIEF.md, 1 of 2 built

Next: mvp-builder, because 1 of 2 first-version items built so far; it continues with the next one.
```

Then two sentences: "Taking orders in one place is built. Seeing what to bake each day is next, and its tasks are already in TASKS.md." After that, the draft phases, with each `Why this order:` as `Suggestion (your call):`.

## The person answers

"Yes, that order works. Text messages first, then the money things, then the second shop."

## The roadmap after they accept it

```
# ROADMAP: Bakery order list

Roadmap status: Final
Source brief: IDEA_BRIEF.md, status Final
Current phase: P1
Last updated: 2026-12-22

## Where you are

- 1. Shape the idea (idea-clarifier): IDEA_BRIEF.md, Final
- 2. Check it is worth building, optional (idea-check): IDEA_CHECK.md, not used (optional)
- 3. Write the spec (brief-to-spec): SPEC.md, Final
- 4. Pick the build tools, optional (tech-picker): decisions/, 1 Decided
- 5. Plan the screens, optional (screen-flow): SCREENS.md, not used (optional)
- 6. Design the system, optional (system-design): DESIGN.md, not used (optional)
- 7. Split into tasks (build-planner): TASKS.md, Final
- 8. Build, at most 3 items at a time (mvp-builder): build marks in IDEA_BRIEF.md, 1 of 2 built

Next: mvp-builder, because 1 of 2 first-version items built so far; it continues with the next one.

## Phases

### P1. First version

Items:
- Take an order in one place (built: 2026-12-08)
- See what to bake each day (not built yet)

### P2. Tell customers when an order is ready

Items:
- a text message when an order is ready
Why this order: its revisit point comes first, right after the first version, and it builds on the order list. (you accepted my suggestion)
Revisit when: after the first version is done (from brief)

### P3. Money

Items:
- taking payments
- monthly sales totals
Why this order: both need a month of real orders in the list, and the totals are more useful once payments are recorded. (you accepted my suggestion)
Revisit when: after one month of use (from brief)

### P4. Second shop

Items:
- orders for the second shop
Why this order: it waits for the second shop to open, which is the latest revisit point. (you accepted my suggestion)
Revisit when: when the second shop opens in spring (from brief)

## Not doing

- a customer-facing order page (from brief: orders stay by phone and in person)
```

Notes on what makes this work:

- "Where you are" is the script's output pasted unchanged. idea-check, screen-flow, and system-design show as `not used (optional)`, not as missing, because the baker skipped them on purpose.
- There is one `Next:` line and it names one skill. The reason says what the files show, in plain words.
- P1 copies the brief's items and build marks; it adds nothing.
- Each later phase has only a name, items, why it comes there, and its revisit point. No screens, tasks, or dates: those come when the phase starts.
- Payments and totals share a phase because they share a revisit point and one needs the other. A phase holds about as many items as one build round.
- When "See what to bake each day" is built, `Next:` becomes idea-clarifier for a check-in. Only after that check-in brings the text message into the brief's first version does `Current phase:` become P2.
