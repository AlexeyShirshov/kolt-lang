# Grammar provenance and adaptations (issue #49 spike)

## Upstream source

- Repository: [antlr/grammars-v4](https://github.com/antlr/grammars-v4), directory `kotlin/kotlin/`
- Pinned revision: `250d516d18c62ffcec3cd1413714181bf7d51e46`
  (last commit touching `kotlin/kotlin/KotlinParser.g4` on `master` at spike time)
- Files: `KotlinLexer.g4`, `KotlinParser.g4`, `UnicodeClasses.g4`, copied verbatim
  before the adaptations below. Upstream headers state the grammar is based on the
  Kotlin specification grammar (jetbrains.github.io/kotlin-spec) and was tested
  against Kotlin compiler PSI test data.
- License: the pinned revision has no root `LICENSE` file; GitHub reports the
  repository license as MIT (detected from `_scripts/antlr4-tools/LICENSE`,
  "MIT License, Copyright (c) 2022 Antlr Project"). The ANTLR tool itself is
  BSD-3-Clause. Treat the grammar files as MIT-licensed per the repository
  metadata, and re-verify before any non-spike use.

## Generator

- ANTLR tool `4.13.2` (`antlr-4.13.2-complete.jar`,
  <https://www.antlr.org/download/antlr-4.13.2-complete.jar>,
  sha256 `eae2dfa119a64327444672aff63e9ec35a20180dc5b8090b7a6ab85125df4d76`).
- Target: C#, `-visitor -no-listener`, package `Kolt.Frontend.Prototype.Grammar`.
- Runtime package: `Antlr4.Runtime.Standard` 4.13.1 (the `Antlr4.Runtime`
  package on nuget.org stops at 4.6.6; `.Runtime.Standard` is the maintained
  package id for ANTLR 4.10+ C# runtimes).
- Generated sources are committed under `src/Kolt.Frontend.Prototype/Generated/`
  so ordinary builds need only .NET. Regeneration needs a JRE/JDK; see
  `scripts/regenerate-parser.sh`.

## Target-specific adaptations (complete list)

1. `KotlinLexer.g4`: new experimental keyword tokens `OWNED` (`'owned'`),
   `BORROW` (`'borrow'`), `MOVE` (`'move'`), plus the matching
   `Inside_OWNED`/`Inside_BORROW`/`Inside_MOVE` remaps for the `Inside`
   lexer mode. These words are no longer usable as plain identifiers in
   this grammar — accepted for the prototype only.
2. `KotlinParser.g4`: new rule
   `ownershipModifier: OWNED | BORROW | MOVE;`, used optionally at the head
   of `parameter` and of `propertyDeclaration`.

No other changes. The ownership vocabulary is parsed into the AST only;
this spike implements no ownership semantics.
