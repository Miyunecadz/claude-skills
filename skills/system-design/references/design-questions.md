# Design questions

The technical counterpart of brief-to-spec's build questions. Use it to settle each part of DESIGN.md in order, skipping anything the spec, a decision record, SCREENS.md, or the developer already answered. Each section gives what to settle, common options with what each gives and costs, and the default to suggest when nothing in the spec points elsewhere.

The defaults are starting points, not rules. Tie every suggestion to the spec's items, volumes, builder, and limits, and say what it gives up. The developer can take the suggestion or bring their own solution; record theirs with `(you said)` and check it only against the spec.

Facts about products (rate limits, quotas, what an API supports, backup policies) change. Check them and record the source and date, or mark them `Unknown:` and add them to `Still to research:`.

## What belongs to tech-picker, not here

These are build choices. They live in the spec's "How it will be built" or a decision record. If one is open or questioned, write it under `Waiting on tech-picker:` and go on with the parts that don't depend on it.

- The database product or storage service (which hosted database, a spreadsheet, files).
- The host or where it runs (a cloud platform, a server, a device).
- A sign-in service, if the spec has not said "the framework's own sign-in".
- The framework, language, or no-code tool.
- Any paid outside service (payments, email, text messages, maps), and whether the first version has one at all. That one is also a spec question: it goes under `Spec changes needed:` if the spec's Integrations line does not have it.

Design choices inside those tools are yours to offer: how parts split, contract style, IDs, relations, sessions, error format, refresh or push, background work.

## 1. Shape of the system

Settle: how many deployable parts there are and how a request flows through them.

Options:
- Server-rendered pages and one server. Gives: fewest parts, one deploy, sign-in by cookie. Costs: less interactive pages; a later phone app needs an API added.
- A single-page app with a JSON API. Gives: richer pages, and the API can serve a phone app later. Costs: two parts to build and deploy, token or cookie handling across them, more code for an AI assistant to keep consistent.
- Serverless functions behind static pages. Gives: no server to run, pay per use. Costs: cold starts, per-function limits, harder local testing.

Default: server-rendered pages and one server for a first version with a few items and one or two roles, unless a first-version item needs something only the others give. Name that item if so.

## 2. Components

Settle: the parts, each with one job.

- Split by job, not by layer of code. "Order server" is a component; "controllers" is not.
- A database or storage service that the spec chose is a component when the design needs to show what it owns; an outside service the system only calls (payments, email) is not a component, it is named in an interface's `Between:` as `outside: <name>`.
- Background work (a scheduled job, a queue worker) is its own component only if a first-version item needs it.

Default: the fewest components that keep each job clear. Two to four is typical for a first version.

## 3. Interfaces

Settle for each: who calls whom, the kind, the contract, and the errors.

Kind:
- HTTP endpoint. The default between a browser or app and a server.
- Function call. Between two parts in the same process, when the split matters for the design.
- Event or queue. Only when work must happen later or survive a failure (sending reminders, processing uploads). Costs a worker and a way to see failed messages.
- File. An import or export the spec names.
- Outside API. Calls to a service the spec chose.

Contract style:
- Resource paths (`GET /orders`, `POST /orders`, `PATCH /orders/{id}`). Gives: familiar, easy to test with a browser and common tools. Default for HTTP.
- One endpoint per action (`POST /orders/mark-done`). Gives: names that match the spec's stories. Costs: more endpoints, less uniform.
- A query language (GraphQL). Gives: flexible reads for many screens. Costs: more setup and a schema to keep; rarely worth it for a first version.

What every contract states:
- Request: method and path, path and query parameters, body fields with types, which are optional.
- Response: success status and body shape with types, sort order when it matters to an acceptance criterion.
- Errors: one bullet per condition with status and body. Cite the spec `E` ID each one handles. Mark errors the spec does not name `(technical)`: not signed in, not allowed, malformed input, not found, a dependency down.

Error format: suggest one shape for every error (for example `{ error: "code", field: "name" }`) so the pages can show messages consistently. Field-level codes let a form point at the wrong field.

