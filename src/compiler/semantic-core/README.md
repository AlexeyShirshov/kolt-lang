# Kolt-authored semantic core (#61, step-02/step-03/step-04/step-05/step-06/step-07/step-08/step-09/step-12/step-15 slice)

This component is the first production-shaped Kolt-authored consumer of the #59 typed AST.
It is built by the inherited stage-0 toolchain (`scripts/kolt.sh`) into `Kolt.Semantic.dll`
and executed without Java for semantic work. Step 02 established AST #59 consumption and
local binding; step 03 extends the same core with direct target CLR metadata import for
ordinary public static method calls. Step 04 adds an **explicitly selected temporary
bound-model → BIR bridge** (`Kolt.Bridge.BirAdapter`, `--emit-bir`) and proves the first
stage-1 CIL compilation/execution slice through the existing `bir2cir` → `ilemit` backend.
Step 05 extends the bound model, flow facts and bridge to single-file conditional
branching, primitive arithmetic/comparison, and recursive/general same-file function
calls (`fib.kolt`: `fib(10) = 55` by executing the emitted CIL). Step 06 extends the same
path with initialized mutable local declarations/assignments, `while` loops and the
bounded `IntArray` slice (construction, `size`, indexed read/write): `sum-squares.kolt`
executes `sumSquares(10) = 285`. The `kotlin.IntArray` declaration facts are resolved
directly from the exact SDK/MSBuild compile-reference metadata (including the matching
`Kolt.Private.Stdlib.dll` binding assembly). Step 07 extends the same path to one
multi-file/two-package compilation: `main.kolt` explicitly imports a typed function from
`math.kolt` through a source declaration and prints its Int result with `println(Int)`
resolved from the exact `Kolt.Private.Stdlib` metadata; executing the emitted CIL writes the
observable stdout line `285`. Step 08 extends the same path to real separate compilation: a
Kolt library is built first (`sumSquares` compiled to its own assembly), then a stage-1
application importing `math.sumSquares` is compiled **without the producer source**, resolving
the declaration from the producer assembly metadata carrier in the target compile references,
and calling both that Kolt library function and an ordinary CLR static method (`Add`) through
the explicit BIR bridge to executable CIL (observable stdout `285`; `combined(10) = 327`).
The semantic model, binder and metadata importer remain
independent of BIR/CIR; only the separate bridge file knows BIR JSON vocabulary.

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
| `src/Kolt/Semantic/StdlibMetadata.kt` | Direct `System.Reflection.Metadata` resolution of the bounded `kotlin.IntArray` declaration facts and selected top-level stdlib function families (e.g. `kotlin.io.println`) from `Kolt.Private.Stdlib` in the exact target compile references: carrier validation (`KotlinDeclarationIdentityAttribute`, `bir-msgpack/1`), decoded instance/static signatures, logical package/function/signature and CLR identity |
| `src/Kolt/Semantic/KoltLibraryMetadata.kt` | Step-08 direct `System.Reflection.Metadata` resolution of exported top-level functions from separately compiled Kolt library assemblies in the exact target compile-reference set: shared carrier/signature decoders from `StdlibMetadata.kt`, producer-side logical declaration identity verbatim, decoded signature discrimination, conflicting/missing identity facts as explicit errors |
| `src/Kolt/Semantic/ReturnTypeChecker.kt` | Adapted FIR return expression/return completeness checks and structured reachable-path flow facts for the bounded primitive slice (a non-literal `while` may complete normally; a literal `while (true)` never does) |
| `src/Kolt/Semantic/AstBinder.kt` | Consumes the real #59 typed AST through the CLR API for one or more `.kolt` files; binds packages/imports, functions, scopes, returns, if/while statements, initialized locals/assignments, Unit expression statements, IntArray construction/size/index operations, binary operations, references, same-file and explicitly imported cross-file Kotlin calls, selected stdlib function calls and target CLR calls |
| `src/Kolt/Semantic/Main.kt` | CLI adapter for one or more source files printing the bound model/flow facts or diagnostics; optional explicit `--emit-bir` (single file) or `--emit-bir-dir` (one BIR per source) selection |
| `src/Kolt/Bridge/BirAdapter.kt` | Temporary explicit bound-model → BIR JSON bridge (functions with declaration identity and `main` entry point, params, returns, if/while statements, initialized variables, local/element assignments, expression statements, local references/binary ops, IntArray construction with exact constructor declaration identity, array length/get/set, same-file/cross-file source calls with exact `declarationId`, selected stdlib and separately compiled Kolt library calls with exact carrier `declarationId`, CLR calls with exact `nativeMethodKey`); no semantic resolution, flow analysis or physical lowering |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Step-16 A-02 evaluation on the accepted revision: session/boundary ownership, inputs and facts per boundary, bridge handoff, and a per-technique assessment (applied / partial / absent-with-deferral-reason) bound to operating code and gate evidence |
| `build.sh` | Stage-0 build of the Kolt core into `build/semantic-core/` |

