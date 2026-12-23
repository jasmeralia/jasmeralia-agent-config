---
name: new-github-repo-setup
description: Set up a new GitHub repository that Morgan creates - .gitignore, Dependabot, dependency graph and alerts, CodeQL, Codecov, required checks, Dependabot auto-merge, secrets and alert-monitor coverage. Use when creating, bootstrapping or first publishing a new repository, or when checking that a newly created one is fully set up. Not for forks.
---

# New GitHub repository setup

## When to use

Use this for every **new** repository Morgan creates.

- **Not for forks.** Forking is done through GitHub directly, and none of these steps
  apply to a fork.
- A new Gitea repository only needs the `.gitignore` in step 1.
- Creating a repository, or choosing or changing its visibility, needs Morgan's request.
  Ask if the visibility is unstated.

## What applies

| Item | Private | Public |
|---|---|---|
| `.gitignore` with `.kanna/` | yes | yes |
| Dependabot config, dependency graph, alerts | yes | yes |
| Alert-monitor coverage | yes | yes |
| Codecov | no | yes |
| CodeQL | no | yes |
| Required checks and Dependabot auto-merge | ask first (step 7) | yes |

Private repositories get no CodeQL unless Morgan explicitly authorizes GitHub Code
Security spending. Never say or imply a private repository is being code scanned.

## Order

Follow the steps in order. A check can only be required by its exact name after it has
run once, auto-merge without required checks does not wait for CI, and once the checks
are required, later changes go through a pull request.

Commands below assume these, and the template paths are relative to this skill's folder.
Replace `master` in the templates if the default branch differs.

```sh
R=<owner>/<repo>
BRANCH=<default branch>
```

## 1. `.gitignore`

Create or update a `.gitignore` that fits the repository before the first commit:

- `.kanna/`, so repo-local Kanna state is not committed.
- Local environment files and secrets (`.env`, `.env.*`, `.dev.vars`), with templates
  such as `!.env.example` kept.
- Build outputs, caches and generated files.

Keep source files and useful templates trackable; avoid broad patterns that hide them.
For `.serena/`, follow the "Serena files" section of the global instructions
(`global/39-serena-files-global.md` in `jasmeralia-agent-config`).

## 2. Dependabot, dependency graph and alerts

Copy `references/dependabot.yml` to `.github/dependabot.yml` and keep one entry for each
ecosystem the repository really uses (`github-actions`, `pip`, `uv`, `npm`, `docker`,
`gomod`, `cargo` and so on). Check names and keys against GitHub's
[options reference](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference)
instead of copying stale ones, and make sure the YAML parses.

Once the repository exists on GitHub, enable alerts, which also enables the dependency
graph, and check both:

```sh
gh api -X PUT "repos/$R/vulnerability-alerts"
gh api -i "repos/$R/vulnerability-alerts" | head -1          # 204 on, 404 off
gh api "repos/$R/dependency-graph/sbom" --silent && echo ok  # 404 means disabled
```

## 3. CI and Codecov (public)

The repository needs a CI workflow that runs on pull requests and on pushes to the
default branch. Add the upload after the tests that write coverage:

```yaml
      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v7
        with:
          token: ${{ secrets.CODECOV_TOKEN }}
          files: coverage.xml
```

A failed upload does not fail the job by default, so read that step's log on the first
run and confirm the report appears on Codecov. If nothing in the repository produces
coverage, tell Morgan instead of adding an upload that sends nothing.

## 4. CodeQL (public)

Use a GitHub Actions workflow, **not** default setup: default setup cannot exclude
Dependabot pull requests. Copy `references/codeql.yml` to
`.github/workflows/codeql.yml` and set the matrix to the repository's languages:

- Identifiers: `actions` (whenever there are workflows), `c-cpp`, `csharp`, `go`,
  `java-kotlin`, `javascript-typescript`, `python`, `ruby`, `rust`, `swift`.
- After a push, `gh api "repos/$R/code-scanning/default-setup" --jq .languages` lists
  what GitHub detects. Reading it enables nothing.
- `build-mode: none` suits interpreted languages, C/C++, C#, Java and Rust. Go, Kotlin
  and Swift need `autobuild` or manual build steps, and Swift needs a macOS runner.

Leave default setup off; with it on, GitHub rejects this workflow's results.

Keep the Dependabot condition on the steps. A condition on the whole job would skip the
matrix too, and the required `Analyze (<language>)` check might never report.

