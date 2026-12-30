# 5. Result and error propagation

[Draft specification](index.md) · [Русский](../ru/standard/errors.md) · Working draft

## 5.1 Prefix `try`

### Grammar and precedence

```antlr
propagationExpression
    : 'try' prefixUnaryExpression
    ;
```

Add `propagationExpression` as an alternative at the `prefixUnaryExpression` level. When the next significant token after `try` is `{`, parse the existing Kotlin `tryExpression` instead. A block requires `catch` or `finally`.

Calls, indexing and member access bind more tightly than prefix `try`. Binary arithmetic binds less tightly. Consecutive prefixes group from right to left. Parentheses can change which expression supplies the `Result`.

```kotlin
fun read(): Result<Int, ReadError>

fun increment(): Result<Int, ReadError> {
    val value = try read() + 1
    return Ok(value)
}
```

The initializer means `(try read()) + 1`. For `Ok(41)`, `increment` returns `Ok(42)`. For `Err(e)`, it returns `Err(e)` without adding. Writing `try (read() + 1)` instead attempts to add to the `Result` itself and fails to compile without a suitable `plus` operator.

### Evaluation and propagation

Evaluate the operand of type `Result<T, E>` once. `Ok(v)` yields `v`. `Err(e)` transfers control to the nearest matching handler in this function. Without one, return `Err(e)` through the [exit rules](defer.md). This requires a compatible result type. A call without the prefix preserves its `Result` except in the statement context defined in § 5.2.

An operand that is not a `Result` is a compile-time error. For example, `try 42` is invalid.

## 5.2 Block `try` and local conversion

```kotlin
fun debit(): Result<Unit, TransferError> {
    try {
        withdraw()
    } catch (e: BusinessError) {
        return Err(TransferError.WithdrawFailed(e))
    }
    return Ok(Unit)
}
```

Assume `withdraw()` returns `Result<Unit, BusinessError>`. In the protected body of `try`, a standalone call returning `Result<T, E>` whose value is discarded behaves as if prefixed by `try`. Evaluate the call once. Apply § 5.1 to `Err`, including propagation when no handler matches. Discarding `Ok` must respect [linear obligations](linear.md).

Here `Ok(Unit)` skips `catch` and execution reaches `return Ok(Unit)`. On `Err(e)` the handler returns `Err(TransferError.WithdrawFailed(e))`.

The rule also applies to the last call when the whole `try` is used as a statement. It does not apply to a call supplying a block value, an initializer, an assignment, an argument or a return value. A binding remains a value context even if it is never read.

For `getAmount(): Result<Decimal, BusinessError>`, compare these alternatives inside the same protected body.

| Code | Success | Failure |
|---|---|---|
| `withdraw()` | Continue | Propagate to handler |
| `val result = withdraw()` | `result = Ok(Unit)` | `result = Err(e)` |
| `val amount = try getAmount()` | `amount: Decimal` | Propagate to handler |

`result` has type `Result<Unit, BusinessError>` both inside and outside the block. Its `Err` does not enter `catch` automatically.

A function handling all errors locally may return an ordinary value. `Result` inherits ownership tracking recursively when either payload is tracked. A CLR exception requires its own exception handler.

[Proposals P005](../proposals/index.md) · [Design decisions D005](../decisions/index.md) · [Guide](../../guide/errors.md)
