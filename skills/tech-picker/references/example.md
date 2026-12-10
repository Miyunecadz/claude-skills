# Example: a finished decision record

This shows the length and level of detail to aim for. It is an example only. The products are made up and the prices are invented, so never copy its content or numbers into a real record.

The situation: a baker's SPEC.md has `Data it keeps: Not decided yet`. The baker built a website once with a website builder, has 3 evenings a week, can spend up to 10 USD a month, and uses a Windows laptop and an Android phone. The helper, Ana, adds orders from her own phone.

```
# Decision: Where should the order list's data live?

Decision status: Decided
Area: Data it keeps
For: Bakery order list
Source: SPEC.md
Date: 2026-12-09
Replaces: None

## What it must do

- F1: keep every order (customer name, phone, pickup date, items) in one list (from spec)
- F1: the baker and Ana both add orders from their phones (from spec)
- About 40 orders a week (from spec)
- Customer phone numbers stay private to the baker and Ana (from spec)

## About you

Skills: built one site with a website builder, no coding yet (you said)
Time: 3 evenings a week (from spec)
Money: up to 10 USD a month (from spec)
Devices: Windows laptop, Android phone (you said)

## Options

### A. SheetBase (shared spreadsheet with a form)

What it is: a spreadsheet the baker and Ana open in a browser, with a simple form for new orders.
Fits: nothing new to learn; works on both phones; 40 orders a week is far below its limits.
Costs: free for 2 editors (checked: sheetbase.example/pricing, 2026-12-09)
Limits: 10,000 rows on the free plan, about 4 years of orders at this pace (checked: sheetbase.example/pricing, 2026-12-09)
Drawback: sorting and reminders stay manual; anyone with edit access sees every phone number.

### B. TableKit (no-code database)

What it is: a database you set up by clicking, with phone-friendly forms and views.
Fits: separate views for the baker and Ana; reminders later without code.
Costs: free for 2 editors; 12 USD a month per editor for automations (checked: tablekit.example/pricing, 2026-12-09)
Limits: 1,000 records on the free plan, about 6 months of orders (checked: tablekit.example/pricing, 2026-12-09)
Drawback: the free plan fills up in about 6 months, and the paid plan is over the budget.

### C. A hosted database behind a small website

What it is: a database service plus a website built with an AI coding assistant.
Fits: full control and room to grow.
Costs: free plan with 500 MB of data (checked: hostdb.example/pricing, 2026-12-09)
Limits: free projects pause after 7 days without use (checked: hostdb.example/docs/pausing, 2026-12-09)
Drawback: weeks of learning before the first order is saved; more than 3 evenings a week can carry.

Left out: a phone app with its own storage, because F1 needs both phones to see the same list.

## Choice

Chosen: A. SheetBase (you accepted my suggestion)
Why: it meets F1 this week with skills the baker already has, at no cost, on the devices they own.
Gives up: B's private views and C's room to grow.
Revisit when: orders pass 150 a week, or reminders move from "Later, not now" into the first version.

## Facts checked

- SheetBase free plan allows 2 editors and 10,000 rows: sheetbase.example/pricing, checked 2026-12-09
- TableKit free plan allows 1,000 records: tablekit.example/pricing, checked 2026-12-09
- HostDB pauses free projects after 7 days without use: hostdb.example/docs/pausing, checked 2026-12-09

Still unknown: None

## For SPEC.md

Data it keeps: orders (customer name, phone, pickup date, items) in a SheetBase spreadsheet with an order form, shared with the baker and Ana (you accepted my suggestion) (record: decisions/0001-order-data.md)
Also affects: Stack (no code: the SheetBase spreadsheet and its order form); Hosting (Not needed: SheetBase hosts it); Running cost per month (0 on the free plan for 2 editors)
```
