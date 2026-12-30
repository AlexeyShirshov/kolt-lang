# Reproducible baseline build and CI

Status: baseline of the upstream DotKt tree Kolt inherits, plus the CI and
release guards Kolt adds on top. Tracked in [#3](https://github.com/AlexeyShirshov/kolt-lang/issues/3);
package identity is [#1](https://github.com/AlexeyShirshov/kolt-lang/issues/1).
Baseline commit: `8789727b89241c08a08bbf16b073495f686dcb1c`
([upstream](https://github.com/tmyt/dotkt/commit/8789727b89241c08a08bbf16b073495f686dcb1c));
upstream verification of that tree: https://github.com/tmyt/dotkt/actions/runs/48698355656.

## Toolchain pins

| Input | Pin | Source of truth |
|---|---|---|
| .NET SDK | `10.0.100`, roll-forward `latestFeature`, no prereleases | `global.json` |
| .NET runtime for the compiler tools | 10.0.12 or later in the 10.0 line | `docs/user/getting-started.md` |
| Kotlin compiler / frontend | 2.4.21 (embeddable + Gradle plugin), MessagePack core 0.9.12 | `src/compiler/koltc/build.gradle.kts`, `packaging/Kolt.Versions.props` |
| JDK for the frontend build | 25 (a host JVM launches Gradle; the Foojay resolver auto-provisions the JDK 25 toolchain when the host differs; CI installs Temurin 25 explicitly) | `settings.gradle.kts`, `src/compiler/koltc/build.gradle.kts`, `.github/workflows/verify.yml` |
| Gradle | 9.1.0 (wrapper) | `gradle/wrapper/gradle-wrapper.properties` |
| ILVerify | `dotnet-ilverify` 10.0.15, installed by CI; allowed failures are the machine-readable `ILVERIFY_XFAIL` baseline in `tests/run-ilverify.sh` | `.github/workflows/verify.yml` |
| Custom MSBuild SDKs in-repo | `Kolt.Sdk` / `Kolt.Sdk.Mpp` `0.1.0` (renamed from the inherited DotKt identities in #1) | `global.json`, `packaging/Kolt.Versions.props` |
| Host tools | `bash`, `make`, `find`, `tar`, `python3`, `git` (the Makefile and test harnesses are bash/python) | `Makefile`, `scripts/`, `tests/` |

A JVM must be available to launch the Gradle wrapper (`JAVA_HOME` or `java`
on `PATH`); without one `./gradlew` fails before doing anything. Compilation
targets JDK 25 (`jvmToolchain(25)`), which the Foojay resolver in
`settings.gradle.kts` auto-provisions when the host JDK is a different
version; CI simply installs Temurin 25 explicitly instead of relying on that.
The packaged-SDK CI job additionally installs .NET 11 (`11.0.x`) because the
packaged SDK supports `net11.0` targets; the compiler tools themselves run on .NET 10.

## Build and test commands

The Makefile is the only build interface; it orchestrates `scripts/` and
`tests/` and owns the artifact DAG (`koltc` → stdlib KLIB/ref/rt → five packages).

| Goal | Command |
|---|---|
| Full local package build (toolchain → stdlib → 5 NuGet packages into `build/nuget-feed`) | `make pack` |
| Compiler toolchain only (`koltc` installDist + `bir2cir`/`ilemit`/`dll2klib` + MSBuild tasks) | `make toolchain` |
| CLR stdlib artifacts (frontend KLIB, reference DLL, runtime DLL) | `make stdlib` |
| Canonical full gate | `make verify` (= `verify-core` + `verify-packaged-sdk`) |
| Compiler behaviour only (categorized NUnit + ILVerify + negative compilation) | `make verify-tests` |
| Change-aware subset (prints the selected suites and why) | `bash scripts/gate.sh --dry-run` (drop `--dry-run` to execute) |
| Compile (and optionally run) one file | `make dev SRC=path/to/Foo.kt [RUN=1]` |

`make verify-core` is the canonical gate set except the packaged-SDK release
gate: NUnit cohorts, schema + sanity over the freshly emitted BIR/CIR corpus,
synthetic lowering, and the integration lanes (MSBuild projects, target
universe, C# 14 extension ABI, P/Invoke, gate selection, stdlib upstream
alignment, stdlib source arrays, dll2klib end-to-end). See
[`docs/project/internal/agent-workflow.md`](../project/internal/agent-workflow.md) for the lane checklist used to
judge a CI run; the Makefile targets above are the executable definition.

Local full-gate duplication is diagnostic only: the merge gate is the complete
CI run on the final pull-request head.

## CI

`.github/workflows/verify.yml` runs on pushes to `main`, on pull requests, and
by manual dispatch. It needs no repository secrets. Layout:

- `prerequisites` (ubuntu): builds and packs once with `make pack`, archives the
  same-SHA tools, Gradle state and local NuGet feed for the shards.
- `verify-nunit` shards (`core`, `roundtrip`): categorized NUnit cohorts.
- `verify-core / test-corpus`: joins the shard corpora, audits the complete
  ILVerify baseline, then runs schema + sanity over the corpus.
- `verify-core` matrix lanes: `compile-fail`, `lowering`, `integration`,
  `target-universe`, `dll2klib-e2e` (each a Makefile target).
- `packaged-sdk`: restores the five packages from the same-run local feed into
  an isolated package cache and runs every packaged scenario.
- `verify`: aggregate that requires every job above to succeed; a skipped,
  cancelled or partial job is not a pass. This preserves the historical
  required-check name.

Token permissions are least-privilege: `contents: read` and `actions: read`
(jobs consume only same-run artifacts/caches through the runner runtime; no job
manages Actions itself).

### Baseline evidence and gaps

- At the time this document was written, this repository had **no recorded
  GitHub Actions runs** (`gh api repos/AlexeyShirshov/kolt-lang/actions/runs`
  reported a total count of 0 after the #2 documentation PR merged), even
  though both workflows are registered and `active`, and Actions is enabled
  with all actions allowed. The first Kolt-side evidence is therefore the
  `verify` run on the pull request that introduces this document; check the
  PR's checks for the run linked to its final head SHA rather than trusting
  this paragraph afterwards. The upstream run above is the prior evidence for
  the inherited tree itself.
- Platforms: CI executes on `ubuntu-latest` only. Local foundation work was
  done on Linux (WSL2/Ubuntu) with the pins above. Windows is unverified
  (the build assumes bash/make/find/tar; `gradlew.bat` covers only the `koltc`
  sub-build). macOS is unverified (same shell assumptions; filesystem case
  sensitivity has not been audited). Treat non-Linux support as a gap to
  close deliberately, not as inherited fact.
- Pre-existing failures: none are waived here. The inherited gate is expected
  to be green on the baseline (`ILVERIFY_XFAIL` is an audited expected-failure
  baseline, not a waiver list for new failures; every packaged-SDK scenario
  must pass). If a baseline lane is red, record the exact lane, head SHA and
  log link here and in the issue before building on it.

## Release audit: publishing stays disabled

The inherited `.github/workflows/release.yml` published the five DotKt
packages to `https://dotkt.utatane.dev/nuget/index.json` (overridable by a
repository variable) using a `NUGET_API_KEY` secret from a `release`
environment, triggered by any `v*` tag push (plus manual dispatch on a tag).
This repository configures no secrets, variables or environments
(`gh secret list`, `gh variable list` and the environments API are empty), so
the inherited job could not have published — but its trigger still pointed at
the upstream feed under DotKt package identities, which is exactly the
accidental-publication path #1 and #3 exist to remove.

As of this change:

- `release.yml` was a dispatch-only stub with `contents: read`, no secrets,
  no feed and no packaging steps; its only job failed with an explicit
  error. There was no tag trigger, so tagging a tree could never publish
  anything.
- The stub is now replaced by the milestone release automation
  ([release process](release-process.md)): merging a `release/<version>`
  branch into `main` creates the annotated tag and the GitHub release,
  dispatches trusted NuGet publishing on the exact tag, and closes the
  milestone only after a successful package push. Do not restore the
  inherited publish steps.
- Package publication is configured in-repo (protected `nuget`
  environment, OIDC trusted publishing via `NuGet/login`); it becomes
  effective once the owner creates the matching trusted publishing
  policy on nuget.org and sets the `NUGET_USER` repository secret — see
  [the release process](release-process.md#packages) for the exact
  policy values.
