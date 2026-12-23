# Kolt language extensions

[Русский](ru/index.md)

The draft covers Kolt extensions for ownership, linear obligations, cleanup, error propagation, nullable ownership, suspension inference and CLR interoperability. For the underlying syntax see the [Kotlin specification](https://kotlinlang.org/spec/).

- [Proposals](proposals/index.md) — problems, alternatives and open questions.
- [Design decisions](decisions/index.md) — the rationale for each design choice.
- [Draft specification](standard/index.md) — grammar, semantics and compile-time errors.

## Find a rule

- [1. Ownership transfer](standard/ownership.md)
- [2. Borrowing and lifetimes](standard/borrowing.md)
- [3. Linear types and obligations](standard/linear.md)
- [4. Deferred execution](standard/defer.md)
- [5. Result and error propagation](standard/errors.md)
- [6. Nullable ownership](standard/nullability.md)
- [7. Suspension inference](standard/async.md)
- [8. CLR interoperability](standard/interop.md)

To propose a change, describe the affected clause, motivation, alternatives and positive and negative examples. Record the decision with its rationale, then update the affected clauses in both languages. Track compiler support separately.
