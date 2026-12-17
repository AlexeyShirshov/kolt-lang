# 4. Borrowing, aliasing and lifetimes

[Course](index.md) · Lesson 4 of 7 · [Русский](../../ru/guide/ownership/04-borrowing.md)

## Why do we need borrowing?

A checksum function needs to read a buffer, not take responsibility for returning it. Moving ownership into every helper would be inconvenient; cloning a buffer for every read would waste memory. We need temporary access without transferring ownership.

## Terms

**Ownership** determines who is responsible for a resource and who may transfer it or end its use.

At the call site, `give` transfers ownership and `lend` grants temporary access. An `owned T` parameter receives ownership. A `given T` result transfers ownership to the caller.

| Owner passes | Function parameter | What the function receives | What the owner can do |
| --- | --- | --- | --- |
| `give x` | `owned T` | Ownership of the resource | No further use of the transferred value |
| `lend x` | `borrowed T` | Temporary read access | Read and allow other readers |
| `lend mutable x` | `borrowed mutable T` | Exclusive read and write access | Access the same region only after the borrow ends |

In `pass(give x)`, the caller transfers `x` to `pass` and continues after the call. As a standalone statement, `give x` exits the current function and transfers ownership of the result to its caller. Ordinary `return x` retains Kotlin behavior for a result without an ownership contract.

### What does the caller receive?

| Result type | Caller’s rights |
| --- | --- |
| `given T` | Takes ownership and responsibility for the resource. |
| `lent T` | May read temporarily. The source retains ownership. |
| `lent mutable T` | May read and write temporarily with exclusive access. The source retains ownership. |
| `T` | Ordinary Kotlin result without an explicit ownership contract. |

`borrowed` describes temporary access received through a parameter. `lent` describes temporary access returned to the caller. The result cannot outlive its source.

### What `mutable` changes

**Who can access the same region at the same time?** *Shared* allows multiple readers. *Exclusive* gives a single borrower sole access. These conditions exclude each other for the same region at the same time.

**Which operations are allowed?** *Mutable* grants permission to write. This Kolt model requires exclusive access for writing. Otherwise a reader could observe an array halfway through a sort. *Mutable borrow* and *exclusive mutable borrow* therefore name the same mode, `borrowed mutable`. The borrower holds the right to write even while only reading.

