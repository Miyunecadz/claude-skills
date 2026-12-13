# Writing a skill for this collection

This guide covers how skills in this repository are laid out, written, tested, and reviewed. The official reference is the [Claude Code skills documentation](https://code.claude.com/docs/en/skills).

## Layout

The repository root is both the plugin and its marketplace:

```
.claude-plugin/
  plugin.json          plugin name and version
  marketplace.json     marketplace listing (one plugin, source "./")
skills/
  <skill-name>/
    SKILL.md           required
    references/        optional: longer docs the skill reads when needed
    templates/         optional: exact output formats
    scripts/           optional: deterministic helpers
tests/                 unit tests for every script
docs/skills/           one user guide per skill
```

Every folder under `skills/` with a `SKILL.md` is picked up automatically. Users run it as `/miyunecadz-skills:<skill-name>`.

## SKILL.md

```markdown
---
name: my-skill
description: What it does, when to use it (real phrasings people type), and when not to use it.
---

# My skill

Instructions for Claude...
```

### Frontmatter

Use only these fields, so the skill also works when uploaded to claude.ai or the Skills API:

| Field | Required | Notes |
|---|---|---|
| `name` | yes | Lowercase, hyphens, matches the folder name |
| `description` | yes | The only thing Claude sees before the skill loads. Keep it to 1,024 characters or fewer: the [Agent Skills specification](https://agentskills.io/specification) and the Claude API Skills docs set that limit, while Claude Code only cuts its skill listing at 1,536. `tests/test_skill_frontmatter.py` checks it |
| `license` | no | Defaults to the repository licence |
| `compatibility` | no | Requirements such as "Python 3", up to 500 characters |
| `metadata` | no | Free-form, ignored by Claude Code |
| `allowed-tools` | no | Pre-approves tools without prompting. It does **not** restrict tools |

Fields such as `argument-hint`, `disable-model-invocation`, and `context` work in Claude Code but make claude.ai uploads fail. If a skill truly needs one, say why in the pull request.

### Description

Claude decides whether to load a skill from its description alone. A good description:

- says what the skill does and what it produces,
- lists situations and phrasings that should start it, including ones that do not name it,
- says when it should not be used, naming the nearest wrong uses.

### Body

- Write steps Claude can act on without guessing. Put each rule next to the step it governs.
- Explain why a rule matters. Claude follows reasons better than capital letters.
- Keep `SKILL.md` under 500 lines. Move long material to `references/` and say in `SKILL.md` when to read each file.
- Keep rules that apply to every reply in `SKILL.md` itself, not in a reference file that might not get loaded.
- Cover failure paths: missing input, bad input, a script that cannot run.

### Paths to bundled files

Refer to the skill's own files with `${CLAUDE_SKILL_DIR}`, which Claude Code replaces with the skill's folder:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/check.py" input.md
```

The variable is replaced in the Markdown only. It is not set as an environment variable inside Bash commands.

## Scripts

Add a script only when a deterministic check or transformation is worth more than Claude doing it by hand. Scripts in this repository:

- use the Python standard library only,
- make no network calls,
- read input from a file argument or stdin (`-`), and never modify their input,
- exit `0` on success, `1` on a failed check, and `2` on bad usage,
- have tests in `tests/test_<script>.py` that cover passing input, failing input, and bad usage.

The skill must say what to do if the script cannot run, for example "do the checks by hand and carry on".

## Testing

1. Start Claude Code with your working copy: `claude --plugin-dir .`
2. Try at least:
   - a prompt that should start the skill without naming it,
   - an explicit `/miyunecadz-skills:<skill-name>` call,
   - a near miss that should **not** start it,
   - a missing or bad input.
3. After edits, run `/reload-plugins` in the session.
4. Run the checks CI runs:

   ```bash
   claude plugin validate . --strict
   python3 -m unittest discover -s tests
   ```

Describe what you tried in the pull request.

## Before you open the pull request

- [ ] The skill folder name and `name` match.
- [ ] The description says when to use it and when not to.
- [ ] Every file `SKILL.md` mentions exists, and every file in the folder is used.
- [ ] Scripts have tests and the tests pass.
- [ ] `docs/skills/<skill-name>.md` exists and the README has a row for it in the right phase table under "Skills".
- [ ] You did not change the plugin version.
- [ ] A skill on the idea-to-build path uses the file names, status lines, and IDs in [new-skills-contract.md](new-skills-contract.md).
- [ ] Files and replies follow [readable-output.md](readable-output.md): a `Next:` line, no `None` lines, lists of at most 5.
