# Errors and Result

[Русская версия](../ru/guide/errors.md)

> Proposed Kolt syntax. Compiler support is not guaranteed.

## When to use try

A withdrawal returns `Result<Unit, BusinessError>`. If the caller returns a `Result` with a compatible error type, one line suffices.

```kotlin
try tx.withdraw(from, amount)
```

Prefix `try` unwraps `Ok`. On `Err`, it passes the error to the nearest matching `catch` in this function. If no handler matches, the function returns `Err` early. Only then must its signature admit that error.

## Returning a different error

Here, opening the transaction, depositing and committing already use `TransferError`. Only the withdrawal returns `BusinessError`. Keeping the protected block narrow identifies the operation that failed.

```kotlin
fun transfer(from: Account, to: Account, amount: Decimal): Result<Unit, TransferError> {
    val tx = try beginTransaction()
    defer { tx.dispose() }
    errdefer { tx.rollback() }

    try {
        tx.withdraw(from, amount)
    } catch (e: BusinessError) {
        return Err(TransferError.WithdrawFailed(e))
    }

    try tx.deposit(to, amount)
    try tx.commit()
    return Ok(Unit)
}
```

Here `tx.withdraw(from, amount)` is a standalone call in the protected body. An `Err` goes directly to `catch`, which preserves the original cause in `WithdrawFailed(e)`. Success continues after the block.

To handle the result yourself, write `val result = tx.withdraw(from, amount)`. This stores either `Ok` or `Err` without entering `catch`. To extract a value and propagate errors, write `val amount = try getAmount()`.

If the handler recovers, execution continues after the block. A function that handles all errors locally can return a plain value. CLR exceptions retain ordinary `try { … } catch` syntax with an exception type.

## When rollback runs

- If opening the transaction fails, no cleanup has been registered yet.
- Returning `Err` after opening runs `errdefer` to roll back, then `defer` to release the resource, in reverse registration order.
- Returning `Ok` runs only `defer`. Entering a handler alone does not trigger rollback in the enclosing scope.

This example assumes rollback and disposal cannot fail and that a failed commit leaves the transaction available for rollback.

See also [how to distinguish `Ok(null)` from `Err` in a user lookup](nullability.md).