## 5. Secrets

Set these before the first run. Runs that Dependabot triggers can only read the
**Dependabot** secret store, not the Actions store.

| Secret | Actions store | Dependabot store |
|---|---|---|
| `CODECOV_TOKEN` (public) | yes | yes |
| `DEPENDABOT_MERGE_TOKEN` | no | yes |

On typhoon, feed the source files straight to `gh`. Never open, print, copy or log
them.

```sh
gh secret set CODECOV_TOKEN -R "$R" --app actions < ~/.config/codecov-secret
gh secret set CODECOV_TOKEN -R "$R" --app dependabot < ~/.config/codecov-secret
gh secret set DEPENDABOT_MERGE_TOKEN -R "$R" --app dependabot < ~/.config/dependabot-secret
gh secret list -R "$R" --app actions      # names only
gh secret list -R "$R" --app dependabot
```

For an organization-owned repository, check whether an organization secret already
covers it before adding a repository one. The merge token needs write access to the new
repository's contents and pull requests, and to workflows for Actions updates. If it is
limited to selected repositories, Morgan has to add the new one.

## 6. Push and verify the first runs

Push the initial files (everything except the auto-merge workflow), then confirm CI and
CodeQL succeed on the default branch:

```sh
gh run list -R "$R" --branch "$BRANCH" --json workflowName,status,conclusion,url
gh api "repos/$R/code-scanning/analyses?tool_name=CodeQL&ref=refs/heads/$BRANCH" \
  --jq '.[] | [.category, .error, .commit_sha] | @tsv'
```

For a public repository, expect one analysis per matrix language, for the commit just
pushed, with an empty error column. A green workflow run alone is not enough.

## 7. Required checks

For a public repository, require CI and every `Analyze (<language>)` check on the
default branch. Take the names from the first run:

```sh
gh api "repos/$R/commits/$(git rev-parse HEAD)/check-runs" \
  --jq '.check_runs[] | [.name, .conclusion] | @tsv'
```

If the repository already has a ruleset or branch protection, add the checks there.
Otherwise edit the contexts in `references/ruleset.json` and create it (`15368` is the
GitHub Actions app):

```sh
gh api "repos/$R/rulesets" --jq '.[].name'
gh api -X POST "repos/$R/rulesets" --input <edited ruleset.json>
gh api "repos/$R/rules/branches/$BRANCH" \
  --jq '.[] | select(.type == "required_status_checks")
        | .parameters.required_status_checks[].context'
```

For a private repository, stop and ask Morgan before this step and the next. Required
checks would block the direct-to-default-branch push workflow, the plan may not offer
rulesets, and without required checks auto-merge does not wait for CI.

## 8. Dependabot auto-merge

Only after the required checks are active, allow auto-merge:

```sh
gh api -X PATCH "repos/$R" -F allow_auto_merge=true -F allow_squash_merge=true
```

Then add `references/dependabot-auto-merge.yml` as
`.github/workflows/dependabot-auto-merge.yml` through a pull request. It must act only on
Dependabot pull requests: on the pull request that adds it, which a person opened, its
job must show as skipped. Dependabot pull requests opened before it merged are not
picked up until Dependabot updates them (comment `@dependabot recreate`).

## 9. Alert monitoring

`git-activity-monitor` sends Dependabot and CodeQL alerts to Discord. It needs no
per-repository setup when the owner is in its `OWNERS` list, which covers every non-fork,
non-archived repository of that owner. Otherwise add `<owner>/<repo>` to `REPOSITORIES`.
`ENABLED_EVENTS` must include `alerts`, and its GitHub token must be able to read both
alert types for the repository.

It runs as a TrueNAS cron job (home network only). Its `.env` also holds secrets, so
read only these lines:

```sh
ssh truenas.windsofstorm.net \
  "grep -E '^(OWNERS|REPOSITORIES|ENABLED_EVENTS)=' /mnt/myzmirror/git-activity-monitor/.env"
```

First-poll behavior for a newly covered repository:

- **CodeQL:** every alert already open is sent once; fixed and dismissed ones are
  recorded silently. Later polls send new, reopened, fixed and dismissed alerts.
- **Dependabot:** existing alerts are recorded silently; only later changes are sent.
- A repository where code scanning is unavailable is logged and skipped.

## Finish

Report each row of the table as done and verified, skipped (with the reason), or waiting
on Morgan. Do not call an item done on the strength of a committed file alone.
