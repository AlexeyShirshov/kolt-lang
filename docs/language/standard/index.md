# Draft specification

[Kolt language extensions](../index.md) · [Русский](../ru/standard/index.md) · Working draft

The draft covers Kolt extensions for ownership, linear obligations, cleanup, error propagation, nullable ownership, suspension inference and CLR interoperability. The following rules describe the design. Verify compiler support separately.

[1. Ownership transfer](ownership.md) — Who may use a value after a call?

[2. Borrowing and lifetimes](borrowing.md) — Which accesses may overlap?

[3. Linear types and obligations](linear.md) — Which paths must discharge an obligation?

[4. Deferred execution](defer.md) — When does rollback run?

[5. Result and error propagation](errors.md) — Which errors may leave a function?

[6. Nullable ownership](nullability.md) — When does an optional resource need closing?

[7. Suspension inference](async.md) — Which calls propagate suspension?

[8. CLR interoperability](interop.md) — When may a CLR method retain a reference?

## Notation and scope

The fragments use ANTLR 4 notation. A rule begins with its name and `:` and ends with `;`. Single quotes mark literal tokens. Parentheses group alternatives separated by `|`. A suffix `?` makes the preceding element optional, so `'mutable'?` permits zero or one occurrence of `mutable`.

These fragments extend Kotlin at the indicated positions. They omit lexer modes and newline handling and cannot generate a standalone parser. `type`, `block`, `nullableType`, `expression` and `classDeclaration` refer to [Kotlin grammar](https://kotlinlang.org/spec/syntax-and-grammar.html). Examples illustrate the rules. Signatures without bodies denote assumed contracts.

[Ownership course](../../guide/ownership/index.md)
