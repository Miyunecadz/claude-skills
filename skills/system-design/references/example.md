# Example: one first-version item, from spec to design

This shows the level of detail to aim for. It is an example only; never copy its content into a real design.

The situation: the bakery spec from brief-to-spec, first-version item F1. The brief's size is Small, so the skill would normally offer to skip this step. The baker ran `/miyunecadz-skills:system-design` by name, so it ran. The baker builds with an AI coding assistant and wants the design as instructions the assistant can follow. A developer friend reviews it.

## From the spec

```
### F1. Take an order in one place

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

Who builds it: the baker, with an AI coding assistant. (you said)
Platform: a website that works on phones and computers. (you accepted my suggestion)
Sign-in and access: two personal accounts, baker and helper. (you accepted my suggestion)
Data it keeps: customers (name, phone) and orders (customer, pickup date, items, status). Kept for one year. (you said)
Stack: a widely used web framework with a hosted database, chosen for its documentation. (you accepted my suggestion)
```

## One design choice, as offered

AC1.3 says the baker sees the helper's order "without doing anything else". That can mean three different things technically, so the skill offered it as a choice:

```
How a new order reaches the other person's screen:

A. Reload on open, plus a refresh button. The list is fetched each time the page opens.
   Simplest; no extra parts. The baker must open or refresh the list to see a new order.
B. Polling. The open list asks the server for changes every 30 seconds.
   New orders appear by themselves within 30 seconds. More requests, still no extra parts.
C. Live updates over a socket. The server pushes each new order to open lists.
   Instant. Adds a connection type the free host may limit, and more to build and test.

Suggestion (your call): A. AC1.3 is met when the baker opens the list, and the baker checks
the list before baking, not all day. Move to B if the baker says orders get missed.
```

The developer friend asked whether B costs more on the free plan. The skill said the request count was `Unknown:` and that B could wait. The choice stayed open, so the design below is a Draft.

## In the design

~~~~
# DESIGN: Bakery order list

Design status: Draft
Source spec: SPEC.md, status Draft
Source screens: none
Builder: the baker, with an AI coding assistant
Last updated: 2026-12-10

## Overview

A website the baker and the helper open on a phone or the shop computer. The browser pages (C1) call one server (C2) over HTTPS. The server checks sign-in, validates orders, and keeps all data in the hosted database (C3).

```mermaid
flowchart LR
  C1[C1 Web pages] -- I1, I2, I3 --> C2[C2 Order server]
  C2 -- I4 --> C3[(C3 Hosted database)]
```

## Components

### C1. Web pages

Job: shows the sign-in page, the order form, and the order list, and sends what people enter to C2.
Covers: F1, S1.1, S1.2, S1.3, AC1.1, AC1.2, AC1.3, AC1.4, E1.1, E1.2, E1.3
Talks to: C2 through I1, I2, I3
Built with: the web framework chosen in the spec, pages rendered on the server (from spec)

### C2. Order server

Job: checks who is signed in, validates orders, and reads and writes them.
Covers: F1, S1.1, S1.2, S1.3, AC1.1, AC1.2, AC1.3, AC1.4, E1.1, E1.3
Talks to: C1, C3 through I4
Built with: the web framework chosen in the spec (from spec)

### C3. Hosted database

Job: keeps accounts, customers, orders, and order items.
Covers: F1
Talks to: None
Built with: the hosted database chosen in the spec (from spec)

## Interfaces

### I1. Sign in

Between: C1 and C2
Kind: HTTP endpoint
Contract:
- Request: POST /session, body { email: string, password: string }
- Response: 200, body { role: "baker" or "helper" }, and a session cookie (HttpOnly, Secure)
Errors:
- (technical): wrong email or password -> 401, body { error: "sign_in_failed" }

### I2. Create an order

Between: C1 and C2
Kind: HTTP endpoint
Contract:
- Request: POST /orders, body { customerName: string, phone: string or null, pickupDate: date, items: list of { name: string, quantity: integer, 1 or more }, confirmDuplicate: boolean, optional }
- Response: 201, body { order: Order as D3, with its customer (D2) and items (D4) }
Errors:
- E1.1: pickupDate before today in the shop's time zone -> 422, body { error: "pickup_date_past", field: "pickupDate" }
- E1.2: phone empty or missing -> not an error; the order saves with phone null and C1 marks it "no phone"
- E1.3: same customer, pickupDate, and items as an existing order, and confirmDuplicate is not true -> 409, body { error: "possible_duplicate", existingOrderId: UUID }; C1 shows the warning and resends with confirmDuplicate: true if the person saves anyway
- E1.4: no connection -> open in the spec; see "Spec changes needed"
- (technical): no items -> 422, body { error: "no_items" }; not signed in -> 401

