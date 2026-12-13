# 6. What ownership can improve — and what it cannot

[Course](index.md) · Lesson 6 of 7 · [Русский](../../ru/guide/ownership/06-performance.md)

Ownership is a rule about authority and lifetime. Allocation strategy is a separate decision. Do not confuse "owned" with "stack allocated" or "linear" with "GC-free".

## Where the gains can come from

Consider processing 1,000 messages. Suppose each message contains a buffer and ten processing stages need to read it. If every stage duplicates the buffer, copying and allocations grow with the number of stages. Borrowed read-only views can avoid those copies. Ownership transfer can pass a buffer to a new stage without allocating another buffer. An exclusive mutable borrow can allow safe reuse of storage rather than making a defensive copy.

There is also a reclamation opportunity: if a compiler can prove all uses of a native buffer are complete, it can arrange deterministic release. For groups of values with a common lifetime (for example a compiler's temporary AST), an arena may allocate many objects from larger blocks and release those blocks together after the last valid use.

```text
allocate arena
  parse → bind → analyze → emit
  all temporary arena references end
release arena
```

The lifetime proof is essential. An arena by itself cannot prevent a reference escaping into a cache that outlives it. Native allocations, freeing, synchronization, copying, alignment and locality all still cost time.

## What is not promised

| Statement | Why it does not follow |
|---|---|
| Owned means stack allocated | An owned buffer can live on the heap. |
| Move always costs nothing | Descriptors or large values may be copied; operations can still allocate. |
| Borrowing is a faster algorithm | It removes some copies; it does not fix poor algorithms or cache locality. |
| Zero managed allocations here means no GC pauses | Other code and runtime activity may trigger collections. |
| No tracing GC means no leaks | Resource cycles, explicit leaks and incomplete protocols are separate problems. |
| Ownership makes all concurrency bugs impossible | Checked borrowing and thread-safety rules prevent specific classes; deadlocks and logical races remain. |

A language targeting .NET can retain ordinary GC-managed objects and separately use checked native storage or value representations. The CLR cannot simply free arbitrary managed objects because a source variable was moved. The representation and runtime boundary must support the semantics. NativeAOT also does not automatically remove GC.

## Measure, don't assume

Compare equivalent algorithms, inputs and outputs on the same machine. Measure execution time, managed allocation bytes, native allocations, GC counts/time where available, and memory footprint. Compiler allocations and application allocations are different measurements. Keep JIT/AOT and warmup conditions comparable. A zero-allocation claim must say which path and memory category it covers.

Kolt's [baseline benchmark report](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/benchmarks-baseline.md) is an inherited compiler baseline, not evidence of ownership benefits. [#46](https://github.com/AlexeyShirshov/kolt-lang/issues/46) requires C# parity before production ownership. Later measurements must show what the new features actually improve.

## Try it

A Kolt function does not allocate on the managed heap but calls a native allocator ten times. Is it allocation-free? Can it guarantee no GC pause?

<details><summary>Answer</summary>

No. It may be free of managed allocations within a stated scope, not free of all allocations. GC may be triggered elsewhere in the process. Both claims require precise contracts and evidence.

</details>

---

[← How the compiler proves the rules](05-checking-paths.md) · [Designing a resource-aware API →](07-api-design.md)
