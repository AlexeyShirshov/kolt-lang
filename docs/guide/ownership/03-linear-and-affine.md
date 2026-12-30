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

### How do `obligated` and `owned` differ?

`owned` identifies who owns a particular value. The `obligated` modifier on a class or interface assigns an obligation to each instance. Type theory calls this requirement linearity.

```kotlin
obligated class Transaction
```

In this example the owner must commit, roll back, or transfer ownership together with that obligation. If a function only reads the state through a `borrowed Transaction` parameter, the owner still owes completion.

### What if the protocol belongs to an interface?

In an alternative design, put the obligation on the interface.

```kotlin
obligated interface Transaction
interface DbTransaction : Transaction
class SqlTransaction : DbTransaction
```

Every `SqlTransaction` inherits the obligation through `DbTransaction`. Repeating `obligated` is optional. An implementation cannot weaken the contract. Viewing the same instance as `Transaction` or casting it back cannot discharge or duplicate its obligation. See [§ 3.3](../../language/standard/linear.md).

### Why use `give tx`?

The parameter `tx: owned Transaction` in the signature of `commit` means that the function takes ownership of the transaction rather than a temporary reference to it. The call `commit(give tx)` explicitly transfers ownership from the caller to `commit`.

```text
Before the call:
  caller's tx → transaction

After ownership transfer:
  caller's tx [unavailable]
  commit's tx → same transaction
```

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

`given Transaction` transfers ownership of the result to the caller. The compiler infers the type of `tx` and preserves the obligation declared on `Transaction`. For simplicity, assume that `commit` and `rollback` succeed and each completes the entire resource protocol.

```kotlin
fun openTransaction(): given Transaction
fun commit(tx: owned Transaction): Unit
fun rollback(tx: owned Transaction): Unit

val tx = openTransaction()
if (success) {
    commit(give tx)
} else {
    rollback(give tx)
}
```

The transaction is not copied. `give` does not commit the transaction or release the resource: it transfers ownership. The `commit` function now handles completion of the transaction. The compiler also checks its implementation: a linear parameter cannot simply be abandoned.

```kotlin
val tx = openTransaction()
commit(give tx)

tx.execute("SELECT 1") // Error: tx has already been moved.
rollback(give tx)     // Error: repeated transfer of tx.
```

### Why write `give` at the call site?

`commit(give tx)` makes it clear that `tx` is unavailable afterwards. This model rejects `commit(tx)` for an owning linear parameter. A function that only reads the transaction state accepts `borrowed Transaction`. Calling `inspect(lend tx)` keeps ownership with the caller.

### What does the linear type check?

`give` prevents subsequent use of the transferred value. The linear type adds another requirement: the value must be transferred or completed on every checked path.

In the `if/else` example, the compiler checks both branches: `commit` receives ownership on the first path and `rollback` on the second. After the conditional, the caller no longer owns the transaction. Removing `else` leaves a path with an unfinished linear value, which the compiler detects.

### Existing .NET classes

An external Kolt contract can declare a CLR type `obligated` without changing its assembly. For example, a strict `DbTransaction` contract can require two steps. A successful `Commit()` or `Rollback()` resolves the transaction. The owner still owes a call to `Dispose()`. The contract specifies exceptional outcomes separately.

## Check your understanding

Which discipline rejects a double close? Which also rejects losing an acquired obligation without cleanup on a covered return?

<details><summary>Answer</summary>

Affine and linear both reject consuming twice. Linear also requires discharge or transfer of the outstanding obligation. A permitted automatic cleanup can satisfy it. Reading the data more than once need not consume the ownership token.

</details>

Further reading: [C# using](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/using), [Go defer](https://go.dev/blog/defer-panic-and-recover), [GHC linear types](https://ghc.gitlab.haskell.org/ghc/doc/users_guide/exts/linear_types.html).

---

[← Owners, copies and moves](02-move-and-copy.md) · [Borrowing, aliasing and lifetimes →](04-borrowing.md)
