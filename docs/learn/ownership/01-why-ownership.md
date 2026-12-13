# 1. Why ownership if I already have a GC?

[Course](README.md) · Lesson 1 of 7 · [Русский](ru/01-why-ownership.md)

You already deal with ownership when you rent a buffer, close a file or return a database connection. The difference is that today's compiler usually leaves those rules to you.

## A familiar bug

Consider this C# fragment (intentionally incorrect):

```csharp
using System.Buffers;

var pool = ArrayPool<byte>.Shared;
byte[] buffer = pool.Rent(1024);
byte[] alias = buffer;

buffer[0] = 42;
pool.Return(buffer);
Console.WriteLine(alias[0]); // Compiles, but violates the pool contract.
```

The GC can keep the array alive because alias still references it. That does not make the final read legitimate: the pool can have handed the same storage to another renter. Returning the same array a second time is also wrong. The problem is not a dangling managed pointer; it is a **lost right to use a resource**.

Go developers encounter a related problem with borrowed-looking slices:

```go
buf := []byte{1, 2, 3}
view := buf[:2]
view[0] = 9
fmt.Println(buf[0]) // 9
```

A slice shares underlying storage. Passing it to another function or goroutine does not revoke the original variable's access. A convention such as "after sending, do not touch this buffer" is useful, but Go does not generally enforce that convention.

## Three questions, three different answers

| Question | Who normally answers it? |
|---|---|
| Is a managed object still reachable? | Garbage collector |
| Is this variable still allowed to use a rented buffer? | API contract and programmer |
| Who must close or return the resource, and when? | Programmer, using/finally/defer, API design |

Ownership moves the second and third questions into the type system where possible. It can also make memory lifetime predictable enough to avoid some managed allocations or tracing. It does not require every object to be native memory.

The target is not "the programmer must write free everywhere". The target is knowing, before execution, who has authority and who has the obligation to finish the resource.

## Try it

If you add `buffer = null!` after Return in the C# example, has the problem been solved?

<details><summary>Answer</summary>

No. alias still refers to the same array. Clearing one variable is not a proof that every other alias has stopped using the resource. A real ownership transfer must affect the permitted uses of all relevant values/references.

</details>

Further reading: [.NET ArrayPool.Return contract](https://learn.microsoft.com/en-us/dotnet/api/system.buffers.arraypool-1.return?view=net-6.0), [Go slices](https://go.dev/blog/slices-intro).

---

[← Course](README.md) · [Owners, copies and moves →](02-move-and-copy.md)
