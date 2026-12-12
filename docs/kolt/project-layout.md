# Project layout

Tracked in [#43](https://github.com/AlexeyShirshov/kolt-lang/issues/43).
This document maps where everything lives, why the exceptions exist, and
how the move to a top-level `src/` progresses. Each phase is a
pure-rename change (no content edits inside moved files beyond the
mechanical relative-import fixes listed below) landing as its own commit
on the milestone release branch.

## Current map

| Path | What it is | Notes |
|---|---|---|
| `src/compiler/koltc/` | Kotlin/JVM frontend (`koltc`): Kotlin IR → BIR | Gradle project; its own `src/main/kotlin/` is the Gradle convention and stays |
| `src/compiler/bir2cir/` | .NET tool: BIR → CIR | `*.cs` next to the csproj (dotnet convention) |
| `src/compiler/ilemit/` | .NET tool: CIR → CIL | sends one-to-one, no re-resolution |
| `src/compiler/dll2klib/` | .NET tool: CLR assemblies → klib | interop entry point |
| `src/compiler/msbuild/` | MSBuild tasks (`Kolt.Build`) | assembly `Kolt.Build.dll` |
| `src/compiler/ir/bir-common/`, `cir-common/`, `ref-common/` | shared BIR/CIR/reference-model sources | no project of their own; linked (`Compile Include … Link=`) into the .NET tools so all tools compile the identical contract |
| `libraries/stdlib/` | the standard library sources | internal layout frozen: `common/` etc. stay byte-aligned with upstream Kotlin (gate in `tests/stdlib-common-upstream/`); the whole tree moves as one, contents untouched |
| `tests/` | category suites (basic, coroutines, interop, ir, packaged-sdk, …) | execution harnesses, not product sources |
| `packaging/` | the five NuGet packages (`Kolt.Sdk` … `Kolt.Templates`) | distribution, not sources |
| `scripts/`, `eng/`, `Makefile`, `settings.gradle.kts`, `global.json` | build entry points and orchestration | output paths (`build/…`) are load-bearing and do not move |

## Target layout

```text
kolt-lang/
├── src/
│   ├── compiler/
│   │   ├── koltc/                 # phase 2 (done); keeps src/main/kotlin inside (Gradle)
│   │   ├── bir2cir/               # phase 1
│   │   ├── ilemit/                # phase 1
│   │   ├── dll2klib/              # phase 1
│   │   ├── msbuild/               # phase 1
│   │   └── ir/
│   │       ├── bir-common/        # phase 1
│   │       ├── cir-common/        # phase 1
│   │       └── ref-common/        # phase 1
│   └── stdlib/                    # phase 3; whole libraries/stdlib tree, internals frozen
├── tests/                         # unchanged
├── packaging/                     # unchanged
├── scripts/  eng/  Makefile       # unchanged locations; path references updated per phase
├── benchmarks/                    # unchanged
└── docs/                          # unchanged
```

## Phase inventory

Measured with `git grep` on the pre-move tree. Only functional references
(build files, scripts, csproj/targets imports, workflows, test harnesses)
must change per phase; historical prose in `docs/` outside `docs/kolt/`
is updated only where it states current paths.

**Phase 1** (`toolchain/{bir2cir,ilemit,dll2klib,msbuild,bir-common,cir-common,ref-common}` → `src/compiler/…`):
33 files reference these paths — `Makefile` (tool build rules), `scripts/lib.sh`
(`toolchain/$t` builds), `scripts/pack-nuget.sh` and the Python IR-model
generators (generated-file output paths), `scripts/gate.sh` (path
classification), `eng/KotlinClr.targets` (per-tool `dotnet build` commands),
20 files under `tests/`, plus the moved projects' relative imports:
`../../packaging/Kolt.Versions.props` gains one `../`, and the
`../bir-common|../cir-common|../ref-common` `<Compile Include>` links in
bir2cir/ilemit/dll2klib become `../ir/…`. Output paths (`build/<tool>-bin`)
and the `make toolchain` target name do not change.

**Phase 2** (`toolchain/koltc` → `src/compiler/koltc`, done): `settings.gradle.kts`
(`projectDir`), `Makefile` (`KOTC`, `KOTC_SRC`), `scripts/lib.sh`,
`scripts/pack-nuget.sh` (install-dir copy), `eng/KotlinClr.targets`
(compiler path), `.github/workflows/verify.yml` (prerequisite archive
includes `src/compiler/koltc/build`), `scripts/gate.sh`, the Python generators'
Kotlin output paths (`…/koltc/bir/*.Generated.kt`), and test harnesses
reading `src/compiler/koltc/build/test-results/…`.

**Phase 3** (`libraries/stdlib` → `src/stdlib`): 13 files — `Makefile`,
`scripts/lib.sh`, `scripts/build-stdlib-*.sh`, `scripts/gate.sh`,
`scripts/hooks/check-jvm-emulation.sh`, `eng/KotlinClr.targets` (via
`stdlib.ktproj` import depth), and the upstream-alignment gate under
`tests/stdlib-common-upstream/` (path mapping only; content hashes must
not change).

## Rules for every phase

- Moves are `git mv` renames; a moved file's content changes only where a
  relative import/link must follow it (depth changes above), never
  semantically.
- Build *output* paths (`build/…`, including `build/<tool>-bin` and
  `build/nuget-feed`) never move — only source inputs.
- The stdlib's internal layout and the generated-file locations inside
  `koltc` (`src/main/kotlin/koltc/bir/`) are frozen; generators keep
  writing to the same relative places inside their components.
- After each phase the full CI gate must be green on the phase head
  before the next phase starts.
