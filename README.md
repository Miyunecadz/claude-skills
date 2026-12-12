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

The skills are grouped by phase of the path, in the order you would use them. Each group notes the role whose work it covers.

### Shape the idea

Product work: what to build, for whom, and why. Mostly the product owner or product manager role.

| Skill | What it does | Start it with |
|---|---|---|
| [idea-clarifier](docs/skills/idea-clarifier.md) | Turns a vague idea into a goal in your own words, a plan sized to the idea, and one first step of 60 minutes or less. Plans only; never builds. | `/miyunecadz-skills:idea-clarifier <your idea>` |
| [idea-check](docs/skills/idea-check.md) | Checks, before the spec, whether something already does the job and whether the brief's riskiest assumption holds. Searches for existing tools and signs of demand, cites each source, and ends with a verdict: build it, use or adapt an existing tool, or rethink first. Writes `IDEA_CHECK.md`. Never builds. | `/miyunecadz-skills:idea-check IDEA_BRIEF.md` |
| [brief-to-spec](docs/skills/brief-to-spec.md) | Turns a finished Idea Brief into `SPEC.md`: user stories, acceptance criteria, edge cases, out of scope, and the build decisions (platform, stack, data, integrations). Specifies only; never builds. | `/miyunecadz-skills:brief-to-spec IDEA_BRIEF.md` |

### Design

How it works and what it is built with: tech lead, UX, and engineering work.

| Skill | What it does | Start it with |
|---|---|---|
| [tech-picker](docs/skills/tech-picker.md) | Compares 2 or 3 options for one build choice (stack, database, hosting, no-code tool) against your skills, time, money, and devices, checks prices and free-plan limits online, and writes a short decision record. Never builds. | `/miyunecadz-skills:tech-picker SPEC.md` |
| [screen-flow](docs/skills/screen-flow.md) | Turns `SPEC.md` into `SCREENS.md`: every screen in plain words, what it shows, what you can do there, where each action leads, and its empty and error states, tied to the spec's stories and edge cases. Text only; no mockups or code. | `/miyunecadz-skills:screen-flow SPEC.md` |
| [system-design](docs/skills/system-design.md) | Turns `SPEC.md` into `DESIGN.md` for a developer to review: components, interfaces with request and response shapes, a typed data model, access and security, and limits. Offers each design choice as options with a labelled recommendation and records your own solution as yours. No implementation code. | `/miyunecadz-skills:system-design SPEC.md` |

### Plan and build

Turning the spec into tasks and a working first version: project manager or tech lead, then developer.

| Skill | What it does | Start it with |
|---|---|---|
| [build-planner](docs/skills/build-planner.md) | Turns `SPEC.md` and its brief into build tasks of 60 minutes or less, ordered by dependency, each with a done check. Writes `TASKS.md`, and can load the tasks into GitHub issues, Jira (with Epics and issue types), or Asana. Plans only; never builds. | `/miyunecadz-skills:build-planner SPEC.md` |
| [mvp-builder](docs/skills/mvp-builder.md) | Builds the first version from your Idea Brief (and `SPEC.md` if you have one), one item at a time and at most 3: builds it, runs it, shows you how to try it, and ticks it in the brief when you confirm. Anything outside the first version is politely refused and added to "Later, not now". | `/miyunecadz-skills:mvp-builder IDEA_BRIEF.md` |

### Track

Where you are and what comes after the first version: product or project manager.

| Skill | What it does | Start it with |
|---|---|---|
| [roadmap](docs/skills/roadmap.md) | Shows where you are on the path, with each file and its status and the one skill to run next, and groups the brief's "Later, not now" items into phases after the first version. Writes `ROADMAP.md`. Never builds. | `/miyunecadz-skills:roadmap` |

## How the skills fit together

The skills form one path from a loose idea to a built first version. Each one reads the files the earlier ones wrote, and you can start at any step if you already have its input. Only the brief is required; the steps marked optional are there when they help.

1. **idea-clarifier** turns the idea into `IDEA_BRIEF.md`: the goal, the first version, a plan, and a first step.
2. **idea-check** (optional) tests the brief against the outside world: does something already do this, and is the riskiest assumption true? It writes `IDEA_CHECK.md` with lines to paste into the brief.
3. **brief-to-spec** turns the Final brief into `SPEC.md`: stories, acceptance criteria, edge cases, and how it will be built.
4. **tech-picker** (optional, at any point from step 3 on) settles one hard build choice with checked prices and writes `decisions/NNNN-<name>.md`. brief-to-spec and system-design read it.
5. **screen-flow** (optional) describes every screen the spec needs in `SCREENS.md`, in plain words.
6. **system-design** (optional) writes the technical design in `DESIGN.md`, for a developer to accept or replace. For a Small idea or a no-code tool it offers to skip.
7. **build-planner** turns the Final spec, and the screens and design when they exist, into `TASKS.md`, and on request GitHub issues, Jira, or Asana.
8. **mvp-builder** builds the first version one item at a time and ticks each item in the brief once you confirm it works.

**roadmap** can run at any point. It reads the status line of every file above, tells you where you are and the one next step, and keeps the phases after the first version in `ROADMAP.md`, so a long project never loses its thread.

Steps 1 to 7 plan, analyse, and design; none of them writes code. Building starts with mvp-builder, or with the first task in `TASKS.md` if you build yourself.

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
