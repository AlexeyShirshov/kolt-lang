# Provenance, adaptations and attribution — `src/compiler/semantic-core`

This component is a Kolt-authored semantic core whose relevant algorithms are adapted from
the K2/FIR implementation of the Kotlin compiler revision pinned by the inherited bootstrap
compiler. It is not a full FIR port; only the bounded step-02 (AST consumption and local
binding), step-03 (target CLR metadata import and call binding) and step-05 (reachable-path
return completeness extensions) slices are adapted, together with a Kolt-authored bounded
branching/recursion/loop/local/IntArray rule slice developed under the same pinned revision
(step 06 extends the core with initialized locals, assignments, `while` and the bounded
`IntArray` slice; its direct `kotlin.IntArray` metadata import is Kolt-authored and adds no
new upstream file adaptation; step 07 extends the same core with one multi-file/two-package
compilation, explicit source/stdlib imports, Unit expression statements and direct
`Kolt.Private.Stdlib` top-level function metadata resolution, all Kolt-authored and adding no
new upstream file adaptation; step 08 extends the same core with separately compiled Kolt
library top-level function metadata resolution from producer assembly carriers in the exact
target compile references, also Kolt-authored and adding no new upstream file adaptation).
Step 04 adds a Kolt-authored temporary explicit bridge (`src/Kolt/Bridge/BirAdapter.kt`) from
the bound model to BIR JSON for the existing backend; step 05 extends it to serialize bound
if/binary/same-file-call statements and expressions; step 06 extends it to serialize bound
while/var/setLocal/array operations and the resolved `IntArray` constructor declaration
identity; step 07 extends it to serialize cross-file source calls by declaring owner and exact
source `declarationId`, selected stdlib calls by the exact carrier `declarationId`, Unit
expression statements and the `main` entry-point flag; step 08 extends it to serialize calls
to separately compiled Kolt library functions by the exact producer carrier `declarationId`
resolved by the core from producer assembly metadata. It is component glue, not an upstream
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
| `src/Kolt/Semantic/FirTowerDataContext.kt` | `compiler/fir/semantics/src/org/jetbrains/kotlin/fir/declarations/ImplicitReceiverUtils.kt`; `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/transformers/body/resolve/BodyResolveContext.kt` | `FirTowerDataContext.localScopes`/`addLocalScope` (lines 93, 141–147); `withParameters`/`forFunctionBody` (lines 864–902) | Represents only the ordered local-scope stack; receivers, context parameters, implicit values, local variable scope cache and tower modes omitted. The binder mirrors `forFunctionBody`/`withParameters` by storing every value parameter into a fresh local scope before body resolution; step 06 adds the Kolt-authored `storeVariableInTopScope` helper to append a block local into the current scope and creates fresh block scopes for function bodies, `if` branches and `while` bodies. |
| `src/Kolt/Semantic/TowerDataElementsForName.kt` | `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/calls/tower/FirTowerResolveTask.kt`; `compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/calls/tower/TowerLevels.kt` | `TowerDataElementsForName.reversedFilteredLocalScopes` (lines 35–58); local-scope enumeration (line 154); `ScopeBasedTowerLevel.processPropertiesByName` (lines 481–495) | Uses Kolt lists and `String` names; iterates local scopes from innermost to outermost filtered by `mayContainName`, returning candidates from the first matching scope (FIR tower-level stopping semantics). Non-local levels, implicit receivers, extensions and functions/calls omitted. |
| `src/Kolt/Semantic/Symbols.kt` | `compiler/fir/tree/src/org/jetbrains/kotlin/fir/symbols/impl/FirCallableSymbol.kt`, `FirFunctionSymbol.kt`, `FirVariableSymbol.kt` | `FirCallableSymbol` (20), `FirFunctionSymbol` (35), `FirVariableSymbol` (27) | Minimal symbol model: declaration id, name, logical primitive type, source spans, owner declaration id. CallableId/FqName, lazy resolve phases, generic frames, receivers/contexts, status/contracts and annotations omitted. |
| `src/Kolt/Semantic/ReturnTypeChecker.kt` | `compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/expression/FirFunctionReturnTypeMismatchChecker.kt`; `compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/declaration/FirFunctionReturnChecker.kt` | Return type mismatch check (lines 31–137, `isSubtypeForTypeMismatch` at 89); `checkHasReturnIfBlock` (lines 23–45) | `isSubtypeForTypeMismatch`/`fullyExpandedType`/smart-cast/nullability logic is reduced to exact logical-type identity for non-nullable `Int`/`Boolean`/`Unit`/`IntArray`. Step 02 checked only presence of a `return` statement; step 05 extends this to structured reachable-path completeness (`statementMayCompleteNormally`/`blockMayCompleteNormally`) corresponding to the upstream CFG exit `BlockExitNode` deadness test, for the bounded `return`/`if` slice; step 06 adds the conservative `while` exit rule (the condition may be false on entry, without constant folding); step 15 adds the single literal case `while (true)`, which has no false edge and no `break` in this slice and therefore never completes normally, without throws, lambdas or a general CFG. |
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

