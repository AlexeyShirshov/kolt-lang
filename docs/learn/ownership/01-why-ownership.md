# 1. Why ownership if I already have a GC?

[Course](README.md) · Lesson 1 of 7 · [Русский](ru/01-why-ownership.md)

You already deal with ownership when you rent a buffer, close a file or return a database connection. The difference is that today's compiler usually leaves those rules to you.

## Why do we need ownership?

A garbage collector prevents many memory errors. But an application also rents buffers, opens files, acquires locks and starts transactions. These resources have rules: return the buffer once, close the file, release the lock, finish the transaction. Keeping the object reachable does not make every use of it valid.

The motivation for ownership is to let the compiler enforce these rules where possible, rather than making every caller remember them.

## Terms

| Term | Meaning |
|---|---|
| Resource | Something with a limited period of valid use, such as a rented buffer or an open file. |
| Owner | The holder of the right and responsibility to manage a resource, including transferring or releasing it. |
| Alias | Another reference or view of the same resource or storage. |
| Lifetime | The interval in which a resource or a particular access is valid. |
| Reachability | Whether a managed object can still be reached through live references. |

A garbage collector (GC) generally decides which managed objects may be reclaimed from their reachability. It does not generally track API-specific rights to use or release resources.

## How it works

Think of a rental agreement, not just a memory address. An owner has responsibility for a resource. Other code may have permission to access it temporarily. When the agreement ends, that permission ends too.

```text
Acquire → valid resource access → release
                                   │
                                   └─ further access is invalid
```

The same bytes can remain allocated after release. A checked ownership model aims to reject uses whose permission has ended, as well as incompatible releases. Later lessons explain transfer, obligations and temporary access separately.

## How familiar languages handle it

### C#: reachability is not ownership

This fragment deliberately violates the pool contract:

```csharp
using System.Buffers;

var pool = ArrayPool<byte>.Shared;
var rented = pool.Rent(1024);
var alias = rented;
pool.Return(rented);
Console.WriteLine(alias[0]); // Compiles; invalid use of the lease.
```

The reference keeps the array reachable. The pool is nevertheless entitled to reuse its storage after Return. C# does not generally revoke every alias when a lease ends.

### Go: a resource can be closed while references remain

```go
f, err := os.Open("data.txt")
if err != nil {
    return err
}
alias := f
_ = f.Close()
_, err = alias.Read(make([]byte, 1)) // Compiles; read of a closed file.
return err
```

This is a fragment inside a function returning error; the second operation is expected to fail. The GC and the file API solve different problems. Go's ordinary pointer assignment does not express exclusive resource authority.

### Rust: the type system can revoke access

```rust
fn main() {
    let data = vec![7, 8, 9];
    drop(data);
    println!("{}", data.len()); // Does not compile.
}
```

The call to drop takes ownership of the vector; the compiler rejects its later use. This shows a specific checked rule for an owned value, not a promise that all application protocols complete correctly.

## What this could look like in Kolt

**Illustrative pseudocode; not implemented Kolt syntax.** Suppose a rental API returns a value whose validity is tied to the lease:

```text
val buffer = rentBuffer(1024)
buffer[0] = 42
release(buffer)      // Ends ownership and the lease.
print(buffer[0])     // Desired compile-time error.
```

The desired guarantee is that a checked program cannot access the buffer after returning it to the pool. It does not require native allocation or elimination of the GC. How ownership transfers and references are represented is a separate design choice.

## Check your understanding

If you assign null to rented after Return in the C# example, is the violation eliminated?

<details><summary>Answer</summary>

No. The alias still refers to the array. Clearing one variable does not prove that other references are no longer used. Ownership is about the validity of access, not simply whether an object still exists.

</details>

Further reading: [.NET buffer ownership guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines), [ArrayPool.Return](https://learn.microsoft.com/en-us/dotnet/api/system.buffers.arraypool-1.return), [Go File.Close](https://pkg.go.dev/os#File.Close), [Rust ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html).

---

[← Course](README.md) · [Owners, copies and moves →](02-move-and-copy.md)