## Supported input slice

One or more authored `.kolt` files accepted by `KoltFrontend.CheckExecutable` (the #59
executable admission path), bound in one compilation with optional package declarations and
explicit imports, containing top-level functions with:

- explicit primitive `Int`/`Boolean` parameters (no ownership modifiers; #59 admission rejects
  experimental ownership modifiers with `KFE0003`);
- explicit `Int`/`Boolean`/`Unit` return type (omitted return type is the AST's implicit `Unit`);
- block bodies containing `return` statements (a bare `return` is valid for `Unit`), `if`
  and `while` statements whose condition has logical type `Boolean` and whose then/else/body
  blocks contain supported statements (`return`, nested `if`/`while`, initialized local
  declarations, assignments and Unit-typed expression statements);
- initialized local `val`/`var` declarations (`val name = expr`, `var name: Int = expr`, with
  logical type inference from the initializer or an explicit `Int`/`Boolean`/`IntArray` type;
  step 12 adds declarations with an explicit type and no initializer (`val name: Int`,
  `var name: Int`): the type must be declared (an untyped uninitialized declaration is refused
  `KSE0002`), and definite-assignment analysis governs reads and `val` assignment — a read
  before definite assignment is refused `KSE0027` (branch joins intersect the definite sets of
  the branches that can complete normally — nested joins compose, and a branch that always
  returns contributes nothing at the join; a `while` body does not make a variable definite
  after the loop), a second
  assignment to a `val` (including one that may already have been assigned on some path) is
  refused `KSE0016`, a same-scope duplicate declaration is refused `KSE0005`, while a nested
  block may shadow an outer local or parameter with its own declaration identity) and
  assignments to mutable locals or `IntArray` elements;
- the bounded `IntArray` slice: `IntArray(size)` construction (one `Int` argument), `.size`
  on an `IntArray`, indexed read `array[index]` and indexed write `array[index] = value`
  with an `Int` index and `Int` element value; incompatible receiver/index/value types yield
  source-located semantic diagnostics;
- value expressions: name references, integer/boolean literals, supported calls, binary
  expressions on `Int` (`+`, `-`, `*`, `/`, `%` → `Int`; `<`, `<=`, `>`, `>=`, `==`, `!=` →
  `Boolean`), equality on `Boolean` (`==`, `!=` → `Boolean`), short-circuit `&&`/`||` on
  `Boolean` operands (step 12; the bridge serializes them to BIR `cond` nodes so the right
  operand — and its effects — genuinely evaluate only when needed), unary `-`/`+` on `Int`
  and `!` on `Boolean` (step 12), and typed `if` expressions `if (cond) expr else expr` whose
  `Boolean` condition and branch types must match (step 12, `KSE0028` on branch mismatch);
- calls to another top-level function declared in the same file (including the enclosing
  function itself / recursion and forward references) or explicitly imported from another
  `.kolt` file/package in the same compilation with exact argument count and logical types;
  same-name declarations in the compilation are overloads when their parameter-type lists
  differ (step 15) and are selected by exact signature — never by name or declaration order;
  zero applicable overloads is `KSE0011` and more than one is `KSE0006`, both at the call span,
  while an identical name + parameter-type list remains a duplicate (`KSE0005`);
  the bound call keeps the exact `FirNamedFunctionSymbol` source declaration identity. Input
  file order does not affect binding: files are processed in sorted path order and imports
  select by exact package-qualified declaration name;
- explicit imports of source declarations (`import package.function`), selected top-level
  stdlib functions (`import kotlin.io.println`), exported top-level functions of a separately
  compiled Kolt library assembly present in the target compile-reference set
  (`import math.sumSquares`, resolved from the producer assembly metadata carrier; the
  producer source is not an input of the consuming compilation), and explicit member imports
  `import Namespace.Type.Member` naming a public static non-generic method family of one
  ordinary CLR owner type in the target compile-reference set; the bounded Kotlin default
  import package `kotlin.io` resolves unqualified top-level calls such as `println(Int)` from
  the exact binding stdlib metadata;
- calls `Member(arg, ...)` whose arguments are supported value expressions and whose decoded
  target signature uses only `Int32`, `Boolean` (and `Void` for returns), or a selected
  `Kolt.Private.Stdlib` function whose parameter is nullable `Any` (e.g. `println(message: Any?)`)
  in the target compile-reference metadata;
- a Unit-returning `main` function is marked as the emitted assembly entry point when it has
  no parameters (`fun main(): Unit`).

Return completeness is a core flow fact: a non-`Unit` function must not have a reachable path
that reaches the end of the body without a `return` (`if` without `else` may complete normally;
`if`/`else` completes normally only if at least one branch can; a `while` loop is conservatively
treated as possibly completing normally because its condition may be false on entry, except a
literal `while (true)`, which has no false edge and no `break` in this slice and therefore
never completes normally — execution returns from its body or does not terminate). Incomplete
return yields `KSE0004` with a source range and no bound model/BIR/assembly. The flow fact is
computed in the core (`ReturnTypeChecker.kt`: `statementMayCompleteNormally`/
`blockMayCompleteNormally`) and exposed on the model (`FUNCTION ... flowCanCompleteNormally=...`,
`IF ... thenCanCompleteNormally=... elseCanCompleteNormally=...`, `WHILE ... canCompleteNormally=...
bodyCanCompleteNormally=...`); the bridge only copies the bound statement/branch/loop structure.

The target compile-reference set is passed explicitly (`--compile-refs <path;path;...>`),
typically the exact set selected by SDK/MSBuild (`KoltResolveReferenceSets` /
`ReferencePathWithRefAssemblies`). Metadata is read directly with `System.Reflection.Metadata`
from those files only: the core never scans directories, consults the compiler environment,
uses a runtime assembly as a compile reference, or loads/executes imported code. Imports are
imported by simple name; star imports, aliases and type-only imports remain unsupported.

For the bounded `IntArray` slice, `StdlibMetadata.kt` resolves the `kotlin.IntArray` type and the
exact `IntArray(Int)` constructor, `size` property getter (`get_size`), `get(Int): Int` and
`set(Int, Int): Unit` members from the `Kolt.Private.Stdlib` binding assembly in the supplied
compile-reference set. Selection matches decoded CLR instance signatures and validates each
declaration's `KotlinDeclarationIdentityAttribute` carrier (format `bir-msgpack/1`); the
resulting declaration identities are carried on the model (`STDLIB ...`, `ARRAY_NEW ... ctorDecl=`,
`ARRAY_LEN ... getterDecl=`, `ARRAY_GET ... getDecl=`, `ARRAY_SET ... setDecl=`) and the exact
constructor identity is copied into BIR `new.constructorDeclarationId`. No declaration is guessed
from a source name/arity, CLR layout or method body. The runtime stdlib twin is not a source of
these binding declarations (its `kotlin.IntArray` stub has no carriers); a missing, unreadable,
malformed, incomplete or conflicting declaration raises `KSE0019` and writes no BIR/assembly.
No transitional metadata manifest is needed for this slice because the matching binding assembly
provides the required carriers directly.

For selected top-level stdlib functions (step 07), `StdlibMetadata.kt` resolves the logical
package/facade namespace and function name directly from the `Kolt.Private.Stdlib` binding
assembly in the target compile references: public static non-generic methods carrying a valid
`KotlinDeclarationIdentityAttribute` carrier (`bir-msgpack/1`) with decoded static CLR
signatures are candidates. Each selected declaration exposes the logical declaration
(`kotlin.io.println(message: Any?): Unit`), CLR identity (`Kolt.Private.Stdlib` version
`0.0.0.0`, owner `kotlin.io.ConsoleKt`, method `println`, decoded signature
`println(kotlin.Any): System.Void`) and carrier declaration id
(`kolt-declaration-v1:89d6c8c19b0e063a713d71e45b8f053333e0abd81e1d1a6dd264c85c8995439b`).
The runtime stdlib twin `Kolt.Stdlib.dll` is never used for compile-time selection; no
declaration is guessed by name/arity. The bridge copies the selected carrier declaration id
into BIR (`callStatic ... declarationId=...`), and the backend preserves that selection to
emission against the runtime stdlib twin (`Kolt.Stdlib`, `kotlin.io.ConsoleKt.println(System.Object)`).
Missing, malformed, unsupported or conflicting binding metadata raises `KSE0021`/`KSE0022`/
`KSE0023` with a source span and writes no BIR/assembly. No transitional manifest was needed
for step 07: the matching binding assembly provides the required carrier directly.

For separately compiled Kolt libraries (step 08), `KoltLibraryMetadata.kt` resolves an
exported top-level function (`import math.sumSquares`) directly from a producer assembly in
the exact target compile-reference set: public static non-generic methods whose namespace is
the logical package and which carry a valid `KotlinDeclarationIdentityAttribute` carrier
(`bir-msgpack/1`, decoded by the shared step-06/07 decoder) are candidates. The logical
declaration identity is the producer-side carrier identity verbatim — independent of any
process-local metadata handle in the consuming compilation and distinct from the physical CLR
identity (assembly/owner/decoded signature, e.g. `KoltMathLib`, `math.MathKt`,
`sumSquares(System.Int32): System.Int32`). Candidates of one logical name are distinguished
by their decoded signature in the core; the bridge copies only the selected carrier identity
into BIR (`callStatic ... declarationId=...`) and the backend preserves that selection to
emission. A namespace/name-matched member without a valid carrier, conflicting declarations
for one logical signature, or a malformed carrier raises `KSE0024`; a call with no applicable
candidate raises `KSE0025` and an ambiguous applicable set `KSE0026` — each with a source span
and no BIR/assembly. A member present only in a runtime twin never substitutes for a missing
compile reference. Ordinary CLR members keep the step-03 path and never gain a fabricated
Kolt identity. No transitional manifest was needed for step 08: the producer assembly carries
the required identity directly.

For the temporary BIR bridge, a bound CLR call also carries the exact portable CLR
declaration key computed from that same selected `MethodDefinition` (owner assembly full
name, owner metadata name, raw method name and raw signature shape). `--emit-bir` writes BIR
containing that identity as `nativeMethodKey` plus the selected owner/assembly/method/signature
facts; the adapter neither resolves names nor chooses overloads, and the backend consumes the
exact key to locate the already-selected MethodDef. A same-file or cross-file Kotlin call
carries the already-bound `declarationId` of its source declaration and its declaring facade
owner (`fileClass`); `bir2cir` binds it to the local MethodDef across all BIR inputs (the
emitted CIL call is a direct MethodDef call token, not a MemberRef). A selected stdlib call
carries the exact carrier `declarationId` from the metadata facts; the backend preserves that
selection to the runtime stdlib member reference. A call to a separately compiled Kolt
library function likewise carries only the exact producer carrier `declarationId` (owner
`null`, logical signature); the backend preserves that selection to the producer assembly
member reference. `--emit-bir-dir` writes one BIR file per
source file in the compilation. No BIR or assembly is written on refusal.

The bound model exposes:

- the function logical signature (`name(params): returnType`, package-qualified when present)
  and reachable-path flow fact `flowCanCompleteNormally`;
- a `REF` entry whose `decl` is the exact `PARAM`/`LOCAL` declaration identity resolved through
  the FIR-adapted local scope (`kind=parameter` or `kind=local`);
- `LOCAL` entries for initialized local declarations (name, `mutable`, logical type, exact
  declaration identity, statement/name/type/initializer spans, initializer type); `ASSIGN`
  entries for mutable-local assignments (target name/span/declaration/type, value span/type);
- `WHILE` entries with statement span, Boolean condition type, reachability facts and bound body;
  `IF` entries with statement span, Boolean condition type, then/else presence and per-branch
  reachability; `BINARY` entries with operator, result/operand types and source span;
- `STDLIB` resolution facts for the bounded `IntArray` declarations (type/constructor/size
  getter/get/set declaration identities, assembly identity and selected compile-ref source path)
  and `ARRAY_NEW` (`IntArray(size)`), `ARRAY_LEN` (`.size`), `ARRAY_GET` (read) and `ARRAY_SET`
  (write) entries carrying original spans, logical types and the resolved stdlib declaration
  identities (`ctorDecl`, `getterDecl`, `getDecl`, `setDecl`);
- `SOURCE_IMPORT` entries for explicit source imports (path, import span, simple name,
  target declaration identity, logical name and target source path/package),
  `STDLIB_IMPORT` entries for explicit stdlib imports (path, span, candidate count) and
  `METADATA_IMPORT` entries for separately compiled Kolt library imports (path, span, simple
  name, candidate count);
- `STDLIB_FUNCTION` entries for selected stdlib function declarations (logical name/signature,
  package, facade owner, metadata method name, carrier declaration id, binding assembly/version,
  exact compile-ref source path, decoded CLR signature, return type);
- `KOTLIN_CALL` entries for same-file and explicitly imported cross-file calls with call span,
  selected logical signature, argument types and `decl =` the exact target function declaration
  identity (recursive calls name the enclosing declaration); `CALL` entries for target CLR calls
  carry the selected logical signature and exact CLR member identity (`clrAssembly`,
  `clrAssemblyVersion`, `clrOwner`, `clrSignature`), never a fabricated Kolt declaration
  identity; `STDLIB_CALL` entries carry the selected logical declaration, carrier declaration
  id, binding assembly/version/source path, CLR owner/method/signature and argument types;
  `METADATA_FUNCTION`/`METADATA_CALL` entries for separately compiled Kolt library declarations
  carry the producer carrier declaration id, logical name/signature, producer
  assembly/version/exact compile-ref source path, CLR owner/method/decoded signature and
  argument types, with `METADATA_ARG` argument spans and resolved types;
- `EXPR_STMT` entries for Unit-typed expression statements with statement span and bound
  expression details; `STDLIB_ARG`/`ARG` entries with argument spans, resolved types and (for
  names) the exact parameter declaration identity;
- original #59 AST spans for function/parameter/return/if/while/local/assignment/array/binary/
  call/reference nodes and exact diagnostic spans plus 1-based line/column locations.

Anything else reaching the binder is refused explicitly with a source-located diagnostic and
no bound model is output: unsupported imports, unresolved or inconsistent target CLR members
or `IntArray` stdlib facts, unreadable/malformed target compile references, expression-body
functions, local declarations with neither an initializer nor an explicit type, assignment to
immutable locals (including a second assignment to a `val` that may already be assigned on
some path), reads before definite assignment, expression
statements, unsupported assignment targets, unsupported
unary/`if`-expression/`&&`/`||` operand-type combinations, nested/lambda calls, unsupported types,
duplicate declarations (identical name + parameter types), unresolved or ambiguous source/standard-library imports, missing
or ambiguous applicable stdlib declaration, wrong Kotlin-call/IntArray-constructor arity or
argument types, incompatible array index/receiver/value types, non-Boolean `if`/`while`
conditions, incomplete returns and unresolved/ambiguous local names. A non-Unit expression
statement is refused. There is no legacy-frontend or Java fallback in the semantic path.

## Diagnostics

| ID | Meaning |
|---|---|
| `KSE0001` | Unresolved reference in the local scope tower |
| `KSE0002` | Unsupported construct/type/operator/call argument in the bounded slice |
| `KSE0003` | Return type mismatch |
| `KSE0004` | Missing return on a reachable path in a non-`Unit` function |
| `KSE0005` | Duplicate declaration/parameter, or duplicate function declaration with identical name + parameter types |
| `KSE0006` | Ambiguous local reference, or ambiguous source-function call (multiple applicable overloads) |
| `KSE0007` | Unresolved/unsupported CLR member import or missing public static member/type in target compile references |
| `KSE0008` | No applicable public static CLR member for a call (missing, wrong arity or incompatible decoded signature) |
| `KSE0009` | Ambiguous public static CLR member selection (multiple applicable CLR identities) |
| `KSE0010` | Target compile reference could not be read or is not an assembly |
| `KSE0011` | No applicable Kotlin function declaration for a same-file or imported source call (wrong arity/argument types) |
| `KSE0012` | `if`/`while` condition is not `Boolean` |
| `KSE0013` | Local initializer or assignment type mismatch |
| `KSE0014` | Array index receiver is not `IntArray`, or array index is not `Int` |
| `KSE0015` | Array element write value is not `Int` |
| `KSE0016` | Assignment to an immutable `val` local |
| `KSE0017` | Unsupported member access (only `IntArray.size` is supported) |
| `KSE0018` | `IntArray(size)` argument count/type mismatch |
| `KSE0019` | `kotlin.IntArray` declaration facts could not be resolved uniquely from `Kolt.Private.Stdlib` in target compile references |
| `KSE0020` | Unresolved or ambiguous source import, or conflicting explicit imports for one simple name (compilation/source spans) |
| `KSE0021` | Selected standard-library function declaration facts could not be resolved from `Kolt.Private.Stdlib` in target compile references (missing binding/import declaration/malformed or conflicting metadata) |
| `KSE0022` | No applicable selected standard-library function declaration for a call (wrong arity or incompatible argument types) |
| `KSE0023` | Ambiguous applicable selected standard-library function declaration for a call |
| `KSE0024` | Separately compiled Kolt library import failed: missing/malformed/conflicting `KotlinDeclarationIdentity` fact in target compile references (no guessing) |
| `KSE0025` | No applicable separately compiled Kolt library function declaration for a call (wrong arity or incompatible decoded signature) |
| `KSE0026` | Ambiguous applicable separately compiled Kolt library function declaration for a call |
| `KSE0027` | Variable used before definite assignment (branch joins intersect over normally-completing branches; loop bodies do not definite-assign after the loop) |
| `KSE0028` | `if` expression branches have incompatible types |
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
test-only stage-1 runner. A separately compiled Kolt producer enters the selected set the
same way — as an MSBuild `Reference` (`-p:SemanticProducerRef=…`, optionally
`-p:SemanticProducerRef2=…`) chosen by RAR before `DumpSemanticCompileRefs` writes the
list — never by appending a DLL path to the list after selection (step 14, issue-61 A-06).

### Stage 1 — compile/run user .kolt source with pre-built compatible dependencies

No Java, `koltc`, Gradle, KLIB projection or legacy-frontend fallback participates. Use the
exact semicolon-separated compile-reference list selected for the target; for `IntArray` cases
that list must include the matching `Kolt.Private.Stdlib.dll` binding assembly selected by
SDK/MSBuild. The step-06 single-file case is
`tests/semantic-core/fixtures/positive/sum-squares.kolt` (`sumSquares(10) = 285`):

```sh
# 1. Bind real .kolt source with the #59 AST/core and emit BIR via the explicit bridge:
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/sum-squares.kolt \
  --compile-refs "<compile-refs>" --emit-bir <out.bir.json>

# 2. Lower BIR -> CIR with the existing backend (exact identities preserved):
dotnet build/bir2cir-bin/bir2cir.dll <cir-dir> \
  --compile-refs "<compile-refs>" <out.bir.json>

# 3. Emit CIL with the existing emitter:
dotnet build/ilemit-bin/ilemit.dll <out-dir> <assembly-name> \
  --compile-refs "<compile-refs>" --runtime-refs "<runtime-refs>" \
  --target-framework-moniker ".NETCoreApp,Version=v10.0" <cir-dir>/*.cir.json
```

The step-07 new case is the two-file/two-package program
`tests/semantic-core/fixtures/step07/{main,math}.kolt` (`main` explicitly imports
`math.sumSquares`, calls it with `10`, and prints the Int result through `println(Int)`; the
observable stdout line is `285`). Use `--emit-bir-dir` for the one-BIR-per-source compilation
and pass the runtime stdlib in `--runtime-refs` and beside the output assembly:

```sh
# 1. Bind both .kolt sources in one compilation and emit one BIR file per source:
dotnet build/semantic-core/Kolt.Semantic.dll \
  tests/semantic-core/fixtures/step07/main.kolt tests/semantic-core/fixtures/step07/math.kolt \
  --compile-refs "<compile-refs>" --emit-bir-dir <bir-dir>

# 2. Lower all BIR files together -> CIR (cross-file declaration identities preserved):
dotnet build/bir2cir-bin/bir2cir.dll <cir-dir> --compile-refs "<compile-refs>" <bir-dir>/*.bir.json

# 3. Emit CIL with the runtime stdlib + target runtime refs:
dotnet build/ilemit-bin/ilemit.dll <out-dir> MultiFileProgram \
  --compile-refs "<compile-refs>" --runtime-refs "<runtime-refs-with-Kolt.Stdlib.dll>" \
  --target-framework-moniker ".NETCoreApp,Version=v10.0" <cir-dir>/*.cir.json

# 4. Run the compiled entry point (copy Kolt.Stdlib.dll and a runtimeconfig.json beside it):
dotnet <out-dir>/MultiFileProgram.dll   # writes: 285
```

The step-08 case is real separate compilation of the same `sumSquares` example. First build
the Kolt library dependency to its own assembly (this is a consumer-side stage-1 compilation
of the library source, not part of the stage-0 toolchain build above; `<compile-refs>` is the
exact SDK/MSBuild-selected set including `Kolt.Private.Stdlib.dll`, and
`<runtime-refs-with-Kolt.Stdlib.dll>` includes the runtime stdlib twin):

```sh
# 1a. Bind the producer library source alone and emit its BIR:
dotnet build/semantic-core/Kolt.Semantic.dll \
  tests/semantic-core/fixtures/step08/library/math.kolt \
  --compile-refs "<compile-refs>" --emit-bir <lib.bir.json>

# 1b. Lower + emit the producer dependency assembly:
dotnet build/bir2cir-bin/bir2cir.dll <lib-cir-dir> --compile-refs "<compile-refs>" <lib.bir.json>
dotnet build/ilemit-bin/ilemit.dll <lib-out-dir> KoltMathLib \
  --compile-refs "<compile-refs>" --runtime-refs "<runtime-refs-with-Kolt.Stdlib.dll>" \
  --target-framework-moniker ".NETCoreApp,Version=v10.0" <lib-cir-dir>/*.cir.json
# (copy Kolt.Stdlib.dll beside KoltMathLib.dll in <lib-out-dir> for execution checks)
```

Then compile the consuming application **without the producer source**: the only source input
is the application file, and the producer assembly joins the compile-reference set
(`<compile-refs-with-lib>` = `<compile-refs>;<lib-out-dir>/KoltMathLib.dll`):

```sh
# 2a. Bind only the app source (import math.sumSquares resolves from producer metadata)
#     and call both the Kolt library function and ordinary CLR Add(20, 22):
dotnet build/semantic-core/Kolt.Semantic.dll \
  tests/semantic-core/fixtures/step08/app/main.kolt \
  --compile-refs "<compile-refs-with-lib>" --emit-bir <app.bir.json>

# 2b. Lower + emit the application (runtime refs include the producer dependency,
#     the ordinary CLR runtime twin and Kolt.Stdlib.dll):
dotnet build/bir2cir-bin/bir2cir.dll <app-cir-dir> \
  --compile-refs "<compile-refs-with-lib>" <app.bir.json>
dotnet build/ilemit-bin/ilemit.dll <app-out-dir> SeparateApp \
  --compile-refs "<compile-refs-with-lib>" \
  --runtime-refs "<runtime-refs-with-lib-and-target-and-Kolt.Stdlib.dll>" \
  --target-framework-moniker ".NETCoreApp,Version=v10.0" <app-cir-dir>/*.cir.json

# 2c. Run the compiled entry point (copy KoltMathLib.dll, the ordinary CLR runtime
#     twin and Kolt.Stdlib.dll beside SeparateApp.dll, plus a runtimeconfig.json):
dotnet <app-out-dir>/SeparateApp.dll   # writes: 285
```

The step-09 case is the recursive `fib` workload of step 05 moved across the same
separate-compilation boundary: the producer library (recursive `fibmath.fib`, recursion
internal to the producer assembly) is built first to its own assembly, then the consuming
application is compiled on stage 1 **without the producer source**. The three command
groups stay separate — bootstrap (stage-0 toolchain build, above), obtaining the
dependency (1a/1b below, a consumer-side stage-1 compilation of the library source), and
compiling the application (2a–2c):

```sh
# 1a. Bind the fib producer library source alone and emit its BIR:
dotnet build/semantic-core/Kolt.Semantic.dll \
  tests/semantic-core/fixtures/step09/library/fib.kolt \
  --compile-refs "<compile-refs>" --emit-bir <fib-lib.bir.json>

# 1b. Lower + emit the producer dependency assembly:
dotnet build/bir2cir-bin/bir2cir.dll <fib-lib-cir-dir> --compile-refs "<compile-refs>" <fib-lib.bir.json>
dotnet build/ilemit-bin/ilemit.dll <fib-lib-out-dir> KoltFibLib \
  --compile-refs "<compile-refs>" --runtime-refs "<runtime-refs-with-Kolt.Stdlib.dll>" \
  --target-framework-moniker ".NETCoreApp,Version=v10.0" <fib-lib-cir-dir>/*.cir.json
# (copy Kolt.Stdlib.dll beside KoltFibLib.dll in <fib-lib-out-dir> for execution checks)
```

Then compile the consuming application **without the producer source**: the only source
input is the application file, and the producer assembly joins the compile-reference set
(`<compile-refs-with-fib-lib>` = `<compile-refs>;<fib-lib-out-dir>/KoltFibLib.dll`):

```sh
# 2a. Bind only the app source (import fibmath.fib resolves from producer metadata;
#     the producer declaration identity is carried verbatim, distinct from the
#     physical CLR assembly/owner/signature; compile-reference order never selects):
dotnet build/semantic-core/Kolt.Semantic.dll \
  tests/semantic-core/fixtures/step09/app/main.kolt \
  --compile-refs "<compile-refs-with-fib-lib>" --emit-bir <fib-app.bir.json>

# 2b. Lower + emit the application (runtime refs include the producer dependency,
#     the ordinary CLR runtime twin and Kolt.Stdlib.dll):
dotnet build/bir2cir-bin/bir2cir.dll <fib-app-cir-dir> \
  --compile-refs "<compile-refs-with-fib-lib>" <fib-app.bir.json>
dotnet build/ilemit-bin/ilemit.dll <fib-app-out-dir> FibSeparateApp \
  --compile-refs "<compile-refs-with-fib-lib>" \
  --runtime-refs "<runtime-refs-with-fib-lib-and-target-and-Kolt.Stdlib.dll>" \
  --target-framework-moniker ".NETCoreApp,Version=v10.0" <fib-app-cir-dir>/*.cir.json

# 2c. Run the compiled entry point (copy KoltFibLib.dll, the ordinary CLR runtime
#     twin and Kolt.Stdlib.dll beside FibSeparateApp.dll, plus a runtimeconfig.json):
dotnet <fib-app-out-dir>/FibSeparateApp.dll   # writes: 55
```

The same single-file commands run for the other stage-1 cases (`add.kolt`, `choose-bool.kolt`,
`fib.kolt`, `triangular.kolt`, `array-loop.kolt`); `fib.kolt` uses no CLR target import, so any
compile-reference list works, while `add.kolt`/`choose-bool.kolt`/`sum-squares.kolt`/
`array-loop.kolt` and the step-07 multi-file case require the target compile reference set
(and the `IntArray`/`println` cases require `Kolt.Private.Stdlib.dll` in it).

Semantic-only inspection (no bridge) remains available:

```sh
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/identity.kolt
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/fib.kolt
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/sum-squares.kolt \
  --compile-refs "<semicolon-separated target compile references>"
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/clr/positive/add.kolt \
  --compile-refs "<semicolon-separated target compile references>"
dotnet build/semantic-core/Kolt.Semantic.dll \
  tests/semantic-core/fixtures/step07/main.kolt tests/semantic-core/fixtures/step07/math.kolt \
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
# fib(1)=1, fib(10)=55; triangular.kolt -> triangular(5)=15; sum-squares.kolt ->
# sumSquares(0)=0, sumSquares(3)=5, sumSquares(10)=285; array-loop.kolt ->
# windowSum(5)=19; step07 multi-file/two-package main+math -> observable stdout 285
# in forward/reversed input order with identical model/BIR; step08 separate compilation:
# producer KoltMathLib built first, app compiled without producer source -> observable
# stdout 285, combined(10)=327 with ordinary CLR Add, Boolean-signature discrimination;
# step09 separately compiled recursive fib library consumed without producer source ->
# observable stdout 55, producer-first/producer-last compile refs identical model+BIR),
# wrong-arity/incomplete-return/IntArray type and stdlib-metadata/step07/step08
# import/call refusals (span diagnostics, no BIR/assembly):
bash tests/semantic-core/run-stage1.sh
```

## Boundaries

Step 07 covers the bounded two-file/two-package single-compilation slice in addition to the
previously accepted slices: typed top-level functions with initialized `val`/`var` locals and
mutable assignments, `while` loops, the bounded `IntArray` operations (`IntArray(size)`,
`.size`, indexed read/write) resolved from the exact `Kolt.Private.Stdlib` binding declarations
in the target compile references, `if` statements/returns, primitive arithmetic/comparison
binary expressions, same-file and explicitly imported cross-file calls/recursion with exact
source declaration identity, Unit-typed expression statements, `println(Int)` (and other
selected `kotlin.io` top-level functions) bound from exact `Kolt.Private.Stdlib` metadata with
the logical declaration/CLR/carrier identity preserved to emission, reachable-path return
completeness (a non-literal `while` may complete normally), and the existing static CLR call path, all
through the temporary explicit BIR bridge and existing backend; a Unit `main` is the emitted
entry point. Step 08 adds the bounded separate-compilation slice: one exported primitive
top-level function of a separately compiled Kolt library (`math.sumSquares(Int): Int`)
resolved from producer metadata carriers in the exact compile-reference set — without the
producer source in the consuming compilation — called alongside one already-supported
ordinary CLR static method, with producer logical identity preserved verbatim to emission and
missing/conflicting identity facts refused by span diagnostics. Step 09 adds no new
resolution rule: the same separate-compilation path now also carries the recursive
`fibmath.fib(Int): Int` producer workload (recursion internal to the producer assembly)
to `fib(10)=55` in a consumer compiled without the producer source, with
compile-reference order proven irrelevant to selection and to model/BIR output;
unresolvable, inapplicable and conflicting fib declarations are refused by the same
span diagnostics (`KSE0007`/`KSE0025`/`KSE0024`) in either reference order. Step 12 closes the
matrix gaps for locals/scope and primitive expressions: typed uninitialized `val`/`var` with
definite-assignment analysis at branch joins and loop entry (`KSE0027`), nested-block
shadowing with distinct declaration identities (the bridge renames colliding BIR locals by
declaration span), unary `-`/`+`/`!`, typed `if` expressions (`KSE0028`), and short-circuit
`&&`/`||` proven by observable `println` effects in executed CIL; per-row fixture coverage for
the whole #61 matrix is published in [`COVERAGE.md`](COVERAGE.md). Step 15 closes the three
remaining A-01 matrix gaps for this slice: nested-branch definite assignment (joins over
normally-completing branches only), return completeness through a literal `while (true)`, and
single-arity source overloads selected by exact signature (`KSE0011`/`KSE0006` when there is
not exactly one applicable declaration). Full operator/scope/definite-assignment matrices beyond these forms, broader separate-compilation/Kolt library matrices (program-level
workloads, metaclasses, reference/runtime twin matrices, metadata-carrier overload families) and general cross-project scenarios, arbitrary
default-import packages beyond bounded `kotlin.io`, general overload resolution beyond exact logical-type matching (conversions, defaults, varargs),
classes/generics/nullability, SDK cutover, backend replacement, Roslyn performance measurement
or full-repository regression proof remain outside this slice. Flow facts cover the structured
`return`/`if`/`while` slice (no general CFG/throws). Model, binder and importer remain
independent of BIR/CIR; the bridge is temporary and explicit. The legacy production/bootstrap
path and its tests are unchanged. The step-16 A-02 architecture evaluation
(session/resolution/dependency boundaries and per-technique status) is
published in [`ARCHITECTURE.md`](ARCHITECTURE.md).