## Temporary bound-model → BIR bridge (step 04/step 05/step 06/step 07/step 08)

`src/Kolt/Bridge/BirAdapter.kt` is the only file in this component that writes BIR JSON. It
reads the completed `BoundFile` model (no metadata re-read, no semantic lookup and no flow
analysis) and emits functions with their source `declarationId`, parameters, returns, if/while
statements, initialized variables, local/element assignments, primitive literals, local
references, binary operations, IntArray construction/size/index operations, same-file calls
and bound CLR calls; for each same-file call it emits the already-bound exact source
declaration identity (`declarationId` of the resolved `FirNamedFunctionSymbol`), for each CLR
call the bound model's exact owner/assembly/method/signature facts together with
`nativeMethodKey` from `ClrMethodSymbol.clrDeclarationKey`, for a selected stdlib function
call (`BoundStdlibCall`) the exact carrier declaration identity resolved by the core from
`Kolt.Private.Stdlib` metadata (`callStatic ... declarationId=<carrier id>`), for a separately
compiled Kolt library call (`BoundMetadataCall`) the exact producer carrier declaration
identity resolved by the core from the producer assembly in the target compile references
(`callStatic ... declarationId=<producer carrier id>`, owner `null`), for a cross-file
source call the declaring facade owner and already-bound source `declarationId`, and for
`IntArray(size)` the exact constructor declaration identity resolved by the core from the
target compile references (`new.constructorDeclarationId`); array length/get/set lower to BIR
`arrayLen`/`arrayGet`/`arraySet`, Unit expression statements lower to BIR `exprStmt`, and a
zero-parameter Unit `main` carries BIR `entryPoint:true`. The reachable-path flow facts are
computed in the core (`ReturnTypeChecker.kt`);
the bridge copies the bound statement structure verbatim. It performs no physical CLR
lowering (that stays in `bir2cir`) and no IL emission (that stays in `ilemit`). The model,
binder and metadata importer still import no BIR/CIR types or schemas. On any binding refusal
the CLI does not invoke the bridge and writes no BIR file. BIR JSON string encoding uses plain
Kolt string building; the metadata key helper uses the .NET BCL `System.Convert`/
`System.Text.Encoding` types already in the framework reference set.

## Step-05 semantic rules, provenance and upstream coverage

Step 05 develops the accepted FIR-ported semantic core under the same pinned revision
`JetBrains/kotlin v2.4.21@9180ce6a7a7d3627f88b424717583f28ddca052d`:

- **Reachable-path return completeness** (`ReturnTypeChecker.kt`) extends the existing
  adaptation of `FirFunctionReturnChecker.kt` (pinned hash `98e8a53e…` in
  `.pdca/issue-61/rv1/step-02/upstream-files.sha256`): upstream reports
  `NO_RETURN_IN_FUNCTION_WITH_BLOCK_BODY` when the CFG exit `BlockExitNode` is not dead; the
  bounded statement-tree reachability check is the equivalent for `return`/`if` without loops,
  throws or lambdas. This raises `KSE0004` on a reachable path that ends without a required
  return (e.g. `if` without `else`) and accepts `if`/`else` when no path falls through.
- **Branching and expression rules** (`AstBinder.kt`, `Model.kt`, `Main.kt`): Kolt-authored
  bounded rules for Kotlin source semantics — `if` statements with Boolean condition, then/else
  statement blocks, primitive binary operators on `Int` (`+`, `-`, `*`, `/`, `%` → `Int`;
  `<`, `<=`, `>`, `>=`, `==`, `!=` → `Boolean`; Boolean `==`, `!=` → `Boolean`) and same-file
  function calls. The call rule binds a declared top-level function by exact name, arity and
  logical argument types to its `FirNamedFunctionSymbol` declaration identity (supporting
  recursion and forward references because signatures are bound before bodies), reporting
  `KSE0011` when no declaration applies and `KSE0012` for a non-Boolean condition. These rules
  follow Kotlin's primitive operator/call semantics and the FIR port's symbol/declaration
  identity shape; they are not a copy of new upstream files, and no general overload/conflict
  resolver or full FIR call-resolution port is claimed. Operator/type combinations outside
  this bounded slice (e.g. logical `&&`/`||`, unary operators, wrong operand types) are
  refused with `KSE0002`.
- **Flow/bridge boundary**: binding and reachability facts belong to the core and the model;
  `BirAdapter.kt` only serializes bound facts (including `declarationId` for same-file calls).
  The model and importer remain independent of BIR/CIR. On refusal no model, BIR or assembly is
  produced.
