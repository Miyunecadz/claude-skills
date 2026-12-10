# miyunecadz-skills

[![Validate](https://github.com/Miyunecadz/claude-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/Miyunecadz/claude-skills/actions/workflows/validate.yml)
[![Latest release](https://img.shields.io/github/v/release/Miyunecadz/claude-skills)](https://github.com/Miyunecadz/claude-skills/releases)

A small collection of [Claude Code](https://code.claude.com) skills, published as a plugin marketplace.

## Install

In Claude Code:

```
/plugin marketplace add miyunecadz/claude-skills
/plugin install miyunecadz-skills@miyunecadz-skills
```

Or from a terminal:

```bash
claude plugin marketplace add miyunecadz/claude-skills
claude plugin install miyunecadz-skills@miyunecadz-skills
```

To update later: `/plugin marketplace update miyunecadz-skills`. What changed in each version is on the [releases page](https://github.com/Miyunecadz/claude-skills/releases).

## Skills

| Skill | What it does | Start it with |
|---|---|---|
| [idea-clarifier](docs/skills/idea-clarifier.md) | Turns a vague idea into a goal in your own words, a plan sized to the idea, and one first step of 60 minutes or less. Plans only; never builds. | `/miyunecadz-skills:idea-clarifier <your idea>` |
| [brief-to-spec](docs/skills/brief-to-spec.md) | Turns a finished Idea Brief into `SPEC.md`: user stories, acceptance criteria, edge cases, out of scope, and the build decisions (platform, stack, data, integrations). Specifies only; never builds. | `/miyunecadz-skills:brief-to-spec IDEA_BRIEF.md` |
| [tech-picker](docs/skills/tech-picker.md) | Compares 2 or 3 options for one build choice (stack, database, hosting, no-code tool) against your skills, time, money, and devices, checks prices and free-plan limits online, and writes a short decision record. Never builds. | `/miyunecadz-skills:tech-picker SPEC.md` |
| [build-planner](docs/skills/build-planner.md) | Turns `SPEC.md` and its brief into build tasks of 60 minutes or less, ordered by dependency, each with a done check. Writes `TASKS.md`, and can load the tasks into GitHub issues, Jira (with Epics and issue types), or Asana. Plans only; never builds. | `/miyunecadz-skills:build-planner SPEC.md` |
| [mvp-builder](docs/skills/mvp-builder.md) | Builds the first version from your Idea Brief (and `SPEC.md` if you have one), one item at a time and at most 3: builds it, runs it, shows you how to try it, and ticks it in the brief when you confirm. Anything outside the first version is politely refused and added to "Later, not now". | `/miyunecadz-skills:mvp-builder IDEA_BRIEF.md` |

## How the skills fit together

The four skills form one path from a loose idea to a build plan. Each one reads the file the previous one wrote, and you can start at any step if you already have its input.

1. **idea-clarifier** turns the idea into `IDEA_BRIEF.md`: the goal, the first version, a plan, and a first step.
2. **brief-to-spec** turns the Final brief into `SPEC.md`: stories, acceptance criteria, edge cases, and how it will be built.
3. **tech-picker** (optional, at any point in step 2 or later) settles one hard build choice with checked prices and writes `decisions/NNNN-<name>.md`. brief-to-spec reads it into the spec.
4. **build-planner** turns the Final spec into `TASKS.md`, and on request GitHub issues, Jira, or Asana.

None of them writes code. Building starts with the first task in `TASKS.md`.

## Contributing

Ideas, bug reports, and improvements are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md).

- [Suggest a skill](https://github.com/Miyunecadz/claude-skills/issues/new?template=skill-idea.yml)
- [Report a bug](https://github.com/Miyunecadz/claude-skills/issues/new?template=bug-report.yml)
- [Writing a skill for this collection](docs/authoring-skills.md)
- [How releases work](docs/releasing.md) (maintainer)

## Repository layout

```
.claude-plugin/   plugin and marketplace manifests
skills/           one folder per skill
tests/            unit tests for the bundled scripts
docs/             user guides and contributor docs
.github/          CI, release workflow, issue and pull request templates
```

## License

[MIT](LICENSE)
