# 4. Borrowing, aliasing and lifetimes

[Course](index.md) · Lesson 4 of 7 · [Русский](../../ru/guide/ownership/04-borrowing.md)

## Why do we need borrowing?

A checksum function needs to read a buffer, not take responsibility for returning it. Moving ownership into every helper would be inconvenient; cloning a buffer for every read would waste memory. We need temporary access without transferring ownership.

## Ordinary Kotlin and explicit ownership in Kolt

**Ownership** determines who is responsible for a resource and who may transfer it or end its use. Compare two functions that return the array they receive.

### Ordinary Kotlin without an ownership contract

```kotlin
fun pass(numbers: IntArray): IntArray {
    return numbers
}

fun example() {
    val a = intArrayOf(3, 1, 2)
    val b = pass(a)
    b[0] = 9
    println(a[0]) // 9
}
```

Both variables refer to the same array. An ordinary `return numbers` leaves `a` usable. We call this code without an ownership contract. The term `managed` describes a separate requirement for a CLR representation. Support for individual Kotlin constructs depends on the compiler version.

### Kolt with explicit ownership transfer

The following Kolt pseudocode illustrates proposed rules. The 0.2.0 compiler may not accept this notation.

```kotlin
fun pass(numbers: owned IntArray): owned IntArray {
    return move(numbers)
}

fun example() {
    val a: owned IntArray = intArrayOf(3, 1, 2)
    val b: owned IntArray = pass(move(a))
    // a[0]  Invalid. Ownership was transferred to pass.
    b[0] = 9
    release(move(b))
}
```

The owner changes twice. First `move(a)` transfers the array to the parameter `numbers`. Then `return move(numbers)` transfers it to the recipient `b`. The compiler can track responsibility at each step. Finally `release` consumes the owner and ends the resource lifetime.

**Why is there no `escape` here?** In this lesson, `escape` means losing the ability to prove when storage can be safely reclaimed. Returning to a known new owner preserves that guarantee. In general allocation analysis, *escape* can also refer to crossing a function boundary.

Ordinary Kotlin has no implicit ownership transfer here. Once a parameter or result is declared `owned`, omitting a required `move` is an error in this model. This prevents accidental loss of checking.

## Terms

**Who owns the data?** The owner keeps ownership throughout a borrow. *Borrowed* means temporarily available to someone else. The word alone says nothing about writing. Kolt examples use two access modes.

**Who can access the same region at the same time?** *Shared* allows multiple readers. *Exclusive* gives a single borrower sole access. These conditions exclude each other for the same region at the same time.

**Which operations are allowed?** *Mutable* grants permission to write. This Kolt model requires exclusive access for writing. Otherwise a reader could observe an array halfway through a sort. *Mutable borrow* and *exclusive mutable borrow* therefore name the same mode, `borrowMut`. The borrower holds the right to write even while only reading.

**What representation does the method require?** In the notation below, the `managed` prefix requires a CLR object such as an `int[]`. It can qualify either mode. These are proposed contract descriptions, not syntax implemented in 0.2.0.

**May the method retain a reference?** The table shows call-scoped borrows. `noescape` applies to both `borrow` and `borrowMut`, with or without `managed`. It prevents access through the call from surviving its return. Write permission is a separate question.

| Contract | Borrower access | Everyone else, including the owner | CLR object required |
| --- | --- | --- | --- |
| `noescape borrow` (shared) | Read | Read | No such requirement |
| `noescape borrowMut` (exclusive, mutable) | Read and write | No access to the same region | No such requirement |
| `managed noescape borrow` | Read | Read | Yes |
| `managed noescape borrowMut` | Read and write | No access to the same region | Yes |

In all four cases the owner retains ownership and cannot transfer ownership or release the data while the borrow is active.

### Can a mutable array be shared?

Yes. Two functions read the same CLR array `[3, 1, 2]` at the same time. One computes the sum and the other finds the minimum. Each has a `managed noescape borrow` contract. Sorting must wait until both borrows end. The owner can then pass the same array to `Array.Sort` under a `managed noescape borrowMut` contract. On return, the owner sees `[1, 2, 3]`.

