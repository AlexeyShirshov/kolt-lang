# Ownership and linear types for beginners

[Guide](../index.md) · [Documentation](../../index.md) · [Русская версия](../../ru/guide/ownership/index.md)

**For experienced C# and Go developers who are new to ownership.** No type-theory background is required. Seven sequential lessons with exercises.

## Tracked types

**Tracked** is Kolt’s type system for ownership, borrowing and resource lifetimes. For each value of a tracked type, the compiler checks who owns it, who may read or modify its data and where it is safe to release the resource.

When ownership of a buffer changes, the compiler continues tracking the same buffer. Once the buffer is returned to its pool, the former owner loses access even if the array still exists. [Lesson 1 walks through this example](01-why-ownership.md#tracked).

**Composite types.** A struct or union is automatically `tracked` if any field in the struct or in any union variant has a `tracked` type, including through nested types.

You will learn to distinguish memory reachability from resource authority, read moves and borrows, recognize affine versus linear use, understand why the compiler analyzes control flow, and evaluate performance claims.

## Lessons

1. [Why ownership if I already have a GC?](01-why-ownership.md)
2. [Owners, copies and moves](02-move-and-copy.md)
3. [Linear types: what exactly is counted?](03-linear-and-affine.md)
4. [Borrowing, aliasing and lifetimes](04-borrowing.md)
5. [How the compiler proves the rules](05-checking-paths.md)
6. [What ownership can improve — and what it cannot](06-performance.md)
7. [Designing a resource-aware API](07-api-design.md)

## How to use the examples

Each lesson introduces the motivation and terms, explains the mechanism, compares C# and Go and their limitations, and then explains Kolt's rules. C# and Go fragments use ordinary language semantics; place Go statements inside a function with the appropriate imports. Intentional errors are labeled.

## Reading `give` and `lend`

At the call site, `give` transfers ownership and `lend` grants temporary access. An `owned T` parameter receives ownership. A `given T` result transfers ownership to the caller.

| Tracked type | The compiler checks access rights and lifetimes for each value of this type on every control-flow path. |
| Owner passes | Function parameter | What the function receives | What the owner can do |
| --- | --- | --- | --- |
| `give x` | `owned T` | Ownership of the resource | No further use of the transferred value |
| `lend x` | `borrowed T` | Temporary read access | Read and allow other readers |
| `lend mutable x` | `borrowed mutable T` | Exclusive read and write access | Access the same region only after the borrow ends |

In `pass(give x)`, the caller transfers `x` to `pass` and continues after the call. As a standalone statement, `give x` exits the current function and transfers ownership of the result to its caller. Ordinary `return x` retains Kotlin behavior for a result without an ownership contract.

### What does the caller receive?

| Result type | Caller’s rights |
| --- | --- |
| `given T` | Takes ownership and responsibility for the resource. |
| `lent T` | May read temporarily. The source retains ownership. |
| `lent mutable T` | May read and write temporarily with exclusive access. The source retains ownership. |
| `T` | Ordinary Kotlin result without an explicit ownership contract. |

## Glossary

| Term | Meaning in this course |
|---|---|
| Owner | A value that owns a resource. It can be used to access, transfer ownership of, or release that resource according to its rules. |
| Alias | Another reference/view to the same storage or resource. |
| Move | Transfer ownership; previous binding is no longer valid as owner. |
| Copy / clone | Duplicate a copyable value / perform explicit type-defined duplication. |
| [`obligated`](03-linear-and-affine.md) | Class modifier. The owner of each instance must complete its protocol or transfer the obligation with ownership. |
| Affine / linear | At most once / exactly once consumption under the specified rules. |
| Borrow | Temporarily permitted access without taking ownership. |
| Lifetime | Period/region for which access is valid, as constrained by the language. |
| Ownership | The contract identifying who is responsible for a resource and can transfer or end ownership. |
| [Escape](04-borrowing.md#escape) | Loss of the guarantee of deterministic reclamation. With `give x` the owner changes and control is preserved. See [lesson 4](04-borrowing.md). |
| CFG | Graph of possible control-flow edges used for static analysis. |
| Typestate | Type-level description of the valid states and transitions of a resource. |
| RAII / Drop | Resource cleanup tied to a value's destruction under defined execution rules. |
| Arena | Storage group reclaimed together; safety still needs a lifetime contract. |

## Primary sources and next steps

The lessons link to official Go and .NET material near the relevant concepts. Continue with the [.NET buffer ownership guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines), or the [Kolt design principles](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/design-principles.md).

[Start lesson 1 →](01-why-ownership.md)
