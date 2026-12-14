# Provenance, adaptations and attribution — `src/compiler/semantic-core`

This component is a Kolt-authored semantic core whose relevant algorithms are adapted from
the K2/FIR implementation of the Kotlin compiler revision pinned by the inherited bootstrap
compiler. It is not a full FIR port; only the bounded step-02 (AST consumption and local
binding) and step-03 (target CLR metadata import and call binding) slices are adapted.
Step 04 adds a Kolt-authored temporary explicit bridge (`src/Kolt/Bridge/BirAdapter.kt`) from
the bound model to BIR JSON for the existing backend; it is component glue, not an upstream
FIR adaptation, and adds no new upstream file or third-party package.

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
step-02/step-03 slices; no PSI/LightTree, JVM, IDE or multiplatform infrastructure was ported.

| Kolt file (this component) | Upstream path @ `9180ce6a…` | Upstream lines / elements | Kolt modifications and deviations |
|---|---|---|---|
| `src/Kolt/Semantic/FirScope.kt` | `compiler/fir/tree/src/org/jetbrains/kotlin/fir/scopes/FirScope.kt` | 17–83 (`FirScope`, `processFunctionsByName`, `processPropertiesByName`, `mayContainName`, `getFunctions`, `getProperties`) | Uses Kolt `String` names and Kolt symbol classes instead of `org.jetbrains.kotlin.name.Name`/`FirScope` star types. Classifier, constructor, type-scope, session-copy and override processing omitted. |
| `src/Kolt/Semantic/FirLocalScope.kt` | `compiler/fir/providers/src/org/jetbrains/kotlin/fir/scopes/impl/FirLocalScope.kt` | 31–106 (`FirLocalScope`, `storeFunction`, `storeVariable`, `processFunctionsByName`, `processPropertiesByName`, `mayContainName`) | Uses immutable Kolt lists instead of `PersistentMap`/`PersistentMultimap`; classifier/type-alias/backing-field storage and `FirSession` parameters omitted. Lookup keeps FIR's name-filtered processor contract. |
| `src/Kolt/Semantic/FirTowerDataContext.kt` | `compiler/fir/semantics/src/org/jetbrains/kotlin/fir/declarations/ImplicitReceiverUtils.kt`; `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/transformers/body/resolve/BodyResolveContext.kt` | `FirTowerDataContext.localScopes`/`addLocalScope` (lines 93, 141–147); `withParameters`/`forFunctionBody` (lines 864–902) | Represents only the ordered local-scope stack; receivers, context parameters, implicit values, local variable scope cache and tower modes omitted. The binder mirrors `forFunctionBody`/`withParameters` by storing every value parameter into a fresh local scope before body resolution. |
| `src/Kolt/Semantic/TowerDataElementsForName.kt` | `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/calls/tower/FirTowerResolveTask.kt`; `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/calls/tower/TowerLevels.kt` | `TowerDataElementsForName.reversedFilteredLocalScopes` (lines 35–58); local-scope enumeration (line 154); `ScopeBasedTowerLevel.processPropertiesByName` (lines 481–495) | Uses Kolt lists and `String` names; iterates local scopes from innermost to outermost filtered by `mayContainName`, returning candidates from the first matching scope (FIR tower-level stopping semantics). Non-local levels, implicit receivers, extensions and functions/calls omitted. |
| `src/Kolt/Semantic/Symbols.kt` | `compiler/fir/tree/src/org/jetbrains/kotlin/fir/symbols/impl/FirCallableSymbol.kt`, `FirFunctionSymbol.kt`, `FirVariableSymbol.kt` | `FirCallableSymbol` (20), `FirFunctionSymbol` (35), `FirVariableSymbol` (27) | Minimal symbol model: declaration id, name, logical primitive type, source spans, owner declaration id. CallableId/FqName, lazy resolve phases, generic frames, receivers/contexts, status/contracts and annotations omitted. |
| `src/Kolt/Semantic/ReturnTypeChecker.kt` | `compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/expression/FirFunctionReturnTypeMismatchChecker.kt`; `compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/declaration/FirFunctionReturnChecker.kt` | Return type mismatch check (lines 31–137, `isSubtypeForTypeMismatch` at 89); `checkHasReturnIfBlock` (lines 23–45) | `isSubtypeForTypeMismatch`/`fullyExpandedType`/smart-cast/nullability logic is reduced to exact logical-type identity for non-nullable `Int`/`Boolean`/`Unit`. Return completeness checks presence of a `return` statement for non-`Unit` block bodies without the FIR CFG/dead-code analysis. |
| `src/Kolt/Semantic/FirImportScope.kt` | `compiler/fir/providers/src/org/jetbrains/kotlin/fir/scopes/impl/FirExplicitSimpleImportingScope.kt`; `compiler/fir/providers/src/org/jetbrains/kotlin/fir/scopes/impl/FirAbstractImportingScope.kt` | `FirExplicitSimpleImportingScope.simpleImports` grouped by imported simple name (lines 15–25); `FirAbstractImportingScope.getStaticsScope` (lines 32–40) and `processCallablesFromImportsByName`/`processFunctionsByName` (lines 94–137: a class-qualified import resolves through the owner's statics scope and retains static callables) | Uses Kolt lists and plain strings; explicit simple imports of the form `Namespace.Type.Member` bind the public static callable family of one ordinary CLR owner type from the target compile-reference metadata. Star imports, aliases, top-level package callables, conflict resolvers, receivers, FIR sessions and imported-symbol copying are omitted. Exact applicability filtering for the narrow primitive signature slice lives in `AstBinder`; no full FIR overload resolver is ported. |

The binder (`src/Kolt/Semantic/AstBinder.kt`) performs traversal and conversion from the #59
typed AST records to these symbols; it is Kolt-authored glue for this component, not a
parallel C# binder. It imports `Kolt.Frontend` AST/admission types, Roslyn `TextSpan` for span
copying, and `System.Reflection.Metadata` / `System.Reflection.PortableExecutable` metadata
types through CLR references. `ClrMetadata.kt` is Kolt-authored direct metadata import code;
it builds CLR member identities without a C# metadata facade and without loading or executing
the imported assemblies. It also computes the exact portable CLR declaration key for the
selected `MethodDefinition` (base64 raw name, owner assembly full name and metadata type name,
raw generic/return/parameter signature shape over the supported primitive slots, and the JSON
owner leaf list) so the temporary bridge can pass the already-selected declaration identity
(`nativeMethodKey`) to `bir2cir` without overload re-selection.

## Temporary bound-model → BIR bridge (step 04)

`src/Kolt/Bridge/BirAdapter.kt` is the only file in this component that writes BIR JSON. It
reads the completed `BoundFile` model (no metadata re-read, no semantic lookup) and emits
functions, parameters, returns, primitive literals, local references and bound CLR calls; for
each call it emits the bound model's exact owner/assembly/method/signature facts together with
`nativeMethodKey` from `ClrMethodSymbol.clrDeclarationKey`. It performs no physical CLR
lowering (that stays in `bir2cir`) and no IL emission (that stays in `ilemit`). The model,
binder and metadata importer still import no BIR/CIR types or schemas. On any binding refusal
the CLI does not invoke the bridge and writes no BIR file. BIR JSON string encoding uses plain
Kolt string building; the metadata key helper uses the .NET BCL `System.Convert`/`System.Text.Encoding`
types already in the framework reference set.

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
  - .NET 10 shared-framework BCL metadata APIs (`System.Reflection.Metadata.dll`,
    `System.Reflection.PortableExecutable` types) read directly from Kolt for the step-03
    target metadata slice; no new package or C# metadata wrapper/facade is introduced.
- Runtime stage 1 (semantic analysis and step-04 compilation): Kolt stdlib (`Kolt.Stdlib.dll`,
  copied by `kolt.sh`) plus the three reference assemblies above and the .NET 10 BCL metadata
  APIs; no JVM, `koltc`, Gradle, KLIB projection or legacy frontend participates (verified by
  the test scripts' `java`/`koltc`/`gradle`/`dll2klib` tripwires). Target compile references
  are input data read metadata-only with `PEReader`/`MetadataReader`; the core never loads,
  executes or copies imported assemblies and never reads a runtime twin as a compile reference
  (verified by the execution marker). Step-04 stage 1 then uses the pre-built .NET backend
  tools (`build/bir2cir-bin/bir2cir.dll`, `build/ilemit-bin/ilemit.dll`) which consume the
  emitted BIR/CIR documents; stage-1 compilation does not invoke stage-0 construction tools.
- Independent of BIR/CIR: the model and binder import no BIR/CIR types or schemas. The
  temporary bridge (`Kolt.Bridge.BirAdapter`) is the explicit exception for wire emission only.

No upstream Kotlin compiler code is embedded or executed by this component; only the
adapted source files above are Kolt source compiled by stage 0.

## Licensing and attribution

- Upstream Kotlin and this repository are licensed under Apache-2.0. Adapted files retain
  the upstream JetBrains copyright headers and their "Apache 2.0 license … license/LICENSE.txt"
  notice; the repository's `LICENSE` contains the full Apache License 2.0.
- `THIRD-PARTY-NOTICES.md` records the Kotlin compiler/FIR source attribution and the pinned
  v2.4.21 commit used for the adaptation (its `src/compiler/semantic-core` row covers both
  step-02 and step-03 adapted portions; the exact step-03 upstream file hashes are pinned in
  the step evidence manifest alongside step-02's manifest).
- No new third-party package or binary is redistributed by this component; the referenced
  #59 frontend and its NuGet dependencies are already recorded in `src/compiler/frontend` and
  `THIRD-PARTY-NOTICES.md`.

## Adapted upstream test coverage

The gate `tests/semantic-core/run.sh` includes adapted upstream test shapes (with adaptation
comments in the fixture files) plus authored slice-boundary refusal tests and authored
step-03 target CLR metadata cases:

| Fixture (under `tests/semantic-core/fixtures/`) | Upstream source @ `9180ce6a…` | Adaptation / expected result |
|---|---|---|
| `upstream/function-return-types-positive.kolt` | `compiler/testData/diagnostics/tests/FunctionReturnTypes.kt` line 47 (`blockReturnValueTypeMatch(): Int { return 1 }`) | Literal return replaced by an explicit `Int` parameter reference; return-type match binds successfully (`RESULT bound=true`, `REF` resolves to its `PARAM` declaration). |
| `upstream/function-return-types-mismatch.kolt` | `compiler/testData/diagnostics/tests/FunctionReturnTypes.kt` line 9 (`unitIntReturn(): Unit { return 1 }` with `RETURN_TYPE_MISMATCH`) | Literal replaced by an `Int` parameter reference; expected semantic refusal `KSE0003` at the return expression span with no bound model. |
| `upstream/unresolved-reference.kolt` | `compiler/testData/diagnostics/tests/Unresolved.kt` lines 11–33 (unresolved reference `i` shape, `foo1(<!UNRESOLVED_REFERENCE!>i<!>)`) | Unresolved name placed in `return missing` of `fun identity(value: Int): Int`; expected refusal `KSE0001` with the exact `missing` span and no bound model. |
| `negative/missing-return.kolt` | `compiler/testData/diagnostics/tests/FunctionReturnTypes.kt` line 35 (`intEmpty(): Int { <!NO_RETURN_IN_FUNCTION_WITH_BLOCK_BODY!> }`) | Adapted to a parameterized empty block; expected refusal `KSE0004` (missing return for non-`Unit`) with no bound model. |
| `positive/identity.kolt`, `positive/two-functions.kolt`, `positive/boolean.kolt`, `positive/unit-return.kolt` | Authored step-02 candidate / identity cases | Positive bound-model and exact-declaration identity coverage (including same parameter name in two functions resolving to distinct declaration IDs, Boolean and Unit return handling). |
| `negative/unsupported-binary-expression.kolt`, `unsupported-local-declaration.kolt`, `unsupported-type.kolt` | Authored step-02 slice-boundary cases | Unsupported forms reaching the new path must be refused with source-located `KSE0002` and no bound model. |
| `clr/positive/add.kolt`, `choose-int.kolt`, `choose-bool.kolt`, `noop.kolt`; `clr/negative/*.kolt` | Authored step-03 target CLR metadata cases (not upstream test files) | Positive: selected target CLR member identity (assembly/version/owner/decoded signature), original call and argument spans, same-name/same-arity `Choose(Int)` vs `Choose(Boolean)` selection, Unit/void call. Negative: incompatible decoded signature, wrong arity, unresolved callee/import, ambiguity, runtime-twin-only overload/import, framework-only/no compile references. The CLR reference and runtime twin are built by `tests/semantic-core/clr-library/`; the compile-reference set is selected by SDK/MSBuild; an imported-code execution marker and `java`/`koltc` tripwires stay clean. |
| `tests/semantic-core/run-stage1.sh`, `verify_stage1.py`, `stage1-runner/` | Authored step-04 stage-1 gate and test host (not upstream test files) | Reuses `add.kolt` and `choose-bool.kolt` through the explicit `--emit-bir` bridge -> `bir2cir` -> `ilemit`, asserts exact `nativeMethodKey`/CIR `memberRef`/emitted MemberRef and IL call target, executes the compiled programs against the target runtime twin (`sum(20,22) == 42`; `choose(true) == 20` with only `Choose(Boolean)` observed), and asserts a binding error (`wrong-arity.kolt`) yields a source-located `KSE0008` with no BIR or assembly output. |

The upstream test files use Kotlin compiler diagnostic markers (`<!…!>`), which are not
part of the step-02 slice; adaptations preserve the semantic case while expressing it in the
supported `.kolt` syntax and asserting the corresponding Kolt semantic diagnostic ID/span.
No new upstream test file was adapted for step 03: its target metadata behavior is
#61-specific and covered by the authored CLR cases above while the step-02 adapted upstream
fixtures remain in the same gate unchanged.

## Known deviations and limits of the slice

- Only top-level functions in one file; explicit member imports
  `import Namespace.Type.Member` naming public static non-generic CLR methods with decoded
  primitive `Int32`/`Boolean`/`Void` signatures are supported. Package declarations do not
  import top-level Kolt libraries; star/alias/type-only imports, Kolt function calls, local
  declarations, classes/objects, control flow/CFG, operators, arrays, nullable/generic types,
  stdlib/KLIB import and a general overload engine are not supported. Step 03 selects only
  by exact decoded signature for the narrow primitive slice and rejects missing, incompatible
  or ambiguous members without guessing.
- Target metadata is read directly from the explicitly supplied target compile-reference
  files via `System.Reflection.Metadata`; no compiler-environment or runtime-twin assembly
  participates, and imported code is never executed during semantic import/metadata reading
  (execution happens only for a compiled user program after CIL emission, against the target
  runtime assembly beside the output). The model remains independent of BIR/CIR.
- Logical primitive types are exact non-nullable `Int`/`Boolean`/`Unit`; there is no
  subtyping, integer literal type approximation or smart-cast handling beyond the FIR
  checker adaptation described above.
- Diagnostics use Kolt semantic IDs `KSE*` and #59 `KFE*` pass-through; FIR diagnostic
  names/messages are not reproduced verbatim. Step 03 adds `KSE0007` (import/member missing in
  target compile references), `KSE0008` (no applicable public static CLR member),
  `KSE0009` (ambiguous CLR member) and `KSE0010` (unreadable/non-assembly target compile
  reference); metadata-derived names are sanitized before output.
- Declaration identity for Kolt source declarations is a source-span-bound deterministic id
  (`kolt-source-v1:<sourcePath>#<logicalName>@<span.start>:<span.length>[/param/<index>@<nameSpan>]`)
  for this single-file slice; it is not the final cross-module identity scheme. Ordinary CLR
  members retain their CLR identity (`clrAssembly`, `clrAssemblyVersion`, `clrOwner`,
  `clrSignature`) and are never assigned a fabricated Kolt declaration identity.
- Step 04 adds only the temporary explicit bound-model → BIR bridge and the bounded stage-1
  primitive compile/execute slice; there is still no control-flow breadth (Fib/sumSquares in
  full), multi-file linking, stdlib/`IntArray`/`println` import, separate-compilation Kolt
  library, SDK cutover, backend replacement, full reference/runtime twin machinery, full
  regression proof or performance measurement (Roslyn comparison). The legacy path is
  unchanged.
