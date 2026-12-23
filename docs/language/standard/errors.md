# 5. Result and error propagation

[Draft specification](index.md) · [Русский](../ru/standard/errors.md) · Working draft

```antlr
propagationExpression
    : 'try' expression
    ;
```

## 5.1 Extraction

Evaluate the operand of type `Result<T, E>` once. `Ok(v)` yields `v`. `Err(e)` transfers control to the nearest matching handler in this function. Without one, return `Err(e)` through the [exit rules](defer.md). This requires a compatible result type. A plain call leaves the `Result` intact.

```kotlin
fun debit(): Result<Unit, TransferError> {
    try {
        try withdraw()
    } catch (e: BusinessError) {
        return Err(TransferError.WithdrawFailed(e))
    }
    return Ok(Unit)
}
```

## 5.2 Local conversion

Assume `withdraw()` returns `Result<Unit, BusinessError>`. The outer block handles the error extracted by the inner prefix. Removing the handler and retaining `try withdraw()` is a compile-time error if `BusinessError` cannot be returned as `TransferError`.

A function handling all errors locally may return an ordinary value. `Result` inherits ownership tracking recursively when either payload is tracked. A CLR exception requires its own exception handler.

[Proposals P005](../proposals/index.md) · [Design decisions D005](../decisions/index.md) · [Guide](../../guide/errors.md)
