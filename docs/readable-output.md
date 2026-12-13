# Readable output

Next: answer the 2 decisions below, then roll the rules out to the other 8 skills, one pull request per batch.

Status: rules written; screen-flow converted as the pilot; 8 skills to go.

## What is wrong

The prose is mostly fine. The templates force the clutter. Measured on the `tests/fixtures/*_good_final.md` files (v2.3.0):

1. **No next action.** Only ROADMAP.md says what to do next. Every other file makes the reader work it out.
2. **Lines that say nothing.** `None`, `Not needed:` and bookkeeping labels fill 9 to 28% of lines. SCREENS.md was worst: 21 of 74 lines.
3. **ID soup.** DESIGN.md has 139 ID references in 156 lines; TASKS.md has 88 in 138. Readers follow pointers instead of reading content.
4. **The same thing said several times.** SCREENS.md said each move three times (`Actions:`, `Reached from:`, Navigation). SPEC.md copies the brief's constraints and lists, and ROADMAP.md copies them again.
5. **Instructions inside labels.** The brief's label is `First version includes (up to 3 outcomes unless you chose more, each with its supporting requirements and how you'll know it's done):`. That is a rule for the writer, printed in every file.

Source tags such as `(you accepted my suggestion)` on nearly every line add to all five.

## The rules

Your 10 rules split in two: some fit a chat reply, some fit a saved file.

**Replies** (the "How every reply reads" block, copied into each SKILL.md):

1. Line 1: the state in one line. It replaces a recap, so "restate state" and "no recap" do not clash.
2. Line 2: the next action, or the one question that blocks it. Number multi-step tasks.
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

Same bakery example, same coverage, same checker guarantees:

- Words: 512 to 394 (down 23%).
- Lines that say only `None` or `Not needed`: 8 to 0.
- Bookkeeping lines: 21 to 9. ID references: 53 to 35.
- Navigation moved above the screens. `Reached from:` dropped, because Navigation already says it.
- v2.3.0 files still pass, with two warnings that nudge them to the new shape.

## Decisions for you

1. **Source tags.** Tags prove where each line came from, which is a feature. Recommendation: keep them in Drafts; in a Final file keep only `(checked: source, date)`, because Final already means the person accepted everything.
2. **Old labels.** The long brief label above lives in three checkers. Recommendation: accept both old and new labels for one release, write only the new ones, and drop the old in the release after.

## Rollout

One batch per pull request, least-coupled first:

1. idea-check, tech-picker: few readers, short files.
2. system-design, build-planner: cut ID soup (cite IDs once per entry, not in prose).
3. brief-to-spec: stop copying the brief's lists; link to them by name instead.
4. idea-clarifier, roadmap, mvp-builder: they share the brief's labels, so they change together after decision 2.

For each: add the two rule blocks, rewrite the example first (Claude copies the example's density more than any rule), then the template, checker, fixtures and tests.

## Sources

- Short sentences: [GOV.UK writing guidance](https://www.gov.uk/guidance/content-design/writing-for-gov-uk); the [Australian Style Manual](https://www.stylemanual.gov.au/) suggests an average of 15 words, at most 25.
- Front-load what matters, because people scan the left edge: [Nielsen Norman Group, F-shaped reading](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/).
- Conclusion first: [BLUF](https://en.wikipedia.org/wiki/BLUF_(communication)).
- ADHD-friendly writing: no research-backed style guide was found. The 10 rules come from you, and the sources above support most of them.
