# DESIGN: Bakery order list

Design status: Final
Source spec: SPEC.md, status Final
Source screens: none
Builder: the baker, with an AI coding assistant
Last updated: not recorded

## Overview

One website and one database.

## Components

### C1. Web pages

Job: shows the order form and the lists.
Covers: F1, the order form
Talks to: C1, C7
Built with: React

### C1. Order server

Job: stores orders.
Covers: F1, AC1.9
Talks to: C1
Built with: Suggestion (your call): the spec's web framework

## Interfaces

### I1. Create an order

Between: the browser and the database
Kind: carrier pigeon
Contract:
- Request: POST /orders, body { customerName: string }
Errors:
- pickup date in the past -> 422

```sql
CREATE TABLE orders (id uuid);
```

## Data model

### D1. Order

Fields:
- id: UUID, required
- pickupDate
Relations: belongs to D9
Owned by: the server
Kept for: forever

## Access and security

Roles:
- The baker: everything
Sign-in: email and password (you said)
Secrets: Unknown: where they live
Personal data: names and phones (from spec)

## Limits and operations

Volumes: about 40 orders a week (you said)
Speed: fast
Backups: Not needed: the first version can lose data (you said)
Uptime: Not needed: shop hours only (you said)
Logging: no request bodies (from spec)

## Coverage

- F1: I1
- AC1.1: C1, C9
Not covered: AC1.2

## Open questions

Open decisions: None
Suggestions not yet accepted: None
Waiting on tech-picker: Hosting
Spec changes needed: None
Still to research: None

## Decision log

Choices:
- IDs are UUIDs
Rejected or replaced: None
