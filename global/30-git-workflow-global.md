## Git workflow

Commit changes by default, even when pushing or opening a PR must wait, unless Morgan
explicitly directs otherwise. Prefer a clean git state before review so changes are easy
to inspect or revert.

Choose the delivery workflow by repository type:

- **Public/shared repositories Morgan maintains:** use a feature branch and PR: create a
  branch, commit, push it, open a PR, then merge with `gh pr merge --squash` by default
  and watch the resulting Actions run.
- **Private repositories, including all Gitea-hosted repositories:** commit and push
  directly to `master`; a PR is not required unless Morgan directs otherwise. Morgan's
  Gitea instance is not publicly exposed, so treat its repositories as private.
- **Fork repositories:** ask Morgan whether to use a feature branch or the repository's
  actual primary branch. If Morgan chooses the primary branch, inspect the repository's
  default branch instead of assuming its name. Never raise a PR against upstream unless
  Morgan explicitly requests it.

If Copilot review was requested, wait for it and address its findings before merging. If
the Copilot quota is exhausted, skip Copilot review. If a review is stalled, ask Morgan
for direction; do not merge while a requested review is pending. The exception is a
pending CODEOWNERS review request on `nclemons78`, which does not block merging.

### Verify all required PR checks

Codecov checks are always delayed and may report after the Actions workflow finishes.
Inspect the full current PR check rollup with `gh pr view <number> --json
statusCheckRollup,mergeStateStatus,reviewDecision,reviewRequests` or `gh pr checks
<number>`. Verify every required status context configured by branch protection or
rulesets. Refresh and keep checking while any required context is pending or has not
appeared. Report success only when all required contexts succeed; name any pending or
failed context.

Do not infer that `mergeStateStatus: BLOCKED` means review is the blocker. Check
required statuses, `reviewDecision`, and review requests, and identify only blockers
supported by that evidence.
