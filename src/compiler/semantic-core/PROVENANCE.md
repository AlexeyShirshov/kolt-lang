# Provenance, adaptations and attribution — `src/compiler/semantic-core`

This component is a Kolt-authored semantic core whose relevant algorithms are adapted from
the K2/FIR implementation of the Kotlin compiler revision pinned by the inherited bootstrap
compiler. It is not a full FIR port; only the bounded step-02 slice is adapted.

## Upstream source revision

- Repository: <https://github.com/JetBrains/kotlin> (JetBrains/kotlin)
- Tag: `v2.4.21`
- Commit: `9180ce6a7a7d3627f88b424717583f28ddca052d`
- Bootstrap-version sources in this repository:
  - `src/compiler/koltc/build.gradle.kts` — `kotlin("jvm") version "2.4.21"` and
    `org.jetbrains.kotlin:kotlin-compiler-embeddable:2.4.21`
  - `packaging/Kolt.Versions.props` / `packaging/Kolt.Toolchain/buildShared/Kolt.Toolchain.public.props` —
    `<KoltKotlinVersion>2.4.21</KoltKotlinVersion>`
  - `tests/stdlib-common-upstream/run.sh` — records the same snapshot as
    `JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)`

## Adapted source files

Each adapted Kolt file retains the upstream Apache-2.0 copyright header and records its
upstream path in its header. Adaptations are simplified to the primitive, single-file
step-02 slice; no PSI/LightTree, JVM, IDE or multiplatform infrastructure was ported.

| Kolt file (this component) | Upstream path @ `9180ce6a…` | Upstream lines / elements | Kolt modifications and deviations |
|---|---|---|---|
| `src/Kolt/Semantic/FirScope.kt` | `compiler/fir/tree/src/org/jetbrains/kotlin/fir/scopes/FirScope.kt` | 17–83 (`FirScope`, `processFunctionsByName`, `processPropertiesByName`, `mayContainName`, `getFunctions`, `getProperties`) | Uses Kolt `String` names and Kolt symbol classes instead of `org.jetbrains.kotlin.name.Name`/`FirScope` star types. Classifier, constructor, type-scope, session-copy and override processing omitted. |
| `src/Kolt/Semantic/FirLocalScope.kt` | `compiler/fir/providers/src/org/jetbrains/kotlin/fir/scopes/impl/FirLocalScope.kt` | 31–106 (`FirLocalScope`, `storeFunction`, `storeVariable`, `processFunctionsByName`, `processPropertiesByName`, `mayContainName`) | Uses immutable Kolt lists instead of `PersistentMap`/`PersistentMultimap`; classifier/type-alias/backing-field storage and `FirSession` parameters omitted. Lookup keeps FIR's name-filtered processor contract. |
| `src/Kolt/Semantic/FirTowerDataContext.kt` | `compiler/fir/semantics/src/org/jetbrains/kotlin/fir/declarations/ImplicitReceiverUtils.kt`; `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/transformers/body/resolve/BodyResolveContext.kt` | `FirTowerDataContext.localScopes`/`addLocalScope` (lines 93, 141–147); `withParameters`/`forFunctionBody` (lines 864–902) | Represents only the ordered local-scope stack; receivers, context parameters, implicit values, local variable scope cache and tower modes omitted. The binder mirrors `forFunctionBody`/`withParameters` by storing every value parameter into a fresh local scope before body resolution. |
| `src/Kolt/Semantic/TowerDataElementsForName.kt` | `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/calls/tower/FirTowerResolveTask.kt`; `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/calls/tower/TowerLevels.kt` | `TowerDataElementsForName.reversedFilteredLocalScopes` (lines 35–58); local-scope enumeration (line 154); `ScopeBasedTowerLevel.processPropertiesByName` (lines 481–495) | Uses Kolt lists and `String` names; iterates local scopes from innermost to outermost filtered by `mayContainName`, returning candidates from the first matching scope (FIR tower-level stopping semantics). Non-local levels, implicit receivers, extensions and functions/calls omitted. |
| `src/Kolt/Semantic/Symbols.kt` | `compiler/fir/tree/src/org/jetbrains/kotlin/fir/symbols/impl/FirCallableSymbol.kt`, `FirFunctionSymbol.kt`, `FirVariableSymbol.kt` | `FirCallableSymbol` (20), `FirFunctionSymbol` (35), `FirVariableSymbol` (27) | Minimal symbol model: declaration id, name, logical primitive type, source spans, owner declaration id. CallableId/FqName, lazy resolve phases, generic frames, receivers/contexts, status/contracts and annotations omitted. |
| `src/Kolt/Semantic/ReturnTypeChecker.kt` | `compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/expression/FirFunctionReturnTypeMismatchChecker.kt`; `compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/declaration/FirFunctionReturnChecker.kt` | Return type mismatch check (lines 31–137, `isSubtypeForTypeMismatch` at 89); `checkHasReturnIfBlock` (lines 23–45) | `isSubtypeForTypeMismatch`/`fullyExpandedType`/smart-cast/nullability logic is reduced to exact logical-type identity for non-nullable `Int`/`Boolean`/`Unit`. Return completeness checks presence of a `return` statement for non-`Unit` block bodies without the FIR CFG/dead-code analysis. |

The binder (`src/Kolt/Semantic/AstBinder.kt`) performs traversal and conversion from the #59
typed AST records to these symbols; it is Kolt-authored glue for this component, not a
parallel C# binder. It imports only `Kolt.Frontend` AST/admission types (and Roslyn
`TextSpan` for span copying) through CLR references.

## Dependency closure

