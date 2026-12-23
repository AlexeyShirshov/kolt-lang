# 3. Linear types and obligations

[Draft specification](index.md) · [Русский](../ru/standard/linear.md) · Working draft

```antlr
obligatedClass
    : 'obligated' classDeclaration
    ;
```

## 3.1 Obligation per instance

`owned` identifies the current owner. `obligated` on a class requires each instance to complete its protocol exactly once on every covered path. Transfer moves the outstanding obligation to the recipient. Borrowing leaves it with the owner. Reclaiming memory alone does not discharge it.

```kotlin
obligated class Transaction

fun openTransaction(): given Transaction
fun commit(tx: owned Transaction): Unit
fun rollback(tx: owned Transaction): Unit
```

## 3.2 Normal exits

Assume both consuming operations succeed and discharge the obligation. An `owned` parameter alone only establishes transfer.

```kotlin
fun finish(success: Boolean) {
    val tx = openTransaction()
    if (success) {
        commit(give tx)
    } else {
        rollback(give tx)
    }
}
```

Each reachable exit must discharge the obligation or pass it to another owner. Deleting the `else` branch leaves an outstanding obligation when `success` is false. Adding `rollback(give tx)` after the complete conditional uses a transferred value. Both changes independently cause compile-time errors.

Open questions include how to declare terminal operations and who owns the transaction if completion fails. This clause covers normal exits only.

[1. Ownership transfer](ownership.md) · [2. Borrowing and lifetimes](borrowing.md)

[Proposals](../proposals/index.md) · [Design decisions](../decisions/index.md)

For [deferred cleanup](defer.md), check the operations that actually run on each exit. An `errdefer` rollback alone leaves the obligation open on an early `Ok` path without commit or transfer.
