# Ownership and linear types for beginners

[Learn](../index.md) · [Documentation](../../index.md) · [Русская версия](../../ru/guide/ownership/index.md)

**For experienced C# and Go developers who are new to ownership.** No Rust or type theory required. Seven short lessons, about 75 minutes including exercises.

An ownership-based language does not just check whether a method exists or whether an argument has the right type. It can check whether the caller still has permission to use a resource, whether a reference remains valid, and whether a resource obligation has been satisfied.

You will learn to distinguish memory reachability from resource authority, read moves and borrows, recognize affine versus linear use, understand why the compiler analyzes control flow, and evaluate performance claims.

## Lessons

1. [Why ownership if I already have a GC?](01-why-ownership.md) — 9 min
2. [Owners, copies and moves](02-move-and-copy.md) — 13 min
3. [Linear types: what exactly is counted?](03-linear-and-affine.md) — 10 min
4. [Borrowing, aliasing and lifetimes](04-borrowing.md) — 11 min
5. [How the compiler proves the rules](05-checking-paths.md) — 10 min
6. [What ownership can improve — and what it cannot](06-performance.md) — 10 min
7. [Designing a resource-aware API](07-api-design.md) — 12 min

## How to use the examples

C# and Go snippets use ordinary language/library semantics; Go fragments belong in a function with the appropriate imports. Rust blocks are actual Rust syntax, with intentional compile failures labeled. You can try them in your local compiler. Blocks marked pseudocode illustrate possible checked-resource contracts, **not implemented Kolt syntax**. The course does not require a Kolt installation.

A successful compilation in an example proves only the relevant supported rule, not arbitrary program correctness. The current Kolt release does not provide the full ownership/linear/lifetime system described here.

## Glossary

| Term | Meaning in this course |
|---|---|
| Owner | Holds the responsibility for a resource/value and its permitted transfer or destruction. |
| Alias | Another reference/view to the same storage or resource. |
| Move | Transfer ownership; previous binding is no longer valid as owner. |
| Copy / clone | Duplicate a copyable value / perform explicit type-defined duplication. |
| Affine / linear | At most once / exactly once consumption under the specified rules. |
| Borrow | Temporarily permitted access without taking ownership. |
| Lifetime | Period/region for which access is valid, as constrained by the language. |
| Escape | Reference reaches a place or use beyond its allowed lifetime. |
| CFG | Graph of possible control-flow edges used for static analysis. |
| Typestate | Type-level description of the valid states and transitions of a resource. |
| RAII / Drop | Resource cleanup tied to a value's destruction under defined execution rules. |
| Arena | Storage group reclaimed together; safety still needs a lifetime contract. |

## Primary sources and next steps

The lessons link to official Rust, Go, .NET and GHC material near the relevant concepts. Continue with the [Rust Book's ownership chapter](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html), the [.NET buffer ownership guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines), or the [Kolt design principles](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/design-principles.md) for planned features.

[Start lesson 1 →](01-why-ownership.md)
