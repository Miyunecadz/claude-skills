# Sending tasks to a tracker

Read this before creating anything in GitHub, Jira, or Asana. TASKS.md stays the plan; the tracker is a copy of it. The commands below are for you to run on the person's behalf after they agree. They never go into TASKS.md.

Ask before every bulk creation, as SKILL.md Step 4 says: where, how many, and how Epics and types map. Create parents first, then tasks in list order. If anything fails partway, stop, report what was created and what wasn't, and ask before retrying, so nothing is created twice.

Tracker products change their fields and importers. The notes below were checked against the vendors' help pages and community answers in December 2026. If a step fails or a field is missing, say so and fall back to the import file or to TASKS.md; don't guess field names.

## How the task fields map

| TASKS.md | GitHub | Jira | Asana |
|---|---|---|---|
| `Epic:` | a parent issue per Epic, plus a label such as `F1` | an issue of type Epic; each task's parent is that Epic | a section per Epic |
| `Type:` | a label (`story`, `task`) | the issue type (Story, Task, or the project's own) | a tag, or text at the top of the description |
| `### T4. <title>` | issue title, starting with `T4` | Summary, starting with `T4` | task name, starting with `T4` |
| `Do:`, `Done check:`, `Covers:`, `Design:` | issue body | Description | Description |
| `Estimate:` | text in the body | Original Estimate | text in the description |
| `Depends on:` | "Depends on #12" in the body | a "blocks" link, or text in the Description | a dependency, or text in the description |

Keep the task ID at the start of every title. It is how TASKS.md, the tracker, and later conversations refer to the same task.

The issue or ticket body is:

```
Covers: S1.1, AC1.1
Design: SC2, C1, I1
Depends on: T2 (#12)
Estimate: 45 min

Do: <Do line>

Done check: <Done check line>

From TASKS.md, built from SPEC.md.
```

Leave out the `Design:` line when the task has none or it is `None`.

## GitHub issues

Use the `gh` command-line tool if it is installed and signed in. Check with `gh auth status`. If it isn't signed in, ask the person to run `! gh auth login` themselves; never ask for a token.

1. Confirm the repository: `gh repo view --json nameWithOwner`. If the current folder isn't the right repository, ask for `owner/name`.
2. Create the labels that don't exist yet (one per Epic, such as `F1`, `Setup`, plus `story` and `task`) with `gh label create`. Labels that exist are left as they are.
3. Create one parent issue per Epic, titled with the Epic (`F1. Take an order in one place`), with the item's "Covers brief Done when" line in the body.
4. Create the task issues in list order with `gh issue create --title ... --body-file ... --label ...`, writing each body to a temporary file in the session's temporary folder. Replace `T2` in "Depends on" with `T2 (#12)` once #12 exists.
5. Attach each task to its parent: if the repository supports sub-issues, use `gh api` with the REST sub-issues endpoint (`POST /repos/{owner}/{repo}/issues/{parent_number}/sub_issues` with the child's numeric `id`, not its number). If that fails, edit the parent's body to hold a checklist of its task issues (`- [ ] #13`) instead.

Without `gh`, offer TASKS.md only. The person can copy tasks by hand, or install and sign in to `gh` and come back.

## Jira

Jira groups tickets under Epics. Each first-version item becomes one Epic; `Setup` becomes an Epic too unless the person prefers setup tickets without one. Ask which project key to use and whether the project's issue types are the usual Story and Task; if they use others (for example Spike for research), use theirs and record them in the `Type:` lines.

With a connected Jira tool (an Atlassian or Jira MCP server, or a Jira CLI the person already uses and is signed in to):

1. Look up the project and its issue types first, so names match.
2. Create the Epics, then each task with its type, summary, description, the Epic as parent, and the estimate as Original Estimate (for example `45m`).
3. Add "blocks" links for dependencies if the tool supports issue links; otherwise leave them in the description.

Without a connected tool, make a CSV file for Jira's importer:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/export_tasks.py" TASKS.md --format jira > tasks-jira.csv
```

It has one row per Epic and per task, with `Issue Id`, `Parent`, `Issue Type`, `Summary`, `Description`, `Original Estimate`, and `Labels`. Tell the person:

- Import it with the CSV importer. The administrator importer (System > External system import) has handled estimates more reliably than the per-project one.
- In the field mapping, map `Issue Id` to Issue Id and `Parent` to the parent field (some versions call it Parent Id). That is what puts tasks under their Epics.
- `Original Estimate` is in seconds (2700 is 45 minutes), which is what Jira's importer reads. Check one imported ticket; some importers have rounded estimates.
- Dependencies are in each description; adding "blocks" links after import is optional.

## Asana

Each Epic becomes a section in one project. Ask which project, or whether to create one.

With a connected Asana tool (an Asana MCP server):

1. Create the sections, then the tasks in list order, each in its section, with the body as the description.
2. Add dependencies if the tool supports them (Asana's dependencies need a paid plan); otherwise keep them in the description.

Without a connected tool, make a CSV file for Asana's importer:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/export_tasks.py" TASKS.md --format asana > tasks-asana.csv
```

Its columns are `Name`, `Description`, `Section`, `Type`, `Estimate (minutes)`, in the order Asana's help asks for (name first, then description, then section). Tell the person to check the column mapping in the import preview, because Asana has put tasks under "No value" when a section column wasn't mapped. Dependencies are in each description; Asana's CSV import doesn't reliably link them.

## Other trackers

For Linear, Trello, Notion, or anything else, use a connected tool if one exists, following the same mapping (Epic as project, list, or parent; ID at the start of every title; body as above). Otherwise give TASKS.md and say the tracker isn't supported yet.
