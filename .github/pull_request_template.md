## What this changes

<!-- Plain words. The PR title and this section become the input for the release notes,
     so write them for people who use the skills. -->

## Why

<!-- Link the issue if there is one: "Closes #12". New skills need an accepted "Skill idea" issue first. -->

## Type

- [ ] New skill
- [ ] Improvement to an existing skill
- [ ] Bug fix
- [ ] Docs only
- [ ] Repository or CI

## Checklist

- [ ] One skill or one fix per pull request.
- [ ] `claude plugin validate . --strict` passes.
- [ ] `python3 -m unittest discover -s tests` passes.
- [ ] I tried the change in Claude Code with `claude --plugin-dir .` (describe what you tried below).
- [ ] SKILL.md frontmatter uses only `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
- [ ] Scripts (if any) use the standard library only, make no network calls, and have tests.
- [ ] Docs updated (`docs/skills/<skill>.md` and the right phase table under "Skills" in `README.md`).
- [ ] I did not change the version in `.claude-plugin/plugin.json` (the maintainer does that at release time).

## How I tested it

<!-- The prompts you typed and what Claude did. -->
