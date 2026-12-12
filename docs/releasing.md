# Releasing

Releases are for the maintainer. A release is a Git tag such as `v1.2.0` plus a GitHub Release with notes written for users.

## Version numbers

The version lives in `.claude-plugin/plugin.json`. Installed copies stay on their version until it changes, so every release must bump it. The **Release** workflow works out the bump for you:

| Change since the previous tag | Bump | Example |
|---|---|---|
| A skill is removed or renamed (a `skills/<name>/SKILL.md` that was there is gone) | major | 1.4.2 to 2.0.0 |
| A new skill (a new `skills/<name>/SKILL.md`) | minor | 1.4.2 to 1.5.0 |
| Anything else: fixes, wording, docs | patch | 1.4.2 to 1.4.3 |

Git cannot tell a new feature in an existing skill from a fix, or see that a skill behaves differently in a way users rely on. For those, either:

- label the pull request `release: minor` or `release: major` before or after merging it (a label only ever raises the bump), or
- pick `minor` or `major` instead of `auto` when you start the workflow.

Create the labels once:

```bash
gh label create "release: minor" -R Miyunecadz/claude-skills --color 1D76DB --description "Release bumps the minor version"
gh label create "release: major" -R Miyunecadz/claude-skills --color B60205 --description "Release bumps the major version"
```

## Steps

1. Open **Actions > Release > Run workflow** on `main`. Leave **Version bump** on `auto`, or pick a level. Tick **Only work out and show the version** to see the result first without changing anything. From the terminal:

   ```bash
   gh workflow run release.yml -R Miyunecadz/claude-skills -f bump=auto -f dry_run=true
   ```

2. The workflow then:
   1. runs the same checks as **Validate**,
   2. works out the next version from the changes since the previous tag and shows it in the run summary,
   3. opens a pull request titled "Release v1.2.0" that changes only the version in `plugin.json`,
   4. waits for **Validate** to pass on that pull request and squash-merges it,
   5. tags the merge commit and pushes the tag.

3. The tag starts the workflow again, and that run:
   1. runs the same checks as **Validate**,
   2. stops if the tag does not match the version in `plugin.json`,
   3. collects the squash-merged pull requests since the previous tag,
   4. asks Groq to rewrite them as plain-language notes for users,
   5. creates the GitHub Release with those notes and an update instruction.

4. Read the release on GitHub. If the notes need a fix, edit the release text there.

Users get the update with `/plugin marketplace update miyunecadz-skills`.

The workflow stops without changing anything if there are no commits since the previous tag, if the tag already exists, or if `plugin.json` does not hold the previous tag's version. If **Validate** fails on the release pull request, fix the problem, merge the pull request yourself, and push the tag by hand (below). If the run fails after the merge, the version is bumped but not tagged; push the tag by hand at the merge commit, or a new run will stop because `plugin.json` no longer matches the previous tag.

### Setup: `RELEASE_TOKEN`

`main` only accepts pull requests, and only an admin may create `v*` tags. The workflow's own `GITHUB_TOKEN` can do neither, and a pull request it opens would not start **Validate**. So the workflow acts as you, with a token stored as the `RELEASE_TOKEN` secret.

1. Create a [fine-grained personal access token](https://github.com/settings/personal-access-tokens/new) for the `Miyunecadz/claude-skills` repository only, with **Contents: Read and write** and **Pull requests: Read and write**. Give it an expiry date and renew it when GitHub warns you.
2. Store it without pasting it anywhere visible:

   ```bash
   gh secret set RELEASE_TOKEN -R Miyunecadz/claude-skills
   ```

Without the secret, a dry run still works; a real run stops at the first step with an error that names the secret.

### Releasing by hand

The old way still works, for example when the workflow cannot run:

1. Open a pull request that changes only the version in `.claude-plugin/plugin.json`. Title it "Release v1.2.0", and merge it once **Validate** passes.
2. Tag the merge commit and push the tag:

   ```bash
   git checkout main && git pull
   git tag v1.2.0
   git push origin v1.2.0
   ```

The tag starts the release run described in step 3 above.

## Release notes with Groq

The notes come from `.github/scripts/release_notes.py`. It sends only the pull request titles, descriptions, and the list of changed files (all public) to the Groq API, with instructions to write in plain words, use only those facts, and skip changes that do not affect users.

### Setup

| Setting | Where | Value |
|---|---|---|
| `GROQ_API_KEY` | Repository secret | Your Groq API key |
| `GROQ_MODEL` | Repository variable (optional) | A Groq model ID. Default: `openai/gpt-oss-120b` |

Set the secret without pasting the key anywhere visible:

```bash
gh secret set GROQ_API_KEY -R Miyunecadz/claude-skills
```

It prompts for the value and stores it encrypted. To change the model:

```bash
gh variable set GROQ_MODEL -R Miyunecadz/claude-skills --body "llama-3.3-70b-versatile"
```

Check [Groq's model list](https://console.groq.com/docs/models) for current production models.

### If Groq fails

If the key is missing, the API is down, the rate limit is hit, or the reply is empty, the workflow logs a warning and uses GitHub's own generated notes instead. A release is never blocked by Groq.

### Good input makes good notes

The notes are only as good as the pull request titles and descriptions. Write them for users: "idea-clarifier now asks fewer questions after the draft" is better than "refactor step 2 logic".

## Fixing a bad release

Tags matching `v*` are protected against deletion and moving. As admin you can bypass that:

```bash
gh release delete v1.2.0 -R Miyunecadz/claude-skills --yes
git push --delete origin v1.2.0
git tag -d v1.2.0
```

Usually it is simpler to leave the bad release and publish a patch release.
