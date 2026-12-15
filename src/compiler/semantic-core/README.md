# Kolt-authored semantic core (#61, step-02/step-03/step-04/step-05 slice)

This component is the first production-shaped Kolt-authored consumer of the #59 typed AST.
It is built by the inherited stage-0 toolchain (`scripts/kolt.sh`) into `Kolt.Semantic.dll`
and executed without Java for semantic work. Step 02 established AST #59 consumption and
local binding; step 03 extends the same core with direct target CLR metadata import for
ordinary public static method calls. Step 04 adds an **explicitly selected temporary
bound-model → BIR bridge** (`Kolt.Bridge.BirAdapter`, `--emit-bir`) and proves the first
stage-1 CIL compilation/execution slice through the existing `bir2cir` → `ilemit` backend.
Step 05 extends the bound model, flow facts and bridge to single-file conditional
branching, primitive arithmetic/comparison, and recursive/general same-file function
calls (`fib.kolt`: `fib(10) = 55` by executing the emitted CIL). The semantic model,
binder and metadata importer remain independent of BIR/CIR; only the separate bridge file
knows BIR JSON vocabulary.

Provenance, upstream FIR revision, adaptations, dependency closure, licensing and adapted
upstream test coverage are recorded in [`PROVENANCE.md`](PROVENANCE.md).

## Layout

| Path | Content |
|---|---|
| `src/Kolt/Semantic/Symbols.kt` | Logical types and FIR-style function/parameter symbols with declaration identity and spans |
| `src/Kolt/Semantic/Model.kt` | Bound file/function/statement/expression/call model, diagnostics and source line indexing |
| `src/Kolt/Semantic/FirScope.kt`, `FirLocalScope.kt` | Adapted FIR scope contract and immutable local scope |
| `src/Kolt/Semantic/FirTowerDataContext.kt`, `TowerDataElementsForName.kt` | Adapted FIR local-scope tower storage and innermost-first name lookup |
| `src/Kolt/Semantic/FirImportScope.kt` | Adapted FIR explicit-simple-import/statics-scope lookup shape for imported CLR callable families |
| `src/Kolt/Semantic/ClrMetadata.kt` | Direct `System.Reflection.Metadata` target compile-reference reader, decoded primitive signature check, CLR member identity and exact portable CLR declaration key |
| `src/Kolt/Semantic/ReturnTypeChecker.kt` | Adapted FIR return expression/return completeness checks and structured reachable-path flow facts for the primitive slice |
| `src/Kolt/Semantic/AstBinder.kt` | Consumes the real #59 typed AST through the CLR API; binds functions, scopes, returns, if statements, binary operations, references, same-file recursive/general Kotlin calls and target CLR calls |
| `src/Kolt/Semantic/Main.kt` | CLI adapter printing the bound model/flow facts or diagnostics; optional explicit `--emit-bir` bridge selection |
| `src/Kolt/Bridge/BirAdapter.kt` | Temporary explicit bound-model → BIR JSON bridge (functions with declaration identity, params, returns, if statements, literals/locals/binary ops, same-file calls with exact `declarationId`, CLR calls with exact `nativeMethodKey`); no semantic resolution, flow analysis or physical lowering |
| `build.sh` | Stage-0 build of the Kolt core into `build/semantic-core/` |

## Supported input slice

A single authored `.kolt` file accepted by `KoltFrontend.CheckExecutable` (the #59 executable
admission path) containing top-level functions with:

- explicit primitive `Int`/`Boolean` parameters (no ownership modifiers; #59 admission rejects
  experimental ownership modifiers with `KFE0003`);