**What representation does the method require?** In the notation below, the `managed` prefix requires a CLR object such as an `int[]`. It can qualify either mode. The [Tracked](01-why-ownership.md#tracked) type system still tracks the owner and borrows of that array. Requiring a CLR representation does not imply `escape`.

The table describes **function input parameters**. Both borrowing modes preserve lifetime control. If external code may retain a reference indefinitely, see [Escape](#escape).

| Input parameter | Borrower access | Everyone else, including the owner | CLR object required |
| --- | --- | --- | --- |
| `borrowed` (shared) | Read | Read | No such requirement |
| `borrowed mutable` (exclusive, mutable) | Read and write | No access to the same region | No such requirement |
| `managed borrowed` | Read | Read | Yes |
| `managed borrowed mutable` | Read and write | No access to the same region | Yes |

In all four cases the owner retains ownership and cannot transfer ownership or release the data while the borrow is active.

### Can a mutable array be shared?

Yes. Two functions read the same CLR array `[3, 1, 2]` at the same time. One computes the sum and the other finds the minimum. Each has a `managed borrowed` contract. Sorting must wait until both borrows end. The owner can then pass the same array to `Array.Sort` under a `managed borrowed mutable` contract. On return, the owner sees `[1, 2, 3]`.

The array was mutable throughout. Access permissions changed. This model has no separate `shared mutable borrow` mode. Shared mutation through locks or atomic operations would require its own contract.

### Escape

**`escape` means Kolt loses the ability to prove when it is safe to reclaim storage.** For example, an external method may keep an array reference in a static field indefinitely. After that call the owner cannot release the array at will.

| Operation | Who tracks the lifetime? |
| --- | --- |
| `give` transfers ownership | Kolt tracks the new owner. |
| A function returns `lent` or `lent mutable` | Kolt ties the result to its source and limits access accordingly. |
| `escape(numbers)` hands the array to external code | Kolt loses control of the array’s lifetime. The GC tracks reachability. |

This is why the borrowing table has no `escape borrowed` row. Borrowing preserves lifetime control. The .NET boundary uses the separate `managed escape IntArray` contract to relinquish that control. See the [External.Save example](#externalsave).

**Why does the compiler use `noescape`?** This internal analysis result means no access to the argument survives through a particular call. It is omitted from signatures. A `lent` result can outlive the call while Kolt still tracks the borrow. External calls require verified or explicitly trusted retention information. The `int[]` type alone cannot supply it.

### Lifetimes and access checks

| Term | Meaning |
| --- | --- |
| Lifetime | The interval during which a reference is valid. |
| Borrow checker | Compiler analysis that checks lifetimes and conflicting access. |

## How it works

A simple borrowing discipline allows several readers or one exclusive writer of the same region. It is not enough that the owner exists: every reference must remain valid for its allowed lifetime, and conflicting access must be prevented.

Consider a view into a growable buffer. If the buffer reallocates, the view may point to old storage. If the owner is released while the view is still needed, the view becomes invalid.

Time runs from left to right. The top row shows the owner’s access to the data.

### How ownership changes across a call to `pass`

```text
Before call      a ── give a ──┐
Inside pass                   numbers ── give numbers ──┐
After return                                            b
```

The same array passes from `a` to `numbers` and then from `numbers` to `b`.

### lend → borrowed

```text
Owner        ├── read ────────────────┬── write ───┤
Reader               ├── read ────────┤
```

Both can read the same data. The owner can modify it after the last borrowed read.

### lend mutable → borrowed mutable

```text
Owner        ├───────┤ access suspended     ├──────┤
Writer               ├── read and write ────┤
```

The owner remains responsible for the buffer. During the exclusive borrow, all access to this region goes through that borrow.

A compiler can determine when a borrow is no longer needed, possibly before the lexical block ends. Returning a view of a caller-owned input may be valid under a lifetime contract; returning a view of memory released on return is not. Lifetime constraints do not themselves extend the life of storage.

### Lifetime of a `lent` result

```text
Owner        ├─────────────────────────────────────┤
Call to view     ├──────────┤
Lent result                 ├──── read ──────┤
```

The call ends before the last use of the borrowed result. The owner remains known throughout.

### Managed NoEscape

```text
Owner        ├────┤ pause ├── reads 1 ───┤
Array.Sort        ├───────┤
int[]        ├── 3, 1, 2 ─┴── 1, 2, 3 ───┤
```

The owner still uses the array after `Sort` returns. The right edge marks the last use in this example. [#34](https://github.com/AlexeyShirshov/kolt-lang/issues/34) tests whether storage can be reclaimed at that point.

### Managed Escape

```text
Local use    ├───────────────┤
External.Save     ├───────┤
.NET field            ├── retains reference ─────→
int[]        ├─────────── reachable ─────────────→
```

A static field keeps the array alive after `Save` returns and local use ends. The array becomes eligible for collection once no strong path from a GC root remains. Collection time is unspecified.

[How these contracts affect array storage](06-performance.md)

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

## Ordinary Kotlin and explicit ownership in Kolt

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

Both variables refer to the same array. An ordinary `return numbers` leaves `a` usable.

### Kolt with explicit ownership transfer

```kotlin
fun pass(numbers: owned IntArray): given IntArray {
    give numbers
}

fun example() {
    val a: owned IntArray = intArrayOf(3, 1, 2)
    val b: owned IntArray = pass(give a)
    // a[0]  Invalid. Ownership was transferred to pass.
    b[0] = 9
    release(give b)
}
```

`given IntArray` describes the result. The statement `give numbers` exits the function and transfers the array to the caller. Now `b` owns the array.

**Why is there no `escape` here?** `escape` means losing the ability to prove when storage can be safely reclaimed. Returning to a known new owner preserves that guarantee. In general allocation analysis, *escape* can also refer to crossing a function boundary.

For an `owned` parameter, the caller writes `pass(give a)`. For a `given` result, the function ends with `give numbers`.

## How it works in Kolt

### Borrowing within Kolt

Declarations specify what each function receives. The calls show which permission the owner grants.

```kotlin
fun fill(data: borrowed mutable Buffer): Unit { ... }
fun checksum(data: borrowed Buffer): Int { ... }
fun release(data: owned Buffer): Unit { ... }

val buffer: owned Buffer = rentBuffer(1024)
fill(lend mutable buffer)
val total: Int = checksum(lend buffer)
release(give buffer)
```

Neither `fill` nor `checksum` retains access to the buffer after returning. The ordinary integer returned by `checksum` retains no buffer reference. Releasing the buffer while a borrow is still needed is invalid.

```kotlin
val buffer: owned Buffer = rentBuffer(1024)
val view: borrowed Buffer = lend buffer
release(give buffer) // Invalid. The next line uses view.
print(view[0])
```

### Returning temporary access

```kotlin
fun view(data: borrowed IntArray): lent IntArray {
    return lend data
}

fun edit(data: borrowed mutable IntArray): lent mutable IntArray {
    return lend mutable data
}

val numbers: owned IntArray = intArrayOf(3, 1, 2)
val reader: borrowed IntArray = view(lend numbers)
val first = reader[0]
val writer: borrowed mutable IntArray = edit(lend mutable numbers)
writer[0] = 9
release(give numbers)
```

After the last read through `reader`, the owner can grant exclusive access to `writer`. After the last write, the owner releases the array. Both functions tie the result to `data`. The `lent` result preserves access after return, and Kolt tracks it until its last use. Returning a view of a local array destroyed on exit would be invalid.

### One array, two .NET contracts

```kotlin
external fun Stats.Sum(data: managed borrowed IntArray): Int
external fun System.Array.Sort(data: managed borrowed mutable IntArray): Unit

val numbers: managed owned IntArray = intArrayOf(3, 1, 2)
val sum: Int = Stats.Sum(lend numbers)        // 6
System.Array.Sort(lend mutable numbers)      // [1, 2, 3]
val first: Int = numbers[0]                  // 1
release(give numbers)
```

Both methods require a CLR array and use it only during the call. The owner uses `lend` for reading and `lend mutable` for sorting. Both calls preserve ownership. Only `release(give numbers)` transfers it.

[Issue #34](https://github.com/AlexeyShirshov/kolt-lang/issues/34) uses a trusted contract for `Array.Sort<int>(int[])`. The .NET signature alone carries no ownership information.

### Sorting native memory with Span

The selected overload determines whether Kolt needs a CLR array. `Array.Sort<int>(int[])` requires one. [`MemoryExtensions.Sort<int>(Span<int>)`](https://learn.microsoft.com/dotnet/api/system.memoryextensions.sort) can sort a contiguous region of native memory in place.

```kotlin
fun process(numbers: borrowed mutable IntArray) {
    System.MemoryExtensions.Sort<Int>(lend mutable numbers)
}

val numbers: owned IntArray = intArrayOf(3, 1, 2)
process(lend mutable numbers)
println(numbers[0]) // 1
release(give numbers)
```

For a verified or trusted synchronous call that retains no access, Kolt maps `Span<int>` to `borrowed mutable IntArray` and `ReadOnlySpan<int>` to `borrowed IntArray`. Neither requires `managed`. The owner keeps the storage alive throughout the call. The span type alone cannot establish a retention contract for arbitrary external code.

The IL path can construct the span directly. In the proposed native path, `process` calls a managed adapter via reverse P/Invoke with a pointer and an element count. The adapter constructs the span and calls .NET on the same thread. GC pauses can apply during managed execution. Native storage needs no pinning or element copy. If the pointer came from a movable CLR array, keep the array pinned throughout native use, including the callback.

## External.Save

Now an external method stores the array in a static field. This example marks the exit from deterministic ownership explicitly.

```kotlin
external fun External.Save(data: managed escape IntArray): Unit

val numbers: managed owned IntArray = intArrayOf(3, 1, 2)
External.Save(escape(numbers))
// release(give numbers)  Invalid. Lifetime control has been lost.
```

`escape(numbers)` consumes the local ownership right. Unlike `give`, it leaves no new owner that the compiler can track. The array must already be in ordinary GC-managed storage at the handoff. The GC then tracks reachability. Retention alone does not establish a memory leak.

Safe code cannot silently turn a borrow into an `escape`. A method with unknown retention behavior cannot receive a scoped borrow. A resource that requires explicit close also needs a contract naming who will close it. GC alone cannot provide that guarantee.

## Check your understanding

How do `return numbers`, `give numbers` and `External.Save(escape(numbers))` differ?

<details><summary>Answer</summary>

Ordinary Kotlin preserves access through the original reference. A move establishes a new tracked owner. Escape gives up the guarantee of deterministic reclamation.

</details>

Does ReadOnlySpan ensure the underlying array never changes? Can an arbitrary external function safely receive a temporary borrow if it may retain the reference?

<details><summary>Answer</summary>

No. ReadOnlySpan restricts mutation through that view, not all aliases. A retained reference needs a sufficient lifetime contract, a valid ownership transfer, or independent storage. The compiler cannot assume that unknown external code respects the contract.

</details>

Further reading: [C# reference safety](https://learn.microsoft.com/en-us/dotnet/csharp/write-safe-efficient-code), [.NET memory ownership guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines), [Go slices](https://go.dev/blog/slices-intro).

---

[← Linear types: what exactly is counted?](03-linear-and-affine.md) · [How the compiler proves the rules →](05-checking-paths.md)
