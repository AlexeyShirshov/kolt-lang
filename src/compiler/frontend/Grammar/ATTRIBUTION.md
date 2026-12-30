# Grammar provenance and adaptations — .NET frontend parser (#59)

This directory is the maintained home of the Kolt parser grammar. The component
under `src/compiler/frontend` builds from the committed generated C# sources in
`../Generated/`; an ordinary .NET build or test never runs the ANTLR Java tool.

## Upstream source

- Repository: [antlr/grammars-v4](https://github.com/antlr/grammars-v4), directory `kotlin/kotlin/`
- Pinned revision: `250d516d18c62ffcec3cd1413714181bf7d51e46`
  (last commit touching `kotlin/kotlin/KotlinParser.g4` on `master` at the time
  of the #49 experiment; the same revision was promoted here unchanged apart
  from the documented adaptations)
- Files: `KotlinLexer.g4`, `KotlinParser.g4`, `UnicodeClasses.g4`. Upstream
  headers state the grammar is based on the Kotlin specification grammar
  (jetbrains.github.io/kotlin-spec) and was tested against Kotlin compiler PSI
  test data.
- License: the pinned revision has no root `LICENSE` file; GitHub reports the
  repository license as MIT (detected from `_scripts/antlr4-tools/LICENSE`,
  "MIT License, Copyright (c) 2022 Antlr Project"). The ANTLR tool itself is
  BSD-3-Clause. The grammar files are treated as MIT-licensed per the repository
  metadata; re-verify before any redistribution decision. See
  `THIRD-PARTY-NOTICES.md` at the repository root.

## Generator and runtime

- ANTLR tool `4.13.2` (`antlr-4.13.2-complete.jar`,
  <https://www.antlr.org/download/antlr-4.13.2-complete.jar>,
  sha256 `eae2dfa119a64327444672aff63e9ec35a20180dc5b8090b7a6ab85125df4d76`).
- Target: C#, `-visitor -no-listener`, package `Kolt.Frontend.Grammar`,
  output `../Generated/`.
- Runtime package: `Antlr4.Runtime.Standard` 4.13.1 (the `Antlr4.Runtime`
  package on nuget.org stops at 4.6.6; `.Runtime.Standard` is the maintained
  package id for ANTLR 4.10+ C# runtimes). The tool 4.13.2 / runtime 4.13.1
  pair is pinned by the component project.

## Regeneration (the only Java-requiring command)

```sh
# Requires a Java runtime on PATH (or JAVA_BIN=/path/to/java) and curl.
# The pinned tool jar is downloaded to $ANTLR_CACHE on first use.
src/compiler/frontend/scripts/regenerate-parser.sh

# Reproducibility check: regenerate into a temporary directory and compare
# byte-for-byte with the committed Generated/ inputs.
src/compiler/frontend/scripts/regenerate-parser.sh --check
```

The generated sources are committed, so `dotnet build` and `dotnet test` of the
component are .NET-only. Regeneration is an explicit maintainer action and is
not wired into the ordinary build or the CI verification lanes; see the
component README for the full supported-subset and diagnostics contract.

## Target-specific adaptations (complete list)

1. `KotlinLexer.g4`: new experimental keyword tokens `OWNED` (`'owned'`),
   `BORROW` (`'borrow'`), `MOVE` (`'move'`), plus the matching
   `Inside_OWNED`/`Inside_BORROW`/`Inside_MOVE` remaps for the `Inside` lexer
   mode.
2. `KotlinParser.g4`: new rule
   `ownershipModifier: OWNED | BORROW | MOVE;`, used optionally at the head
   of `parameter` and of `propertyDeclaration`.
3. `KotlinParser.g4`: `OWNED`, `BORROW` and `MOVE` are added to the
   `simpleIdentifier` soft-keyword alternatives. This is the #49 ownership
   keyword-collision fix: the words stay usable as ordinary identifiers
   (variables, functions, parameters, properties, package segments), while the
   optional `ownershipModifier` position alone decides the modifier reading.
   The final ownership syntax and semantics are not frozen here.

No other changes. Ownership vocabulary is parsed into the AST only; the
executable-admission path rejects it with a source-located diagnostic until
ownership semantics exist.
