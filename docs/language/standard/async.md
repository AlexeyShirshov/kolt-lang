# 7. Suspension inference

[Draft specification](index.md) · [Русский](../ru/standard/async.md) · Working draft

## 7.1 Propagation

A bodyless suspending contract must declare `suspend`. An explicit `suspend` remains part of the contract even if the current body never suspends. For functions with bodies, infer the effect from resolved suspending calls and `await()` operations, including in public functions. A synchronous interface member cannot have a suspending implementation.

```kotlin
interface Reader {
    suspend fun read(): ByteArray
    fun readSync(): ByteArray
}

fun load(r: Reader): ByteArray = r.read()
fun size(r: Reader): Int = load(r).size
fun sizeSync(r: Reader): Int = r.readSync().size
```

### Recursive and indirect calls

For a recursive group, propagate the effect until no additional function acquires it. A cycle alone introduces no suspension. For an indirect call, use the declared function type. Creating or passing a callback alone does not suspend the enclosing function.

```kotlin
fun first(n: Int, read: suspend () -> Int): Int =
    if (n <= 0) read() else second(n - 1, read)

fun second(n: Int, read: suspend () -> Int): Int =
    first(n, read)
```

The call `read()` makes `first` suspending. Calling `first` propagates the effect to `second`. If `read()` is replaced by `0`, passing `read` around the cycle does not make either function suspending.

### Published contracts

Export declared and inferred effects in module metadata. A change to a published effect must be diagnosed as a potential binary compatibility break. A suspending entry point requires a host capable of driving it to completion.

## 7.2 Tasks and loans

`load` and `size` infer suspension. `sizeSync` does not. Suspension does not start a new task. Returning a CLR task alone adds no effect. Calling `await()` may suspend even when a particular invocation completes immediately. Successful waits yield `T` for `Task<T>` or `ValueTask<T>` and `Unit` for their non-generic counterparts.

Each `await()` unwraps one task layer. For example, awaiting `Task<Task<Int>>` once yields `Task<Int>`. Failure and cancellation remain distinct outcomes, including when the task has already completed.

An [exclusive loan](borrowing.md) stays active while the operation can access its buffer. A cancellation request alone cannot release the loan.

[Proposals P007](../proposals/index.md) · [Design decisions D007](../decisions/index.md) · [Guide](../../guide/async.md)