- **Upstream test coverage**: the authored fixture `tests/semantic-core/fixtures/negative/incomplete-return.kolt`
  carries provenance comments for `compiler/testData/diagnostics/tests/FunctionReturnTypes.kt`
  lines 94–129 (`blockReturnValueTypeMatch9` / `blockNoReturnIfEmptyIf` /
  `blockNoReturnIfUnitInOneBranch`, `NO_RETURN_IN_FUNCTION_WITH_BLOCK_BODY`; upstream file
  hash `8f7c85bc…`, pinned in step-02 manifest) and adapts the reachable-path incomplete
  return shape to the parameterized slice. `positive/fib.kolt` is the #61 matrix `Fib(10)=55`
  example; `positive/triangular.kolt` is an authored different-name recursive case (semantic
  probe for general rules, not a name/workload special case). `tests/semantic-core/verify_step05.py`
  and the extended `run-stage1.sh` are authored #61 step-05 checks. The existing step-02
  adapted upstream fixtures remain in the gate unchanged; the step-02 slice-boundary
  `unsupported-binary-expression.kolt` fixture was updated from `value + 1` (now supported) to
  `value && value` (still refused with `KSE0002`) to keep covering unsupported binary forms.

## Step-06 semantic rules, metadata facts and upstream coverage

Step 06 continues the accepted FIR-ported semantic core under the same pinned revision
`JetBrains/kotlin v2.4.21@9180ce6a7a7d3627f88b424717583f28ddca052d`:

- **Locals, assignments, `while`** (`AstBinder.kt`, `Model.kt`, `ReturnTypeChecker.kt`,
  `Main.kt`): Kolt-authored bounded rules for Kotlin source semantics — initialized `val`/`var`
  local declarations with explicit `Int`/`Boolean`/`IntArray` type or initializer inference,
  exact local declaration identity (`<function>/local@<nameSpan.start>:<nameSpan.length>`),
  block-scoped names stored through the already-adapted FIR local-scope tower, assignment to
  mutable locals (`val` assignment refused `KSE0016`), `while` statements with a Boolean
  condition (`KSE0012`), and conservative reachable-path completeness (a `while` may complete
  normally; no constant folding). Type mismatches on initializer/assignment raise `KSE0013`.
  These are bounded language rules following Kotlin semantics and the existing FIR port
  shape; no new upstream file is copied and no general CFG/definite-assignment/scope matrix
  is claimed.
- **`IntArray` direct metadata facts** (`StdlibMetadata.kt`, `AstBinder.kt`, `Model.kt`,
  `BirAdapter.kt`): the type, `IntArray(Int)` constructor, `size` property getter
  (`get_size`), indexed `get(Int): Int` and `set(Int, Int): Unit` declarations are read
  directly from the exact SDK/MSBuild compile-reference set through
  `System.Reflection.Metadata`/`System.Reflection.PortableExecutable`, from the
  `Kolt.Private.Stdlib` binding assembly. Selection matches decoded CLR instance signatures
  and validates each declaration's `KotlinDeclarationIdentityAttribute` carrier (format
  `bir-msgpack/1`, key-0 digest/text payload); no declaration is guessed from source
  name/arity, CLR layout or method body. The runtime `Kolt.Stdlib` twin does not provide the
  binding carriers (its `kotlin.IntArray` is a compiler-generated stub), and a compile
  reference set without the binding assembly yields `KSE0019` with a source-located refusal
  and no BIR/assembly. The matching `Kolt.Private.Stdlib.dll` contains every fact needed by
  this slice, so no transitional metadata manifest is required and none was added. The exact
  resolved declaration identities appear on the model (`STDLIB`, `ARRAY_NEW`, `ARRAY_LEN`,
  `ARRAY_GET`, `ARRAY_SET`) and the constructor identity is carried into BIR
  `new.constructorDeclarationId`; physical array representation/lowering remains in `bir2cir`.
- **Array rules** (`AstBinder.kt`): `IntArray(size)` requires one `Int` argument (`KSE0018`);
  `.size` is supported on `IntArray` via the resolved size getter; indexed read/write require
  an `IntArray` receiver and an `Int` index (`KSE0014`), and an `Int` element value (`KSE0015`);
  unsupported member access raises `KSE0017`. On any refusal no model/BIR/assembly is produced.
- **Flow/bridge boundary**: local/array binding, metadata resolution and flow facts belong to
  the core and the model; `BirAdapter.kt` only serializes bound facts. The model and importer
  remain independent of BIR/CIR.
- **Upstream test coverage**: no new upstream test file was adapted for step 06 — the #61
  matrix workload `sumSquares` is the authored kernel example from
  `docs/kolt/frontend-foundation.md` (not an upstream Kotlin test), and the `IntArray`
  metadata behavior is #61-specific. The authored fixtures `positive/sum-squares.kolt`,
  `positive/array-loop.kolt` (different name/shape probe, not a name/workload special case),
  `negative/array-index-type.kolt`, `negative/array-value-type.kolt`,
  `negative/array-read-index-type.kolt` and `tests/semantic-core/verify_step06.py` are step-06
  checks. The previously adapted upstream fixtures remain in their gates unchanged; the
  step-02 slice-boundary fixture `negative/unsupported-local-declaration.kolt` was updated
  from the now-supported initialized local `val copy = value` to an uninitialized local
  declaration (still refused `KSE0002`) to keep covering the unsupported local declaration
  boundary.


