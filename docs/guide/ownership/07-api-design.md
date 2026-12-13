# 7. Designing a resource-aware API

[Course](index.md) · Lesson 7 of 7 · [Русский](../../ru/guide/ownership/07-api-design.md)

## Why put ownership into the API?

A caller should be able to understand who releases a resource, who may modify it and whether it can be retained, without reconstructing the implementation. Consider a message pipeline that rents a buffer, fills it, reads a checksum and sends the message to an asynchronous queue.

## Terms

| Term | Meaning |
|---|---|
| Ownership contract | A declaration of who holds or receives the resource obligation. |
| Access contract | A declaration of permitted read, mutation and retention. |
| Transfer | A change of holder of the obligation, invalidating the old owner's use. |
| Trusted boundary | An interface whose implementation must uphold specified guarantees that the checker cannot establish itself. |

## How it works

Decide the role of each operation before choosing syntax:

| Operation | Required permission |
|---|---|
| Rent | Create a resource and its obligation. |
| Fill | Exclusive access without taking ownership. |
| Checksum | Read access, with no unauthorized retention. |
| Publish | Receive responsibility, including release or a valid subsequent transfer. |

The error contract matters: if a send fails, who owns the message? A valid protocol either returns the obligation to the caller, or completes it according to the agreed rules.

## How familiar languages handle it

### C#: useful types, but manual ownership contracts

```csharp
using System.Buffers;

using IMemoryOwner<byte> owner = MemoryPool<byte>.Shared.Rent(1024);
Fill(owner.Memory.Span);
int digest = Checksum(owner.Memory.Span);
Console.WriteLine(digest);
```

Here Fill takes `Span<byte>` and Checksum takes `ReadOnlySpan<byte>`. These express mutable and read-only access through each view. using arranges disposal. Neither these types nor ordinary assignment generally prove exclusive access, prohibit all lease-invalid aliases or transfer the obligation to an asynchronous recipient. If a send retains the memory, the caller must not dispose before it is done unless responsibility was validly transferred.

### Go: documented buffer ownership

```go
var pool = sync.Pool{New: func() any { return make([]byte, 1024) }}
buf := pool.Get().([]byte)
fill(buf)
digest := checksum(buf)
pool.Put(buf)
fmt.Println(digest)
```

The helper functions receive slices. The agreement is that they do not keep the buffer beyond the permitted period, and that the caller returns it once. Go does not revoke the slice after Put. Sending a slice through a channel likewise does not automatically prevent the sender using it again.

## How it works in Kolt

**Hypothetical notation, not a language specification.** The types below represent roles introduced in previous lessons:

```kotlin
fun rent(size: Int): owned Buffer
fun fill(data: borrowMut Buffer): Unit
fun checksum(data: borrow Buffer): Int
fun publish(data: owned Buffer): Unit
```

Assume publish accepts the obligation on every covered outcome (a real API must specify its failure behavior).

```kotlin
val message = rent(1024)
fill(borrowMut(message))
val digest = checksum(borrow(message))
publish(move(message))
print(digest)
// message is no longer available to this caller.
```

The compiler should reject retaining the read-only view past its valid lifetime, a conflicting mutation and using the owner after transfer. Passing a native borrow to arbitrary .NET code must not silently extend its lifetime. Options include a checked/trusted synchronous contract, verified retention until I/O completes, valid transfer, or independent copied data.

This course does not decide the syntax, memory layout, destructor semantics or complete interop rules. Those are separate [Kolt design tasks](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/roadmap.md).

## Check your understanding

Choose a role for each operation:

1. Read message length.
2. Change bytes in a buffer.
3. Send a buffer to a queue whose receiver returns it.
4. Keep two independently mutable buffers.
5. Call unverified code that may retain the input.

<details><summary>Answers</summary>

1. Shared borrow; return a copyable integer.
2. Exclusive mutable borrow, with no conflicting access.
3. Move, with a specified failure and receiver-completion contract.
4. Explicit duplication into independent storage.
5. Require a sufficient checked or trusted lifetime contract, an ownership transfer or independent storage. Reject if none is established.

</details>

Even in C# or Go, these distinctions improve reviews and API design. The intended Kolt improvement is to enforce them for a specified safe subset. **A value has a type, access has a permission and a lifetime, and a resource may carry an obligation.**

Further reading: [.NET memory ownership guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines), [Go sync.Pool](https://pkg.go.dev/sync#Pool), [Kolt design principles](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/design-principles.md).

---

[← What ownership can improve — and what it cannot](06-performance.md) · [Course and glossary](index.md)