- Build-time stage 0: inherited `koltc` (Kotlin compiler embeddable 2.4.21), `bir2cir`,
  `ilemit`, `dll2klib` and the repository CLR stdlib artifacts, driven by `scripts/kolt.sh`
  through `build.sh`. Java/JDK 25 is used only for this stage-0 compilation, as in the
  existing bootstrap path.
- Direct semantic-core references:
  - `Kolt.Frontend.dll` — the #59 .NET library (`src/compiler/frontend`), consumed through
    the typed CLR API (`KoltFrontend.CheckExecutable` → `ExecutableCheckResult`/`SourceFile`
    typed AST records and `Microsoft.CodeAnalysis.Text.TextSpan`).
  - `Microsoft.CodeAnalysis.dll` 5.12.0 (Roslyn public text/diagnostic API types used by the
    #59 AST spans/diagnostics; no fork).
  - `Antlr4.Runtime.Standard.dll` 4.13.1 (runtime dependency of the #59 parser library).
- Runtime stage 1 (semantic analysis): Kolt stdlib (`Kolt.Stdlib.dll`, copied by `kolt.sh`)
  plus the three reference assemblies above; no JVM, `koltc`, legacy frontend, BIR or CIR
  executable participates (verified by the test script's `java`/`koltc` tripwires).
- Independent of BIR/CIR: the model and binder import no BIR/CIR types or schemas.

No upstream Kotlin compiler code is embedded or executed by this component; only the
adapted source files above are Kolt source compiled by stage 0.

## Licensing and attribution

- Upstream Kotlin and this repository are licensed under Apache-2.0. Adapted files retain
  the upstream JetBrains copyright headers and their "Apache 2.0 license … license/LICENSE.txt"
  notice; the repository's `LICENSE` contains the full Apache License 2.0.
- `THIRD-PARTY-NOTICES.md` records the Kotlin compiler/FIR source attribution and the pinned
  v2.4.21 commit used for the adaptation.
- No new third-party package or binary is redistributed by this component; the referenced
  #59 frontend and its NuGet dependencies are already recorded in `src/compiler/frontend` and
  `THIRD-PARTY-NOTICES.md`.

## Adapted upstream test coverage

The gate `tests/semantic-core/run.sh` includes adapted upstream test shapes (with adaptation
comments in the fixture files) plus authored slice-boundary refusal tests:

| Fixture (under `tests/semantic-core/fixtures/`) | Upstream source @ `9180ce6a…` | Adaptation / expected result |
|---|---|---|
| `upstream/function-return-types-positive.kolt` | `compiler/testData/diagnostics/tests/FunctionReturnTypes.kt` line 47 (`blockReturnValueTypeMatch(): Int { return 1 }`) | Literal return replaced by an explicit `Int` parameter reference; return-type match binds successfully (`RESULT bound=true`, `REF` resolves to its `PARAM` declaration). |
| `upstream/function-return-types-mismatch.kolt` | `compiler/testData/diagnostics/tests/FunctionReturnTypes.kt` line 9 (`unitIntReturn(): Unit { return 1 }` with `RETURN_TYPE_MISMATCH`) | Literal replaced by an `Int` parameter reference; expected semantic refusal `KSE0003` at the return expression span with no bound model. |
| `upstream/unresolved-reference.kolt` | `compiler/testData/diagnostics/tests/Unresolved.kt` lines 11–33 (unresolved reference `i` shape, `foo1(<!UNRESOLVED_REFERENCE!>i<!>)`) | Unresolved name placed in `return missing` of `fun identity(value: Int): Int`; expected refusal `KSE0001` with the exact `missing` span and no bound model. |
| `negative/missing-return.kolt` | `compiler/testData/diagnostics/tests/FunctionReturnTypes.kt` line 35 (`intEmpty(): Int { <!NO_RETURN_IN_FUNCTION_WITH_BLOCK_BODY!> }`) | Adapted to a parameterized empty block; expected refusal `KSE0004` (missing return for non-`Unit`) with no bound model. |
| `positive/identity.kolt`, `positive/two-functions.kolt`, `positive/boolean.kolt`, `positive/unit-return.kolt` | Authored step-02 candidate / identity cases | Positive bound-model and exact-declaration identity coverage (including same parameter name in two functions resolving to distinct declaration IDs, Boolean and Unit return handling). |
| `negative/unsupported-binary-expression.kolt`, `unsupported-local-declaration.kolt`, `unsupported-type.kolt` | Authored step-02 slice-boundary cases | Unsupported forms reaching the new path must be refused with source-located `KSE0002` and no bound model. |

The upstream test files use Kotlin compiler diagnostic markers (`<!…!>`), which are not
part of the step-02 slice; adaptations preserve the semantic case while expressing it in the
supported `.kolt` syntax and asserting the corresponding Kolt semantic diagnostic ID/span.

## Known deviations and limits of the slice

- Only top-level functions in one file; no packages/imports resolution (imports refused),
  no classes/objects, no locals, no calls/overloads, no control flow or CFG, no operators,
  no nullable/generic types, no stdlib or CLR metadata import (later step).
- Logical primitive types are exact non-nullable `Int`/`Boolean`/`Unit`; there is no
  subtyping, integer literal type approximation or smart-cast handling beyond the FIR
  checker adaptation described above.
- Diagnostics use Kolt semantic IDs `KSE*` and #59 `KFE*` pass-through; FIR diagnostic
  names/messages are not reproduced verbatim.
- Declaration identity is a source-span-bound deterministic id
  (`kolt-source-v1:<sourcePath>#<logicalName>@<span.start>:<span.length>[/param/<index>@<nameSpan>]`)
  for this single-file slice; it is not the final cross-module identity scheme.
- No performance measurement (Roslyn comparison) is in this step.