## Step-07 semantic rules, metadata facts and upstream coverage

Step 07 continues the accepted FIR-ported semantic core under the same pinned revision
`JetBrains/kotlin v2.4.21@9180ce6a7a7d3627f88b424717583f28ddca052d`:

- **Multi-file single compilation and source imports** (`AstBinder.kt`, `Model.kt`, `Main.kt`):
  all input `.kolt` files are parsed through the #59 `CheckExecutable` path and bound in one
  compilation in sorted source-path order; signatures/symbols are collected across files
  before bodies so an explicit import `import package.function` binds a call to the exact
  `FirNamedFunctionSymbol` source declaration in another file/package regardless of input
  file order. Duplicate package-qualified declarations across source files raise `KSE0005`;
  unresolved or ambiguous source imports and conflicting explicit imports raise `KSE0020`.
  The bound `KOTLIN_CALL` keeps the exact target declaration identity; the bridge emits the
  declaring file facade and that identity, and `bir2cir` binds cross-file calls to the direct
  local MethodDef (no external MemberRef). No new upstream file is copied; this is a bounded
  Kolt-authored rule following Kotlin package/import semantics and the existing FIR symbol
  shape.
- **Selected stdlib function metadata facts** (`StdlibMetadata.kt`, `AstBinder.kt`, `Model.kt`,
  `BirAdapter.kt`): explicit `import kotlin.io.println` and the bounded Kotlin default import
  package `kotlin.io` resolve top-level function families directly from the exact
  `Kolt.Private.Stdlib` binding assembly in the supplied compile-reference set through
  `System.Reflection.Metadata`. Candidates are public static non-generic methods on public
  types in the binding facade namespace, with decoded static CLR signatures and required
  `KotlinDeclarationIdentityAttribute` carriers (`bir-msgpack/1`, key-0 digest/text). The
  selected declaration exposes its logical declaration (`kotlin.io.println(message: Any?): Unit`),
  CLR identity (`kotlin.io.ConsoleKt`, `println`, `println(kotlin.Any): System.Void`,
  assembly/version, exact compile-ref source path) and carrier declaration identity
  (`kolt-declaration-v1:89d6c8c19b0e063a713d71e45b8f053333e0abd81e1d1a6dd264c85c8995439b`).
  Overload applicability uses the decoded parameter types with `Any?` accepting supported
  value types; missing/malformed/unsupported/conflicting metadata raises `KSE0021`, no
  applicable declaration raises `KSE0022`, and ambiguous applicable declarations raise
  `KSE0023`, always with source spans and no BIR/assembly. The runtime `Kolt.Stdlib` twin is
  never a source of compile-time selection; the selected carrier id is carried through the
  model and bridge to the backend, which preserves the selection to the runtime stdlib
  member reference (`Kolt.Stdlib`, `kotlin.io.ConsoleKt.println(System.Object)`). No
  name/arity hardcoding or runtime-assembly lookup is used, and no transitional metadata
  manifest was needed: the matching binding assembly provides the required carrier directly.
- **Unit expression statements and entry point** (`AstBinder.kt`, `BirAdapter.kt`, `Model.kt`):
  an expression statement is accepted only when the bound expression has logical type `Unit`
  (e.g. selected `println(Int)`); it is modelled as `EXPR_STMT` and serialized as BIR
  `exprStmt`. A zero-parameter Unit `main` function is serialized with BIR `entryPoint:true`
  so `ilemit` emits the assembly entry point; executing the emitted CIL writes the observable
  stdout line `285` for the two-file `sumSquares(10)` program. Non-Unit expression statements
  remain refused with `KSE0002`.
- **Flow/bridge boundary**: package/import binding, stdlib metadata resolution, call
  selection and flow facts belong to the core/model; `BirAdapter.kt` only serializes bound
  facts and `--emit-bir-dir` writes one BIR file per source. The model and importer remain
  independent of BIR/CIR.
