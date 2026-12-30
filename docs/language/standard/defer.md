# 4. Deferred execution

[Draft specification](index.md) · [Русский](../ru/standard/defer.md) · Working draft

```antlr
cleanupStatement
    : ('defer' | 'errdefer') block
    ;
```

## 4.1 Registration and exit

Execution registers a block only when control reaches its declaration. On leaving the scope, run eligible blocks once each in reverse registration order. For a function returning `Result`, `Ok` selects only `defer`, while `Err` selects both kinds. Entering a local handler does not exit the enclosing function scope.

```kotlin
fun save(): Result<Unit, DbError> {
    val tx = try beginTransaction()
    defer { tx.dispose() }
    errdefer { tx.rollback() }
    try tx.write()
    try tx.commit()
    return Ok(Unit)
}
```

## 4.2 Paths and obligations

Assume `commit` leaves the transaction open on failure and cleanup cannot fail. Failure to open runs neither block. Failure to write or commit runs `rollback` then `dispose`. Success runs only `dispose`. Returning `Ok` before commit would skip rollback.

Under [§ 3](linear.md), disposal counts only if the protocol accepts it as completion. With `defer { close(give file) }` the transfer happens at exit. An earlier transfer that leaves this block without a valid owner is a compile-time error. This draft leaves CLR exception unwinding and cleanup failures open.

[Proposals P004](../proposals/index.md) · [Design decisions D004](../decisions/index.md) · [Guide](../../guide/errors.md)
