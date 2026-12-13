# SCREENS: Bakery order list

Screens status: Final
Next: build-planner, to split the spec and these screens into tasks.
Source spec: SPEC.md, status Final
Source brief: IDEA_BRIEF.md, status Final
Last updated: 2026-12-10

## Start

- The baker: SC1 Sign in, then SC2 Order list
- The helper: SC1 Sign in, then SC2 Order list

## Navigation

- SC1 -> SC2: sign in
- SC2 -> SC3: choose "New order"
- SC2 -> SC4: choose "Today"
- SC3 -> SC2: save, or cancel
- SC4 -> SC2: go back to all orders

```mermaid
flowchart TD
  start([Start])
  SC1["SC1. Sign in"]
  SC2["SC2. Order list"]
  SC3["SC3. New order"]
  SC4["SC4. Today"]
  start -->|"The baker, The helper"| SC1
  SC1 -->|"sign in"| SC2
  SC2 -->|"choose 'New order'"| SC3
  SC2 -->|"choose 'Today'"| SC4
  SC3 -->|"save, or cancel"| SC2
  SC4 -->|"go back to all orders"| SC2
```

## Screens

### SC1. Sign in

Who sees it: The baker, The helper
Covers: From spec: Sign-in and access
Shows: places for the account name and password, and a "Sign in" choice.
Actions:
- Sign in -> SC2
Error states:
- Wrong account name or password: the screen says sign-in failed and keeps the name filled in. (you accepted my suggestion)

### SC2. Order list

Who sees it: The baker, The helper
Covers: S1.1, S1.2, E1.2
Shows:
- Every order, grouped under its pickup date.
- For each order: name, phone, and items.
- "no phone" on an order saved without one (E1.2).
- "New order" and "Today" choices.
Actions:
- Choose "New order" -> SC3
- Choose "Today" -> SC4
Empty state: the list says "No orders yet" and still shows "New order". (you accepted my suggestion)

### SC3. New order

Who sees it: The baker, The helper
Covers: S1.1, S1.2, E1.1
Shows: places for name, phone, pickup date, and items, with "Save" and "Cancel".
Actions:
- Save -> SC2: the order appears under its pickup date.
- Cancel -> SC2: nothing is saved.
Error states:
- E1.1 Pickup date in the past: the form says so and does not save.
- No item entered: the form asks for at least one item. (you accepted my suggestion)

### SC4. Today

Who sees it: The baker, The helper
Covers: S2.1, E2.1
Shows:
- Today's orders, each with its items.
- Orders marked done, at the bottom.
Actions:
- Mark an order done (the baker only) -> stays here: the order moves to the bottom.
- Go back to all orders -> SC2
Empty state: E2.1 the page says "No orders for today".

## Decision log

Rejected or replaced: a separate screen for each order's details (you said: the list shows enough for now)