- **Upstream test coverage**: no new upstream test file was adapted for step 07 — the
  two-file/two-package `sumSquares`/`println(Int)` case is the #61 matrix slice, and the
  stdlib function metadata behavior is #61-specific. Authored fixtures
  `fixtures/step07/{main,math}.kolt` (positive two-package program) and
  `fixtures/step07/negative/*` (unresolved/ambiguous import, no applicable source/stdlib
  declaration, missing import call, stdlib binding without `Kolt.Private.Stdlib`), together
  with `tests/semantic-core/verify_step07.py` and the extended `run-stage1.sh`, are step-07
  checks. The previously adapted upstream fixtures remain in their gates unchanged.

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
- Runtime stage 1 (semantic analysis and step-04/step-05 compilation): Kolt stdlib
  (`Kolt.Stdlib.dll`, copied by `kolt.sh`) plus the three reference assemblies above and the
  .NET 10 BCL metadata APIs; no JVM, `koltc`, Gradle, KLIB projection or legacy frontend
  participates (verified by the test scripts' `java`/`koltc`/`gradle`/`dll2klib` tripwires).
  Target compile references are input data read metadata-only with
  `PEReader`/`MetadataReader`; the core never loads, executes or copies imported assemblies
  and never reads a runtime twin as a compile reference (verified by the execution marker).
  Step 06/07 stdlib resolution reads the matching `Kolt.Private.Stdlib.dll` binding
  assembly from that selected set (and the runtime `Kolt.Stdlib.dll` twin remains a runtime
  asset; the core does not take binding declarations from it). Stage-1 compilation uses the
  pre-built .NET backend tools (`build/bir2cir-bin/bir2cir.dll`, `build/ilemit-bin/ilemit.dll`)
  which consume the emitted BIR/CIR documents; stage-1 compilation does not invoke stage-0
  construction tools. The step-05 branching/recursion case (`fib.kolt`) requires no CLR
  target import; step-06 `IntArray` and step-07 multi-file/`println(Int)` cases require the
  target compile-reference set including `Kolt.Private.Stdlib.dll`; executable step-07
  programs also copy/runtime-reference the runtime `Kolt.Stdlib.dll` twin beside the output.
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
| `negative/unsupported-binary-expression.kolt`, `unsupported-local-declaration.kolt`, `unsupported-type.kolt` | Authored step-02 slice-boundary cases | Unsupported forms reaching the new path must be refused with source-located `KSE0002` and no bound model; `unsupported-local-declaration.kolt` now covers an uninitialized local declaration (initialized locals became supported in step 06). |
| `clr/positive/add.kolt`, `choose-int.kolt`, `choose-bool.kolt`, `noop.kolt`; `clr/negative/*.kolt` | Authored step-03 target CLR metadata cases (not upstream test files) | Positive: selected target CLR member identity (assembly/version/owner/decoded signature), original call and argument spans, same-name/same-arity `Choose(Int)` vs `Choose(Boolean)` selection, Unit/void call. Negative: incompatible decoded signature, wrong arity, unresolved callee/import, ambiguity, runtime-twin-only overload/import, framework-only/no compile references. The CLR reference and runtime twin are built by `tests/semantic-core/clr-library/`; the compile-reference set is selected by SDK/MSBuild; an imported-code execution marker and `java`/`koltc` tripwires stay clean. |
| `tests/semantic-core/run-stage1.sh`, `verify_stage1.py`, `stage1-runner/` | Authored step-04 stage-1 gate and test host (not upstream test files) | Reuses `add.kolt` and `choose-bool.kolt` through the explicit `--emit-bir` bridge -> `bir2cir` -> `ilemit`, asserts exact `nativeMethodKey`/CIR `memberRef`/emitted MemberRef and IL call target, executes the compiled programs against the target runtime twin (`sum(20,22) == 42`; `choose(true) == 20` with only `Choose(Boolean)` observed), and asserts a binding error (`wrong-arity.kolt`) yields a source-located `KSE0008` with no BIR or assembly output. |
| `negative/incomplete-return.kolt` | `compiler/testData/diagnostics/tests/FunctionReturnTypes.kt` lines 94–129 (`blockReturnValueTypeMatch9` / `blockNoReturnIfEmptyIf` / `blockNoReturnIfUnitInOneBranch`, `NO_RETURN_IN_FUNCTION_WITH_BLOCK_BODY`) | Reachable-path incomplete return after an `if` without `else`; expected refusal `KSE0004` at the function span with no model/BIR/assembly. |
| `positive/fib.kolt`, `positive/triangular.kolt`, `tests/semantic-core/verify_step05.py`, extended `run-stage1.sh` | Authored step-05 #61 cases (not upstream test files; `fib` is the #61 matrix example) | Single-file recursive branching programs compiled through the explicit bridge -> `bir2cir` -> `ilemit`: `fib(0)=0`, `fib(1)=1`, `fib(10)=55`; `triangular(5)=15` with a different name/shape; model/BIR/CIR assertions check Boolean condition, binary ops, direct recursive MethodDef call/reference-declaration link (`declarationId`/local slot), and `incomplete-return.kolt` refusal with no BIR/assembly. |
| `positive/sum-squares.kolt`, `positive/array-loop.kolt`, `negative/array-index-type.kolt`, `negative/array-value-type.kolt`, `negative/array-read-index-type.kolt`, `tests/semantic-core/verify_step06.py`, extended `run-stage1.sh` | Authored step-06 #61 cases (not upstream test files; `sumSquares` is the #61 matrix kernel from `docs/kolt/frontend-foundation.md`) | Single-file while/local/IntArray programs compiled through the explicit bridge -> `bir2cir` -> `ilemit`: `sumSquares(0)=0`, `sumSquares(3)=5`, `sumSquares(10)=285`; `windowSum(5)=19` with a different name/shape; model/BIR/CIR/IL assertions check `STDLIB` exact `Kolt.Private.Stdlib` declaration identities, `STDLIB` source path from the MSBuild compile-reference manifest, local/mutable/while/array spans and types, `new.constructorDeclarationId`, `arrayLen/arrayGet/arraySet`, `while` loop with backward branch `ldlen/ldelem.i4/stelem.i4`; refusals `KSE0014`/`KSE0015` span diagnostics and `KSE0019` for a reference set without `Kolt.Private.Stdlib.dll`, all with no BIR/assembly. |
| `fixtures/step07/main.kolt`, `fixtures/step07/math.kolt`, `fixtures/step07/negative/*`, `tests/semantic-core/verify_step07.py`, extended `run-stage1.sh` | Authored step-07 #61 cases (not upstream test files) | Two-file/two-package program (`app.main` explicitly imports `math.sumSquares`, calls it with `10`, and prints the Int result via `println(Int)` resolved from `Kolt.Private.Stdlib` metadata): forward and reversed input orders produce identical model/BIR, emit direct cross-file `sumSquares` MethodDef call and `Kolt.Stdlib:kotlin.io.ConsoleKt.println(System.Object)`, and the compiled program's observable stdout is `285`. Refusals cover unresolved/ambiguous source imports (`KSE0020`/`KSE0005`), no applicable source/stdlib declaration (`KSE0011`/`KSE0022`), missing import call (`KSE0008`) and missing binding stdlib facts (`KSE0021`) with spans and no BIR/assembly. |
| `fixtures/step08/library/math.kolt`, `fixtures/step08/library-bool/mathbool.kolt`, `fixtures/step08/app/main.kolt`, `fixtures/step08/app/bool-caller.kolt`, `carrierless-library/`, `tests/semantic-core/verify_step08.py`, extended `run-stage1.sh` | Authored step-08 #61 cases (not upstream test files) | Real separate compilation: the producer `math.sumSquares(Int)` is built first to its own assembly (`KoltMathLib`), then the consuming app is compiled on stage 1 **without the producer source**, resolving `import math.sumSquares` from the producer assembly metadata carrier in the exact target compile references and calling both it (`sumSquares(10)`) and one supported ordinary CLR static method (`Add(20, 22)`) through the explicit BIR bridge to executable CIL (observable stdout `285`; `combined(10)=327`). Model/BIR/CIR/IL assertions check the producer-side logical declaration identity verbatim (matching the producer compilation, distinct from physical CLR identity `KoltMathLib`/`math.MathKt`/`sumSquares(System.Int32): System.Int32`), exact assembly/owner/decoded signature for both calls, no fabricated Kolt identity for the ordinary CLR member, and no local MethodDef lowering. A same-name/same-arity Boolean producer (`math.sumSquares(Boolean)`) discriminates by decoded signature in the core. Refusals with spans and no BIR/assembly: missing producer in compile references (`KSE0007`, runtime-twin-only never substitutes), no applicable metadata declaration (`KSE0025`), carrierless identity fact (`KSE0024`) and conflicting producers (`KSE0024`). |
| `fixtures/step09/library/fib.kolt`, `fixtures/step09/app/main.kolt`, `fixtures/step09/negative/no-applicable.kolt`, `tests/semantic-core/verify_step09.py`, extended `run-stage1.sh` | Authored step-09 #61 cases (not upstream test files; `fib` is the #61 matrix example, already supported generically since steps 05/08 — no step-09 resolution rule added) | The recursive step-05 workload across the step-08 separate-compilation boundary: producer `fibmath.fib(Int): Int` (recursion internal to the producer assembly) is built first to `KoltFibLib`, then the consuming app is compiled on stage 1 **without the producer source**, resolving `import fibmath.fib` directly from producer metadata in the exact SDK/MSBuild compile references and executing cross-module `fib(10)=55` through the explicit BIR bridge to CIL (observable stdout `55`; together with the step-08 section of the same gate, `sumSquares(10)=285`). Model/BIR/CIR/IL assertions check the producer-side logical declaration identity verbatim (extracted from the producer compilation, distinct from physical CLR identity `KoltFibLib`/`fibmath.FibKt`/`fib(System.Int32): System.Int32`), exact assembly/owner/decoded signature, and no local MethodDef lowering; producer-first and producer-last compile-reference orders yield identical model/BIR. Refusals with spans and no BIR/assembly, in either reference order: missing fib producer in compile references (`KSE0007`, runtime-twin-only never substitutes), no applicable fib declaration for `fib(true)` (`KSE0025`), conflicting fib producers (`KSE0024`). |

| `fixtures/step12/positive/*`, `fixtures/step12/negative/*`, `tests/semantic-core/verify_step12.py`, extended `run.sh`/`run-stage1.sh`, `COVERAGE.md` | Authored step-12 #61 matrix-gap cases (not upstream test files; no new upstream source or test file adapted — the adapted FIR scope/return-checker shapes from steps 02/05 now also carry the bounded definite-assignment and shadowing rules) | Typed uninitialized `val`/`var` with definite assignment at branch joins and loop entry, nested-block shadowing with distinct declaration identities, unary `-`/`+`/`!`, typed `if` expressions and short-circuit `&&`/`\|\|` (serialized to BIR `cond`, since the backend has no `&&`/`\|\|` binop form) are bound in the core and executed through the bridge -> `bir2cir` -> `ilemit`: `branchValue(true/false)=10/32`, `shadowed(5/-3)=6005/-3003`, `counted()=15`, `loopTotal()=6`, `negate(±7)=∓7`, `invert(true)=false`, `mixed(5/-3)=0/8`, `pick(true/false)=10/32`, `absolute(-9)=9`, `safeDivide(0/2)=2/1`, `divideOr(0/100)=3/4`, and observable short-circuit stdout `7,7,1011` from `shortcircuit-main.kolt`. Refusals with spans and no BIR/assembly: pre-definite-assignment reads (`KSE0027`, including read-after-loop), `val` reassignment/second assignment/branch assignment (`KSE0016`), same-scope duplicates (`KSE0005`), out-of-scope and use-before-declaration names (`KSE0001`), initializer/assignment type mismatch (`KSE0013`), unsupported `&&`/`!` operand types (`KSE0002`), `if`-expression branch mismatch (`KSE0028`), non-Boolean `if`/`while` conditions (`KSE0012`, `cond-if-type.kolt`/`cond-while-type.kolt`), ownership modifiers through the emission path (`KFE0003` passthrough, `ownership.kolt`, no BIR) and a present-but-malformed declaration carrier (`malformed-library/`, `KSE0024`, no BIR); executed `%` (`modulo.kolt`: `17 % 5 = 2`, `-17 % 5 = -2`) and implicit-`Unit` declarations (`implicit-unit.kolt`, entry `main` stdout `42`) close the remaining matrix-row evidence. `COVERAGE.md` publishes the exact supported syntax and the per-row fixture mapping for the whole #61 matrix, with explicitly open forms listed. |

The upstream test files use Kotlin compiler diagnostic markers (`<!…!>`), which are not
part of the step-02 slice; adaptations preserve the semantic case while expressing it in the
supported `.kolt` syntax and asserting the corresponding Kolt semantic diagnostic ID/span.
No new upstream test file was adapted for step 03: its target metadata behavior is
#61-specific and covered by the authored CLR cases above while the step-02 adapted upstream
fixtures remain in the same gate unchanged.

## Known deviations and limits of the slice

- Top-level functions in one or more `.kolt` files in one compilation; explicit imports
  `import package.function` for source declarations, `import kotlin.io.function` or bounded
  default-import package `kotlin.io` for selected stdlib top-level functions, and explicit
  member imports `import Namespace.Type.Member` naming public static non-generic CLR methods
  with decoded primitive `Int32`/`Boolean`/`Void` signatures are supported. Step 05 adds block
  `if` statements with Boolean conditions, `Int` arithmetic/comparison and Boolean/Int
  equality binary expressions, same-file calls (including recursion/forward references) bound
  to exact source declaration identities, and structured reachable-path return completeness.
  Step 06 adds initialized `val`/`var` locals and mutable assignments, `while` loops, and the
  bounded `IntArray` slice (`IntArray(size)`, `.size`, indexed read/write) with direct
  `Kolt.Private.Stdlib` metadata resolution. Step 07 adds one multi-file/two-package
  compilation with explicit source imports/order-independent declaration selection, Unit
  expression statements, a Unit `main` entry point, and selected `kotlin.io` top-level
  function metadata resolution (including `println(Int)` on nullable `Any?`) with exact
  carrier identity propagated to emission. Step 08 adds one bounded separately compiled
  Kolt library slice: an exported top-level primitive function of a producer assembly in
  the exact target compile-reference set (e.g. `math.sumSquares(Int): Int`) resolved from
  its `KotlinDeclarationIdentity` metadata carrier, with signature discrimination in the
  core and missing/malformed/conflicting identity facts refused (`KSE0024`–`KSE0026`).
  Step 09 adds no new resolution mechanism: the same path carries the recursive
  `fibmath.fib(Int): Int` producer workload across the assembly boundary
  (`fib(10)=55` in a consumer compiled without the producer source), with
  compile-reference order proven irrelevant to selection and output.
  Package declarations do not import separately
  compiled Kolt libraries; star/alias/type-only imports, non-Unit or non-call expression
  statements, default-import packages beyond bounded `kotlin.io`; step 12 adds typed
  `if` expressions, unary `-`/`+`/`!`, short-circuit `&&`/`||` on `Boolean` operands and a
  bounded definite-assignment/shadowing matrix (branch-join intersection, loop-entry
  non-propagation, nested-block shadowing; see `COVERAGE.md` for the exact tested forms and
  the explicitly open remainder), broader
  separate-compilation/Kolt-library matrices,
  classes/objects, general CFG/throws, nullable/generic types beyond the
  bounded `Any?` stdlib parameter applicability, general stdlib/KLIB import and a general
  overload engine are not supported. Step 03 selects only by exact decoded signature for the
  narrow primitive slice and rejects missing, incompatible or ambiguous members without
  guessing; step-05 same-file and step-07 imported source calls require exact
  arity/logical types (`KSE0011`); `if`/`while` conditions require `Boolean` (`KSE0012`);
  step-06 local/array rules report `KSE0013`–`KSE0019`; step-07 source/stdlib import and
  selection rules report `KSE0020`–`KSE0023` as documented in `README.md`.
- Target metadata is read directly from the explicitly supplied target compile-reference
  files via `System.Reflection.Metadata`; no compiler-environment or runtime-twin assembly
  participates, and imported code is never executed during semantic import/metadata reading
  (execution happens only for a compiled user program after CIL emission, against the target
  runtime assembly beside the output). The model remains independent of BIR/CIR.
- Logical primitive types are exact non-nullable `Int`/`Boolean`/`Unit`, plus `IntArray` for
  the bounded array slice and `Any?`/`Any` only for selected stdlib parameter applicability
  (supported value types assignable to `Any?`); there is no general subtyping, integer literal
  type approximation or smart-cast handling beyond the FIR checker adaptation described above.
- Diagnostics use Kolt semantic IDs `KSE*` and #59 `KFE*` pass-through; FIR diagnostic
  names/messages are not reproduced verbatim. Step 03 adds `KSE0007` (import/member missing in
  target compile references), `KSE0008` (no applicable public static CLR member),
  `KSE0009` (ambiguous CLR member) and `KSE0010` (unreadable/non-assembly target compile
  reference); step 06 adds `KSE0013`–`KSE0019`; step 07 adds `KSE0020` (unresolved/ambiguous
  source import or conflicting explicit imports), `KSE0021` (selected stdlib function facts
  unavailable/malformed/conflicting), `KSE0022` (no applicable selected stdlib declaration) and
  `KSE0023` (ambiguous applicable selected stdlib declaration); step 08 adds `KSE0024`
  (separately compiled Kolt library import failed: missing/malformed/conflicting identity
  fact), `KSE0025` (no applicable Kolt library declaration for a call) and `KSE0026`
  (ambiguous applicable Kolt library declaration); step 12 adds `KSE0027` (variable used
  before definite assignment) and `KSE0028` (`if` expression branches have incompatible
  types); metadata-derived names are
  sanitized before output.
- Declaration identity for Kolt source declarations is a source-span-bound deterministic id
  (`kolt-source-v1:<sourcePath>#<logicalName>@<span.start>:<span.length>[/param/<index>@<nameSpan>][/local@<nameSpan.start>:<nameSpan.length>]`)
  for this single-compilation slice; it is not the final separate-compilation identity scheme.
  Ordinary CLR members retain their CLR identity (`clrAssembly`, `clrAssemblyVersion`,
  `clrOwner`, `clrSignature`) and are never assigned a fabricated Kolt declaration identity;
  stdlib `IntArray` and selected top-level stdlib function declarations carry their trusted
  `kolt-declaration-v1:` carrier identities; separately compiled Kolt library functions
  (step 08) carry the producer-side carrier identity verbatim from the producer assembly
  metadata, independent of any process-local descriptor in the consuming compilation and
  distinct from the physical CLR identity (assembly/owner/decoded signature).
- Step 04/05/06/07/08 add the temporary explicit bound-model → BIR bridge and the bounded
  stage-1 primitive compile/execute slice including single-file recursive branching (`fib.kolt`
  -> `fib(10)=55`), while/local/IntArray execution (`sum-squares.kolt` -> `sumSquares(10)=285`,
  indexed array read/write), one multi-file/two-package program with explicit source
  import and `println(Int)` selected from exact stdlib metadata (`fixtures/step07` -> observable
  stdout `285`), and one bounded separate-compilation scenario (`fixtures/step08`: producer
  Kolt library assembly + consuming app without producer source, Kolt library call plus one
  supported ordinary CLR call -> observable stdout `285`, `combined(10)=327`); broader
  separate-compilation/Kolt-library matrices, full control-flow/definite-assignment matrix
  beyond the bounded step-12 forms in `COVERAGE.md`,
  SDK cutover, backend replacement, full
  reference/runtime twin machinery, full regression proof or performance measurement (Roslyn
  comparison) remain outside this slice. The legacy path is unchanged.
