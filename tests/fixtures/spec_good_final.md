# SPEC: Bakery order list

Spec status: Final
Source brief: IDEA_BRIEF.md, status Final
Last updated: 2026-12-09

## Goal

Stop losing phone and counter orders by keeping every order in one list. (from brief)
Done looks like: every order for the week is in one list that both of us can see. (from brief)
Constraints: time 3 evenings a week, no deadline, money up to 10 USD a month, people the baker and the helper (from brief)

## People and roles

- The baker: adds, changes, and marks orders done; sees everything. (from brief)
- The helper: adds and views orders. (from brief)

## First version

### F1. Take an order in one place

Covers brief "Done when": every order from this week is in one list instead of on paper

User stories:
- S1.1 As the baker, I want to add an order with the customer's name, phone, pickup date, and items, so that I stop writing orders on paper. (from brief)
- S1.2 As the helper, I want to add an order while the baker is busy, so that phone orders are not lost. (you said)

Flow:
1. Open the order list.
2. Choose "New order".
3. Enter name, phone, pickup date, and items.
4. Save.

Acceptance criteria:
- AC1.1 Given the order form, when I enter a name, phone, pickup date, and at least one item and save, then the order appears in the list under that date.
- AC1.2 Given the helper is signed in, when the helper saves an order, then the baker sees it in the list without doing anything else.
- AC1.3 Given all of this week's paper orders were entered, when I open the list, then every one of them is there.

Edge cases:
- E1.1 Pickup date in the past: the form says the date has passed and does not save until it is changed. (you accepted my suggestion)
- E1.2 Missing phone number: the order saves, and the list marks it "no phone". (you said)

### F2. See what to bake each day

Covers brief "Done when": each morning I can see today's orders and their items

User stories:
- S2.1 As the baker, I want to see today's orders with their items, so that I know what to bake. (from brief)

Acceptance criteria:
- AC2.1 Given orders for today and tomorrow, when I open "Today", then only today's orders are shown.
- AC2.2 Given an order is marked done, when I open "Today", then it is shown as done at the bottom.

Edge cases:
- E2.1 No orders today: the page says "No orders for today". (you accepted my suggestion)

## Rules that apply everywhere

- Only the baker and the helper can see orders. (from brief)
- Works on a phone and on the shop computer. (from brief)

## How it will be built

Who builds it: the baker, with an AI coding assistant. (you said)
Platform: a website that works on phones and computers. (you accepted my suggestion)
Sign-in and access: two personal accounts, baker and helper. (you accepted my suggestion)
Data it keeps: customers (name, phone) and orders (customer, pickup date, items, status). Kept for one year. (you said)
Integrations: Not needed: no payments or messages in the first version. (you said)
Stack: a widely used web framework with a hosted database, chosen for its documentation. (you accepted my suggestion)
Hosting: a hosting service with a free plan. (you accepted my suggestion)
Running cost per month: 0 on the free plan (checked: provider pricing page, 2026-12-09)

## Build rules

Always: keep customer phone numbers visible only to signed-in users.
Ask first: adding any paid service; adding a feature not listed above.
Never: put phone numbers in logs; delete orders without asking.

## Out of scope

Later, not now: taking payments (revisit after one month of use)
Not doing: a customer-facing order page (you said: orders stay by phone and in person)

## Assumptions and main risk

Assumptions: the helper will enter phone orders during the shift.
Main risk: the helper may keep using paper when busy; the first week checks that every order is in the list.

## Open questions

Open decisions: None
Suggestions not yet accepted: None
Still to research: None

## Decision log

Rejected or replaced: a shared spreadsheet (you chose a website with accounts)
