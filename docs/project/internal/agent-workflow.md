# Agent workflow

[AGENTS.md](../../../AGENTS.md) defines the project principles. This
runbook supplies the operational steps for one task. It does not grant authority
to pick unrelated issues, repeat a milestone loop, merge, or publish a release;
use the scope authorized by the current user request.

## 1. Establish scope and a worktree

Read the applicable instructions, current issue, and current implementation.
Record a narrow acceptance condition and exclusions. An old issue's diagnosis
may no longer describe the code. A milestone goal is not a single PR's scope.
Give new issues labels and the user-agreed milestone; leave PR milestones unset.
Track validated unrelated findings separately rather than growing the diff.

From the primary checkout, use a dedicated branch and worktree based on the
current remote base. Substitute task-specific names in these examples:

```sh
repo_root=$(git rev-parse --show-toplevel)
branch_name=issue/NUMBER-short-name
worktree_dir="$repo_root/build/agent-worktrees/issue-NUMBER"
git fetch origin main
git worktree add -b "$branch_name" "$worktree_dir" origin/main
```

Do not reset, clean, or edit the primary checkout or another task's worktree.
If resuming an existing branch, inspect its state instead of recreating it.
Respect sandbox permissions for Git metadata and network access; use the
environment's approval mechanism where required.

While a PR waits for CI, work on an independent issue in another worktree when
authorized. Normally keep one CI-waiting task and one active implementation,
with separate scope, artifacts, and checkpoints. Dependent changes must wait
for their prerequisites. When the base advances, inspect relevant code, build,
and test changes and integrate them when necessary; the updated head needs its
own CI result. Unconsumed documentation-only base changes do not inherently
invalidate implementation tests, but never claim unequal trees are identical
and always obey repository up-to-date requirements.

## 2. Implement, focus-test, and create a draft

Implement the general rule at its owning compiler layer. Keep upstream common
sources aligned and do not add legacy-artifact fallbacks. Use the narrowest
checks that exercise the change; inspect existing coverage before adding tests
that duplicate an existing contract. Avoid issue-number-only code comments.

Once focused checks pass, commit, push the task branch, and create the draft:

```sh
gh pr create --draft --base main --head "$branch_name" \
  --title 'Concise outcome' --body-file /absolute/path/to/pr-body.md
```

The description contains the problem, bounded solution, issue link, focused
results, and outstanding full-gate steps. Update pending steps as they finish,
but do not accumulate a chronological status diary or large status tables.

Documentation/comment-only changes to files not executed or consumed by the
build or gates are exempt from the full gate.
Name that exemption in the PR and check the actual changed paths: some Markdown
files are package-version or schema gate inputs. Use `git diff --check`, link
checks, and the selector's dry run as appropriate. For example:

```sh
bash scripts/gate.sh --dry-run AGENTS.md docs/project/internal/agent-workflow.md docs/README.md
```

## 3. Final gate, ready, and CI

After material fixes, rerun focused checks. Push the stable final diff and use
the complete CI full gate on that immutable PR head as the final validation.
Local focused checks remain required; a duplicate
local `make verify` is not routine. Keep it available as a diagnostic equivalent,
including during CI outages, without bypassing repository-required checks.
A change-aware subset is not a replacement for the full CI gate.

For the [verify workflow](../../../.github/workflows/verify.yml), confirm success of
`prerequisites`, both `verify-nunit` shards, all `verify-core` lanes
(`test-corpus`, `compile-fail`, `lowering`, `integration`, `target-universe`,
`dll2klib-e2e`), the standalone `frontend-parser` lane, `packaged-sdk`, and the final `verify` aggregate.
The corpus lane validates the combined NUnit outputs and audits the complete ILVerify baseline.
Inspect individual jobs: a skipped, cancelled, incomplete, or partial run is
not a passing full gate. Check other repository-required checks too. Record
the PR head SHA, run URL/ID, run head SHA, and job conclusions; they must refer
to the final head, not an earlier successful push. For example:

```sh
gh pr view NUMBER --json headRefOid
gh run view RUN_ID --json headSha,status,conclusion,jobs,url
gh pr checks NUMBER
```

