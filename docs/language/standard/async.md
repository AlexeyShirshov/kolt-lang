# 7. Suspension inference

[Draft specification](index.md) · [Русский](../ru/standard/async.md) · Working draft

## 7.1 Propagation

Kolt adds inference to the existing `suspend` syntax. A call to a suspending function makes its caller suspending, transitively, including public functions. Export the inferred effect in metadata. Adding suspension when implementing a synchronous interface member is a compile-time error.

```kotlin
interface Reader {
    suspend fun read(): ByteArray
    fun readSync(): ByteArray
}

fun load(r: Reader): ByteArray = r.read()
fun size(r: Reader): Int = load(r).size
fun sizeSync(r: Reader): Int = r.readSync().size
```

## 7.2 Tasks and loans

`load` and `size` infer suspension. `sizeSync` does not. Suspension does not start a new task. Returning a CLR task alone adds no effect. Calling `await()` may suspend even when a particular invocation completes immediately. Successful waits yield `T` for `Task<T>` or `ValueTask<T>` and `Unit` for their non-generic counterparts.

An [exclusive loan](borrowing.md) stays active while the operation can access its buffer. A cancellation request alone cannot release the loan.

[Proposals P007](../proposals/index.md) · [Design decisions D007](../decisions/index.md) · [Guide](../../guide/async.md)
