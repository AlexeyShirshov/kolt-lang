# Kolt-authored semantic core (#61, step-02/step-03/step-04 slice)

This component is the first production-shaped Kolt-authored consumer of the #59 typed AST.
It is built by the inherited stage-0 toolchain (`scripts/kolt.sh`) into `Kolt.Semantic.dll`
and executed without Java for semantic work. Step 02 established AST #59 consumption and
local binding; step 03 extends the same core with direct target CLR metadata import for
ordinary public static method calls. Step 04 adds an **explicitly selected temporary
bound-model → BIR bridge** (`Kolt.Bridge.BirAdapter`, `--emit-bir`) and proves the first
stage-1 CIL compilation/execution slice through the existing `bir2cir` → `ilemit` backend.
The semantic model, binder and metadata importer remain independent of BIR/CIR; only the
separate bridge file knows BIR JSON vocabulary.

Provenance, upstream FIR revision, adaptations, dependency closure, licensing and adapted
upstream test coverage are recorded in [`PROVENANCE.md`](PROVENANCE.md).

## Layout

| Path | Content |
|---|---|
| `src/Kolt/Semantic/Symbols.kt` | Logical types and FIR-style function/parameter symbols with declaration identity and spans |
| `src/Kolt/Semantic/Model.kt` | Bound file/function/return/expression/call model, diagnostics and source line indexing |
| `src/Kolt/Semantic/FirScope.kt`, `FirLocalScope.kt` | Adapted FIR scope contract and immutable local scope |
| `src/Kolt/Semantic/FirTowerDataContext.kt`, `TowerDataElementsForName.kt` | Adapted FIR local-scope tower storage and innermost-first name lookup |
| `src/Kolt/Semantic/FirImportScope.kt` | Adapted FIR explicit-simple-import/statics-scope lookup shape for imported CLR callable families |
| `src/Kolt/Semantic/ClrMetadata.kt` | Direct `System.Reflection.Metadata` target compile-reference reader, decoded primitive signature check, CLR member identity and exact portable CLR declaration key |
| `src/Kolt/Semantic/ReturnTypeChecker.kt` | Adapted FIR return expression/return completeness checks for the primitive slice |
| `src/Kolt/Semantic/AstBinder.kt` | Consumes the real #59 typed AST through the CLR API; binds functions, scopes, returns, references and target CLR calls |
| `src/Kolt/Semantic/Main.kt` | CLI adapter printing the bound model or diagnostics; optional explicit `--emit-bir` bridge selection |
| `src/Kolt/Bridge/BirAdapter.kt` | Temporary explicit bound-model → BIR JSON bridge (functions/params/returns/literals/locals/calls; exact selected CLR identity as `nativeMethodKey`); no semantic resolution or physical lowering |
| `build.sh` | Stage-0 build of the Kolt core into `build/semantic-core/` |

## Supported input slice

A single authored `.kolt` file accepted by `KoltFrontend.CheckExecutable` (the #59 executable
admission path) containing top-level functions with:

- explicit primitive `Int`/`Boolean` parameters (no ownership modifiers; #59 admission rejects
  experimental ownership modifiers with `KFE0003`);
