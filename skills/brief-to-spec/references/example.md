# Example: one first-version item, from brief to spec

This shows the level of detail to aim for. It is an example only; never copy its content into a real spec.

## From the brief

```
Who it is for: me (the baker) and my one part-time helper
First version includes:
1. Take an order in one place (you said)
   - customer name, phone, pickup date, what they ordered
   Done when: every order from this week is in one list instead of on paper
Constraints: time 3 evenings a week, money up to 10 a month, people only me and Ana
```

## In the spec

```
### F1. Take an order in one place

Covers brief "Done when": every order from this week is in one list instead of on paper

User stories:
- S1.1 As the baker, I want to add an order with the customer's name, phone, pickup date, and items, so that I stop writing orders on paper. (from brief)
- S1.2 As the helper, I want to add an order while the baker is busy, so that phone orders are not lost. (you said)
- S1.3 As the baker, I want to see all orders in one list sorted by pickup date, so that I know what to bake each day. (from brief)

Flow:
1. Open the order list.
2. Choose "New order".
3. Enter name, phone, pickup date, and items.
4. Save; the order appears in the list under its pickup date.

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
```

Notes on what makes this work:

- Every story serves F1 and nothing beyond the brief. Payment, which the person mentioned under Later, is not here.
- Each criterion is a check anyone can do with the finished thing. AC1.4 covers the brief's "Done when".
- E1.4 is a product decision, so it is asked, not decided.
- No code, schema, or screen design appears. The fields are named in plain words.
