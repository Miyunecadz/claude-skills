# Example: one spec item turned into screens

This shows the level of detail to aim for. It is an example only; never copy its content into a real SCREENS.md. Item F1 is the one from brief-to-spec's own example, so the IDs match.

## From the spec

```
# SPEC: Bakery order list

Spec status: Draft

## People and roles

- The baker: adds, changes, and marks orders done; sees everything. (from brief)
- The helper: adds and views orders. (from brief)

## First version

### F1. Take an order in one place

Covers brief "Done when": every order from this week is in one list instead of on paper

User stories:
- S1.1 As the baker, I want to add an order with the customer's name, phone, pickup date, and items, so that I stop writing orders on paper. (from brief)
- S1.2 As the helper, I want to add an order while the baker is busy, so that phone orders are not lost. (you said)
- S1.3 As the baker, I want to see all orders in one list sorted by pickup date, so that I know what to bake each day. (from brief)

Acceptance criteria:
- AC1.1 Given the order form, when I enter a name, phone, pickup date, and at least one item and save, then the order appears in the list under that date.
- AC1.2 Given orders for several dates, when I open the list, then orders are sorted by pickup date, earliest first.
- AC1.3 Given the helper is signed in, when the helper saves an order, then the baker sees it in the list without doing anything else.
- AC1.4 Given all of this week's paper orders were entered, when I open the list, then every one of them is there.

Edge cases:
- E1.1 Pickup date in the past: the form says the date has passed and does not save until it is changed. (you accepted my suggestion)
- E1.2 Missing phone number: the order saves, and the list marks it "no phone". (you said)
- E1.3 Same customer, same date, same items entered twice: the form warns "this looks like a duplicate" and lets the person save anyway. (you accepted my suggestion)
- E1.4 No internet in the shop: Unknown: whether orders must be taken offline. Asked as an open decision.

## How it will be built

Sign-in and access: two personal accounts, baker and helper. (you accepted my suggestion)
```

## In SCREENS.md

```
# SCREENS: Bakery order list

Screens status: Draft
Source spec: SPEC.md, status Draft
Source brief: IDEA_BRIEF.md, status Final
Last updated: not recorded

## Start

- The baker: SC1 Sign in, then SC2 Order list
- The helper: SC1 Sign in, then SC2 Order list

## Screens

### SC1. Sign in

Who sees it: The baker, The helper
Covers: From spec: Sign-in and access
Shows: a place for the account name and the password, and a "Sign in" choice.
Actions:
- Sign in -> SC2
Empty state: Not needed: a form is never empty.
Error states:
- Suggestion (your call): Wrong account name or password: the screen says the sign-in did not work and lets the person try again.
Reached from: Start

### SC2. Order list

Who sees it: The baker, The helper
Covers: S1.2, S1.3, AC1.2, AC1.3, AC1.4, E1.2
Shows:
- Every order, sorted by pickup date, earliest first, grouped under each date.
- For each order: the customer's name, phone, and items.
- An order saved without a phone is marked "no phone" (E1.2).
- A "New order" choice.
Actions:
- Choose "New order" -> SC3
Empty state: Suggestion (your call): the list says "No orders yet" and still shows the "New order" choice.
Error states: None
Reached from: SC1, SC3

### SC3. New order

Who sees it: The baker, The helper
Covers: S1.1, S1.2, AC1.1, E1.1, E1.3
Shows: places for the customer's name, phone, pickup date, and items, with "Save" and "Cancel" choices.
Actions:
- Save -> SC2: the order appears in the list under its pickup date.
- Save anyway, after the duplicate warning -> SC2: the second order is kept.
- Cancel -> SC2: nothing is saved.
Empty state: Not needed: a form is never empty.
Error states:
- E1.1 Pickup date in the past: the form says the date has passed and does not save until the date is changed.
- E1.3 Same customer, date, and items as an order already saved: the form says "this looks like a duplicate" and offers "Save anyway".
Reached from: SC2

## Navigation

- SC1 -> SC2: sign in
- SC2 -> SC3: choose "New order"
- SC3 -> SC2: save, save anyway, or cancel

## Coverage

- S1.1: SC3
- S1.2: SC2, SC3
- S1.3: SC2
Not covered: None

## Open questions

Open decisions: E1.4, what the list and the form do with no internet. The spec leaves it Unknown, so it is settled in the spec with brief-to-spec first, then added here.
Suggestions not yet accepted: the wrong-password message on SC1; the empty list message on SC2.
Spec changes needed: 1. Once accepted, the wrong-password message on SC1 needs an edge case under F1 in the spec (brief-to-spec).

## Decision log

Rejected or replaced: None
```

Notes on what makes this work:

- Every screen serves a spec ID, or a spec line for sign-in. No screen adds a feature, and there is no Today page, because that is not in F1.
- Each action says where it leads. "Save" goes back to the list and says what the person sees there, which is AC1.1 in plain words.
- Error states cite the spec's `E` IDs. The wrong-password message is not in the spec, so it stays a suggestion until the person accepts it, and then goes to the spec too.
- E1.2 is not an error. It changes what the list shows, so it is under `Shows:` and cited in `Covers:`.
- E1.4 is still an open decision in the spec, so the file stays Draft and the question goes back to brief-to-spec. screen-flow does not decide product behaviour the spec left open.
- Nothing describes colours, fonts, layout, or code. A beginner can read each screen and know what they will see and what they can do.
