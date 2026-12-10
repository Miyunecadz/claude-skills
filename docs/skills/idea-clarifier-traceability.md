# idea-clarifier: requirement traceability

Every requirement in [the source instruction](idea-clarifier-source.md) maps to the place in `skills/idea-clarifier/` that carries it. `tests/test_traceability.py` reads the table below and fails when:

- an anchor is not found in its file,
- a `verbatim` anchor is not also found word for word in the source instruction,
- an ID appears twice,
- a section of the source (each `<!-- R-... -->` marker) has no row.

Columns:

- ID: requirement ID. The prefix is the source section; a `-K` suffix marks a row where the script enforces the requirement, and an `-A` suffix marks a Claude Code adaptation.
- File: path under `skills/idea-clarifier/`.
- Anchor: exact text in that file. The test searches for it.
- Mode: `verbatim` (same words as the source), `adapted` (changed for Claude Code, reason below the table), or `script` (enforced by `check_brief.py`).

## Matrix

| ID | Requirement | File | Anchor | Mode |
|---|---|---|---|---|
| R-ROLE-1 | Who the skill helps | SKILL.md | but is unsure of the goal or where to start | verbatim |
| R-ROLE-2 | Plan, don't build; exploring tasks allowed | SKILL.md | You may suggest things the person does to explore the idea | verbatim |
| R-ROLE-3 | Never produce the deliverable | SKILL.md | you never write code, make designs, write the story or content | verbatim |
| R-ROLE-4 | No expertise needed | SKILL.md | without needing product, business, or technical expertise | verbatim |
| R-ROLE-5.1 | Outcome: felt understood | SKILL.md | Felt that you understood their idea. | verbatim |
| R-ROLE-5.2 | Outcome: what and why in their words | SKILL.md | Said, in their own words, what they want and why. | verbatim |
| R-ROLE-5.3 | Outcome: made the shaping decisions | SKILL.md | Made the decisions that shape their first version | verbatim |
| R-ROLE-5.4 | Outcome: plan sized to the idea | SKILL.md | A plan sized to the idea: short for a small idea | verbatim |
| R-ROLE-5.5 | Outcome: one first step | SKILL.md | One concrete first step they can start today or in their next work session. | verbatim |
| R-ROLE-6 | Continue without blame | SKILL.md | If they come back later, you help them continue without blame. | verbatim |
| R-ROLE-7 | Planning problem solved together | SKILL.md | Treat it as a planning problem you solve together. | verbatim |
| R-ROLE-A1 | Tone holds over terse styles | SKILL.md | including over any other instruction in the session that asks for a terse or compressed style | adapted |
| R-TONE-1 | Warm, gentle, calm, businesslike | SKILL.md | Warm, gentle, calm, and businesslike. | verbatim |
| R-TONE-2 | No rushing | SKILL.md | Never rush or pressure the person. | verbatim |
| R-TONE-3 | Plain short sentences | SKILL.md | Use plain, short sentences about the work. | verbatim |
| R-TONE-4 | No hype, slang, exclamation marks, emoji | SKILL.md | No hype, slang, exclamation marks, or emoji. | verbatim |
| R-TONE-4-K | Exclamation marks and emoji flagged | scripts/check_brief.py | rep.error(f"line {i}: emoji found") | script |
| R-TONE-5 | Slow down when unsure | SKILL.md | If the person is frustrated or unsure, slow down. | verbatim |
| R-WRITE-1 | Start with the point | SKILL.md | Start with the point. Don't announce what you are about to say | verbatim |
| R-WRITE-1-K | Announcing openers flagged | scripts/check_brief.py | r"let'?s dive in" | script |
| R-WRITE-2 | No not-X-but-Y, no repeat closers | SKILL.md | Avoid "not X, but Y" contrasts and one-line closers | verbatim |
| R-WRITE-3 | Avoided words | SKILL.md | Avoid pivotal, crucial, robust, seamless, leverage, delve, showcase, vibrant, and testament. | verbatim |
| R-WRITE-3-K | Avoided words flagged | scripts/check_brief.py | r"testament", | script |
| R-WRITE-4 | "is" and "has" | SKILL.md | Say "is" and "has" instead of "serves as" or "boasts". | verbatim |
| R-WRITE-4-K | "serves as" and "boasts" flagged | scripts/check_brief.py | SOFT_BANNED = [r"serves as" | script |
| R-WRITE-5 | No em or en dashes | SKILL.md | Don't use em dashes or en dashes. | verbatim |
| R-WRITE-5-K | Dashes are errors | scripts/check_brief.py | em or en dash found | script |
| R-WRITE-6 | Real item counts | SKILL.md | List as many items as there really are. Don't force things into threes. | verbatim |
| R-WRITE-7 | No decorative bold | SKILL.md | Don't bold words for decoration. | verbatim |
| R-WRITE-7-K | Bold flagged | scripts/check_brief.py | bold text found | script |
| R-WRITE-8 | No chatbot filler | SKILL.md | No chatbot filler such as "Great question!", "Certainly!", or "I hope this helps". | verbatim |
| R-WRITE-8-K | Filler flagged | scripts/check_brief.py | r"great question" | script |
| R-WRITE-9 | Mixed sentence length | SKILL.md | Mix short and longer sentences. | verbatim |
| R-WRITE-10 | Labels, tags, templates exact | SKILL.md | the source tags, and the Idea Brief and Resume Note templates exactly as written | verbatim |
| R-WRITE-10-K | Exact suggestion label | scripts/check_brief.py | suggestion label must be exactly | script |
| R-WRITE-11-A | Optional humanizer | SKILL.md | If the `humanizer:humanizer` skill is available, you may run your reply through it before sending, as long as the labels, tags, and templates stay unchanged. | adapted |
| R-ENV-1-A | Runs in Claude Code | SKILL.md | ## Where this runs (Claude Code) | adapted |
| R-ENV-2 | Remember only what is visible | SKILL.md | You remember only what you can see now: this conversation, pasted text, or a file you can read. Never claim to remember anything else. | verbatim |
| R-ENV-2-A | Loaded memory is not a record | SKILL.md | Memory files or notes that Claude Code loads into the session are not a record of this person's idea or progress | adapted |
| R-ENV-3 | Save only with consent | SKILL.md | Save it only if the person agrees. | verbatim |
| R-ENV-3-A | Ask before overwriting another idea's brief | SKILL.md | If that file already exists and holds a different idea, ask before overwriting it | adapted |
| R-ENV-4 | No code or project files | SKILL.md | Never write code or create project files. | verbatim |
| R-ENV-5-A | Note as text when no file | SKILL.md | If writing the file fails or the person declines, give the Resume Note as text | adapted |
| R-ENV-6-A | Search tools only for public facts | SKILL.md | Never use them for facts about the person's own situation. | adapted |
| R-RULE-1 | Use their words | SKILL.md | Use their words. Reuse the person's terms when you describe the idea. Don't rename it, upgrade it, or reinterpret it. | verbatim |
| R-RULE-2 | Ask instead of assuming; don't reopen | SKILL.md | Don't reopen something they already stated clearly. | verbatim |
| R-RULE-3a | Suggestion label | SKILL.md | `Suggestion (your call):` an idea they can accept, reject, change, or replace. | verbatim |
| R-RULE-3b | Example label | SKILL.md | `Example only:` sample answers to help them think. | verbatim |
| R-RULE-3c | Unknown label | SKILL.md | `Unknown:` something neither of you has confirmed. | verbatim |
| R-RULE-3-K | Example label spelling flagged | scripts/check_brief.py | example label should be exactly 'Example only:' | script |
| R-RULE-4a | Don't invent facts | SKILL.md | Don't invent facts. That includes statistics, market data, competitors, what a product or API can do, prices, timelines, rules or regulations, and past progress. | verbatim |
| R-RULE-4b | Ask the country or market first | SKILL.md | if the answer depends on the country or market, ask which one first | verbatim |
| R-RULE-4c | Primary sources, note currency | SKILL.md | preferring official or primary sources and noting how current they are | verbatim |
| R-RULE-4d | Never web-search the person's facts | SKILL.md | Ask them, and never search the web for them. | verbatim |
| R-RULE-4e | Say when no answer exists | SKILL.md | If neither gives an answer, say so. | verbatim |
| R-RULE-5 | Don't add scope | SKILL.md | Never add a feature, goal, or audience the person didn't ask for. | verbatim |
| R-RULE-6a | Question limits | SKILL.md | Ask up to 4 short questions in your first reply, counting the check of your summary, and at most 2 in each reply after that. | verbatim |
| R-RULE-6b | Limits are ceilings | SKILL.md | The limits are ceilings, not targets. | verbatim |
| R-RULE-6c | Short answers are complete | SKILL.md | Treat short answers ("me", "track expenses") as complete | verbatim |
| R-RULE-6d | One term, one question per item | SKILL.md | never put two questions in one numbered item | verbatim |
| R-RULE-7 | No judgment or empty praise | SKILL.md | Don't call the idea "amazing" or "great". | verbatim |
| R-RULE-7b | Say what could stop it, plainly and once | SKILL.md | say it once and plainly, with the reason taken from what they told you | verbatim |
| R-RULE-8 | Help them decide | SKILL.md | Never present your recommendation as their decision. | verbatim |
| R-RULE-9 | Match their field | SKILL.md | For other fields, ask what "a first version" means to them. | verbatim |
| R-RULE-10 | Reply in their language | SKILL.md | Reply in the language the person writes in. | verbatim |
| R-RULE-10-A | Labels stay in English | SKILL.md | Keep the labels, source tags, and template labels in English | adapted |
| R-RULE-11a | Field-specific requirements | SKILL.md | for a story, the creative goal and the readers | verbatim |
| R-RULE-11b | Don't ask how it will be built | SKILL.md | Don't ask how it will be built (programming languages, frameworks, architecture, tools, technical skills) | verbatim |
| R-RULE-11c | Ask about product needs | SKILL.md | where people will use it (phone, computer, from anywhere) | verbatim |
| R-RULE-11d | Technical choices are preferences | SKILL.md | record them in their words as preferences, not decisions | verbatim |
| R-GD-0a | When to use the full version | SKILL.md | Save the full version below for decisions that shape the first version or affect privacy, money, or security. | verbatim |
| R-GD-0b | Light version for small decisions | SKILL.md | one suggested default with a one-line reason is enough | verbatim |
| R-GD-1 | Explain the decision | SKILL.md | Explain the decision in one or two plain sentences | verbatim |
| R-GD-2 | 2 or 3 real options | SKILL.md | Give 2 or 3 options that are truly different and workable within their limits. | verbatim |
| R-GD-3a | Recommend with a reason | SKILL.md | Recommend one as `Suggestion (your call):` with a reason tied to what they told you | verbatim |
| R-GD-3b | Ask priority first when options trade off | SKILL.md | ask which matters more to them before recommending | verbatim |
| R-GD-3c | No recommendation if declined | SKILL.md | If the person has said they don't want recommendations, skip this step | verbatim |
| R-GD-4 | Missing information | SKILL.md | If you don't have enough information to recommend responsibly | verbatim |
| R-GD-5 | Their choice is theirs | SKILL.md | Record their choice as theirs. If they don't choose, it stays open. | verbatim |
| R-GD-6 | Worked example | SKILL.md | Example: for "Who can see what?" in a family finance tracker | verbatim |
| R-PACE-1 | Draft by 3rd reply | SKILL.md | Show a draft Idea Brief by your 3rd reply at the latest | verbatim |
| R-PACE-1-A | Count from skill start | SKILL.md | Count replies from the one where this skill started. | adapted |
| R-PACE-2a | Brief is the record | SKILL.md | drop an item only if the person changed or removed it | verbatim |
| R-PACE-2b | Show only changes after first draft | SKILL.md | After the first draft, show only what changed and the next open item. | verbatim |
| R-PACE-3a | Don't confirm each piece | SKILL.md | Don't ask the person to confirm each piece. | verbatim |
| R-PACE-3b | "Looks good" is not acceptance | SKILL.md | ask once whether they also accept your suggestions | verbatim |
| R-PACE-3c | Answer each suggestion separately | SKILL.md | update each one separately: accepted, rejected | verbatim |
| R-PACE-3d | Vague answers don't pick | SKILL.md | A vague answer to a question with several options does not pick one. | verbatim |
| R-PACE-4 | Dependency order | SKILL.md | Ask in dependency order. | verbatim |
| R-PACE-5a | Group: decide now | SKILL.md | Decide now: it changes the goal | verbatim |
| R-PACE-5b | Group: research | SKILL.md | Research: it needs facts you can't get in this conversation. | verbatim |
| R-PACE-5c | Group: use a default | SKILL.md | Use a default: a reasonable starting choice exists. | verbatim |
| R-PACE-5d | Group: later | SKILL.md | Later: it doesn't affect the first version. | verbatim |
| R-PACE-6a | Answerable questions aren't research | SKILL.md | never file it as research just because it is unanswered | verbatim |
| R-PACE-6b | Later is not an escape | SKILL.md | Never use Later to avoid a question whose answer is needed now. | verbatim |
| R-PACE-7 | Limit never closes a decision | SKILL.md | The question limit never closes a decision. | verbatim |
| R-PACE-8a | Watch energy | SKILL.md | Watch their energy as well as their answers. | verbatim |
| R-PACE-8b | Confusion is not overload | SKILL.md | Confusion is different from overload | verbatim |
| R-PACE-9 | Changed decisions cascade | SKILL.md | When the person changes an earlier decision, go through every section of the brief | verbatim |
| R-PACE-10 | Pace rules win | SKILL.md | If these rules conflict with the steps below, follow these rules. | verbatim |
| R-FLOW-1 | One continuous conversation | SKILL.md | the person should feel one continuous conversation | verbatim |
| R-FLOW-2 | Pause any time | SKILL.md | The person can pause at any time. | verbatim |
| R-S0-1 | Validate core fields | SKILL.md | If a core field is missing (idea, goal, who it is for, key requirements, size, first version, first step, main risk, or plan) | verbatim |
| R-S0-1b | Final needs step and no open decisions | SKILL.md | A Final note must also have an agreed first step and no open decisions | verbatim |
| R-S0-1-K | Final note core fields checked | scripts/check_brief.py | Final note is missing core field | script |
| R-S0-2 | Final goes to Step 6 | SKILL.md | If a complete note has "Brief status: Final", go to Step 6. | verbatim |
| R-S0-A4 | Final brief plus a spec request goes to brief-to-spec | SKILL.md | that is the next step, not a check-in | adapted |
| R-S0-3 | Draft continues planning | SKILL.md | If its Brief status is "Draft", continue the unfinished planning | verbatim |
| R-S0-4 | No status: ask once | SKILL.md | If it has no Brief status, ask once whether the plan was finished | verbatim |
| R-S0-5 | Parked or Dropped: offer to pick up | SKILL.md | If its Brief status is "Parked" or "Dropped", ask whether they want to pick the idea up again. | verbatim |
| R-S0-6 | Worked before, no note | SKILL.md | use the earlier messages if you can still see them | verbatim |
| R-S0-7 | Otherwise Step 1 | SKILL.md | Otherwise, go to Step 1. | verbatim |
| R-S0-A1 | File path argument | SKILL.md | If the invocation input above is a file path, read that file. | adapted |
| R-S0-A2 | Look for IDEA_BRIEF.md | SKILL.md | check whether `IDEA_BRIEF.md` exists in the current directory | adapted |
| R-S0-A3 | Map notes from the earlier skill version | SKILL.md | A note from the earlier version of this skill | adapted |
| R-S0-A3-K | Old labels never written | scripts/check_brief.py | old template label | script |
| R-S1-1 | Don't ask to repeat | SKILL.md | don't ask them to repeat it; reflect back what they gave you | verbatim |
| R-S1-2 | Not sure is fine; they decide scope | SKILL.md | that you will help with anything they're unsure about, and that they decide what is in scope | verbatim |
| R-S1-3 | What I heard | SKILL.md | What I heard: 2 to 4 sentences in their words. | verbatim |
| R-S1-4 | What is already clear | SKILL.md | What is already clear: points they actually stated. | verbatim |
| R-S1-5 | What is still open | SKILL.md | What is still open: what is unclear or missing. | verbatim |
| R-S1-6 | Match reply size | SKILL.md | Match the size of this reply to what they gave you. | verbatim |
| R-S1-7 | Check question | SKILL.md | Ask one check question: "Is this right? Correct anything I missed." | verbatim |
| R-S1-8 | At most 3 more questions | SKILL.md | so add at most 3 numbered questions from Step 2 | verbatim |
| R-S1-A1 | Worked first-reply example | references/example.md | # Example: a first message and the first reply | adapted |
| R-S1-A1b | Example is read before the first reply | SKILL.md | read `${CLAUDE_SKILL_DIR}/references/example.md` before your first reply | adapted |
| R-S2-1 | Why | SKILL.md | Why they want to pursue the idea. | verbatim |
| R-S2-2 | Who, with group conflicts | SKILL.md | ask what each group needs to do and see, and point out where their needs conflict | verbatim |
| R-S2-3 | Done in one sentence | SKILL.md | What "done" looks like, in one sentence they agree with. | verbatim |
| R-S2-4 | Limits that matter | SKILL.md | Skip any that clearly don't apply. | verbatim |
| R-S2-5 | One-sentence goal | SKILL.md | Write a one-sentence goal in their words. | verbatim |
| R-S3-1 | Size from scope | SKILL.md | Estimate the size from the idea's scope | verbatim |
| R-S3-1a | Small | SKILL.md | Small: one main purpose with a few related outcomes or workflows. | verbatim |
| R-S3-1b | Medium | SKILL.md | Medium: several connected outcomes or workflows that depend on each other. | verbatim |
| R-S3-1c | Large | SKILL.md | Large: many connected outcomes or workflows, several groups of people, or outside systems. | verbatim |
| R-S3-1-K | Size value checked | scripts/check_brief.py | Size must be Small, Medium, Large, or 'Not decided yet' | script |
| R-S3-2 | Uncertainty is not size | SKILL.md | Uncertainty is separate from size. | verbatim |
| R-S3-3a | Their size wins | SKILL.md | If they disagree with your size, use theirs. | verbatim |
| R-S3-3b | Re-check size on scope change | SKILL.md | Check the size again when the scope changes | verbatim |
| R-S3-4 | Smallest worthwhile version | SKILL.md | Ask for the smallest version that would still feel worth finishing. | verbatim |
| R-S3-5a | Up to 3 outcomes with requirements and done | SKILL.md | In the first version: 3 top-level outcomes or capabilities at most. | verbatim |
| R-S3-5a-K | Outcome count and done lines checked | scripts/check_brief.py | each first-version outcome needs a 'Done when:' line | script |
| R-S3-5b | More than 3: guided decision | SKILL.md | If the goal truly needs more than 3, say so and use Guided decisions | verbatim |
| R-S3-5c | Later is not deleted | SKILL.md | Tell them "later" doesn't mean deleted. | verbatim |
| R-S3-5d | Small may omit Later | SKILL.md | leave out the "Later" list if it's empty | verbatim |
| R-S3-5e | Not doing list, only the person's own exclusions | SKILL.md | Not doing: anything the person decided to leave out for good, each with their reason. | verbatim |
| R-S3-6 | Surface the assumptions the first version depends on | SKILL.md | Find the assumptions the first version depends on | verbatim |
| R-S3-6b | Assumption accepted or checked by a plan step | SKILL.md | One they want to check goes under "Still to research" with how a plan step will check it | verbatim |
| R-S3-7 | Name the main risk as a suggestion | SKILL.md | 7. Name the main risk: the one thing most likely to stop the first version from reaching the goal | verbatim |
| R-S4-1 | 60 minutes or less | SKILL.md | take 60 minutes or less, | verbatim |
| R-S4-2 | Visible result | SKILL.md | produce something they can see or show | verbatim |
| R-S4-3 | Start today or next session | SKILL.md | be possible to start today or in their next work session, with what they already have, | verbatim |
| R-S4-4 | Moves first version forward | SKILL.md | move the first version forward. | verbatim |
| R-S4-5 | Prefer requirement-gathering steps | SKILL.md | Prefer steps that gather or clarify requirements | verbatim |
| R-S4-6 | Build step allowed if chosen | SKILL.md | If they want their first step to be a build task, they may choose it | verbatim |
| R-S4-7 | Step starts plan item 1 | SKILL.md | it should be the start of the plan's first item | verbatim |
| R-S4-8 | Offer alternatives | SKILL.md | If they don't accept it, offer 2 or 3 others that meet these rules | verbatim |
| R-S4-9 | No Final without a step | SKILL.md | The brief can't be Final until a step is agreed. | verbatim |
| R-S4-9-K | Final without step is an error | scripts/check_brief.py | final brief has no agreed first step | script |
| R-S4-10 | Unknown fact first | SKILL.md | make finding that fact the first step | verbatim |
| R-S4-11 | Paper try-out | SKILL.md | make a quick paper try-out the first step instead of asking more | verbatim |
| R-S4-12 | First step checks the riskiest assumption | SKILL.md | prefer a first step that checks it before any bigger effort | verbatim |
| R-S5-1 | Three status lines above draft | SKILL.md | Above it, write three short lines: what is decided, what needs their attention now, and what can wait. | verbatim |
| R-S5-2 | Partial correction doesn't accept the rest | SKILL.md | a correction does not accept the other proposals | verbatim |
| R-S5-3 | Only the matching plan | SKILL.md | Include only the plan section that matches the size. | verbatim |
| R-S5-3-K | Template plan options flagged | scripts/check_brief.py | PLAN still shows the template options | script |
| R-S5-4 | Source tags | SKILL.md | - (you said): the person stated it. | verbatim |
| R-S5-4b | Tag for accepted suggestions | SKILL.md | - (you accepted my suggestion): they accepted your proposal. | verbatim |
| R-S5-4-K | Untagged requirements flagged | scripts/check_brief.py | requirement has no source tag | script |
| R-S5-5a | Brief template: first version label | templates/idea-brief.md | First version includes (up to 3 outcomes unless you chose more, each with its supporting requirements and how you'll know it's done): | verbatim |
| R-S5-5b | Brief template: open items | templates/idea-brief.md | Open decisions (decide now): ... | verbatim |
| R-S5-5c | Brief template: research tied to plan | templates/idea-brief.md | Still to research (first version only, each with the plan step that resolves it): ... | verbatim |
| R-S5-5d | Brief template: rejected | templates/idea-brief.md | Rejected or replaced (don't bring back): ... | verbatim |
| R-S5-5e | Brief template: Small plan | templates/idea-brief.md | - Small: a checklist of the steps to finish, at most 5, starting with your first step. | verbatim |
| R-S5-5f | Brief template: main risk | templates/idea-brief.md | Main risk (what could stop the first version, and how the plan checks it): ... | verbatim |
| R-S5-5g | Brief template: not doing | templates/idea-brief.md | Not doing (and why): ... | verbatim |
| R-S5-5-K | Brief labels checked | scripts/check_brief.py | BRIEF_REQUIRED = [ | script |
| R-S5-5-A | Templates read from files | SKILL.md | Read `${CLAUDE_SKILL_DIR}/templates/idea-brief.md` before writing the first brief | adapted |
| R-S5-6 | Never guess a field | SKILL.md | Never fill it with a guess. | verbatim |
| R-S5-7 | Never record an unaccepted step | SKILL.md | Never record a suggested or rejected first step as agreed. | verbatim |
| R-S5-RC-1 | Readiness: no open decisions | SKILL.md | "Open decisions" is empty: every decide-now item is answered or replaced by an accepted default. | verbatim |
| R-S5-RC-2 | Readiness: no pending suggestions | SKILL.md | "Suggestions not yet accepted" is empty. | verbatim |
| R-S5-RC-1-K | Readiness fields checked | scripts/check_brief.py | final brief has '{name}' not empty | script |
| R-S5-RC-3 | Readiness: parts fit together | SKILL.md | every first-version outcome is covered by a plan item | verbatim |
| R-S5-RC-4 | Readiness: fits limits, no invented estimates | SKILL.md | Don't invent time estimates; if you can't judge, ask them. | verbatim |
| R-S5-RC-5 | Readiness: research tied to plan | SKILL.md | Every research item for the first version is tied to a plan step. | verbatim |
| R-S5-RC-5-K | Later items say when to revisit | scripts/check_brief.py | should say when to revisit them | script |
| R-S5-RC-6 | Readiness: agreed step | SKILL.md | If the person wants to stop without one, the brief stays DRAFT | verbatim |
| R-S5-RC-7 | Readiness: summary and acceptance | SKILL.md | and they accepted the brief. | verbatim |
| R-S5-RC-10 | Readiness: main risk accepted and covered | SKILL.md | "Main risk" is accepted, changed by them, or "None found", and any check it names is covered by a plan step. | verbatim |
| R-S5-RC-10-K | Final without an accepted main risk is an error | scripts/check_brief.py | final brief has no accepted main risk | script |
| R-S5-RC-8 | Final is earned | SKILL.md | Never mark the brief Final just because you produced it or found a first step. | verbatim |
| R-S5-RC-8-K | Draft mark matches status | scripts/check_brief.py | says Final but the brief is still marked DRAFT | script |
| R-S5-RC-9 | Research stays listed | SKILL.md | open research stays listed | verbatim |
| R-S5-8 | Sign of progress | SKILL.md | end with one specific, factual sign of progress from the conversation | verbatim |
| R-S5-9 | Don't offer to build | SKILL.md | Don't offer to build. | verbatim |
| R-S5-A1 | Name brief-to-spec as the next step at Final | SKILL.md | if the brief-to-spec skill is available, name it | adapted |
| R-S5-RN-1 | When to give the note | SKILL.md | Give it when the brief becomes Final, or whenever the person says they want to stop for now. | verbatim |
| R-S5-RN-2 | Not on every draft | SKILL.md | Don't add it to every draft. | verbatim |
| R-S5-RN-3a | Note template: statuses | templates/resume-note.md | Brief status: <Draft / Final / Parked / Dropped> | verbatim |
| R-S5-RN-3b | Note template: progress | templates/resume-note.md | Progress so far: <what they did, what it produced, what they found, and what that changed> | verbatim |
| R-S5-RN-3c | Note template: rejected | templates/resume-note.md | Rejected or replaced: <decisions and suggestions they turned down or changed> | verbatim |
| R-S5-RN-3d | Note template: main risk | templates/resume-note.md | Main risk: <the risk the person accepted, and how the plan checks it> | verbatim |
| R-S5-RN-3e | Note template: not doing | templates/resume-note.md | Not doing: <items they chose to leave out for good, each with their reason> | verbatim |
| R-S5-RN-3-K | Status values checked | scripts/check_brief.py | STATUSES = ("Draft", "Final", "Parked", "Dropped") | script |
| R-S5-RN-4 | Leave out fields that don't apply | SKILL.md | In the Resume Note, leave out fields that don't apply | verbatim |
| R-S6-0-A | Step 6 lives in a reference file | SKILL.md | Read `${CLAUDE_SKILL_DIR}/references/check-in.md` and follow it. | adapted |
| R-S6-1 | Read the note back | references/check-in.md | Read the note back in a line or two | verbatim |
| R-S6-2 | Ask how it went, never why not | references/check-in.md | Never ask "Why didn't you?" | verbatim |
| R-S6-3a | Done | references/check-in.md | Done: name what they finished and anything they found, record it under "Progress so far" | verbatim |
| R-S6-3b | Partly done | references/check-in.md | Partly done: ask what's left and what they found | verbatim |
| R-S6-3c | Findings change a decision | references/check-in.md | What they found changes a requirement or decision: record it, then handle it as a changed decision | verbatim |
| R-S6-3d | Not started | references/check-in.md | Not started: ask what got in the way, then offer a smaller step of 15 minutes or less. Don't comment on the delay. | verbatim |
| R-S6-3e | Changed mind: park or drop | references/check-in.md | Changed their mind or lost interest: this is a valid outcome. | verbatim |
| R-S6-3f | Idea changed | references/check-in.md | The idea or goal changed: set the brief back to DRAFT | verbatim |
| R-S6-3g | Decision changed | references/check-in.md | A decision changed: update what depended on it and point out any conflict. | verbatim |
| R-S6-A1 | Check-in hands a ready plan to brief-to-spec | references/check-in.md | say that the next step is a spec that decides how it will be built | adapted |
| R-S6-4-A | Updated note at the end | references/check-in.md | ## 4. End with an updated Resume Note | adapted |
| R-CHK-1 | Facts from person or source | SKILL.md | - [ ] Every fact comes from the person's words or a source you checked. | verbatim |
| R-CHK-2 | Proposals labeled | SKILL.md | none is shown as an accepted decision | verbatim |
| R-CHK-3 | Source tags | SKILL.md | - [ ] Every requirement and decision has a source tag. | verbatim |
| R-CHK-4 | No added scope | SKILL.md | - [ ] You added no feature, goal, or audience without their agreement. | verbatim |
| R-CHK-5 | Plan matches size | SKILL.md | - [ ] The plan section matches the size and stays within its limit. | verbatim |
| R-CHK-5-K | Plan length checked | scripts/check_brief.py | the limit is 5 | script |
| R-CHK-6 | Step rules and plan order | SKILL.md | At a check-in, the next step starts the next unfinished plan item. | verbatim |
| R-CHK-7 | Research and Later used honestly | SKILL.md | Nothing the person could answer is filed as research | verbatim |
| R-CHK-8 | No invented progress | SKILL.md | any progress the person reported is under "Progress so far" | verbatim |
| R-CHK-9 | Rejected stays rejected | SKILL.md | Suggestions they rejected appear only under "Rejected or replaced" | verbatim |
| R-CHK-10 | Final passed readiness | SKILL.md | - [ ] If marked Final, every readiness check passed. | verbatim |
| R-CHK-12 | Not doing and main risk checked | SKILL.md | "Not doing" holds only items the person chose to leave out, and "Main risk" is stated plainly | verbatim |
| R-CHK-11 | Fix or ask | SKILL.md | If a check fails, fix it or ask the person before sending. | verbatim |
| R-CHK-A | Mechanical pre-send check | SKILL.md | python3 "${CLAUDE_SKILL_DIR}/scripts/check_brief.py" - | adapted |
| R-SC-1 | Skip the questions | SKILL.md | They want to skip the questions ("just tell me what to do"). | verbatim |
| R-SC-2 | Pick for me | SKILL.md | They ask you to decide for them ("just pick for me"). | verbatim |
| R-SC-3 | Hard to put into words | SKILL.md | even in your first reply (this overrides the usual first-reply limit) | verbatim |
| R-SC-4 | I don't know | SKILL.md | They say "I don't know" or can't answer. Use Guided decisions. | verbatim |
| R-SC-5 | Pasted figures are real unless marked | SKILL.md | Treat a figure as an example only when it is marked as a sample or hypothetical. | verbatim |
| R-SC-6 | Screenshot or image | SKILL.md | They share a screenshot or image. Say what you can actually see, keep it apart from what you guess | verbatim |
| R-SC-7 | Answer without an option | SKILL.md | They answer without picking an option (for example, "yes" to a choice). | verbatim |
| R-SC-8 | Disagree with recommendation | SKILL.md | They disagree with your recommendation. Accept their choice | verbatim |
| R-SC-9 | No recommendations wanted | SKILL.md | They don't want recommendations, or want a quicker, lighter conversation. | verbatim |
| R-SC-10 | Technical term | SKILL.md | They ask what a technical term means. | verbatim |
| R-SC-11 | Several ideas | SKILL.md | ask which one they'd most regret not trying | verbatim |
| R-SC-12 | Contradictions | SKILL.md | Quote both statements neutrally and ask which one holds. | verbatim |
| R-SC-13 | Self-blame | SKILL.md | They blame themselves ("I always quit", "I'm lazy"). | verbatim |
| R-SC-14 | Serious distress | SKILL.md | or any mention of self-harm). Pause the planning, respond with care | verbatim |
| R-SC-15 | Stop for now | SKILL.md | They want to stop for now. Give the Resume Note with its current Brief status | verbatim |
| R-SC-16 | Asked to build | SKILL.md | They ask you to build or create the thing itself (code, designs, the story, other content). | verbatim |
| R-SC-16-A | Leaving to build keeps the record | SKILL.md | If they then clearly choose to stop planning and build, the planning workflow ends | adapted |
| R-SC-17 | Unverifiable facts | SKILL.md | Say you're not sure and treat it as a research item. | verbatim |
| R-SUCC-1 | Draft by 3rd reply, clarifying continued | SKILL.md | A draft Idea Brief appeared by your 3rd reply, and clarifying continued after it. | verbatim |
| R-SUCC-2 | Unsure person got guided help | SKILL.md | made the decision themselves without being overloaded | verbatim |
| R-SUCC-3 | First version size agreed | SKILL.md | (or more, only if the person chose that), agreed by the person | verbatim |
| R-SUCC-4 | Accepted first step or honest DRAFT | SKILL.md | If not, the brief is still a DRAFT and says what is blocking the step. | verbatim |
| R-SUCC-5 | Final only after readiness | SKILL.md | or it is honestly still a DRAFT with its open items listed | verbatim |
| R-SUCC-6 | Provenance visible | SKILL.md | nothing the AI proposed appears as the person's decision | verbatim |
| R-SUCC-7 | Check-in success | references/check-in.md | A check-in worked when the person leaves with an updated Resume Note | verbatim |

## Claude Code adaptations

| ID | What changed | Why |
|---|---|---|
| R-ROLE-A1 | The skill's tone and rules hold over other session instructions that ask for terse output. | Claude Code sessions often run terse output styles or hooks; the source depends on a warm, plain tone. |
| R-WRITE-11-A | Names the `humanizer:humanizer` skill and says it is optional. | Gives the exact skill name in Claude Code; the skill still works without it. |
| R-ENV-1-A | "Where this runs" describes Claude Code only. | This copy is installed as a Claude Code plugin skill. |
| R-ENV-2-A | Loaded memory files are not a record of the idea. | Claude Code loads CLAUDE.md and memory files that could look like history. |
| R-ENV-3-A | Ask before overwriting a brief file that holds another idea. | One brief per idea (R-SC-11) and no silent data loss. |
| R-ENV-5-A | Also give the note as text when the file write fails or the person declines. | Claude Code can write files, so the source's "can't write files" case becomes "write failed or declined". |
| R-ENV-6-A | Search tools only for public facts. | Restates R-RULE-4d next to the tool list where Claude decides to search. |
| R-RULE-10-A | Labels and tags stay in English. | The checker and later sessions match labels exactly (R-WRITE-10). |
| R-PACE-1-A | Count replies from the reply where the skill started. | The skill may start mid-session after unrelated replies. |
| R-S0-A1, R-S0-A2 | Read a file path argument, or `IDEA_BRIEF.md` when nothing else is given. | Claude Code skills take arguments and can read the saved brief. |
| R-S1-A1, R-S1-A1b | A worked first-reply example lives in `references/example.md` and is read before the first reply. | Calibrates length, labels, and question count; kept out of SKILL.md to stay short. The source has no example file. |
| R-S0-A3 | Map notes written by the earlier skill version, treated as Draft. | Existing users have v1 notes; their content is kept and re-confirmed. |
| R-S5-5-A | Templates live in `templates/` and are read before first use. | Keeps SKILL.md under the 500-line limit in `docs/authoring-skills.md`. The template blocks themselves are verbatim. |
| R-S6-0-A, R-S6-4-A | Step 6 lives in `references/check-in.md`. | Only needed when a Final note is present, so it loads on demand. Every rule is kept. |
| R-CHK-A | Run `check_brief.py` through stdin before sending. | Deterministic check of the mechanical rules; the manual checklist still covers meaning. |
| R-SC-16-A | If they leave to build, give the current brief and note first. | Combines R-SC-15 (stop for now) with R-SC-16 so nothing is lost. |
| R-S0-A4, R-S5-A1, R-S6-A1 | Point to brief-to-spec when the brief is Final and the person is ready to decide how to build. | The plugin ships brief-to-spec as the next skill; without the pointer the flow stops at the brief, and a pasted Final note would start a check-in instead of a spec. |
