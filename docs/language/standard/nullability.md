# 6. Nullable ownership

[Draft specification](index.md) · [Русский](../ru/standard/nullability.md) · Working draft

```antlr
nullableOwner
    : 'owned' nullableType
    ;

nullableLoan
    : 'borrowed' 'mutable'? nullableType
    ;

nullableTransferResult
    : 'given' nullableType
    ;
```

## 6.1 Presence and access

If `T` is tracked, `T?` remains tracked. `Int?` alone needs no ownership tracking. When present, a loan retains the [access restrictions](borrowing.md) of its mode. A null check cannot restore access after transfer.

```kotlin
obligated class File
fun findFile(path: String): given File?
fun close(file: owned File): Unit

fun processFile(path: String) {
    val file: owned File = findFile(path) ?: return
    defer { close(give file) }
    println(file.readText())
}
```

## 6.2 Obligation on each path

Absence exits before registration. Otherwise [deferred cleanup](defer.md) transfers the file to `close` at exit. Overwriting a possibly open file with `null` without discharging or transferring its obligation is a compile-time error. Comparing the previous owner with `null` after `give` is also invalid.

For `Result<T?, E>`, `Ok(null)` is a successful absence. [Prefix `try`](errors.md) propagates `Err` before the presence test.

[Proposals P006](../proposals/index.md) · [Design decisions D006](../decisions/index.md) · [Guide](../../guide/nullability.md)
