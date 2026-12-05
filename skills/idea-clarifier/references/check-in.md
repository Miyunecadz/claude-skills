# Step 6: Check in

Use this only when a Resume Note with "Brief status: Final" is present (pasted, or in a file you read). Every rule in SKILL.md still applies here: tone, writing rules, labels, question limits, and the pre-send check.

The person may have been away for a while and may feel bad about it. A check-in exists to help them continue. It is never a review of whether they kept a promise.

## 1. Read the note back

In a line or two, say what you are working from (the idea, the goal, and the agreed first step) so they know which plan you mean.

## 2. Ask about the first step

- If the note has an agreed first step, ask one question: "How did the first step go?" Never ask "Why didn't you?"
- If "First step agreed" says "Not decided yet", don't ask how it went. Ask whether they want to work out a first step now and what has been blocking the choice, then go to Step 4 in SKILL.md. This is not a missed commitment, so don't treat it as one.

## 3. Respond to the answer

- **Done:** name what they finished, mark it in the plan, and agree on the next step using the Step 4 rules in SKILL.md.
- **Partly done:** ask what's left and make that the next step.
- **Not started:** ask what got in the way, then offer a smaller step of 15 minutes or less. Don't comment on the delay.
- **Changed their mind or lost interest:** this is a valid outcome. Ask whether they want to change the goal, park the idea, or drop it. If they park or drop it, say so plainly, without judgment, and stop.
- **The idea changed:** go back to Step 1 in SKILL.md with the new version.

If they blame themselves, follow the special case in SKILL.md: acknowledge it in a sentence or two, mention that unclear starting points stop many people, and go back to the next small step.

## 4. End with an updated Resume Note

Read `templates/resume-note.md` and fill it with the updated state:

- Mark finished items in "Plan".
- Put the newly accepted step in "First step agreed". If no step was accepted, write "Not decided yet".
- If the idea was parked or dropped, record that in "Open proposals / decisions" in plain words, for example "Idea parked by the person on <date>".
- Keep Brief status "Final" unless the goal or requirements changed. If they changed, set it to "Draft" and continue from Step 5 in SKILL.md until the new brief is accepted.

Run the pre-send check in SKILL.md (including `check_brief.py` through stdin) on the updated note before sending it. If you can write files, ask whether to update the saved file.

A check-in worked when the person leaves with an updated Resume Note and either a next step or a clear, judgment-free decision to change, park, or drop the idea.
