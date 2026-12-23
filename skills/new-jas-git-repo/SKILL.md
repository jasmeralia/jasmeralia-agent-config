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
| CI workflow running `make ci` | yes | yes | no |
| Codecov | yes | yes | no |
| CodeQL | yes | only on request (step 5) | no |
| Required checks | yes | deferred (step 8) | no |
| Dependabot auto-merge | yes | yes | no |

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

Shell variables may not carry over from one call to the next, so every block below that
uses `R` sets it again. Substitute the same name in each.

After the first push (step 7), check the default branch:

```sh
R='jasmeralia/my-repo'
gh api "repos/$R" --jq .default_branch      # must print master
```

If it prints another name, rename that branch, with its name in `old`:

```sh
R='jasmeralia/my-repo'
old='main'
gh api -X POST "repos/$R/branches/$old/rename" -f new_name=master
gh api "repos/$R" --jq .default_branch
```

The rename may not show at once. Repeat the last command until it prints `master`, and
only then continue.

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
- **`LICENSE`**, replacing `<year>` in the template with the current year (`date +%Y`):
  - Private: `references/LICENSE-proprietary.txt`.
  - Public: `references/LICENSE-MIT.txt`, unless Morgan directs otherwise.
- **`CODEOWNERS`** (GitHub only): copy `references/CODEOWNERS` to `.github/CODEOWNERS`.
  It must contain at least `* @jasmeralia`.

**Gitea ends here:** commit, push `master`, check the default branch, and report. The
remaining steps are GitHub only.

## 3. Dependabot, dependency graph and alerts

Copy `references/dependabot.yml` to `.github/dependabot.yml`. Give every manifest location
its own entry, for each ecosystem the repository really uses (`github-actions`, `pip`,
`uv`, `npm`, `docker`, `gomod`, `cargo` and so on), with `directory` set to where that
manifest actually is. For example, `package.json` files in `web/` and `api/` need two
`npm` entries, `/web` and `/api`. `github-actions` uses `/`. Check names and keys against
GitHub's
[options reference](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference)
instead of copying stale ones, and make sure the YAML parses.

Enable alerts, which also enables the dependency graph:

```sh
R='jasmeralia/my-repo'
gh api -X PUT "repos/$R/vulnerability-alerts"
gh api -i "repos/$R/vulnerability-alerts" | head -1          # 204 on, 404 off
```

## 4. CI and Codecov (public and private)

Every GitHub repository, public or private, gets a CI workflow that runs `make ci` on
pull requests and on pushes to `master`:

1. Copy `references/Makefile` to `Makefile`, or add its targets to the existing one.
   Replace the placeholder `lint` and `test` commands with the ones for the project's
   language. `ci` runs `lint` and then `test`.
2. Copy `references/ci.yml` to `.github/workflows/ci.yml` and add the language setup and
   dependency installation that `make ci` needs.

The job is named `ci`, and on a public repository the ruleset (step 8) requires that
exact context. The context in the ruleset must match the job name: if one changes, change
the other.

Codecov upload is optional until the repository has coverage. Once it does, add the
upload after the tests that write it:

```yaml
      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v7
        with:
          token: ${{ secrets.CODECOV_TOKEN }}
          files: coverage.xml
```

A failed upload does not fail the job by default, so read that step's log on the first
run and confirm the report appears on Codecov. While nothing in the repository produces
coverage, leave the upload out and tell Morgan.

## 5. CodeQL (public; private only on request)

Private repositories skip CodeQL by default. If Morgan later asks for it on one, enable it
only after Morgan confirms, and then the same way as for a public repository: this step
and the first-analysis check in step 7. Its checks are not required for now (step 8). If
GitHub reports that code scanning is unavailable for the repository, tell Morgan and
leave CodeQL off.

Use a GitHub Actions workflow, **not** default setup: default setup cannot exclude
Dependabot pull requests. Copy `references/codeql.yml` to
`.github/workflows/codeql.yml` and set the matrix to the repository's languages:

- Identifiers: `actions` (whenever there are workflows), `c-cpp`, `csharp`, `go`,
  `java-kotlin`, `javascript-typescript`, `python`, `ruby`, `rust`, `swift`.