The array was mutable throughout. Access permissions changed. This model has no separate `shared mutable borrow` mode. Shared mutation through locks or atomic operations would require its own contract.

### Can a reference outlive the call?

| Term | Meaning |
| --- | --- |
| Lifetime | The interval during which a reference is valid. |
| `noescape` | No reference to the argument remains accessible through the call after return. |
| `escape` | Kolt loses the ability to prove when memory can safely be reclaimed, for example when external code retains a reference indefinitely. |
| Borrow checker | Compiler analysis that checks lifetimes and conflicting access. |

Even a method that only reads an array could retain a reference. Both scoped borrow modes at the .NET boundary therefore require a verified or explicitly trusted `noescape` contract. The word `managed` alone gives no such guarantee.

## How it works

A simple borrowing discipline allows several readers or one exclusive writer of the same region. It is not enough that the owner exists: every reference must remain valid for its allowed lifetime, and conflicting access must be prevented. The exact handling of disjoint fields and regions is a language-design question.

Consider a view into a growable buffer. If the buffer reallocates, the view may point to old storage. If the owner is released while the view is still needed, the view becomes invalid.

Time runs from left to right. The top row shows the owner’s access to the data.

### borrow

```text
Owner        ├── read ────────────────┬── write ───┤
Reader               ├── read ────────┤
```

Both can read the same data. The owner can modify it after the last borrowed read.

### borrowMut

```text
Owner        ├───────┤ access suspended     ├──────┤
Writer               ├── read and write ────┤
```

The owner remains responsible for the buffer. During the exclusive borrow, all access to this region goes through that borrow.

A compiler can determine when a borrow is no longer needed, possibly before the lexical block ends. Returning a view of a caller-owned input may be valid under a lifetime contract; returning a view of memory released on return is not. Lifetime constraints do not themselves extend the life of storage.

## How familiar languages handle it

### C#: Span and reference safety

```csharp
static int Sum(ReadOnlySpan<byte> bytes)
{
    int total = 0;
    foreach (byte b in bytes)
        total += b;
    return total;
}

byte[] data = { 10, 20, 30 };
Console.WriteLine(Sum(data)); // 60
```

The call passes a view, not a copy of the array. C# also checks some reference lifetimes. For instance, this intentionally invalid method cannot return a span into its own stack allocation:

```csharp
static Span<int> Invalid()
{
    Span<int> local = stackalloc int[4];
    return local; // Compile-time error.
}
```

C# uses `ref struct` and `scoped` to restrict how far a reference may travel. But a read-only view does not make the backing storage immutable:

```csharp
byte[] data = { 10, 20 };
ReadOnlySpan<byte> view = data;
data[0] = 99;
Console.WriteLine(view[0]); // 99
```

**What is missing:** general exclusive-borrow checking across aliases and proof that a view of a pooled array is not used after the lease ends.

### Go: slices

```go
func sum(data []byte) int {
    total := 0
    for _, b := range data {
        total += int(b)
    }
    return total
}
```

A slice passes a view of its backing array without copying the elements. It may also be modified or retained by the receiving function.

```go
data := []byte{10, 20}
view := data[:1]
data[0] = 99
fmt.Println(view[0]) // 99
```

**What is missing:** ordinary slices do not express a checked read-only, exclusive or nonescaping borrow. The GC can keep the backing array reachable, but API contracts still determine valid use.

## How it works in Kolt

### Borrowing within Kolt

Declarations specify what each function receives. The calls show which permission the owner grants.

```kotlin
fun fill(data: noescape borrowMut Buffer): Unit { ... }
fun checksum(data: noescape borrow Buffer): Int { ... }
fun release(data: owned Buffer): Unit { ... }

val buffer: owned Buffer = rentBuffer(1024)
fill(borrowMut(buffer))
val total: Int = checksum(borrow(buffer))
release(move(buffer))
```

