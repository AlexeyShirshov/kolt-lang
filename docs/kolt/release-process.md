# Release process: one milestone, one release branch

Status: adopted for Kolt releases; workflow and automation adapted from the
`AlexeyShirshov/pginline` milestone-release pipeline
(`release-milestone.yml` + `scripts/release_milestone.py`). Package
publishing to a NuGet feed is **not** part of this process yet (see
"Packages" below).

## Model

- **A release is a milestone.** The milestone title is exactly the version,
  e.g. `0.2.0`. There is one release branch per milestone:
  `release/<version>`, created from `main`.
- **All milestone work lands on the release branch** — task branches merged
  into it, or direct commits on it. Nothing for the milestone goes straight
  to `main`.
- **The release branch reaches `main` through one pull request**
  (`release/<version>` → `main`). That pull request is approved and merged
  **only by the repository owner**. Agents open and prepare it (green CI,
  complete description) but never merge it.
- **On merge, automation cuts the release** (`.github/workflows/release-milestone.yml`):
  an annotated `v<version>` tag on the exact merge commit, a GitHub
  release, and closure of the milestone.
- Every milestone issue must be **closed before the release PR is merged**.
  The automation refuses to tag a milestone with open issues; it never
  closes issues on its own — finishing or moving an issue out of the
  milestone is a human decision made beforehand.

## Preparing a release branch

1. Create `release/<version>` from the current `main`.
2. Make `<KoltVersionPrefix>` in `packaging/Kolt.Versions.props` equal to
   `<version>` on that branch (plus the copies `scripts/pack-nuget.sh`
   guards: SDK `Sdk.props` defaults and `global.json` pins). The automation
   verifies the declared prefix against the branch name at the merge
   commit and refuses mismatches — bump first, merge afterwards.
3. Land all milestone work on the branch; close or move every issue in the
   milestone.
4. Open the `release/<version>` → `main` PR, wait for the full CI gate on
   its head, and hand it to the repository owner for approval and merge.

## What the automation does (and refuses to do)

`scripts/release_milestone.py`, run by the workflow on the merged commit:

1. `resolve` — the PR is merged, targets `main`, originates in this
   repository, its head is `release/<version>`, the merge commit is
   reachable from `main`, exactly one milestone is titled `<version>`,
   `packaging/Kolt.Versions.props` declares `<version>`, and the milestone
   has no open issues or pull requests.
2. `test-automation` — the automation's own offline unit tests
   (`scripts/tests/test_release_milestone.py`) pass on the merged tree.
3. `wait-verify` — the `verify` workflow run for the exact merge commit
   (the push run on `main`) concludes successfully. No tag is created
   before this gate.
4. `prepare` — creates the annotated `v<version>` tag whose message carries
   deterministic release notes (milestone description, PR description,
   milestone issue list) plus a machine-readable metadata trailer.
5. `finalize` — creates the GitHub release `Kolt <version>` from the tag
   annotation (metadata trailer stripped).
6. `close` — re-verifies milestone membership against the tag snapshot,
   then closes the milestone.

All steps are idempotent. A failed or interrupted run is retried with
`workflow_dispatch` on `main` with the merged PR number as the only input;
existing tags/releases are preserved, never replaced. Manual lightweight
tags are never touched. A merge commit (rather than squash) keeps the
release branch history visible in `main`; the automation works either way
because it keys on the PR's merge commit.

## Packages

The solution's main build artifact is the set of **five NuGet packages**
built by `make pack` (`scripts/pack-nuget.sh`) into `build/nuget-feed`:
`Kolt.Sdk`, `Kolt.Sdk.Mpp`, `Kolt.Toolchain`, `Kolt.Stdlib` and
`Kolt.Templates`, versioned from `packaging/Kolt.Versions.props`.

Publishing them is **not configured**: this repository has no NuGet feed,
no publishing secrets, variables or environments, and the inherited
upstream publishing path stays removed (see
[baseline build](baseline-build.md#release-audit-publishing-stays-disabled)).
GitHub releases therefore state that package publishing is not configured
and certify the verified source tree only. Configuring publication — a
Kolt feed, a protected publishing environment and trusted publishing
(OIDC), following the pginline `publish-nuget.yml` shape — is a separate,
explicit change; when it lands, milestone closure should move behind the
successful package push, as pginline does.

## Repository settings the owner enables

`main` currently has **no branch protection and no rulesets** (verified
through the GitHub API when this process was adopted), so today the
merge-only-by-owner rule is procedural: agents are instructed never to
merge a `release/*` → `main` pull request. The technical half is a branch
ruleset the owner enables in repository settings:

- target: the default branch (`main`), enforcement **active**, **no
  bypass actors** (not even administrators);
- rules: require a pull request before merging; require status checks
  before merging (`verify`); require branches to be up to date before
  merging; block force pushes; block deletions.

One limit to know: GitHub cannot distinguish the owner from an agent
acting with the owner's credentials, and an author cannot approve their
own pull request. A *technical* approve-and-merge-only-by-owner rule
therefore additionally needs a separate bot/machine account that authors
agent pull requests, with the owner's approval required via `CODEOWNERS`.
Until such an account exists, the ruleset above is the enforceable part
(no direct pushes, no merges without green checks) and the
never-merge-a-release-PR rule binds the agent procedurally.
