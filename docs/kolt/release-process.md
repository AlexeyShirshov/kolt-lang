# Release process: one milestone, one release branch

Status: adopted for Kolt releases; workflow and automation adapted from the
`AlexeyShirshov/pginline` milestone-release pipeline
(`release-milestone.yml` + `scripts/release_milestone.py`). NuGet
publishing runs as a separate trusted-publishing workflow on the release
tag (see "Packages" below).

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
4. `generate` (read-only job, pginline `release/0.1.10` pattern) — a model
   writes human, user-facing release notes from bounded evidence: patches
   for product/packaging files only (test, documentation and automation
   files excluded), plus the milestone description, PR text and issues
   with labels as intent references. The evidence is untrusted data. The
   model returns an overview plus breaking-changes / changed / fixed /
   added bullets, each a short plain-text user-facing sentence; issue
   references (#NN) must exist in the evidence. Providers are tried in
   order OpenRouter → OpenCode CLI → Hugging Face, each only when its
   secret is configured (`OPENROUTER_API_KEY`, `OPENCODE_API_KEY`,
   `HF_TOKEN`; models via `RELEASE_NOTES_MODEL` /
   `OPENCODE_RELEASE_NOTES_MODEL` / `HF_RELEASE_NOTES_MODEL` variables,
   defaulting to the pginline free-model choices). The summary JSON is
   strictly validated (exact keys, length/formatting rules, no technical
   implementation detail, issue references checked), transferred
   base64-encoded, and re-validated by `prepare`. Any failure — no secret
   configured, provider error, invalid output — falls back to a
   deterministic summary classified from milestone issues by label/title;
   model failure never blocks a release. The tag's metadata trailer is
   computed from verified facts only, never from model output.
5. `prepare` — creates the annotated `v<version>` tag whose message carries
   the release notes (model summary when available, otherwise the
   deterministic classified summary) plus a machine-readable metadata
   trailer.
6. `finalize` — creates the GitHub release `Kolt <version>` from the tag
   annotation (metadata trailer stripped).
7. `dispatch` — starts `.github/workflows/publish-nuget.yml` on the exact
   tag (a token-created tag does not fire push workflows by itself). That
   workflow re-validates the tag (on `main`, version matches
   `Kolt.Versions.props`), re-checks the `verify` gate of the tagged
   commit, builds the five packages from it, publishes them to nuget.org
   from the protected `nuget` environment via OIDC trusted publishing,
   and only after a successful push runs `close --package-pushed`:
   re-verify milestone membership against the tag snapshot, then close
   the milestone. Until the push succeeds the milestone stays open —
   retry by dispatching the publishing workflow on the tag again.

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

Publishing to nuget.org is automated by
`.github/workflows/publish-nuget.yml` (workflow name "NuGet package
publishing"), dispatched on the release tag as described above:

- the publish job runs in the protected **`nuget` environment** (the
  repository owner is the required reviewer, so each publication is
  approved in the GitHub UI before anything is pushed);
- credentials are **OIDC trusted publishing**, not a long-lived API key:
  the job exchanges its GitHub OIDC token via `NuGet/login` using the
  repository secret `NUGET_USER` (the nuget.org username);
- pushes use `--skip-duplicate`, so a retry after a partial upload
  completes the remaining packages instead of failing on the uploaded
  ones; milestone closure waits for the successful push.

For trusted publishing to actually work, the repository owner creates a
trusted publishing policy on nuget.org with exactly these values:

| Field | Value |
|---|---|
| Repository owner (GitHub user/org) | `AlexeyShirshov` |
| Repository | `kolt-lang` |
| Environment | `nuget` |
| Workflow file name | `publish-nuget.yml` |

and sets the repository secret `NUGET_USER` to the nuget.org username
that owns the policy. Until both exist, the publish job fails at the
NuGet login step after owner approval, no packages are pushed, and the
milestone remains open for a retry. The inherited upstream publishing
path (the old DotKt feed) stays removed (see
[baseline build](baseline-build.md#release-audit-publishing-stays-disabled)).

## Repository settings the owner enables

`main` currently has **no branch protection and no rulesets** (verified
through the GitHub API when this process was adopted), so today the
merge-only-by-owner rule is procedural: agents are instructed never to
merge a `release/*` → `main` pull request and never to push to `main` at
all. The technical half is a branch ruleset the owner enables in
repository settings (recommended specification; the owner's recorded
decision on direct pushes follows below):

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

Owner decision (recorded 2026-12-11): direct pushes to `main` remain
possible **for the owner performing them manually** — that manual path is
intentional and outside any agent's authority. Agents are prohibited
from pushing to `main` in any form (direct push or merging the release
pull request); agent work reaches the remote only on task/release
branches. Committing locally on a `main` checkout is allowed for agents,
pushing it is not. The ruleset above is the technical floor (no
deletions, no force pushes, no bypass actors); the owner-only merge rule
binds agents procedurally.
