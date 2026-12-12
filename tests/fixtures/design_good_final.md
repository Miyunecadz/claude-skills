# DESIGN: Bakery order list

Design status: Final
Source spec: SPEC.md, status Final
Source screens: none
Builder: the baker, with an AI coding assistant
Last updated: 2026-12-10

## Overview

A website the baker and the helper open on a phone or the shop computer. The browser pages (C1) call a small server (C2) over HTTP. The server checks sign-in and roles, validates input, and keeps all data in the hosted database (C3). Nothing runs on a schedule and nothing calls an outside service.

```mermaid
flowchart LR
  C1[C1 Web pages] -- I1 to I5 over HTTPS --> C2[C2 Order server]
  C2 -- I6 --> C3[(C3 Hosted database)]
```

## Components

### C1. Web pages

Job: shows the order form, the order list, and the Today page, and sends what people enter to the server.
Covers: F1, F2, S1.1, S1.2, S2.1, AC1.1, AC1.2, AC1.3, AC2.1, AC2.2, E1.1, E1.2, E2.1
Talks to: C2 through I1, I2, I3, I4, I5
Built with: the web framework chosen in the spec, pages rendered on the server (from spec)

### C2. Order server

Job: checks who is signed in, validates orders, and reads and writes them.
Covers: F1, F2, S1.1, S1.2, S2.1, AC1.1, AC1.2, AC1.3, AC2.1, AC2.2, E1.1, E1.2
Talks to: C1, C3 through I6
Built with: the web framework chosen in the spec (from spec)

### C3. Hosted database

Job: keeps accounts, customers, orders, and order items.
Covers: F1, F2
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
- (technical): wrong email or password -> 401, body { error: "sign_in_failed" }, with no hint which one was wrong

### I2. Create an order

Between: C1 and C2
Kind: HTTP endpoint
Contract:
- Request: POST /orders, body { customerName: string, phone: string or null, pickupDate: date (YYYY-MM-DD), items: list of { name: string, quantity: integer, 1 or more } }
- Response: 201, body { order: Order as D3, with its customer (D2) and items (D4) }
Errors:
- E1.1: pickupDate before today in the shop's time zone -> 422, body { error: "pickup_date_past", field: "pickupDate" }
- E1.2: phone empty or missing -> not an error; the order saves with phone null
- (technical): no items -> 422, body { error: "no_items" }; not signed in -> 401

### I3. List orders

Between: C1 and C2
Kind: HTTP endpoint
Contract:
- Request: GET /orders?from={date}, from defaults to today
- Response: 200, body { orders: list of Order as D3 with customer and items }, sorted by pickupDate, earliest first
Errors:
- (technical): not signed in -> 401

### I4. Today's orders

Between: C1 and C2
Kind: HTTP endpoint
Contract:
- Request: GET /orders/today
- Response: 200, body { orders: list of Order as D3 }, open orders first, done orders last
Errors:
- E2.1: no orders today -> 200 with an empty list; C1 shows "No orders for today"
- (technical): not signed in -> 401

### I5. Mark an order done

Between: C1 and C2
Kind: HTTP endpoint
Contract:
- Request: PATCH /orders/{id}, body { status: "done" }
- Response: 200, body { order: Order as D3 }
Errors:
- (technical): the helper tries it -> 403; unknown id -> 404; not signed in -> 401

### I6. Order storage

Between: C2 and C3
Kind: outside API
Contract:
- Input: reads and writes of D1, D2, D3, and D4 through the database service's client library
- Output: the stored rows, or a failure the server turns into an error
Errors:
- (technical): database unreachable -> C2 answers 503 and C1 shows "Could not save, try again"

## Data model

```mermaid
erDiagram
  D2_Customer ||--o{ D3_Order : places
  D3_Order ||--|{ D4_OrderItem : contains
  D1_Account ||--o{ D3_Order : created
```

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
- The baker: create, list, and mark done any order (from spec)
- The helper: create and list orders; cannot mark them done (from spec)
Sign-in: email and password, with a session cookie that lasts 30 days (you accepted my suggestion)
Secrets: the database credentials and the session key live in the host's secret settings, never in the code repository (you accepted my suggestion)
Personal data: customer names and phone numbers; only signed-in accounts can read them, and they never appear in logs (from spec)

## Limits and operations

Volumes: two accounts and about 40 orders a week (you said)
Speed: Not needed: no target in the spec; one request returns a week of orders (you accepted my suggestion)
Backups: the database service's daily backup on the free plan (checked: provider docs, 2026-12-09)
Uptime: Not needed: used during shop hours only, no target in the spec (you said)
Logging: method, path, status, and time taken for each request, never request bodies (from spec)

## Coverage

- F1: C1, C2, C3, I2, I3
- AC1.1: C1, C2, I2, I3
- AC1.2: C1, C2, I1, I2, I3
- AC1.3: C1, C2, I3
- F2: C1, C2, C3, I4, I5
- AC2.1: C1, C2, I4
- AC2.2: C1, C2, I5
Not covered: None

## Open questions

Open decisions: None
Suggestions not yet accepted: None
Waiting on tech-picker: None
Spec changes needed: None
Still to research: None

## Decision log

Choices:
- Shape: server-rendered pages and one server, not a separate single-page app (you accepted my suggestion). Weighed: a single-page app with a JSON API; serverless functions.
- New orders reach the other person when the list is opened or refreshed (you accepted my suggestion). Weighed: polling every 30 seconds; live updates over a socket.
- "Today" means the shop's local date, not the server's (you said).
- IDs are UUIDs made by the server (you accepted my suggestion). Weighed: database sequence numbers.
Rejected or replaced: live updates over a socket (more parts than AC1.2 needs)