If CI fails, reproduce with its failing stage/focused test locally and iterate
there before pushing the fix. Every new behavior-affecting head needs its own
successful full CI gate. Non-consumed documentation/comment-only edits retain
their gate exemption; repository protections still apply.

When the required validation is complete, update the concise PR description
and mark it ready:

```sh
gh pr ready NUMBER
gh pr checks NUMBER
gh pr view NUMBER --json headRefOid,isDraft,mergeStateStatus,url
```

GitHub Copilot review is not part of the merge workflow. Do not request or
re-request it and do not wait for it after Ready. Repository-required checks
still apply.

Investigate CI failures and validate any findings already present before making
changes. Explain justified non-adoption in the thread and resolve it when
authorized.

When a required check is unavailable, report it accurately and seek a current,
scoped user decision if work cannot proceed. An exception does not imply
approval, extend to other checks, or authorize changes to protections or
administrator bypasses.

## 4. Merge, preserve evidence, and clean up

When merge is authorized, confirm the actual final head, CI for that head,
review dispositions, and any explicit exceptions. Use normal repository rules
and a head match so an intervening push cannot silently change what is merged:

```sh
gh pr merge NUMBER --squash --match-head-commit FINAL_HEAD_SHA
```

Confirm GitHub reports the PR merged and check the linked issue's disposition.
Do not describe an open or merely mergeable PR as merged, and do not leave an
authorized merge implicitly to the user. If rules still block it, report the
specific blocker rather than bypassing them.

Before removing the task worktree, preserve a compact receipt outside it: base,
tested head and merged commit/tree, PR URL, focused/full-gate results and logs,
CI links, and exceptions. Keep necessary repros,
not a copy of the entire worktree or multi-GB disposable caches. Check tracked,
untracked, and ignored task outputs for anything that must be retained. Inspect
the exact path and `git status --short --untracked-files=all`, then remove only
the task's clean worktree with `git worktree remove /absolute/task/worktree`.
Do not force removal when it reports uncommitted work.

Remove used task-owned probes and temporary builds once no process needs them.
Never recursively delete broad directories or another task's work. Report
material removal and what is preserved or reproducible. Do not accumulate
`archived-worktree` copies.

## Waiting and resuming

Keep a compact current checkpoint outside the disposable worktree: scope,
issue/PR, worktree/branch, base/head, validation status with log paths, live
process/session handles, exceptions, and next action. Completed history belongs
in receipts, not the active to-do list.

Use resumable process handles and durable logs for long checks. Poll the same
process at sensible intervals; an observation timeout, empty output, or missing
report is not an exit status. Do not launch duplicates or repeatedly reanalyze
unchanged state to fill waiting time. Give concise progress updates without
claiming unobserved success. After interruption/restart, reconcile the checkpoint
with actual processes, Git, PR, and CI state before continuing. Do not reread
completed historical PRs simply because context compacted.
Use an independent task's worktree to overlap useful implementation with CI
waiting, within the bounded concurrency described in section 1.

## Requested releases

A release is a milestone: see [the release process](../../kolt/release-process.md)
for the binding model — `release/<version>` branch, all milestone work
merged into it, one pull request into `main` that **only the repository
owner approves and merges** (agents never merge it), then automated
tag/GitHub-release/milestone closure. Release only when requested; do not
save time by weakening the release contract or redoing already valid checks.

Before reporting completion, confirm all of the following:

- The requested version in `packaging/Kolt.Versions.props` matches the
  release branch and is merged, with valid final-gate/CI evidence.
  Reconcile the tested and merged trees; do not tag an untested integration
  result.
- Every issue in the milestone is closed before the release PR is merged.
  The automation refuses open milestone issues and never closes them itself.
- The annotated matching `vVERSION` tag points to the exact merge commit
  and the GitHub Release exists for it. A version bump or local package
  build is not a release.
- The five packages are published to nuget.org by the trusted-publishing
  workflow dispatched on the tag (protected `nuget` environment; see the
  release process). Report completion only after the push succeeded and
  the milestone closed; a built `.nupkg` or an approved-but-failed login
  is not publication. Partial upload is not completion.

Do not rebuild downstream atomicfu, coroutines, or UI repositories solely as a
release ritual unless the user requests that work. If publication or public
smoke is blocked, report the exact incomplete step instead of calling it done.
