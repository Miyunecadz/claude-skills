# Example: one spec item broken into tasks

This shows the size and wording to aim for. It is an example only; never copy its content into a real task list.

## From the spec

```
Who builds it: the baker, with an AI coding assistant. (you said)
Platform: a website that works on phones and computers.
Sign-in and access: two personal accounts, baker and helper.

### F1. Take an order in one place

Covers brief "Done when": every order from this week is in one list instead of on paper

User stories:
- S1.1 As the baker, I want to add an order with the customer's name, phone, pickup date, and items, so that I stop writing orders on paper. (from brief)
- S1.2 As the helper, I want to add an order while the baker is busy, so that phone orders are not lost. (you said)

Acceptance criteria:
- AC1.1 Given the order form, when I enter a name, phone, pickup date, and at least one item and save, then the order appears in the list under that date.
- AC1.2 Given the helper is signed in, when the helper saves an order, then the baker sees it in the list without doing anything else.
- AC1.3 Given all of this week's paper orders were entered, when I open the list, then every one of them is there.

Edge cases:
- E1.1 Pickup date in the past: the form says the date has passed and does not save until it is changed. (you accepted my suggestion)
- E1.2 Missing phone number: the order saves, and the list marks it "no phone". (you said)
```

## In the task list

Setup tasks T1 to T3 (project running on the hosting service, database connected, two sign-in accounts) come first and are not shown.

```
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
Done check: Given the helper is signed in on a phone, when the helper saves an order, then the baker sees it on the shop computer after reopening the list.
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
```

Notes on what makes this work:

- T4 is the thinnest slice a person can try. Form and list are together because neither can be checked alone.
- Each edge case is its own short task with its own check, so a failure points at one thing.
- T7 depends on T3 (accounts) as well as T4: dependencies name every task whose result is needed, not just the previous one.
- T8 closes the item against the brief's "Done when", using the person's real data.
- No task has code, and every "Do" line names things the way the spec does.
- If T4 had felt like more than an hour for this builder, it would split into "show a list of orders" (with two typed-in sample orders) and "add orders from a form", each checkable.
