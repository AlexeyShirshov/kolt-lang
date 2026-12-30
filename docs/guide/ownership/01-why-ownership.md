# 1. Why ownership if I already have a GC?

[Course](index.md) · Lesson 1 of 7 · [Русский](../../ru/guide/ownership/01-why-ownership.md)

## Why do we need ownership?

In C# and Go, a garbage collector can reclaim an object once it becomes unreachable. But it does not decide when to return an array to a pool, close a file, or finish a transaction.

Suppose a function returns an array to a pool while another part of the program still holds a reference to that array. The garbage collector will not catch the mistake. The array still exists, but the pool may give it to another renter who changes its contents.

## Tracked

Kolt’s **Tracked** type system tracks each buffer lease separately. The pool can rent the same array to another owner immediately after its return. A new lease never restores access through the old one.

| Step | What Kolt checks |
| --- | --- |
| Rent the buffer | The lease has an owner. |
| Lend it for reading | While a reader still needs the buffer, the owner cannot modify or return it. |
| Transfer ownership | The recipient takes on the obligation to return the buffer. |
| Return it to the pool | A second return or a read through the expired lease is invalid. |

**Deterministic release** means that the program ends the resource lifetime at a defined point on each execution path. An error path can return a buffer earlier than the success path. The compiler checks both branches at compile time. Only one runs.

The GC can manage the storage of a CLR array while Kolt tracks its lease. Returning the buffer ends the lease. The pool can still use the array’s storage.

## Terms

| Term | Meaning |
|---|---|
| Resource | Memory, an open file, a rented buffer, or another object with a defined way to finish using it. |
| Ownership | Rules that let the compiler determine which value can be used to access, transfer or release a resource. |
| Owner | A value that owns a resource. For example, a variable holding an owned open file contains the owning value. It can be used to close the file or transfer ownership to another function. |
| Alias | Another reference to the same object or region of memory. |
| Lifetime | The period during which a value or reference can be used. |
| Reachability | Whether an object can be reached through a chain of references from live program roots, such as live local variables. |

We start with a simple model in which a resource has one owner. Shared ownership, automatic cleanup and linear obligations are separate topics.

## How it works

Suppose a function opens a file and stores the result in a variable called file. It needs to read and then close the file. If this function is responsible for closing it, the value in file is the owner in our model.

A compiler with checked ownership can distinguish three operations:

- Use: read data from the open file.
- Transfer: pass the owning value to another function. The original value can no longer be used; the recipient can now close the file.
- Release: close the file. After that, the program cannot read or close it again through the old owning value.

Another function does not need ownership just to read the file. It can receive a temporary reference without the ability to close it. While that reference is still needed, the owner must not close the file. This is borrowing; lesson 4 covers it in detail.

```text
file: opened → read → close → no further use
```

The file object may remain allocated after it has been closed. But it no longer represents an open file. This is the distinction the compiler needs to track.

## How C# and Go handle it

### C#: a rented array

This fragment deliberately violates the ArrayPool contract:

```csharp
using System.Buffers;

var pool = ArrayPool<byte>.Shared;
var buffer = pool.Rent(1024);
var alias = buffer;

pool.Return(buffer);
Console.WriteLine(alias[0]); // Compiles, but the array has been returned.
```

Rent lends an array to the caller. Until Return, the caller can read and modify it. After Return, it must not access the array: the pool may give it to another renter.

In C#, both variables contain references to the same array. Return does not make those variables unavailable to the compiler. The garbage collector does not help either: alias still refers to an existing array.

### Go: an open file

```go
func readClosedFile() error {
    f, err := os.Open("data.txt")
    if err != nil {
        return err
    }
    alias := f
    if err := f.Close(); err != nil {
        return err
    }
    _, err = alias.Read(make([]byte, 1))
    return err
}
```

If the file was opened and closed successfully, Read returns an error. Go permits this function to compile. The variables f and alias point to the same file object; closing the file does not make further uses of those pointers a compile-time error.

## How it works in Kolt

The buffer API signatures are:

```kotlin
fun rentBuffer(size: Int): given Buffer
fun release(buffer: owned Buffer): Unit
```

`rentBuffer` gives the caller ownership of the buffer (`given Buffer`). The `release` function takes ownership (`owned Buffer`) and returns the buffer to the pool.

```kotlin
val buffer: owned Buffer = rentBuffer(1024)
buffer[0] = 42
release(give buffer)
print(buffer[0]) // Compile-time error: buffer was moved.
```

Before the release call, buffer holds the owning value. With `give`, that value is transferred to release. The compiler marks the original value as moved and rejects the last line. It rejects a second `release(give buffer)` for the same reason.

The difference from ordinary Kotlin is not the release call but the checked owned contract and `give` operation (a move). The check happens at compile time, independently of the garbage collector. The next lesson explains copying and moving in detail.

## Check your understanding

Would assigning null to buffer after Return in the C# example solve the problem?

<details><summary>Answer</summary>

No. The variable alias still refers to the same array. Every remaining reference must stop accessing the array after it is returned to the pool. Clearing one variable does not establish that.

</details>

Further reading: [ArrayPool.Return](https://learn.microsoft.com/en-us/dotnet/api/system.buffers.arraypool-1.return), [.NET buffer ownership guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines), [Go File.Close](https://pkg.go.dev/os#File.Close).

---

[← Course](index.md) · [Owners, copies and moves →](02-move-and-copy.md)
