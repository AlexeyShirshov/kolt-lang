# Async calls and .NET tasks

[Русский](../ru/guide/async.md)

> Proposed Kolt design. These examples describe the experiments, not released compiler behavior.

## Which calls can suspend?

```kotlin
interface FileReader {
    suspend fun read(path: String): ByteArray
    fun readSync(path: String): ByteArray
}

fun load(reader: FileReader, path: String): ByteArray =
    reader.read(path)

fun size(reader: FileReader, path: String): Int =
    load(reader, path).size

fun sizeSync(reader: FileReader, path: String): Int =
    reader.readSync(path).size
```

The interface declares that `read` may suspend. Kolt infers the same effect for `load` and then `size`, even if they are public. Each caller waits for the value in source order. No separate task starts just because a function can suspend. `readSync` can block the thread. Its call adds no suspension effect to `sizeSync`.

At a module boundary the caller reads the effect from metadata. An implementation of a synchronous interface member cannot silently introduce suspension.

## Start two reads before waiting

```kotlin
import System.IO.File
import System.Threading.Tasks.Task

fun start(path: String): Task<String> =
    File.ReadAllTextAsync(path)

fun readBoth() {
    val first = start("first.txt")
    val second = start("second.txt")
    val completed = Task.WhenAny(first, second).await()
    val other = if (completed === first) second else first

    println(completed.await())
    println(other.await())
}
```

On the success path this prints both files, starting with the one selected by `WhenAny`. `start` returns a task immediately without awaiting it. Only `readBoth` acquires the suspension effect.

The first `await()` unwraps `Task<Task<String>>` to `Task<String>`. The selected task is already complete. Its own `await()` yields text or reports failure or cancellation. The other read continues independently. If the first fails, this short example exits early. Use `Task.WhenAll(first, second).await()` when both operations must finish before handling a failure.

Awaiting `Task` or `ValueTask` yields `Unit` on success. `Task<T>` and `ValueTask<T>` yield `T`. Consume a given `ValueTask` only once.

## What survives suspension?

```kotlin
import InteropProbe.Reader

fun readValue(seed: Int): Int {
    val task = Reader.ReadAsync()
    val value = task.await()
    return seed + value
}
```

The test helper returns a .NET `Task<Int>`. If it is ready, execution can continue immediately. Otherwise the native coroutine saves `seed` and yields the thread. After completion the same coroutine may resume on another OS thread. With `seed = 7` and a result of 35 it must return 42 on either path.

For a tracked buffer lent exclusively to a read, the owner cannot reuse or release it until the operation stops accessing it. Requesting cancellation alone does not end the borrow. A pointer into the old stack cannot survive a return from that stack frame.

[Errors and Result](errors.md) · [#104](https://github.com/AlexeyShirshov/kolt-lang/issues/104) · [#105](https://github.com/AlexeyShirshov/kolt-lang/issues/105)
