# 3. Linear types: what exactly is counted?

[Course](README.md) · Lesson 3 of 7 · [Русский](ru/03-linear-and-affine.md)

Move solves one problem: duplicating exclusive ownership. It does not, by itself, require every resource to be completed.

## Why is move not enough?

Preventing a duplicate owner solves double release. But a file can still be opened and never closed, or a transaction started without the required completion. Some resources should not just be non-copyable; they must carry an obligation.

## Terms

A **consuming operation** takes responsibility for an owned value. It may transfer it, finish the resource or invoke permitted cleanup. Reading a value without taking its responsibility is not consumption.

The following table describes resource obligations in a simplified type-system model.

| Discipline | Allowed consumption of one obligation | Consequence |
|---|---|---|
| Unrestricted | Zero, one or many | No single-use restriction. |
| Affine | At most once | Cannot duplicate exclusive ownership; discarding may be permitted. |
| Linear | Exactly once on each covered terminating path | Cannot duplicate or silently abandon the obligation. |

Here exactly once refers to the use of an ownership obligation, not the number of times the data may be read. Formal linear type systems express usage in different ways; for example, GHC's linear function arrow constrains argument use when its result is consumed once. It is not a heap-layout rule.

## How it works

An acquired resource can carry a token representing its obligation. Transfer moves the token to another holder. The obligation follows it until a legitimate terminal operation discharges it.

```text
Acquire → owner A ──transfer──> owner B ──finish──> no obligation
```

Two holders cannot both consume the same exclusive token. For a linear token, a covered return with an outstanding token is also invalid. The language may permit implicit destruction to satisfy an obligation, or require explicit completion. It must specify error paths, abort and nontermination; exactly once is not a promise that a crashed process finishes every operation.

## How familiar languages handle it

### C#: using

```csharp
using var stream = File.OpenRead("data.txt");
Console.WriteLine(stream.ReadByte());
```

using arranges disposal when the scope exits under its defined control-flow rules. It is a powerful cleanup construct, but does not make IDisposable a linear type. Other references to the object may exist, explicit Dispose may also be called, and an undisposed ordinary resource is not generally a language error.

### Go: defer

```go
f, err := os.Open("data.txt")
if err != nil {
    return err
}
defer f.Close()
return process(f)
```

Here defer schedules a call when the enclosing function exits normally or unwinds a panic. It neither revokes aliases nor ensures that every resource acquisition has a matching cleanup. This fragment omits reporting a possible close error; APIs with such requirements must handle it.

### Rust: affine ownership and destruction

```rust
fn main() {
    let data = vec![1, 2, 3];
    let next = data; // Only next can own this value now.
    drop(next);     // Explicit destruction; normal scope exit also works.
}
```

Rust's non-Copy ownership is usefully described as affine with automatic destruction in normal execution. Safe Rust can still deliberately bypass destruction with mem::forget, and reference-counting cycles can leak. It does not prove that every transaction committed or rolled back. The must_use attribute is a diagnostic aid, not an exactly-once proof.

## What this could look like in Kolt

**Hypothetical pseudocode.** Suppose openTransaction returns a linear obligation which must be discharged by commit or rollback. For simplicity assume both operations succeed and consume the obligation:

```text
val tx = openTransaction()
if success {
    commit(move(tx))
} else {
    rollback(move(tx))
}
```

Both terminating branches finish the transaction once. Omitting the else branch would leave an obligation on one path; consuming tx again after the condition would consume it twice. A real contract must also define what happens if commit fails and whether implicit cleanup is allowed. Those rules have not yet been specified for Kolt.

## Check your understanding

Which discipline rejects a double close? Which also rejects losing an acquired obligation without cleanup on a covered return?

<details><summary>Answer</summary>

Affine and linear both reject consuming twice. Linear also requires discharge or transfer of the outstanding obligation. A permitted automatic cleanup can satisfy it. Reading the data more than once need not consume the ownership token.

</details>

Further reading: [C# using](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/using), [Go defer](https://go.dev/blog/defer-panic-and-recover), [Rust destructors](https://doc.rust-lang.org/reference/destructors.html), [mem::forget](https://doc.rust-lang.org/core/mem/fn.forget.html), [GHC linear types](https://ghc.gitlab.haskell.org/ghc/doc/users_guide/exts/linear_types.html).

---

[← Owners, copies and moves](02-move-and-copy.md) · [Borrowing, aliasing and lifetimes →](04-borrowing.md)
