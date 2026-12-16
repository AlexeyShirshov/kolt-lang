# 6. What ownership can improve — and what it cannot

[Course](index.md) · Lesson 6 of 7 · [Русский](../../ru/guide/ownership/06-performance.md)

## Why should ownership affect performance?

Many managed programs allocate temporary objects or defensively copy data because the ownership and lifetime of the original storage are uncertain. If these facts become statically known, a compiler and library may have more opportunities to reuse storage safely. Ownership is not a memory placement rule or an automatic speedup.

## Terms

| Term | Meaning |
|---|---|
| Managed allocation | Allocation managed by the runtime and its collector. |
| Native allocation | Storage acquired outside the ordinary managed heap. |
| Deterministic release | Releasing a resource at a defined program event, under specified execution rules. |
| Arena | Storage allocated in larger blocks and reclaimed together when its lifetime ends. |
| Allocation effect | A proposed contract describing which allocation operations a function may perform, including through calls. |

## How it works

Suppose 1,000 messages of 4 KiB each go through ten read-only stages. If each stage makes a full copy, the stages copy 40,960,000 bytes (about 39 MiB), excluding object overhead. If all can read a valid borrowed view, those particular copies are unnecessary. This is an illustrative calculation, not a benchmark.

Move can transfer a descriptor rather than duplicate its storage. Exclusive access can allow in-place modification. A known common lifetime can make arena reclamation feasible:

```text
Acquire arena → parse → bind → analyze → emit → release arena
```

All references into the arena must end before release. The arena itself does not enforce that.

## How familiar languages handle it

### C#: views and explicit allocation

```csharp
byte[] data = new byte[4096];
byte[] independent = data.AsSpan(0, 1024).ToArray(); // Copies.
ReadOnlySpan<byte> view = data.AsSpan(0, 1024);      // View.
```

A view avoids allocating a new array for the slice. ArrayPool can also reuse storage. However, its lifetime is governed by an API contract; the compiler does not generally prove that a view stops being used before Return.

### Go: slicing versus cloning

```go
data := make([]byte, 4096)
independent := slices.Clone(data[:1024]) // Separate backing bytes.
view := data[:1024]                    // View of existing bytes.
```

Go can avoid copying elements by sharing a slice. Its escape analysis can sometimes avoid heap allocations. But it does not generally verify an exclusive ownership transfer or the validity of a pooled-resource lease.

Both languages can already implement efficient designs. The additional benefit sought here is a compiler-enforced contract, not the invention of zero-copy processing.

## How it works in Kolt

*Kolt design model.*

An example of using an arena with a checked lifetime in a compiler pipeline:

```kotlin
withArena { arena ->
    val ast = parse(source, arena)
    val bound = bind(borrow(ast), arena)
    emit(borrow(bound))
} // Arena storage can be reclaimed here.
```

In this example, `parse` and `bind` allocate temporary data in the arena. The compiler checks that references to these data do not survive the arena's release. The output from `emit` does not depend on released storage: it resides separately or is transferred under a valid ownership contract. Allocation-effect contracts are intended to cover managed and native allocations; their precise rules remain under development.

Ownership does not imply stack placement, free moves, zero allocations or a GC-free process. On .NET, arbitrary managed objects cannot be manually freed because a source binding moved. Native allocation, cleanup, synchronization, cache locality and bounds checks still have costs. NativeAOT also does not automatically remove GC.

Compare equivalent work with controlled execution time, managed/native allocation counts and bytes, GC measurements and memory footprint. Kolt's [baseline](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/benchmarks-baseline.md) measures the inherited compiler, not benefits of future ownership. [#46](https://github.com/AlexeyShirshov/kolt-lang/issues/46) requires C# parity before production ownership work.

## Where should the array live?

In [lesson 4](04-borrowing.md) the owner reads the array after `Array.Sort` returns. To choose storage, first ask whether the method requires a CLR object. Then check whether Kolt retains lifetime control. Consider every use over the array's lifetime.

| Experimental policy | Example | Who reclaims storage? |
| --- | --- | --- |
| Unmanaged | Sorting can use a `Span<int>` over a native buffer. | Kolt releases the buffer when ownership ends. |
| Managed NoEscape | `Array.Sort` requires an `int[]`. Every call has a verified or explicitly trusted contract that prevents retention. | The experiment tests whether a modified GC can return storage to the allocator on a signal from Kolt. |
| Managed Escape | An external method retains the `int[]` after an explicit `escape`. | The array starts on the ordinary managed heap. The GC tracks reachability, including through the retained reference. |

If the same array later goes to `External.Save(escape(numbers))`, the sort still satisfies its `noescape` contract. We choose Managed Escape for the array as a whole. This preserves its identity without copying between calls.

[Compare the Managed NoEscape and Managed Escape timelines](02-move-and-copy.md)

**What [experiment #34](https://github.com/AlexeyShirshov/kolt-lang/issues/34) tests.** In 0.2.0 this is a research question. The plan is to load a standalone build of Microsoft's GC modified for Managed NoEscape into stock CoreCLR. The JIT and standard library stay unchanged. Other managed objects continue to use the ordinary collection algorithm.

After the owner's last use, we must establish that no live references to the array or its elements remain, including those tracked by the runtime. Only then can the allocator reclaim the storage. The experiment checks whether that storage is available for a new allocation before the next collection. Returning a live array to a pool and returning pages to the operating system are separate measurements.

## Check your understanding

A function performs no managed allocations but calls a native allocator ten times. Is it allocation-free? Does it guarantee no GC pause?

<details><summary>Answer</summary>

No. It may satisfy a no-managed-allocation contract within a defined scope, but native allocations still occur. Other code can trigger GC in the process. Verify the actual claim and measure its cost.

</details>

Further reading: [.NET Span and Memory](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/), [Go slices.Clone](https://pkg.go.dev/slices#Clone), [Go GC guide](https://go.dev/doc/gc-guide).

---

[← How the compiler proves the rules](05-checking-paths.md) · [Designing a resource-aware API →](07-api-design.md)
