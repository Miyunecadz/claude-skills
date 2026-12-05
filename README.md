# miyunecadz-skills

Personal Claude Code skills, published as a plugin marketplace.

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

To get updates later: `/plugin marketplace update miyunecadz-skills`.

## Skills

### idea-clarifier

A plan-only partner for when you have an idea (an app, a design, a product, a tool, a piece of writing, or anything else) but are unsure of the goal or where to start. It does not build anything.

By the end of a session you have:

- the goal, in your own words,
- a plan sized to the idea (a short checklist for a small idea, milestones for a larger one),
- one first step of 60 minutes or less that you can start today,
- an **Idea Brief** and a **Resume Note** you can paste into a later chat to continue.

When you come back with a Resume Note, it checks in on the first step without blame and helps you continue, change, park, or drop the idea.

Start it:

```
/miyunecadz-skills:idea-clarifier I want to make something to help my mum track her medications
```

Or just describe a vague idea; Claude can start the skill on its own. To continue later, paste your RESUME NOTE, or pass the saved file:

```
/miyunecadz-skills:idea-clarifier IDEA_BRIEF.md
```

Notes:

- The brief is saved to `IDEA_BRIEF.md` only if you agree.
- `scripts/check_brief.py` (Python 3, standard library only) checks briefs and notes for the template's mechanical rules. Run it yourself with `python3 skills/idea-clarifier/scripts/check_brief.py <file>`.
- If you use an output-style plugin that forces terse replies, turn it off first; this skill depends on a warm, plain tone.

## Repository layout

```
.claude-plugin/
  plugin.json         plugin manifest
  marketplace.json    marketplace listing (one plugin, source "./")
skills/
  <skill-name>/SKILL.md plus supporting files
```

## Adding a skill

1. Create `skills/<new-skill>/SKILL.md` with `name` and `description` frontmatter.
2. Test locally: `claude --plugin-dir .` from the repo root.
3. Validate: `claude plugin validate . --strict`.
4. Bump `version` in `.claude-plugin/plugin.json` (installed copies stay on the old version until you do), then commit and push.

## License

MIT
