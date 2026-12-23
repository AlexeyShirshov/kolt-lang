# Draft specification

[Kolt language extensions](../index.md) · [Русский](../../ru/language/standard/index.md) · Working draft

This specification covers only Kolt extensions for ownership and linear types. Unmarked constructs retain their Kotlin meaning. The draft describes proposed checks. Compiler support must be verified separately.

[1. Ownership transfer](ownership.md) — Who may use a value after a call?

[2. Borrowing and lifetimes](borrowing.md) — Which accesses may overlap?

[3. Linear types and obligations](linear.md) — Which paths must discharge an obligation?

## Notation and scope

Each grammar fragment extends the corresponding Kotlin position. Quoted words are literal tokens. `|` separates alternatives and `[ ]` marks an optional part. `type`, `expression` and `classDeclaration` refer to [Kotlin grammar](https://kotlinlang.org/spec/syntax-and-grammar.html). Examples illustrate the rules. Signatures without bodies denote assumed contracts.

[Ownership course](../../guide/ownership/index.md)
