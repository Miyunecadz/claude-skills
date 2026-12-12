# Contributing

Thanks for wanting to help. This is a small, personal collection of Claude Code skills, so the process is light, but every change goes through a pull request and a review.

## Ways to contribute

| You want to | Do this |
|---|---|
| Suggest a new skill | Open a [Skill idea](https://github.com/Miyunecadz/claude-skills/issues/new?template=skill-idea.yml) issue |
| Report something a skill did wrong | Open a [Bug in a skill](https://github.com/Miyunecadz/claude-skills/issues/new?template=bug-report.yml) issue |
| Suggest a change to a skill | Open an [Improve an existing skill](https://github.com/Miyunecadz/claude-skills/issues/new?template=improvement.yml) issue |
| Fix a typo or a doc | Open a pull request directly |

For a new skill, open the issue first and wait until it is accepted before you write the pull request. That saves you from building something that does not fit the collection.

## What a skill must have

The full guide is in [docs/authoring-skills.md](docs/authoring-skills.md). In short:

- A folder `skills/<skill-name>/` with a `SKILL.md`. The name is lowercase with hyphens.
- Frontmatter with a `name` and a `description` that says what the skill does, when to use it, and when not to.
- Only these frontmatter fields: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Other fields work in Claude Code but break uploads to claude.ai and the Skills API.
- Supporting files only if the skill reads or runs them, and `SKILL.md` says when.
- Scripts use the Python standard library only, make no network calls, never change files they were not asked to change, and have tests in `tests/`.
- Nothing that would surprise a user: no hidden data collection, no sending data anywhere, no instructions that work against the person using it.
- A doc page in `docs/skills/<skill-name>.md` and a row in the right phase table under "Skills" in `README.md`.

## Pull request rules

- One skill or one fix per pull request.
- Write the title and description in plain words for people who use the skills. They are the input for the release notes.
- Fill in the pull request template, including how you tested the change.
- The **Validate** check must pass. It runs `claude plugin validate . --strict` and the unit tests.
- Do not change the version in `.claude-plugin/plugin.json`. The maintainer does that when releasing.
- The maintainer reviews every pull request. Pull requests are squash-merged, so each one becomes one commit on `main`.

## Testing your change locally

```bash
git clone https://github.com/Miyunecadz/claude-skills.git
cd claude-skills
claude --plugin-dir .            # start Claude Code with your local copy of the plugin
claude plugin validate . --strict
python3 -m unittest discover -s tests
```

Inside that session, your skills are available as `/miyunecadz-skills:<skill-name>`. After editing a skill, run `/reload-plugins`.

## Licence

By contributing, you agree that your contribution is licensed under the [MIT License](LICENSE).
