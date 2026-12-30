# Kolt naming and compatibility

Status: decided and implemented for the public surfaces below; tracked in
[#1](https://github.com/AlexeyShirshov/kolt-lang/issues/1). Release/feed
separation is [#3](baseline-build.md#release-audit-publishing-stays-disabled).

## Public naming convention

| Surface | Kolt name | Inherited DotKt name |
|---|---|---|
| Project / repository | Kolt / `kolt-lang` | DotKt / `tmyt/dotkt` |
| Language driver script | `scripts/kolt.sh` (`make dev`) | `scripts/dotkt.sh` |
| Kotlin frontend compiler | `koltc` (`src/compiler/koltc`, Gradle `:koltc`) | `kotc` |
| NuGet packages (5) | `Kolt.Sdk`, `Kolt.Sdk.Mpp`, `Kolt.Toolchain`, `Kolt.Stdlib`, `Kolt.Templates` | `DotKt.*` counterparts |
| Package version | `0.1.0` (embedded Kotlin metadata stays `+kotlin-2.4.21`) | `0.9.37` |
| Shipped assemblies | `Kolt.Stdlib.dll`, `Kolt.Private.Stdlib.dll`, `Kolt.Build.dll` | `DotKt.*` counterparts |
| Frontend stdlib KLIB artifact | `kolt-stdlib-clr-frontend.klib` | `kotlin-stdlib-clr-frontend.klib` |
| Compiler carrier namespace in emitted assemblies | `Kolt.Runtime.CompilerServices` | `DotKt.Runtime.CompilerServices` |
| MSBuild surface | `Kolt*` properties/targets/items (`KoltVersion`, `KoltMultiplatform`, `KoltCompile`-era targets in `Kolt.Toolchain.targets`), `Sdk="Kolt.Sdk"` | `DotKt*` |
| Build environment variables | `KOLT_*` (`KOLT_BUILD_CONFIGURATION`, `KOLT_VERIFY_PREBUILT_FEED`, …) | `DOTKT_*` |
| `dotnet new` templates | `kolt-cli`, `kolt-mpp` (package `Kolt.Templates`) | `dotkt-cli`, `dotkt-mpp` |
| Source file extension | `.kolt` for user code in templates/SDK projects; `.kt` remains accepted everywhere | `.kt` only |
| Internal ABI strings | `plugin:kolt:…`, `-Xkolt-plugin-arguments=`, `kolt_string_table_codec=…` | `plugin:dotkt:…`, `-Xdotkt-…`, `dotkt_string_table_codec=…` |

The stage names `bir2cir`/`ilemit`/`dll2klib` are not brand names and are unchanged.

## The `.kolt` extension

`koltc` accepts authored `.kolt` files anywhere a `.kt` file is accepted
(explicit file arguments and directory source roots). The stock Kotlin
frontend rejects non-`.kt` source entries, so the `koltc` driver materializes
each `.kolt` file as a same-stem `.kt` shadow in a temporary directory for the
frontend, and records the shadow→authored mapping. Positions emitted into BIR
(source spans, declaration positions, PDB sequence points downstream) are
remapped back to the authored `.kolt` paths, verified end-to-end by compiling
and running a `.kolt` program and inspecting its BIR.

Known limitation: diagnostics produced by the *frontend* stage (before IR)
still print the shadow path (correct line/column, temporary `.kt` path).
Backend-stage diagnostics and BIR positions use the authored path. Repository
sources (stdlib, tests) keep the `.kt` extension: the common stdlib must stay
byte-aligned with upstream Kotlin, which owns the `.kt` sources.

## Compatibility decisions

Deliberately broken, per project principles (internal ABI has no compat
fallbacks): package IDs and versions, shipped assembly names, the
`Kolt.Runtime.CompilerServices` carrier namespace, MSBuild property/target
names, `KOLT_*` environment variables, template identities, and the internal
codec/plugin strings above. Artifacts produced by the DotKt toolchain (KLIBs,
BIR/CIR, DLLs) are unsupported by the Kolt toolchain and vice versa; there is
no dual-name reading and no legacy-name reconstruction.

## Retained DotKt names (not Kolt public surface)

- [Original DotKt README](../specs/legacy/dotkt-readme.md) — the upstream
  README at the fork point, linked from the repository README.
- `CHANGELOG.md` history and `docs/kolt/` provenance text (vision, ADR 0001,
  baseline audit) — these record the DotKt origin and stay accurate.
- Upstream-aligned common sources under `src/stdlib/` (except the CLR
  actuals in `src/stdlib/clr/`, whose `Kolt.Runtime.CompilerServices`
  package was renamed with the carrier namespace).
- `eng/KotlinClr.targets` and the `KotlinClr*` in-repo dev-entry properties —
  an internal development entry point, not a published identity.
- Links to upstream issues/commits (`tmyt/dotkt`) where they cite upstream
  records.

## Provenance and publication separation

- Baseline upstream: [`tmyt/dotkt@8789727b89241c08a08bbf16b073495f686dcb1c`](https://github.com/tmyt/dotkt/commit/8789727b89241c08a08bbf16b073495f686dcb1c);
  fork history preserved. Licensing remains Apache-2.0; upstream copyright
  and `THIRD-PARTY-NOTICES.md` are untouched.
- Package metadata (nuspec authors, project URL, repository URL, template
  metadata) now identifies this repository (`AlexeyShirshov/kolt-lang`), never
  the upstream DotKt project or its feed.
- No Kolt package has been published anywhere. The inherited tag-triggered
  release workflow is disabled (#3) and no public Kolt feed exists yet;
  building from source (`make pack`) produces the five `Kolt.*` packages in a
  local feed only. A future publication needs its own explicit release
  configuration (feed, credentials, versioning beyond `0.1.0`).
