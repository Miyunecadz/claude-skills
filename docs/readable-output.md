# Readable output

Next: roll the rules out to the other 8 skills, one pull request per batch, starting with idea-check and tech-picker.

Status: rules written and decided; screen-flow converted as the pilot (v2.4.0); 8 skills to go.

## What is wrong

The prose is mostly fine. The templates force the clutter. Measured on the `tests/fixtures/*_good_final.md` files (v2.3.0):

1. **No next action at the top.** ROADMAP.md has a `Next:` line and the brief has `YOUR FIRST STEP` halfway down. SPEC.md, SCREENS.md, DESIGN.md, and IDEA_CHECK.md make the reader work it out.
2. **Lines that say nothing.** `None`, `Not needed:` and bookkeeping labels fill 9 to 28% of lines. SCREENS.md was worst: 21 of 74 lines.
3. **ID soup.** DESIGN.md has 139 ID references in 156 lines; TASKS.md has 88 in 138. Readers follow pointers instead of reading content.
4. **The same thing said several times.** SCREENS.md said each move three times (`Actions:`, `Reached from:`, Navigation). SPEC.md copies the brief's constraints and lists, and ROADMAP.md copies them again.
5. **Instructions inside labels.** The brief's label is `First version includes (up to 3 outcomes unless you chose more, each with its supporting requirements and how you'll know it's done):`. That is a rule for the writer, printed in every file.

Source tags such as `(you accepted my suggestion)` are dense in some files (21 in SPEC.md's 66 lines) and rare in others (3 in SCREENS.md, 0 in TASKS.md).

## The rules

Your 10 rules split in two: some fit a chat reply, some fit a saved file.

**Replies** (the "How every reply reads" block, copied into each SKILL.md):

1. Line 1: the state in one line. It replaces a recap, so "restate state" and "no recap" do not clash.
2. Line 2: the next action, or the questions that block it (at most 3, numbered). Number multi-step tasks.
3. Wins and failures in one matter-of-fact line each ("Done: saved." / what failed, the fix).
4. At most 5 items per list; group the rest. Times in minutes.
5. No preamble, no closer, no tangents. End with exactly one next step.

**Files** (each template's "How the file reads" block):

1. `Next:` under the status line.
2. The map or summary before the details.
3. Leave out empty fields and sections. Never write `None` or `Not needed:`.
4. Sentences under 25 words, one per line where possible.
5. At most 5 items in a list inside an entry. Lists of records (screens, tasks, stories) are exempt: they are as long as the work.

The checker enforces 1, 3, 4 and 5 as warnings, so old files still pass.

## Pilot: screen-flow

Same bakery example and same coverage. These numbers come from rewriting the test fixture by hand:

- Words: 512 to 394 (down 23%).
- Lines that say only `None` or `Not needed`: 8 to 0.
- Bookkeeping lines: 21 to 9. ID references: 53 to 35.
- Navigation moved above the screens. `Reached from:` dropped, because Navigation already says it.
- v2.3.0 files still pass, with warnings that nudge them to the new shape.
- With 4 or more screens, a Mermaid map sits under the Navigation lines. `check_screens.py --map` draws it from those lines, and the checker fails a map whose arrows or words no longer match, so the picture and the text cannot disagree. Checked: it renders in Mermaid 11.4.1.

No longer enforced as errors: `Empty state:`, `Error states:`, `Reached from:`, the Coverage rows, each Open questions label, and the Decision log. They are optional now, so "nothing to say" and "forgot" look the same to the checker. With `--spec`, story coverage is still checked in full.

Real run, 2026-12-13: `claude -p "/miyunecadz-skills:screen-flow SPEC.md"` on `tests/fixtures/spec_good_final.md`, asked to skip questions and show the draft. v2.3.1 (installed) against this branch (`--plugin-dir`):

- SCREENS.md words: 765 to 519 (down 32%). Whole reply: 1,024 to 737.
- ID references: 73 to 42. Lines that say only `None`: 6 to 0.
- New checker on the v2.3.1 output: 7 warnings (4 sentences over 25 words, a 6-item list, no `Next:`, 6 `None` lines). On this branch's output: 0.
- The new reply opens with its state, numbers its 3 questions, and ends with one next step. The old one ended with a question and a separate next step.
- Still left: a short note after the file partly repeats one of the questions.

A second run with the map, same spec: the skill ran `--map` itself, pasted the map under Navigation inside a four-backtick fence, and the file passed the checker with 0 errors and 0 warnings (573 words, the map included). The reply opened with its state, asked 3 numbered questions, gave a time in minutes, and ended with one next step. Still left: a 4-sentence summary paragraph after the state line, and a 2-line glossary before the closing step.

One run each, so treat the numbers as a direction, not a benchmark.

## Decisions

Decided 2026-12-13, while the maintainer was away, with their go-ahead to decide.

1. **Source tags: keep them for now.** Removing them loses where a line came from, and they are dense only in SPEC.md and DESIGN.md. Revisit when brief-to-spec is converted, with a real run.
2. **Old labels: accept both for one release.** Applies when the brief's skills (idea-clarifier, roadmap, mvp-builder) convert. Write only the new labels; drop the old ones in the release after.
3. **Empty and error states stay optional.** A warning for a screen with neither would fire on every form and sign-in screen. The hand checklist covers it.
4. **`Next:` stays in Final files.** A Final file is a hand-off, and its reader needs the next step most. roadmap stays the authority on where you are.
5. **Acceptance criteria IDs stay out of `Covers:`.** Coverage counts stories, and the criteria live under their story in the spec.

## Rollout

One batch per pull request, least-coupled first:

1. idea-check, tech-picker: few readers, short files.
2. system-design, build-planner: cut ID soup (cite IDs once per entry, not in prose).
3. brief-to-spec: stop copying the brief's lists; link to them by name instead.
4. idea-clarifier, roadmap, mvp-builder: they share the brief's labels, so they change together, under decision 2.

For each: add the two rule blocks, rewrite the example first (Claude copies the example's density more than any rule), then the template, checker, fixtures and tests.

## Sources

- Short sentences: GOV.UK says to "split up sentences that are over 25 words long" ([clear language](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-language/)).
- Most important first: GOV.UK says to "put the most important information first" ([clear structure](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-structure/)).
- People scan the top and the left edge: [Nielsen Norman Group, F-shaped reading](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/) (read from search summaries, not the page).
- Conclusion first: [BLUF](https://en.wikipedia.org/wiki/BLUF_(communication)).
- ADHD-friendly writing: no research-backed style guide was found. The 10 rules come from you, and the sources above support most of them.
