---
name: new-jas-git-repo
description: Set up a new repository under the jasmeralia GitHub account or on Morgan's Gitea - master branch, .gitignore, README, AGENTS.md, CLAUDE.md, LICENSE, CODEOWNERS, Dependabot, Codecov, CodeQL, required checks, auto-merge, secrets and alert-monitor coverage. Use when creating, bootstrapping or first publishing such a repository, or when checking that a newly created one is fully set up. Not for forks or other accounts.
---

# New repository setup

## When to use

Use this only for a **new** repository created under the `jasmeralia` GitHub account or
on Morgan's Gitea.

- **Not for any other GitHub account.**
- **Not for forks.** Forking is done through GitHub directly, and none of these steps
  apply to a fork.
- Creating a repository, or choosing or changing its visibility, needs Morgan's request.
  Ask if the visibility is unstated.

## Check the account first

Before any GitHub repository setup, run:

```sh
gh auth status
```

The account marked `Active account: true` must be `jasmeralia`. If it is another user,
this skill does not apply: stop and say so. Do not switch accounts to get around it.

## What applies

Gitea repositories count as private.

| Item | GitHub public | GitHub private | Gitea |
|---|---|---|---|
| Default branch `master` | yes | yes | yes |
| `.gitignore` with `.kanna/` | yes | yes | yes |
| `README.md`, `AGENTS.md`, `CLAUDE.md` | yes | yes | yes |
| `LICENSE` | MIT by default | proprietary | proprietary |
| `CODEOWNERS` | yes | yes | no |
| Dependabot config, dependency graph, alerts | yes | yes | no |
| Alert-monitor coverage | yes | yes | no |
| Codecov | yes | yes | no |
| CodeQL | yes | only on request (step 5) | no |
| Required checks and Dependabot auto-merge | yes | ask first (step 8) | no |

Private repositories get no CodeQL by default (opt-in: step 5). Never say or imply a
private repository is being code scanned unless an analysis of it has been verified.

## Order

Follow the steps in order. A check can only be required by its exact name after it has
run once, auto-merge without required checks does not wait for CI, and once the checks
are required, later changes go through a pull request.

The template paths below are relative to this skill's folder.

## 1. Create the repository on `master`

The default branch is always `master`, never `main` or anything else. Start the local
repository with `git init -b master`, or rename its branch with `git branch -m master`.

For GitHub, create an empty repository, so that the first branch pushed is `master`.
Substitute the repository's name for `my-repo`:

```sh
R='jasmeralia/my-repo'
gh repo create "$R" --private      # or --public
git remote add origin "git@github.com:$R.git"
```

After the first push (step 7), check the default branch:

```sh
gh api "repos/$R" --jq .default_branch      # must print master
```

If it prints another name, rename that branch with
`gh api -X POST "repos/$R/branches/<name>/rename" -f new_name=master`.

For Gitea, create an empty repository owned by `morgan`, with `master` as its default
branch and no auto-initialization. The host is reachable only from the home network.
Replace `<repo>` inside the quotes:

```sh
repo='<repo>'
git remote add origin "ssh://git@truenas.windsofstorm.net:30009/morgan/$repo.git"
```

After the first push, confirm the default branch in the repository's settings.

## 2. Required files

Create these before the first commit.

- **`.gitignore`**, fitted to the repository:
  - `.kanna/`, so repo-local Kanna state is not committed.
  - Local environment files and secrets (`.env`, `.env.*`, `.dev.vars`), with templates
    such as `!.env.example` kept.
  - Build outputs, caches and generated files.

  Keep source files and useful templates trackable; avoid broad patterns that hide them.
  For `.serena/`, follow the "Serena files" section of the global instructions
  (`global/39-serena-files-global.md` in `jasmeralia-agent-config`).
- **`README.md`**: what the project is, and how to install, run and test it.
- **`AGENTS.md`**: guidance specific to this repository, such as its purpose, layout,
  build, test and lint commands, and delivery workflow. Do not copy global guidance.
- **`CLAUDE.md`**: exactly one line, `@AGENTS.md`. Put any other guidance in `AGENTS.md`.

  ```sh
  printf '@AGENTS.md\n' > CLAUDE.md
  ```
- **`LICENSE`**, filling in the year:
  - Private: `references/LICENSE-proprietary.txt`.
  - Public: `references/LICENSE-MIT.txt`, unless Morgan directs otherwise.
- **`CODEOWNERS`** (GitHub only): copy `references/CODEOWNERS` to `.github/CODEOWNERS`.
  It must contain at least `* @jasmeralia`.

**Gitea ends here:** commit, push `master`, check the default branch, and report. The
remaining steps are GitHub only.

## 3. Dependabot, dependency graph and alerts