- explicit `Int`/`Boolean`/`Unit` return type (omitted return type is the AST's implicit `Unit`);
- block bodies containing `return` statements (a bare `return` is valid for `Unit`) and `if`
  statements whose condition has logical type `Boolean` and whose then/else blocks contain
  supported statements (`return`, nested `if`);
- value expressions: name references, integer/boolean literals, supported calls, and binary
  expressions on `Int` (`+`, `-`, `*`, `/`, `%` → `Int`; `<`, `<=`, `>`, `>=`, `==`, `!=` →
  `Boolean`) or equality on `Boolean` (`==`, `!=` → `Boolean`);
- calls to another top-level function declared in the same file (including the enclosing
  function itself / recursion and forward references) with exact argument count and logical
  types; the bound call keeps the exact `FirNamedFunctionSymbol` source declaration identity;
- explicit member imports `import Namespace.Type.Member` naming a public static non-generic
  method family of one ordinary CLR owner type in the target compile-reference set; and
- calls `Member(arg, ...)` whose arguments are supported value expressions and whose decoded
  target signature uses only `Int32`, `Boolean` and (for returns) `Void` in the target
  compile-reference metadata.

Return completeness is a core flow fact: a non-`Unit` function must not have a reachable path
that reaches the end of the body without a `return` (`if` without `else` may complete normally;
`if`/`else` completes normally only if at least one branch can). Incomplete return yields
`KSE0004` with a source range and no bound model/BIR/assembly. The flow fact is computed in the
core (`ReturnTypeChecker.kt`: `statementMayCompleteNormally`/`blockMayCompleteNormally`) and
exposed on the model (`FUNCTION ... flowCanCompleteNormally=...`, `IF ... thenCanCompleteNormally=...
elseCanCompleteNormally=...`); the bridge only copies the bound statement/branch structure.

The target compile-reference set is passed explicitly (`--compile-refs <path;path;...>`),
typically the exact set selected by SDK/MSBuild (`KoltResolveReferenceSets` /
`ReferencePathWithRefAssemblies`). Metadata is read directly with `System.Reflection.Metadata`
from those files only: the core never scans directories, consults the compiler environment,
uses a runtime assembly as a compile reference, or loads/executes imported code. Imports are
imported by simple name; star imports, aliases and type-only imports remain unsupported.

For the temporary BIR bridge, a bound CLR call also carries the exact portable CLR
declaration key computed from that same selected `MethodDefinition` (owner assembly full
name, owner metadata name, raw method name and raw signature shape). `--emit-bir` writes BIR
containing that identity as `nativeMethodKey` plus the selected owner/assembly/method/signature
facts; the adapter neither resolves names nor chooses overloads, and the backend consumes the
exact key to locate the already-selected MethodDef. A same-file Kotlin call carries the
already-bound `declarationId` of its source declaration; `bir2cir` binds it to the local
MethodDef (the emitted CIL call is a direct MethodDef call token, not a MemberRef). No BIR or
assembly is written on refusal.

The bound model exposes:

- the function logical signature (`name(params): returnType`, package-qualified when present)
  and reachable-path flow fact `flowCanCompleteNormally`;
- a `REF` entry whose `decl` is the exact `PARAM` declaration identity (owner function
  declaration identity + parameter index/span) resolved through the FIR-adapted local scope;
- `IF` entries with statement span, Boolean condition type, then/else presence and per-branch
  reachability; `BINARY` entries with operator, result/operand types and source span;
- `KOTLIN_CALL` entries for same-file calls with call span, selected logical signature,
  argument types and `decl =` the exact target function declaration identity (recursive calls
  name the enclosing declaration); `CALL` entries for target CLR calls carry the selected
  logical signature and exact CLR member identity (`clrAssembly`, `clrAssemblyVersion`,
  `clrOwner`, `clrSignature`), never a fabricated Kolt declaration identity;
- `ARG` entries with argument spans, resolved types and (for names) the exact parameter
  declaration identity;
- original #59 AST spans for function/parameter/return/if/binary/call/reference nodes and
  exact diagnostic spans plus 1-based line/column locations.

Anything else reaching the binder is refused explicitly with a source-located diagnostic and
no bound model is output: unsupported imports, unresolved or incompatible target CLR members,
ambiguous target CLR members, unreadable/malformed target compile references, expression-body
functions, local declarations, assignment, expression statements, `while`, `if` expressions,
unary operators, logical `&&`/`||` or unsupported operator/type combinations, nested/lambda
calls, unsupported types, duplicate names/overloads, wrong Kotlin-call arity/types,
non-Boolean `if` conditions, incomplete returns and unresolved/ambiguous local names. There is
no legacy-frontend or Java fallback in the semantic path.

## Diagnostics

| ID | Meaning |
|---|---|
| `KSE0001` | Unresolved reference in the local scope tower |
| `KSE0002` | Unsupported construct/type/operator/call argument in the bounded slice |
| `KSE0003` | Return type mismatch |
| `KSE0004` | Missing return on a reachable path in a non-`Unit` function |
| `KSE0005` | Duplicate declaration/parameter or overload in the slice |
| `KSE0006` | Ambiguous local reference |
| `KSE0007` | Unresolved/unsupported CLR member import or missing public static member/type in target compile references |
| `KSE0008` | No applicable public static CLR member for a call (missing, wrong arity or incompatible decoded signature) |
| `KSE0009` | Ambiguous public static CLR member selection (multiple applicable CLR identities) |
| `KSE0010` | Target compile reference could not be read or is not an assembly |
| `KSE0011` | No applicable Kotlin function declaration for a same-file call (wrong arity/argument types) |
| `KSE0012` | `if` condition is not `Boolean` |
| `KSE0000` | Input file not found (CLI usage) |
| `KFE*` | #59 parser/admission diagnostics passed through on refusal |

Exit status: `0` bound model printed (`RESULT bound=true diagnostics=0`); `1` refusal with
diagnostics and no model (`RESULT bound=false diagnostics=<n>`); `2` usage/missing input.
Diagnostic lines have `span=<start>:<length>` relative to the supplied source text and
`location=<path>:<line>:<column>`.

## Build and run

### Stage 0 — build the compiler components (Java/koltc/Gradle/KLIB projection allowed here only)

```sh
# Existing .NET backend tools (built once or when their sources change):
dotnet build src/compiler/bir2cir -c Release -o build/bir2cir-bin -v q --nologo
dotnet build src/compiler/ilemit -c Release -o build/ilemit-bin -v q --nologo

# Kolt-authored semantic core + temporary BIR bridge (inherited stage-0 toolchain):
bash src/compiler/semantic-core/build.sh
# equivalent direct stage-0 invocation:
# bash scripts/kolt.sh src/compiler/semantic-core/src -o Kolt.Semantic -d build/semantic-core --exe \
#   --ref src/compiler/frontend/bin/Release/net10.0/Kolt.Frontend.dll \
#   --ref src/compiler/frontend-cli/bin/Release/net10.0/Microsoft.CodeAnalysis.dll \
#   --ref src/compiler/frontend-cli/bin/Release/net10.0/Antlr4.Runtime.Standard.dll
```

The test target fixture and the exact SDK/MSBuild-selected compile-reference list are
prepared in stage 0 by `tests/semantic-core/run-stage1.sh` (ordinary C# reference/runtime twin
`TargetLibrary` and `TargetContext.ktproj` `DumpSemanticCompileRefs`), together with the
test-only stage-1 runner.

### Stage 1 — compile/run user .kolt source with pre-built compatible dependencies

No Java, `koltc`, Gradle, KLIB projection or legacy-frontend fallback participates. Use the
exact semicolon-separated compile-reference list selected for the target. The step-05 new
case is `tests/semantic-core/fixtures/positive/fib.kolt`:

```sh
# 1. Bind real .kolt source with the #59 AST/core and emit BIR via the explicit bridge:
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/fib.kolt \
  --compile-refs "<compile-refs>" --emit-bir <out.bir.json>

# 2. Lower BIR -> CIR with the existing backend (exact identities preserved):
dotnet build/bir2cir-bin/bir2cir.dll <cir-dir> \
  --compile-refs "<compile-refs>" <out.bir.json>

# 3. Emit CIL with the existing emitter:
dotnet build/ilemit-bin/ilemit.dll <out-dir> <assembly-name> \
  --compile-refs "<compile-refs>" --runtime-refs "<runtime-refs>" \
  --target-framework-moniker ".NETCoreApp,Version=v10.0" <cir-dir>/*.cir.json
```

The same commands run for the other stage-1 cases (`add.kolt`, `choose-bool.kolt`,
`triangular.kolt`); `fib.kolt` uses no CLR target import, so any compile-reference list works,
while `add.kolt`/`choose-bool.kolt` require the target compile reference set.

Semantic-only inspection (no bridge) remains available:

```sh
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/identity.kolt
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/fib.kolt
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/clr/positive/add.kolt \
  --compile-refs "<semicolon-separated target compile references>"
```

On a binding error the core/adapter prints the source-located diagnostic and exits 1 without
writing BIR or any assembly; the backend stages are not entered.

Gates:

```sh
# Existing semantic-core behaviour gate (step 02/03 cases; 24 cases):
bash tests/semantic-core/run.sh
# Stage-1 end-to-end gate: stage-0 setup, then sanitized stage-1 compile -> CIL ->
# inspect/execute (add.kolt -> 42; choose-bool.kolt -> 20; fib.kolt -> fib(0)=0,
# fib(1)=1, fib(10)=55; triangular.kolt -> triangular(5)=15), wrong-arity and
# incomplete-return refusals (span diagnostics, no BIR/assembly):
bash tests/semantic-core/run-stage1.sh
```

## Boundaries

Step 05 covers the bounded single-file recursive branching slice: typed top-level `Int`
functions with `if` statement/`return` blocks, primitive arithmetic/comparison binary
expressions, same-file calls/recursion with exact declaration identity, reachable-path return
completeness, and the existing static CLR call path, all through the temporary explicit BIR
bridge and existing backend. Not in this slice: `while`, `if` expressions, local declarations
and assignment, unary or logical operators, arrays/`sumSquares`, `IntArray`/`println` from
stdlib metadata or `Kolt.Private.Stdlib`, separate Kolt-library import, multi-file/package
linking, general overload resolution, classes/generics/nullability, SDK cutover, backend
replacement, Roslyn performance measurement or full-repository regression proof. Flow facts
cover the structured `return`/`if` slice (no general CFG/loops/throws). Model, binder and
importer remain independent of BIR/CIR; the bridge is temporary and explicit. The legacy
production/bootstrap path and its tests are unchanged.
