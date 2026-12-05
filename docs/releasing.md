# Releasing

Releases are for the maintainer. A release is a Git tag such as `v1.2.0` plus a GitHub Release with notes written for users.

## Version numbers

The version lives in `.claude-plugin/plugin.json`. Installed copies stay on their version until it changes, so every release must bump it.

| Change | Bump | Example |
|---|---|---|
| A skill behaves differently in a way users rely on, or a skill is removed or renamed | major | 1.4.2 to 2.0.0 |
| A new skill, or a new feature in an existing skill | minor | 1.4.2 to 1.5.0 |
| Fixes, wording, docs | patch | 1.4.2 to 1.4.3 |

## Steps

1. Open a pull request that changes only the version in `.claude-plugin/plugin.json`. Title it "Release v1.2.0".
2. Merge it once the **Validate** check passes.
3. Tag the merge commit and push the tag:

   ```bash
   git checkout main && git pull
   git tag v1.2.0
   git push origin v1.2.0
   ```

4. The **Release** workflow then:
   1. runs the same checks as **Validate**,
   2. stops if the tag does not match the version in `plugin.json`,
   3. collects the squash-merged pull requests since the previous tag,
   4. asks Groq to rewrite them as plain-language notes for users,
   5. creates the GitHub Release with those notes and an update instruction.

5. Read the release on GitHub. If the notes need a fix, edit the release text there.

Users get the update with `/plugin marketplace update miyunecadz-skills`.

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