Copy `references/dependabot.yml` to `.github/dependabot.yml` and keep one entry for each
ecosystem the repository really uses (`github-actions`, `pip`, `uv`, `npm`, `docker`,
`gomod`, `cargo` and so on). Check names and keys against GitHub's
[options reference](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference)
instead of copying stale ones, and make sure the YAML parses.

Enable alerts, which also enables the dependency graph:

```sh
gh api -X PUT "repos/$R/vulnerability-alerts"
gh api -i "repos/$R/vulnerability-alerts" | head -1          # 204 on, 404 off
```

## 4. CI and Codecov (public and private)

Every GitHub repository, public or private, gets Codecov. It needs a CI workflow that
runs on pull requests and on pushes to `master`. Add the upload after the tests that
write coverage:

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

## 5. CodeQL (public; private only on request)

Private repositories skip CodeQL by default. If Morgan later asks for it on one, enable it
only after Morgan confirms, and then the same way as for a public repository: this step,
the first-analysis check in step 7 and the required checks in step 8 (still asking first,
as step 8 says for private repositories). If GitHub reports that code scanning is
unavailable for the repository, tell Morgan and leave CodeQL off.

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

## 6. Secrets

Set these before the first run. Runs that Dependabot triggers can only read the
**Dependabot** secret store, not the Actions store.

| Secret | Needed for | Actions store | Dependabot store |
|---|---|---|---|
| `CODECOV_TOKEN` | every GitHub repository | yes | yes |
| `DEPENDABOT_MERGE_TOKEN` | auto-merge (step 9) | no | yes |

On typhoon, feed the source files straight to `gh`. Never open, print, copy or log
them.

```sh
gh secret set CODECOV_TOKEN -R "$R" --app actions < ~/.config/codecov-secret
gh secret set CODECOV_TOKEN -R "$R" --app dependabot < ~/.config/codecov-secret
gh secret set DEPENDABOT_MERGE_TOKEN -R "$R" --app dependabot < ~/.config/dependabot-secret
gh secret list -R "$R" --app actions      # names only
gh secret list -R "$R" --app dependabot
```

The merge token needs write access to the new repository's contents and pull requests,
and to workflows for Actions updates. If it is limited to selected repositories, Morgan
has to add the new one.

## 7. Push and verify the first runs

Push the initial files (everything except the auto-merge workflow) with
`git push -u origin master`. Check the default branch (step 1) and the dependency graph,
then confirm the runs succeeded:

```sh
gh api "repos/$R/dependency-graph/sbom" --silent && echo ok  # 404 means disabled
gh run list -R "$R" --branch master --json workflowName,status,conclusion,url
```

For a public repository, also confirm the first CodeQL analysis:

```sh
gh api "repos/$R/code-scanning/analyses?tool_name=CodeQL&ref=refs/heads/master" \
  --jq '.[] | [.category, .error, .commit_sha] | @tsv'
```

Expect one analysis per matrix language, for the commit just pushed, with an empty error
column. A green workflow run alone is not enough.

## 8. Required checks

For a public repository, require CI and every `Analyze (<language>)` check on `master`.
Take the names from the first run:

```sh
gh api "repos/$R/commits/$(git rev-parse HEAD)/check-runs" \
  --jq '.check_runs[] | [.name, .conclusion] | @tsv'
```

If the repository already has a ruleset or branch protection, add the checks there.
Otherwise edit the contexts in `references/ruleset.json` and create it (`15368` is the
GitHub Actions app). Set `ruleset_path` to the path of the edited file:

```sh
gh api "repos/$R/rulesets" --jq '.[].name'
gh api -X POST "repos/$R/rulesets" --input "$ruleset_path"
gh api "repos/$R/rules/branches/master" \
  --jq '.[] | select(.type == "required_status_checks")
        | .parameters.required_status_checks[].context'
```

For a private repository, stop and ask Morgan before this step and the next. Required
checks would block the direct-to-`master` push workflow, the plan may not offer
rulesets, and without required checks auto-merge does not wait for CI.

## 9. Dependabot auto-merge

Only after the required checks are active, allow auto-merge:

```sh
gh api -X PATCH "repos/$R" -F allow_auto_merge=true -F allow_squash_merge=true
```

Then add `references/dependabot-auto-merge.yml` as
`.github/workflows/dependabot-auto-merge.yml` through a pull request. It must act only on
Dependabot pull requests: on the pull request that adds it, which a person opened, its
job must show as skipped. Dependabot pull requests opened before it merged are not
picked up until Dependabot updates them (comment `@dependabot recreate`).

## 10. Alert monitoring

`git-activity-monitor` sends Dependabot and CodeQL alerts to Discord. Its `OWNERS` list
includes `jasmeralia`, which covers every non-fork, non-archived repository of the
account, so a new one needs no per-repository setup. Confirm that, and that
`ENABLED_EVENTS` includes `alerts`.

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
