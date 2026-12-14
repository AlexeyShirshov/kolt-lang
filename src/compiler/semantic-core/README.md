# Kolt-authored semantic core (#61, step-02/step-03 slice)

This component is the first production-shaped Kolt-authored consumer of the #59 typed AST.
It is built by the inherited stage-0 toolchain (`scripts/kolt.sh`) into `Kolt.Semantic.dll`
and executed without Java for semantic work. Step 02 established AST #59 consumption and
local binding; step 03 extends the same core with direct target CLR metadata import for
ordinary public static method calls. The bounded slice does **not** depend on or emit
BIR/CIR.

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
| `src/Kolt/Semantic/ClrMetadata.kt` | Direct `System.Reflection.Metadata` target compile-reference reader, decoded primitive signature check and CLR member identity |
| `src/Kolt/Semantic/ReturnTypeChecker.kt` | Adapted FIR return expression/return completeness checks for the primitive slice |
| `src/Kolt/Semantic/AstBinder.kt` | Consumes the real #59 typed AST through the CLR API; binds functions, scopes, returns, references and target CLR calls |
| `src/Kolt/Semantic/Main.kt` | CLI adapter printing the bound model or diagnostics |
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

Stage 0 (Java allowed; the project pins JDK 25 for the inherited toolchain):

```sh
bash src/compiler/semantic-core/build.sh
# equivalent direct stage-0 invocation:
# bash scripts/kolt.sh src/compiler/semantic-core/src -o Kolt.Semantic -d build/semantic-core --exe \
#   --ref src/compiler/frontend/bin/Release/net10.0/Kolt.Frontend.dll \
#   --ref src/compiler/frontend-cli/bin/Release/net10.0/Microsoft.CodeAnalysis.dll \
#   --ref src/compiler/frontend-cli/bin/Release/net10.0/Antlr4.Runtime.Standard.dll
```

Stage 1 semantic execution (no Java, koltc or legacy frontend):

```sh
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/positive/identity.kolt
dotnet build/semantic-core/Kolt.Semantic.dll tests/semantic-core/fixtures/clr/positive/add.kolt \
  --compile-refs "<semicolon-separated target compile references>"
```

Gate (builds stage 0, builds one ordinary CLR reference library + runtime twin, obtains the
compile-reference set through the SDK/MSBuild target, then runs positive/negative cases under
a sanitized environment with `java`/`koltc` tripwires and an imported-code execution marker):

```sh
bash tests/semantic-core/run.sh
```

## Boundaries

Not in this slice: general overload engine beyond exact decoded signatures, full reference/
runtime twin coverage, `Kolt.Private.Stdlib` or separate Kolt-library import, BIR/CIR emission
or dependency, CIL output, control flow/CFG, locals/arrays/operators, grammar expansion,
package/import resolution beyond explicit member imports, or Roslyn performance measurement.
The legacy production/bootstrap path and its tests are unchanged.