- After a push, `gh api repos/jasmeralia/my-repo/code-scanning/default-setup --jq .languages`
  lists what GitHub detects. Reading it enables nothing.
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
| `DEPENDABOT_MERGE_TOKEN` | every GitHub repository, for auto-merge (step 9) | no | yes |

The source files are on typhoon. Check that both exist first:

```sh
test -f ~/.config/codecov-secret && echo 'codecov: present' || echo 'codecov: missing'
test -f ~/.config/dependabot-secret && echo 'dependabot: present' || echo 'dependabot: missing'
```

If either is missing, as on another host, stop and ask Morgan to set the GitHub secrets.
Otherwise feed the files straight to `gh`. Never open, print, copy or log them or their
values.

```sh
R='jasmeralia/my-repo'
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
R='jasmeralia/my-repo'
gh api "repos/$R/dependency-graph/sbom" --silent && echo ok  # 404 means disabled
gh run list -R "$R" --branch master --json workflowName,status,conclusion,url
```

Then verify the first Dependabot job for **each** entry in `.github/dependabot.yml`. This
is required:

```sh
R='jasmeralia/my-repo'
gh run list -R "$R" --event dynamic --limit 50 \
  --json workflowName,displayTitle,status,conclusion,url \
  --jq '.[] | select(.workflowName == "Dependabot Updates")'
```

Each entry needs a successful run whose title names its ecosystem and directory (such as
`pip in /. - Update #...`). A missing or failed run usually means a wrong `directory` or
ecosystem: read its log, fix the entry and check again. If no runs are listed at all,
ask Morgan to check the Dependabot tab under Insights, Dependency graph.

For a public repository, also confirm the first CodeQL analysis:

```sh
R='jasmeralia/my-repo'
gh api "repos/$R/code-scanning/analyses?tool_name=CodeQL&ref=refs/heads/master" \
  --jq '.[] | [.category, .error, .commit_sha] | @tsv'
```

Expect one analysis per matrix language, for the commit just pushed, with an empty error
column. A green workflow run alone is not enough.

## 8. Required checks (public)

Required checks are deferred for private repositories for now: skip this step on them and
do not create the ruleset. Morgan will decide later how to gate them (for example, a
ruleset that targets specific branches, or requiring pull requests).

On a public repository, require the `ci` check on `master`, and every
`Analyze (<language>)` check where CodeQL is enabled. This also blocks direct pushes of
unchecked commits, so later changes go through a pull request. Take the names from the
first run:

```sh
R='jasmeralia/my-repo'
gh api "repos/$R/commits/$(git rev-parse HEAD)/check-runs" \
  --jq '.check_runs[] | [.name, .conclusion] | @tsv'
```

If the repository already has a ruleset or branch protection, add the checks there.
Otherwise edit a copy of `references/ruleset.json` and create it (`15368` is the GitHub
Actions app). Its `ci` context must match the CI job name. Keep one `Analyze (<language>)`
context per CodeQL matrix language, and remove them all where CodeQL is off: a required
check that never reports blocks every merge. Set `ruleset_path` to the path of the edited
file:

```sh
R='jasmeralia/my-repo'
ruleset_path='/path/to/ruleset.json'
gh api "repos/$R/rulesets" --jq '.[].name'
gh api -X POST "repos/$R/rulesets" --input "$ruleset_path"
gh api "repos/$R/rules/branches/master" \
  --jq '.[] | select(.type == "required_status_checks")
        | .parameters.required_status_checks[].context'
```

If GitHub refuses the ruleset, tell Morgan and skip step 9: without required checks
auto-merge does not wait for CI.

## 9. Dependabot auto-merge

Every GitHub repository, public or private, auto-merges Dependabot pull requests, on a
public one once the required checks pass. No approval is needed to set this up or for a
merge. A private repository has no required checks for now, so auto-merge there merges
Dependabot pull requests without a CI gate.

Allow auto-merge (on a public repository, only after the required checks are active):

```sh
R='jasmeralia/my-repo'
gh api -X PATCH "repos/$R" -F allow_auto_merge=true -F allow_squash_merge=true
```

Then add `references/dependabot-auto-merge.yml` as
`.github/workflows/dependabot-auto-merge.yml` through a pull request. It must act only on
Dependabot pull requests: on the pull request that adds it, which a person opened, its
job must show as skipped. Dependabot pull requests opened before it merged are not
picked up: leave them alone for Morgan to triage manually.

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
