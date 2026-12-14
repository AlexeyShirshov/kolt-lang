# Kolt-authored semantic core (#61, step-02 slice)

This component is the first production-shaped Kolt-authored consumer of the #59 typed AST.
It is built by the inherited stage-0 toolchain (`scripts/kolt.sh`) into `Kolt.Semantic.dll`
and executed without Java for semantic work. The bounded step-02 slice establishes the
semantic input for a later BIR adapter; it does **not** depend on or emit BIR/CIR.

Provenance, upstream FIR revision, adaptations, dependency closure, licensing and adapted
upstream test coverage are recorded in [`PROVENANCE.md`](PROVENANCE.md).

## Layout

| Path | Content |
|---|---|
| `src/Kolt/Semantic/Symbols.kt` | Logical types and FIR-style function/parameter symbols with declaration identity and spans |
| `src/Kolt/Semantic/Model.kt` | Bound file/function/return/expression model, diagnostics and source line indexing |
| `src/Kolt/Semantic/FirScope.kt`, `FirLocalScope.kt` | Adapted FIR scope contract and immutable local scope |
| `src/Kolt/Semantic/FirTowerDataContext.kt`, `TowerDataElementsForName.kt` | Adapted FIR local-scope tower storage and innermost-first name lookup |
| `src/Kolt/Semantic/ReturnTypeChecker.kt` | Adapted FIR return expression/return completeness checks for the primitive slice |
| `src/Kolt/Semantic/AstBinder.kt` | Consumes the real #59 typed AST through the CLR API; binds functions, scopes, returns and references |
| `src/Kolt/Semantic/Main.kt` | CLI adapter printing the bound model or diagnostics |
| `build.sh` | Stage-0 build of the Kolt core into `build/semantic-core/` |

## Supported step-02 input slice

A single authored `.kolt` file accepted by `KoltFrontend.CheckExecutable` (the #59 executable
admission path) containing top-level functions with:

- explicit primitive `Int`/`Boolean` parameters (no ownership modifiers; #59 admission rejects
  experimental ownership modifiers with `KFE0003`);
- explicit `Int`/`Boolean`/`Unit` return type (omitted return type is the AST's implicit `Unit`);
- block bodies containing `return` statements whose value is a name reference, an integer
  literal or a boolean literal (a bare `return` is valid for `Unit`).

The candidate case from the step brief is covered directly: a top-level function with an
explicitly typed primitive parameter and result returning a reference to its parameter.
See `tests/semantic-core/` for the gate and fixtures.

The bound model exposes:

- the function logical signature (`name(params): returnType`, package-qualified when present);
- a `REF` entry whose `decl` is the exact `PARAM` declaration identity (owner function
  declaration identity + parameter index/span) resolved through the FIR-adapted local scope;
- original #59 AST spans for the file function declaration, name, return type, parameter
  name/type/declaration, return statement, return expression, and reference occurrence;
- exact diagnostic spans plus 1-based line/column locations.

Anything else reaching the binder is refused explicitly with a source-located diagnostic and
no bound model is output: imports, expression-body functions, local declarations, assignment,
expression statements, `if`, `while`, other expression forms, unsupported types, duplicate
names/overloads, missing return in a non-`Unit` function, return type mismatch, unresolved
references. There is no legacy-frontend or Java fallback in the semantic path.

## Diagnostics

| ID | Meaning |
|---|---|
| `KSE0001` | Unresolved reference in the local scope tower |
| `KSE0002` | Unsupported construct/type in the step-02 slice |
| `KSE0003` | Return type mismatch |
| `KSE0004` | Missing return in a non-`Unit` function |
| `KSE0005` | Duplicate declaration/parameter or overload in the slice |
| `KSE0006` | Ambiguous local reference |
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
```

Gate (builds stage 0, then runs positive/negative cases under a sanitized environment with
`java`/`koltc` tripwires):

```sh
bash tests/semantic-core/run.sh
```

## Boundaries

Not in this slice: BIR/CIR emission or dependency, CIL output, external imports, metadata
import, overload resolution, control flow/CFG, local variables, calls, extension grammar,
package-import resolution, stdlib symbol binding, Roslyn performance measurement. The legacy
production/bootstrap path and its tests are unchanged.
