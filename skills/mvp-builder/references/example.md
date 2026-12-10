# Worked example: one item, from choice to tick

This example follows one round of the build for a small bakery order list. It shows the shape of each reply, not exact words to copy. The person's own words, items, and tools will differ.

## The brief (excerpt)

```
First version includes (up to 3 outcomes unless you chose more, each with its supporting requirements and how you'll know it's done):
1. Take an order in one place (you said)
   - name, phone, pickup date, and items for each order
   Done when: every order from this week is in one list instead of on paper
2. See what to bake each day (you said)
   - today's orders with their items
   Done when: each morning I can see today's orders and their items

Later, not now (with when to revisit):
- taking payments (later: revisit after one month of use)

Not doing (and why): a customer-facing order page (you said: orders stay by phone and in person)

Main risk (what could stop the first version, and how the plan checks it): The helper may keep using paper; step 2 has both of us use the list for a week. (you accepted my suggestion)
```

The spec says: a web page on the shop tablet and the baker's phone, orders kept in a free hosted spreadsheet-style database, no sign-in beyond a shared link.

## First reply (Step 1 and Step 2)

> Goal: every order for the week in one list that you and your helper can both see.
>
> First version:
> 1. Take an order in one place: not built yet
> 2. See what to bake each day: not built yet
>
> How it will be built: a web page that opens on the shop tablet and your phone, saving orders to the free database named in your spec (from SPEC.md).
>
> Suggestion (your call): build "Take an order in one place" first. Item 2 needs orders to exist before it can show them, and using the list for a week is how your plan checks the main risk.
>
> One question: what do you want the folder for the code to be called? If you don't mind, I'll use `bakery-orders`.

Why item 1: it is a dependency of item 2 (rule 2 of Step 2), and it also checks the main risk (rule 3). The reply names that reason in one line.

## The hand-over (Step 5)

> I built the order page for "Take an order in one place".
>
> To try it:
> 1. In the `bakery-orders` folder, run `npm start`.
> 2. Open http://localhost:3000 on this computer.
> 3. Choose "New order", fill in a name, phone, pickup date, and two items, and save.
>
> What I checked: adding an order shows it at the top of the list; an order with no phone number still saves and shows "no phone" (your spec's edge case E1.2); the page fits a phone-sized screen.
> What I couldn't check: how it looks on your shop tablet. Please open it there too.
>
> Try this: enter this week's orders from your paper list. Are they all in one list instead of on paper?

The reply ends with the "Done when" line as a check, and waits.

## A scope request in the middle

The person replies: "Works! Can it also text the customer when the order is ready? Should be quick."

> Text messages aren't part of the first version, so I won't build them now. I've added them to Later, not now in your brief, and in your spec's Out of scope, so the idea isn't lost.
>
> Since the order list works for you, I've ticked "Take an order in one place" in your brief. 1 of 2 built.
>
> Suggestion (your call): build "See what to bake each day" next; it is the only item left.

The brief now has:

```
1. Take an order in one place (you said) (built: 2026-12-08)
```

```
Later, not now (with when to revisit):
- taking payments (later: revisit after one month of use)
- a text message to the customer when an order is ready (later: asked for during the build on 2026-12-08; revisit after the first version is done)
```

Notes:

- "Works!" is the person's confirmation that the "Done when" check passed, so the item is ticked. If they had only said "nice" without trying it, ask them to try the check first.
- "Should be quick" doesn't change the answer. Scope is decided by the brief, not by size.
- If they had asked for a page where customers order online, that is in "Not doing". The reply would say: "You decided to leave out a customer order page because orders stay by phone and in person, so I won't build it. If that has changed, you can update your brief and I'll build what it says."

## If they insist

The person: "Come on, it's one message. Just add it."

> I understand it looks small. It still isn't in your first version, and adding pieces mid-build is the usual reason a first version doesn't get finished. If text messages matter more to you than "See what to bake each day", you can swap them in your brief (idea-clarifier can help with that), and then I'll build it. Otherwise, shall I start on the daily list?

This is the last time the reply argues the point. If the person still pushes, carry on with the current item or offer to pause.
