# SCREENS: Bakery order list

Screens status: Final
Source spec: SPEC.md, status Final
Source brief: IDEA_BRIEF.md, status Final
Last updated: 2026-12-10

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
- Wrong account name or password: the screen says the sign-in did not work, keeps the account name filled in, and lets the person try again. (you accepted my suggestion)
Reached from: Start

### SC2. Order list

Who sees it: The baker, The helper
Covers: S1.1, S1.2, AC1.2, AC1.3, E1.2
Shows:
- Every order, grouped under its pickup date.
- For each order: the customer's name, phone, and items.
- An order saved without a phone is marked "no phone" (E1.2).
- A "New order" choice and a "Today" choice.
Actions:
- Choose "New order" -> SC3
- Choose "Today" -> SC4
Empty state: No orders yet: the list says "No orders yet" and still shows the "New order" choice. (you accepted my suggestion)
Error states: None
Reached from: SC1, SC3, SC4

### SC3. New order

Who sees it: The baker, The helper
Covers: S1.1, S1.2, AC1.1, E1.1
Shows: places for the customer's name, phone, pickup date, and items, with "Save" and "Cancel" choices.
Actions:
- Save -> SC2: the order appears in the list under its pickup date.
- Cancel -> SC2: nothing is saved.
Empty state: Not needed: a form is never empty.
Error states:
- E1.1 Pickup date in the past: the form says the date has passed and does not save until the date is changed.
- No item entered: the form says at least one item is needed and does not save. (you accepted my suggestion)
Reached from: SC2

### SC4. Today

Who sees it: The baker, The helper
Covers: S2.1, AC2.1, AC2.2, E2.1
Shows:
- Only today's orders, each with its items.
- Orders marked done are at the bottom, shown as done.
Actions:
- Mark an order done (the baker only) -> stays here: the order moves to the bottom, shown as done.
- Go back to all orders -> SC2
Empty state: E2.1 No orders today: the page says "No orders for today".
Error states: None
Reached from: SC2

## Navigation

- SC1 -> SC2: sign in
- SC2 -> SC3: choose "New order"
- SC2 -> SC4: choose "Today"
- SC3 -> SC2: save, or cancel
- SC4 -> SC2: go back to all orders

## Coverage

- S1.1: SC2, SC3
- S1.2: SC2, SC3
- S2.1: SC4
Not covered: None

## Open questions

Open decisions: None
Suggestions not yet accepted: None
Spec changes needed: None

## Decision log

Rejected or replaced: a separate screen for each order's details (you said: the list shows enough for the first version)
