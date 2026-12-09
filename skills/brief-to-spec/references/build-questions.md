# Build questions

How to ask the "how it will be built" questions for someone who may not be technical. Go in this order; skip anything the brief or the person already answered. Each section gives the question in plain words, why it matters, common options, and the default to recommend when nothing in the brief points elsewhere. The defaults are starting points, not rules: always tie a recommendation to the brief's goal, limits, and the answers so far.

Facts about products (prices, free tiers, limits, what a service supports) change. Check them with a search tool if you have one and name the source and date; otherwise mark them `Unknown:` and add them to "Still to research".

## 1. Who builds it

Ask: "Who will build the first version, and what do they already know or use?"

Why: a stack is only good if the builder can work with it. A person building with an AI coding assistant, a hired developer, and a no-code tool need different choices.

Options:
- The person, with an AI coding assistant. Benefit: no cost for labour, full control. Drawback: they must run and fix it themselves.
- A developer or agency. Benefit: experience. Drawback: cost, and the stack should be one they know.
- A no-code or spreadsheet tool. Benefit: fastest to start, no hosting. Drawback: limits on custom behaviour and on growing later.

Default: if the brief's first version is small and the person has little time or money, recommend the simplest tool that meets every first-version item, often a no-code tool or spreadsheet. Recommend custom code only when an item truly needs it, and say which item.

## 2. Platform

Ask: "Where will people use it: in a web browser, as an app on their phone, on a computer, or somewhere they already are (a spreadsheet, a chat app, email)?"

Why: it decides what can be built, how people get it, and what it costs. Phone apps from app stores need review and developer accounts; a website works on phones and computers without installing.

Options:
- Website that works on phones and computers. Benefit: one build, no app store. Drawback: weaker offline use and phone features.
- Phone app. Benefit: notifications, camera, offline. Drawback: more work, store rules and fees.
- Inside a tool they already use (spreadsheet, chat bot, email). Benefit: nothing new to learn. Drawback: limited by that tool.

Default: a website that works on phones and computers, unless a first-version item needs something only an app can do (for example, working fully offline or using the phone's camera all day). Name that item if so.

## 3. Sign-in and access

Ask: "Who needs to sign in, and who can see or change what?"

Why: it decides whether accounts are needed at all, and it is where privacy mistakes start.

Options:
- No sign-in (one person, or public read-only).
- One shared password or link for a small trusted group.
- Personal accounts with roles (for example owner and staff).

Default: the least that protects the data the brief describes. Personal accounts as soon as different people must see different things or the data is personal. Use the brief's own roles; don't add new ones.

## 4. Data

Ask, one at a time as needed: "What does it need to remember?", "Roughly how many (orders a week, people, photos)?", "Is any of it personal or sensitive (health, money, children, addresses)?", "How long should it be kept, and should people be able to delete theirs?"

Why: data shapes storage, cost, privacy duties, and what happens if it is lost.

Write the answer in plain words: the things it keeps and what each has (for example "a customer has a name and a phone number; an order has a customer, a pickup date, items, and a status"). No schemas.

Defaults: keep only what a first-version item needs. Sensitive data gets an access rule in "Rules that apply everywhere" and a build rule ("Never: put customer phone numbers in logs"). Ask about backups if losing the data would hurt the goal. If laws on personal data may apply, ask which country, then treat the rule as a research item unless you checked it.

## 5. Integrations

Ask: "Does it need to work with anything else: payments, email or text messages, maps, calendars, an existing system or spreadsheet?"

Why: each connection adds cost, setup, accounts, and a way to break.

Default: only connections a first-version item needs. Prefer a manual step in the first version (for example, copying a list by hand once a week) when it saves an integration and the brief's limits are tight; say what the trade-off is. Payment and messaging services charge fees: check them or mark `Unknown:`.

## 6. Stack

Ask only after 1 to 5 are settled, and phrase it as a recommendation: "Given that, here is what I would build it with, and why."

Why: the stack follows from the builder, platform, data, and integrations. Asking it first makes non-technical people guess.

Default: one well-known, well-documented option per layer that the builder can work with, with a one-line reason each. If the person builds with an AI coding assistant, prefer widely used tools with a lot of public documentation. If a developer builds it, ask what they use and record it. Name versions only if the person or a checked source gives them.

## 7. Hosting and running costs

Ask: "Where will it run, and how much can it cost each month?" Use the brief's money limit if it has one.

Why: a free first version that later needs a paid plan is a common surprise.

Default: the cheapest option that meets the first version, with the cost checked and dated, or marked `Unknown:` and added to research. Say plainly if the choices so far don't fit the brief's budget.

## When the idea is not software

Replace sections 2 to 7 with the questions that matter in their field: which tools or materials, which channels (print, email, in person), who does each part, and what it costs. Mark software areas `Not needed: <reason>`.