- explicit `Int`/`Boolean`/`Unit` return type (omitted return type is the AST's implicit `Unit`);
- block bodies containing `return` statements whose value is a name reference, an integer
  literal, a boolean literal, or a supported call (a bare `return` is valid for `Unit`);
- explicit member imports `import Namespace.Type.Member` naming a public static non-generic
  method family of one ordinary CLR owner type in the target compile-reference set; and
- calls `Member(arg, ...)` in return position whose arguments are local names, integer
  literals or boolean literals and whose decoded target signature uses only `Int32`, `Boolean`
  and (for returns) `Void` in the target compile-reference metadata.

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
exact key to locate the already-selected MethodDef. No BIR or assembly is written on refusal.

The bound model exposes:

- the function logical signature (`name(params): returnType`, package-qualified when present);
- a `REF` entry whose `decl` is the exact `PARAM` declaration identity (owner function
  declaration identity + parameter index/span) resolved through the FIR-adapted local scope;
- original #59 AST spans for the file function declaration, name, return type, parameter
  name/type/declaration, return statement, return expression, and reference occurrence;
- a `CALL` entry for a target CLR call with the original call span, selected logical
  signature, and exact CLR member identity (`clrAssembly`, `clrAssemblyVersion`, `clrOwner`,
  `clrSignature`); ordinary CLR members carry no fabricated Kolt declaration identity;
- `ARG` entries with argument spans, resolved types and (for names) the exact parameter
  declaration identity;
- exact diagnostic spans plus 1-based line/column locations.

Anything else reaching the binder is refused explicitly with a source-located diagnostic and
no bound model is output: unsupported imports, unresolved or incompatible target CLR members,
ambiguous target CLR members, unreadable/malformed target compile references, expression-body
functions, local declarations, assignment, expression statements, `if`, `while`, other
expression forms, nested/lambda calls, unsupported types, duplicate names/overloads, missing
return in a non-`Unit` function, return type mismatch and unresolved/ambiguous local names.
There is no legacy-frontend or Java fallback in the semantic path.

## Diagnostics

| ID | Meaning |
|---|---|
| `KSE0001` | Unresolved reference in the local scope tower |
| `KSE0002` | Unsupported construct/type/call argument in the bounded slice |
| `KSE0003` | Return type mismatch |
| `KSE0004` | Missing return in a non-`Unit` function |
| `KSE0005` | Duplicate declaration/parameter or overload in the slice |
| `KSE0006` | Ambiguous local reference |
| `KSE0007` | Unresolved/unsupported CLR member import or missing public static member/type in target compile references |
| `KSE0008` | No applicable public static CLR member for a call (missing, wrong arity or incompatible decoded signature) |
| `KSE0009` | Ambiguous public static CLR member selection (multiple applicable CLR identities) |
| `KSE0010` | Target compile reference could not be read or is not an assembly |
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
`TargetLibrary` and `TargetContext.ktproj` `DumpSemanticCompileRefs`).

### Stage 1 — compile/run user .kolt source with pre-built compatible dependencies

No Java, `koltc`, Gradle, KLIB projection or legacy-frontend fallback participates. Use the
exact semicolon-separated compile-reference list selected for the target:

```sh
# 1. Bind real .kolt source with the #59 AST/core and emit BIR via the explicit bridge:
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/clr/positive/add.kolt \
  --compile-refs "<compile-refs>" --emit-bir <out.bir.json>

# 2. Lower BIR -> CIR with the existing backend (exact CLR identity preserved):
dotnet build/bir2cir-bin/bir2cir.dll <cir-dir> \
  --compile-refs "<compile-refs>" <out.bir.json>

# 3. Emit CIL with the existing emitter:
dotnet build/ilemit-bin/ilemit.dll <out-dir> <assembly-name> \
  --compile-refs "<compile-refs>" --runtime-refs "<runtime-refs>" \
  --target-framework-moniker ".NETCoreApp,Version=v10.0" <cir-dir>/*.cir.json
```

Semantic-only inspection (no bridge) remains available:

```sh
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/identity.kolt
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/clr/positive/add.kolt \
  --compile-refs "<semicolon-separated target compile references>"
```

On a binding error the core/adapter prints the source-located diagnostic and exits 1 without
writing BIR or any assembly; the backend stages are not entered.

Gates:

```sh
# Existing semantic-core behaviour gate (step 02/03 cases preserved):
bash tests/semantic-core/run.sh
# Step-04 stage-1 end-to-end gate: stage-0 setup, then sanitized stage-1 compile -> CIL ->
# inspect/execute (add.kolt -> 42; choose-bool.kolt -> 20) and refusal path:
bash tests/semantic-core/run-stage1.sh
```

## Boundaries

Step 04 covers only the bounded single-file primitive slice through the temporary explicit
BIR bridge and existing backend (static CLR call with primitive arguments, observable result).
Not in this slice: general overload engine beyond exact decoded signatures, full reference/
runtime twin coverage, `Kolt.Private.Stdlib` or separate Kolt-library import, control flow/CFG
(Fib/sumSquares in full), multi-file linking, `IntArray`/`println` from stdlib metadata,
locals/arrays/operators, grammar expansion, package/import resolution beyond explicit member
imports, SDK cutover, backend replacement, Roslyn performance measurement or full-repository
regression proof. Model, binder and importer remain independent of BIR/CIR; the bridge is
temporary and explicit. The legacy production/bootstrap path and its tests are unchanged.