Duplicates and retries:
- If an edge case is about duplicates, decide where it is detected: in the server (a conflict status, with a way to confirm) or only in the page (easier, but two people can still create duplicates).
- If an outside call can be retried (payments, messages), suggest an idempotency key so a retry does not charge or send twice.

Concurrency, when two people can change the same thing:
- Last write wins. Simplest; one change can silently overwrite another.
- Version check. The update sends the version it read; a stale version gets a conflict status. Costs a field and a message for the person.
Default: last write wins, unless the spec has an edge case about two people changing the same thing; then a version check, citing that edge case.

Freshness, when one person must see another's change:
- Reload on open, plus a refresh action. Simplest.
- Polling every N seconds. Changes appear by themselves; more requests.
- Push over a socket or server-sent events. Instant; more parts, and some hosts limit open connections.
Default: the simplest one that meets the acceptance criterion as written.

## 4. Data model

Settle for each entity: fields with types, which are required, relations, the owning component, and how long it is kept.

- One entity per thing the spec's "Data it keeps" names. Add an account entity when there is sign-in, and a join entity only when a relation is many-to-many.
- Types: string, integer, decimal (for money, never a float), boolean, date, timestamp with time zone, UUID, a fixed set of values, or a D ID for a relation.
- IDs. UUIDs made by the server: safe to show in links, no guessing the next one. Database sequence numbers: shorter, but reveal counts and are guessable. Default: UUIDs, unless the developer prefers otherwise.
- Embedded or separate. A list inside a record (items inside an order) is simpler to read and write. A separate entity is needed when the list is searched, counted, or shared. Default: a separate entity when the spec sorts, filters, or counts by it.
- Deleting. Hard delete: simplest, gone for good. Soft delete (a deleted-at field): restorable, but every read must skip deleted rows. Default: follow the spec's edge cases; hard delete if the spec says nothing and the data is personal, so it can actually be removed.
- Time zones. Store timestamps with time zone. Decide what "today" means (the shop's, the person's, or the server's date) whenever an acceptance criterion says "today".
- Retention. `Kept for:` comes from the spec's "Data it keeps". If the spec gives none for personal data, add it to `Spec changes needed:`.

## 5. Access and security

Settle: what each spec role may do through which interface, how sign-in works, where secrets live, and how personal data is handled.

Sessions:
- A cookie session (HttpOnly, Secure). Default for server-rendered pages and a same-site single-page app.
- Bearer tokens. Needed when a phone app or another service calls the API. Costs: token storage on the device and a refresh flow.

Rules to state:
- Every check of a role happens in the server, never only in the page.
- Secrets (database credentials, session keys, outside API keys) live in the host's secret settings; name them by kind, never by value, and never in the code repository.
- Personal data: who can read it, that it never appears in logs or error messages, and how a record is deleted when the spec says it must be.
- Password storage, if the framework's own sign-in is used: a slow password hash, never the password. Name the requirement, not a library.

## 6. Limits and operations

Settle each, from the spec or brief, from the person, checked, or `Not needed: <reason>`:

- Volumes: users, records per week, file sizes. They decide pagination and indexes. Ask once if missing.
- Speed: a target only if the spec has one. Otherwise `Not needed: no target in the spec`.
- Backups: what the storage service does on the chosen plan (check it), and whether that is enough for the spec's main risk.
- Uptime: a target only if the spec has one.
- Logging: what is logged for each request, and what never is (request bodies with personal data, secrets).

## 7. Diagrams

Use Mermaid in fenced `mermaid` blocks. Keep each one small enough to read on a phone.

- Overview: a `flowchart LR` with one node per component, labelled `C1 Name`, and edges labelled with the interface IDs.
- Data model, optional: an `erDiagram` with one entity per D ID.
- A `sequenceDiagram` for one flow, only when the order of calls is the hard part (a payment callback, a retry).

Diagrams repeat what the sections say. The sections are what the checker and build-planner read.
