# TASKS: Bakery order list

Tasks status: Final
Source spec: SPEC.md, status Final
Source brief: IDEA_BRIEF.md
Builder: the baker, with an AI coding assistant
Time available: 3 evenings a week, about 2 hours each
Last updated: 2026-12-09

## Order at a glance

1. T1 Put an empty starting page online (45 min)
2. T2 Connect the order storage (45 min)
3. T3 Set up the baker and helper accounts (60 min)
4. T4 Save an order from a form and show it in a list (60 min)
5. T5 Refuse pickup dates in the past (20 min)
6. T6 Save orders without a phone and mark them (20 min)
7. T7 Let the helper add orders the baker sees (30 min)
8. T8 Check F1 with this week's paper orders (45 min)
9. T9 Show only today's orders on a Today page (45 min)
10. T10 Mark orders done and move them to the bottom (30 min)
11. T11 Check F2 on a real morning (20 min)

Total: 11 tasks, about 7 hours. At 3 evenings a week of about 2 hours, a little over one week.
First task: T1
Main risk checked by: T8, where every paper order of the week goes into the list; if the helper still uses paper, it shows here.

## Tasks

### T1. Put an empty starting page online

Epic: Setup
Type: Task
Covers: Setup: a website on a hosting service with a free plan
Depends on: None
Estimate: 45 min
Do: Create the starting project with the chosen web framework and publish it on the hosting service's free plan.
Done check: Open the site address on a phone and on the shop computer and see the starting page on both.
Status: To do

### T2. Connect the order storage

Epic: Setup
Type: Task
Covers: Setup: a hosted database
Depends on: T1
Estimate: 45 min
Do: Connect the site to the hosted database and keep one sample order in it.
Done check: The sample order's customer name shows on the starting page after a reload.
Status: To do

### T3. Set up the baker and helper accounts

Epic: Setup
Type: Task
Covers: Setup: two personal accounts, baker and helper
Depends on: T1
Estimate: 60 min
Do: Add sign-in with two accounts, one for the baker and one for the helper, and keep every page except sign-in behind it.
Done check: Signed out, the site shows only the sign-in page; signed in as either person, it shows the starting page.
Status: To do

### T4. Save an order from a form and show it in a list

Epic: F1. Take an order in one place
Type: Story
Covers: S1.1, AC1.1
Depends on: T2
Estimate: 60 min
Do: Add a "New order" form with customer name, phone, pickup date, and items, and a page listing saved orders grouped by pickup date.
Done check: Given the order form, when I enter a name, phone, pickup date, and one item and save, then the order appears in the list under that date.
Status: To do

### T5. Refuse pickup dates in the past

Epic: F1. Take an order in one place
Type: Story
Covers: E1.1
Depends on: T4
Estimate: 20 min
Do: When the pickup date is before today, the form shows "This date has passed" and does not save.
Done check: Enter yesterday's date and save: the message appears and the order is not in the list. Change it to tomorrow: it saves.
Status: To do

### T6. Save orders without a phone and mark them

Epic: F1. Take an order in one place
Type: Story
Covers: E1.2
Depends on: T4
Estimate: 20 min
Do: Let the form save with the phone empty, and show "no phone" next to those orders in the list.
Done check: Save an order with no phone: it appears in the list marked "no phone".
Status: To do

### T7. Let the helper add orders the baker sees

Epic: F1. Take an order in one place
Type: Story
Covers: S1.2, AC1.2
Depends on: T3, T4
Estimate: 30 min
Do: Allow the helper's account to open the form and save orders into the same list the baker sees.
Done check: Given the helper is signed in, when the helper saves an order, then the baker sees it in the list after reopening it.
Status: To do

### T8. Check F1 with this week's paper orders

Epic: F1. Take an order in one place
Type: Task
Covers: F1, AC1.3
Depends on: T5, T6, T7
Estimate: 45 min
Do: Enter every paper order from this week, then go through AC1.1 to AC1.3 and E1.1 to E1.2 once more.
Done check: Every paper order from this week is in the list, and each check for F1 gives the result the spec says.
Status: To do

### T9. Show only today's orders on a Today page

Epic: F2. See what to bake each day
Type: Story
Covers: S2.1, AC2.1, E2.1
Depends on: T4
Estimate: 45 min
Do: Add a Today page that lists only orders with today's pickup date and their items, and says "No orders for today" when there are none.
Done check: Given orders for today and tomorrow, when I open Today, then only today's orders show. With none for today, the page says "No orders for today".
Status: To do

### T10. Mark orders done and move them to the bottom

Epic: F2. See what to bake each day
Type: Story
Covers: AC2.2
Depends on: T9
Estimate: 30 min
Do: Add a way to mark an order done on the Today page; done orders are shown as done, below the others.
Done check: Given an order is marked done, when I open Today, then it shows as done at the bottom.
Status: To do

### T11. Check F2 on a real morning

Epic: F2. See what to bake each day
Type: Task
Covers: F2
Depends on: T8, T10
Estimate: 20 min
Do: On a baking morning, use only the Today page to see what to bake, and go through AC2.1, AC2.2, and E2.1.
Done check: The baker can say what to bake today from the Today page alone, and each check for F2 gives the result the spec says.
Status: To do

## Coverage

- AC1.1: T4
- AC1.2: T7
- AC1.3: T8
- E1.1: T5
- E1.2: T6
- AC2.1: T9
- AC2.2: T10
- E2.1: T9
Not covered: None

## Open questions

Open decisions: None
Suggestions not yet accepted: None

## Tracker

Destination: TASKS.md only
Created: None
