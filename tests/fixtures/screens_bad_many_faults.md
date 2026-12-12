# SCREENS: Bakery order list

Screens status: Done
Source spec: SPEC.md, status Final
Source brief: IDEA_BRIEF.md, status Final
Last updated: 2026-12-10

## Start

- The baker: SC1 Sign in

## Screens

### SC1. Sign in

Who sees it: The baker, The helper
Covers: From spec: Sign-in and access
Shows: a place for the account name and the password.
Actions:
- Sign in -> SC2
Empty state: Not needed: a form is never empty.
Error states: None
Reached from: Start

### SC2. Order list

Who sees it: The baker, The helper
Covers: S1.1, S1.2
Shows: every order, grouped under its pickup date.
Actions:
- Go back -> SC1
Empty state: the list says "No orders yet".
Reached from: SC1

### SC3. Today

Who sees it: The baker
Covers: AC2.1
Shows: only today's orders.
Actions:
- Go back -> SC2
Empty state: E2.1 No orders today: the page says "No orders for today".
Error states: None
Reached from: SC2

## Navigation

- SC1 -> SC2: sign in
- SC2 -> SC1: go back
- SC3 -> SC2: go back

## Coverage

- S1.1: SC2
- S1.2: SC2
Not covered: S2.1

## Open questions

Open decisions: None
Suggestions not yet accepted: None
Spec changes needed: None
