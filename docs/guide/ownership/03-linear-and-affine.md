# 3. Linear types: what exactly is counted?

[Course](index.md) · Lesson 3 of 7 · [Русский](../../ru/guide/ownership/03-linear-and-affine.md)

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

Here exactly once refers to the use of an ownership obligation, not the number of times the data may be read. Formal linear type systems describe exact usage of values; here we use a simplified resource model. This is not a heap-layout rule.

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

Automatic destruction, even when it releases memory, is not proof of completing an application protocol. Destroying a transaction object is not equivalent to a successful commit or a valid rollback. Each obligation needs a defined set of discharge operations.

## How it works in Kolt

*Kolt design model.*

The `openTransaction` function returns a linear value. One of two functions accepts it: `commit` or `rollback`. This example covers only successful completion of those operations.

```kotlin
fun openTransaction(): linear Transaction
fun commit(tx: linear Transaction): Unit
fun rollback(tx: linear Transaction): Unit

val tx = openTransaction()
if (success) {
    commit(move(tx))
} else {
    rollback(move(tx))
}
```

### Why use `move(tx)`?

The parameter `tx: linear Transaction` in the signature of `commit` means that the function takes ownership of the transaction rather than a temporary reference to it. The call `commit(move(tx))` explicitly transfers ownership from the caller to `commit`.

```text
Before the call:
  caller's tx → transaction

After ownership transfer:
  caller's tx [unavailable]
  commit's tx → same transaction
```

The transaction is not copied. `move` does not commit the transaction or release the resource: it transfers ownership. The `commit` function now handles completion of the transaction. The compiler also checks its implementation: a linear parameter cannot simply be abandoned.

```kotlin
val tx = openTransaction()
commit(move(tx))

tx.execute("SELECT 1") // Error: tx has already been moved.
rollback(move(tx))     // Error: repeated transfer of tx.
```

### Why make the transfer explicit?

The function signature already contains a linear parameter, so the compiler can infer the transfer without an extra word at the call site. Two syntactic approaches are possible:

| Call | What the developer sees |
|---|---|
| `commit(move(tx))` | Ownership transfer is visible at the call site. |
| `commit(tx)` | The developer must inspect the signature to determine whether ownership is transferred. |

Both approaches can enforce the same safety rules. The course uses explicit `move` so the reader can immediately see why the original value becomes unavailable after the call. The final syntax requirements remain a language-design decision.

### What does the linear type check?

`move` prevents subsequent use of the transferred value. The linear type adds another requirement: the value must be transferred or completed on every checked path.

In the `if/else` example, the compiler checks both branches: `commit` receives ownership on the first path and `rollback` on the second. After the conditional, the caller no longer owns the transaction. Removing `else` leaves a path with an unfinished linear value, which the compiler detects.

The example covers successful operations. Commit failure handling and implicit cleanup rules remain separate Kolt design questions.

## Check your understanding

Which discipline rejects a double close? Which also rejects losing an acquired obligation without cleanup on a covered return?

<details><summary>Answer</summary>

Affine and linear both reject consuming twice. Linear also requires discharge or transfer of the outstanding obligation. A permitted automatic cleanup can satisfy it. Reading the data more than once need not consume the ownership token.

</details>

Further reading: [C# using](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/using), [Go defer](https://go.dev/blog/defer-panic-and-recover), [GHC linear types](https://ghc.gitlab.haskell.org/ghc/doc/users_guide/exts/linear_types.html).

---

[← Owners, copies and moves](02-move-and-copy.md) · [Borrowing, aliasing and lifetimes →](04-borrowing.md)
