# 3. Linear types and obligations

[Draft specification](index.md) · [Русский](../ru/standard/linear.md) · Working draft

```antlr
obligatedClass
    : 'obligated' classDeclaration
    ;
```

## 3.1 Obligation per instance

`owned` identifies the current owner. `obligated` on a class or interface requires each instance to complete its protocol exactly once on every covered path. Transfer moves the outstanding obligation to the recipient. Borrowing leaves it with the owner. Reclaiming memory alone does not discharge it.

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

For [deferred cleanup](defer.md), check the operations that actually run on each exit. An `errdefer` rollback alone leaves the obligation open on an early `Ok` path without commit or transfer.

## 3.3 Interface obligations

The Kotlin rule `classDeclaration` covers both `class` and `interface`. An interface marked `obligated` imposes its protocol on every implementing instance. Derived interfaces and implementing classes inherit it transitively. They need not repeat the modifier and cannot relax the obligation.

In this independent example, assume a successful commit completes the transaction.

```kotlin
obligated interface Transaction
interface DbTransaction : Transaction
class SqlTransaction : DbTransaction

fun commit(tx: owned Transaction): Unit

fun finish(tx: owned SqlTransaction) {
    commit(give tx)
}
```

The parameter of `finish` already carries the obligation. Removing the call makes the normal exit a compile-time error, even though `SqlTransaction` has no explicit modifier. At the call, `give` transfers the same obligation to `commit` through the interface parameter.

An upcast to the interface or a successful downcast to the implementation preserves the same outstanding obligation. The cast itself neither transfers ownership nor discharges or duplicates the obligation. A conversion that would lose the obligation is a compile-time error.

[1. Ownership transfer](ownership.md) · [2. Borrowing and lifetimes](borrowing.md)

[Proposals](../proposals/index.md) · [Design decisions](../decisions/index.md)
