## Git workflow

Commit changes by default, even when pushing or opening a PR must wait. Morgan may
explicitly direct otherwise. Prefer a clean git state before review so the changes
are easy to inspect or revert.

Choose the delivery workflow by repository type:

- **Public/shared repositories Morgan maintains:** use a feature branch and PR:
  1. `git checkout -b feat/short-description`
  2. Commit, then `git push -u origin <branch>`
  3. `gh pr create`
  4. Merge with `gh pr merge --squash` (default; see below)
  5. Watch the resulting GHA run before reporting done
- **Private repositories:** commit and push directly to `master`; a PR is not
  required.
- **Fork repositories:** ask Morgan whether the changes should go to a branch or
  `master`. Never raise a PR against the upstream repository unless Morgan explicitly
  requests it.

After merging any PR, switch the working copy back to master and pull: `git checkout master && git pull`. Then use `gh run watch` to monitor the GitHub Actions run to completion in real time. Do not use `gh run list` retroactively as a substitute -- watching it succeed is not the same as observing it already finished.

If Copilot review was requested for a PR, wait for it to finish and address its
findings before merging. Green required checks do not override a pending Copilot
review. If the review appears stalled, escalate to Morgan and wait for their
direction; never merge on your own just because the review is slow.

### Verify every required PR check, including delayed Codecov results

Do not treat a successful GitHub Actions workflow as proof that every required PR
check has passed. `gh run watch <run-id>` watches that Actions run only; independent
checks such as `codecov/project` and `codecov/patch` may report after the workflow
finishes, even if its coverage-upload step succeeded.

Before reporting a PR as green, ready, or blocked, inspect the PR's full current check
rollup (`gh pr view <number> --json statusCheckRollup,mergeStateStatus,reviewDecision,
reviewRequests`) or `gh pr checks <number>`, and verify every required status context
configured by the base branch's protection rules or rulesets. After Actions finishes,
refresh the PR checks and keep waiting/rechecking while any required context is pending
or has not appeared yet. Report success only when every required context is completed
successfully; call out any pending or failed context by name.

Do not infer that `mergeStateStatus: BLOCKED` means review is the blocker. Check the
required status results and `reviewDecision`/review requests first, and identify only
the blocker supported by that evidence. A green Actions run, a successful upload step,
or a stale PR snapshot is not enough to make that diagnosis.

**Why:** On 2026-10-05, after fixing PR #63's audit failure, the Actions run passed but
`codecov/project` and `codecov/patch` were posted roughly 50 seconds later. I mistook a
review request for the blocker while those required Codecov checks were still pending;
after the checks arrived, both passed and the merge state became clean.