### I3. List orders

Between: C1 and C2
Kind: HTTP endpoint
Contract:
- Request: GET /orders?from={date}, from defaults to today
- Response: 200, body { orders: list of Order as D3 with customer and items }, sorted by pickupDate, earliest first
Errors:
- (technical): not signed in -> 401

### I4. Order storage

Between: C2 and C3
Kind: outside API
Contract:
- Input: reads and writes of D1, D2, D3, and D4 through the database service's client library
- Output: the stored rows, or a failure C2 turns into an error
Errors:
- (technical): database unreachable -> C2 answers 503 and C1 shows "Could not save, try again"

## Data model

### D1. Account

Fields:
- id: UUID, required
- email: string, unique, required
- passwordHash: string, required
- role: "baker" or "helper", required
Relations: creates many D3
Owned by: C2
Kept for: while the person works at the shop (you said)

### D2. Customer

Fields:
- id: UUID, required
- name: string, required
- phone: string, optional
Relations: has many D3
Owned by: C2
Kept for: one year (from spec)

### D3. Order

Fields:
- id: UUID, required
- customerId: D2 id, required
- pickupDate: date, required
- status: "open" or "done", required
- createdBy: D1 id, required
- createdAt: timestamp with time zone, required
Relations: belongs to one D2; has one or more D4; created by one D1
Owned by: C2
Kept for: one year (from spec)

### D4. Order item

Fields:
- id: UUID, required
- orderId: D3 id, required
- name: string, required
- quantity: integer, 1 or more, required
Relations: belongs to one D3
Owned by: C2
Kept for: as long as its order (from spec)

## Access and security

Roles:
- The baker: create and list orders (from spec)
- The helper: create and list orders (from spec)
Sign-in: email and password, with a session cookie that lasts 30 days (you accepted my suggestion)
Secrets: the database credentials and the session key live in the host's secret settings, never in the code repository (you accepted my suggestion)
Personal data: customer names and phone numbers; only signed-in accounts can read them, and they never appear in logs (you accepted my suggestion)

## Limits and operations

Volumes: Unknown: the spec gives no order count; asked the baker
Speed: Not needed: no target in the spec (you said)
Backups: Unknown: whether the database's free plan includes daily backups
Uptime: Not needed: used during shop hours only (you said)
Logging: method, path, status, and time taken for each request, never request bodies (you accepted my suggestion)

## Coverage

- F1: C1, C2, C3, I2, I3
- AC1.1: C1, C2, I2, I3
- AC1.2: C1, C2, I3
- AC1.3: C1, C2, I1, I2, I3
- AC1.4: C1, C2, I3
Not covered: None

## Open questions

Open decisions: E1.4, whether orders must be taken offline (a spec decision)
Suggestions not yet accepted: how new orders reach the other person (see Decision log)
Waiting on tech-picker: None
Spec changes needed: decide E1.4; if orders must be taken offline, C1 needs local storage and a sync interface, which adds about a third more work
Still to research: whether the database's free plan includes daily backups, on its plan docs page

## Decision log

Choices:
- Shape: server-rendered pages and one server, not a separate single-page app (you accepted my suggestion). Weighed: a single-page app with a JSON API; serverless functions.
- Duplicates (E1.3): the server detects them and returns 409, and the form resends with confirmDuplicate (you said). Weighed: checking only in the browser.
- New orders reach the other person: Suggestion (your call): reload on open, plus a refresh button. Weighed: polling every 30 seconds; live updates over a socket.
Rejected or replaced: a single-page app with a JSON API (more parts than one item needs)
~~~~

## What the skill told the person

Above the design, three short lines: what is decided (three components, four interfaces, four entities), what needs an answer now (the refresh choice), and what waits on the spec (E1.4). Then, for brief-to-spec, because the skill never edits the spec:

```
Changes the spec needs, to take to brief-to-spec:
1. E1.4: decide whether orders must be taken offline. If yes, the design gains local storage in C1 and a sync interface.
2. Rules that apply everywhere: an order count per week, so "Volumes" can be filled in.
```

## Notes on what makes this work

- Every component, interface, and entity traces to F1 or to a build line in the spec. Nothing serves an item that is not there.
- `Built with:` repeats the spec's choices. The design did not pick a framework or a database product; that would go to tech-picker.
- Each `Errors:` bullet cites the edge case it handles. Errors the spec does not mention, such as a wrong password, are marked `(technical)` instead of being turned into new product behaviour.
- E1.4 is a product decision, so it goes back to the spec through the person, not into the design as a guess.
- The developer's own idea for duplicates is recorded as `(you said)`, with what it was weighed against.
- Contracts give types and status codes, not code. There is no SQL, no route handler, and no configuration.