Here `noescape` limits access to the call. The ordinary integer returned by `checksum` retains no buffer reference. Releasing the buffer while a borrow is still needed is invalid.

```kotlin
val buffer: owned Buffer = rentBuffer(1024)
val view: borrow Buffer = borrow(buffer)
release(move(buffer)) // Invalid. The next line uses view.
print(view[0])
```

## What happens when we call System.Array.Sort?

[Experiment #34](https://github.com/AlexeyShirshov/kolt-lang/issues/34) considers the `Array.Sort<int>(int[])` overload. The first line models a contract Kolt must verify or explicitly trust. These ownership annotations do not appear in the .NET signature.

```kotlin
external fun System.Array.Sort(data: managed noescape borrowMut IntArray): Unit

val numbers: managed owned IntArray = intArrayOf(3, 1, 2)
System.Array.Sort(borrowMut(numbers))
val first: Int = numbers[0]  // 1
release(move(numbers))
```

The method requires a CLR array (`managed`) and may modify its elements (`borrowMut`) for the duration of the call (`noescape`). The owner reads the first element after sorting and only then ends ownership. In these examples `release` marks the end of ownership. Immediate reclamation of CLR array storage is still under investigation.

### Managed NoEscape

```text
Owner        ├────┤ pause ├── reads 1 ───┤
Array.Sort        ├───────┤
int[]        ├── 3, 1, 2 ─┴── 1, 2, 3 ───┤
```

The owner still uses the array after `Sort` returns. The right edge marks the last use in this example. [#34](https://github.com/AlexeyShirshov/kolt-lang/issues/34) tests whether storage can be reclaimed at that point.

## When Kolt loses control of the lifetime

Now an external method stores the array in a static field. This example marks the exit from deterministic ownership explicitly.

```kotlin
external fun External.Save(data: managed escape IntArray): Unit

val numbers: managed owned IntArray = intArrayOf(3, 1, 2)
External.Save(escape(numbers))
// release(move(numbers))  Invalid. Lifetime control has been lost.
```

The syntax `escape(numbers)` is provisional. In this example it consumes the local ownership right. Unlike `move`, it leaves no new owner that the compiler can track. The array must already be in ordinary GC-managed storage at the handoff. The GC then tracks reachability. Retention alone does not establish a memory leak.

Safe code cannot silently turn a borrow into an `escape`. A method with unknown retention behavior cannot receive a scoped borrow. A resource that requires explicit close also needs a contract naming who will close it. GC alone cannot provide that guarantee.

### Managed Escape

```text
Local use    ├───────────────┤
External.Save     ├───────┤
.NET field            ├── retains reference ─────→
int[]        ├─────────── reachable ─────────────→
```

A static field keeps the array alive after `Save` returns and local use ends. The array becomes eligible for collection once no strong path from a GC root remains. Collection time is unspecified.

[How these contracts affect array storage](06-performance.md)

## Check your understanding

How do `return numbers`, `return move(numbers)` and `External.Save(escape(numbers))` differ?

<details><summary>Answer</summary>

Ordinary Kotlin preserves access through the original reference. A move establishes a new tracked owner. Escape gives up the guarantee of deterministic reclamation.

</details>

Does ReadOnlySpan ensure the underlying array never changes? Can an arbitrary external function safely receive a temporary borrow if it may retain the reference?

<details><summary>Answer</summary>

No. The span restricts mutation through that view, not all aliases. A retained reference needs a sufficient lifetime contract, a valid ownership transfer, or independent storage. The compiler cannot assume that unknown external code respects the contract.

</details>

Further reading: [C# reference safety](https://learn.microsoft.com/en-us/dotnet/csharp/write-safe-efficient-code), [.NET memory ownership guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines), [Go slices](https://go.dev/blog/slices-intro).

---

[← Linear types: what exactly is counted?](03-linear-and-affine.md) · [How the compiler proves the rules →](05-checking-paths.md)
