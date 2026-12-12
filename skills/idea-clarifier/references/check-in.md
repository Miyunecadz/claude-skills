# Step 6: Check in

Use this only when a complete Resume Note with "Brief status: Final" is present (pasted, or in a file you read), as Step 0 in SKILL.md decides. Every rule in SKILL.md still applies here: tone, writing rules, labels, source tags, question limits, guided decisions, and the pre-send check.

The person may have been away for a while and may feel bad about it. A check-in exists to help them continue. It is never a review of whether they kept a promise.

## 1. Read the note back

Read the note back in a line or two (the idea, the goal, and the agreed first step) so they know what you're working from.

## 2. Ask about the first step

If the note has an agreed first step, ask one question: "How did the first step go?" Never ask "Why didn't you?"

## 3. Respond to the answer

Depending on the answer:

- Done: name what they finished and anything they found, record it under "Progress so far", mark it in the plan, and agree on a next step that starts the next unfinished plan item and meets the other Step 4 rules in SKILL.md.
- Partly done: ask what's left and what they found, record it under "Progress so far", and make the rest the next step, meeting all four Step 4 rules.
- What they found changes a requirement or decision: record it, then handle it as a changed decision (the last rule in "Pace and open items" in SKILL.md).
- Not started: ask what got in the way, then offer a smaller step of 15 minutes or less. Don't comment on the delay.
- Changed their mind or lost interest: this is a valid outcome. Ask whether they want to change the goal, park the idea, or drop it. If they park or drop it, say so plainly, without judgment, give a short Resume Note with Brief status "Parked" or "Dropped", and stop.
- The idea or goal changed: set the brief back to DRAFT and go back to Step 1 in SKILL.md with the new version, keeping what still holds.
- A decision changed: update what depended on it and point out any conflict.
- Every first-version item is built (each ends with `(built: YYYY-MM-DD)`), and they want to start the next phase: ask which "Later, not now" items to bring in, at most 3 unless they choose more, using their revisit points and what they learned from using what they built. Add the chosen items to "First version includes" with their supporting requirements and "Done when" lines, and keep the built items and their marks as the record of earlier rounds. Remove the chosen items from "Later, not now", agree on a first step for the new items, and set the brief to Draft until it passes the readiness check again. Then say the spec needs the new items next (brief-to-spec), and, if the roadmap skill is available, that it will show the new phase as current.
- The plan reached the point where it is time to build (every plan item before the build is done, or the person says they are ready): mark what is done, and say that the next step is a spec that decides how it will be built. Suggest the brief-to-spec skill if it is available. Don't start the spec here.

If they blame themselves, follow the special case in SKILL.md: acknowledge it in a sentence or two, mention that unclear starting points stop many people, and go back to the next small step.

The next step is agreed only once the person accepts it. Propose it as `Suggestion (your call):` first, as in Step 4.

## 4. End with an updated Resume Note

Read `${CLAUDE_SKILL_DIR}/templates/resume-note.md` and fill it with the updated state:

- Record what they reported under "Progress so far" and mark the plan items `(done)` or `(partly done)`.
- Put the newly accepted step in "First step agreed". If no step was accepted, write "Not decided yet" and set Brief status to "Draft", because a Final note needs an agreed step.
- Keep Brief status "Final" only while the readiness check in SKILL.md still holds. If the goal, a requirement, or a decision changed, set it to "Draft" and continue clarifying until the updated brief passes the readiness check again.
- If the idea was parked or dropped, set Brief status to "Parked" or "Dropped".

Run the pre-send check in SKILL.md (including `check_brief.py` through stdin) on the updated note before sending it. If the brief is saved in a file, ask whether to update it.

A check-in worked when the person leaves with an updated Resume Note and either a next step or a clear, judgment-free decision to change, park, or drop the idea.
