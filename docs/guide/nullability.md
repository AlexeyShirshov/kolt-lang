# Nullable types and ownership

[Guide](index.md) · [Русская версия](../ru/guide/nullability.md)

In the Kolt design, a concrete type `T` requires a value, while `T?` also allows absence. For example, a user has a name and may have a nickname.

```kotlin
fun displayName(name: String, nickname: String?): String {
    val length: Int? = nickname?.length
    if (length != null && length > 20) return name
    return nickname ?: name
}
```

When `nickname == null`, the safe call `?.` returns `null`. After the check `length != null`, the compiler treats `length` as an `Int` on the right side of the condition. This smart cast applies while the value is guaranteed to remain stable. The Elvis operator `?:` evaluates its right operand only when the left operand is `null`. The expression `nickname!!` throws an exception if the nickname is absent.

## Missing user or failed query?

`findUser` returns `Result<User?, DbError>`. A successful lookup can find no matching record.

```kotlin
fun process(id: Int): Result<Unit, DbError> {
    val user: User = (try findUser(id)) ?: return Ok(Unit)
    println(user.name)
    return Ok(Unit)
}
```

| Lookup result | Action |
| --- | --- |
| `Ok(user)` | Print the user's name. |
| `Ok(null)` | Return `Ok(Unit)` without printing. |
| `Err(error)` | `try` returns `Err(error)` from `process` before the null check. |

See [error propagation and local handling](errors.md). For simple absence, `T?` suffices. The initial design omits a separate `Option<T>`. If `T` already allows `null`, applying `?` adds no second state of absence. For example, distinguishing an omitted field, an explicitly cleared field and a supplied value requires three distinct cases.

## Who closes the file?

The compiler checks nullability and [ownership](ownership/index.md) independently. If `T` is tracked, `T?` remains `tracked`. An `Int?` requires no ownership tracking.

| Type | Rights when the file is present |
| --- | --- |
| `owned File?` | Own the file, transfer it or close it. |
| `borrowed File?` | Read temporarily while the owner retains ownership. |
| `borrowed mutable File?` | Read and modify temporarily with exclusive access. |

```kotlin
obligated class File

fun findFile(path: String): given File?
fun close(file: owned File): Unit

fun processFile(path: String): Unit {
    val file: owned File = findFile(path) ?: return
    defer { close(give file) }

    println(file.readText())
}
```

On `null`, the function exits before registering `defer`. When a file exists, its owner must close it or transfer ownership. Here `give file` runs on block exit. A null check alone does not transfer ownership.

### Why can't I test a moved value for null?

```kotlin
fun closeIfPresent(file: owned File?): Unit {
    if (file == null) return
    close(give file)
    // if (file == null) return  // Compile-time error after give
}
```

You can read and compare `null`. After `give`, the former owner loses the right to read the variable, including comparisons with `null`.

```kotlin
var file: owned File? = findFile(path)
file = null  // Error on the path where this would lose an open file
```

An overwrite is allowed only if the compiler can prove that it preserves all outstanding obligations. The same rule applies when replacing one file with another.

## .NET representation

The planned representation depends on the underlying type.

| Kolt type | Representation |
| --- | --- |
| `Int?`, `Double?` | `Nullable<int>`, `Nullable<double>` |
| Nullable CLR reference type | CLR reference that admits `null` |
| Native pointer | Null pointer if reserved for absence |
| Native struct with no spare representation | Value and a presence flag |

The compiler tracks the state after `give`. No write of `null` to memory is required.
