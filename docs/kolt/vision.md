# Kolt: vision and goals

Status: project direction; implementation progresses through the milestones. The target frontend decision is recorded in [ADR 0002](adr/0002-dotnet-frontend.md). Tracked in [#2](https://github.com/AlexeyShirshov/kolt-lang/issues/2).

## Motivation

Existing managed languages make many allocation and lifetime decisions implicit, trading convenience for runtime overhead and less predictable resource lifetimes. Systems languages offer more control, but writing and reviewing that code requires more care. Agent-assisted development makes it practical to shift part of the authoring burden to an agent without asking a human to review opaque or unnecessarily verbose code.

Kolt starts from the premise that the agent writes code, a human reads and reviews it, and the compiler verifies its memory and resource contracts. The agent is not a trusted proof of correctness. The language should make the compiler's obligations precise enough that unsafe or unsupported operations cannot silently enter the safe subset.

The goal is not manual memory management for its own sake. Avoid the allocation first; when memory or a resource must be acquired, make its lifetime and obligations explicit or statically derivable. Compiler-generated deterministic cleanup is a candidate where it is compatible with those guarantees. Whether explicit consumption is required for a particular resource remains a design decision.

## Goals

1. **Reduce allocations.** Prefer representations that can avoid independent heap allocation, boxing, unnecessary copies, and temporary objects. Make unavoidable allocations observable and controllable.
2. **Reduce GC overhead.** Minimize managed allocation rate, collection frequency, GC time, and latency effects. Explore deterministic reclamation of native memory without tracing; investigate a truly GC-free process only after identifying remaining CLR and library dependencies.
3. **Statically verify memory management.** Design an ownership and borrowing model inspired by Rust. Prevent use-after-free, double-free, conflicting exclusive borrows, use-after-move, and invalid lifetime escapes in the verified safe subset. A callee must not silently retain a borrowed reference beyond its permitted lifetime.
4. **Statically verify resource management.** Extend lifetime and obligation checking to files, sockets, database connections, transactions, and other resources. Distinguish memory safety from resource leaks and application-specific protocols. Check cleanup and transfer on all supported control-flow paths, including errors.
5. **Preserve human readability.** Use Kotlin-derived syntax and meaningful abstractions. Prefer concise, locally understandable ownership, allocation and resource boundaries over incidental boilerplate. Diagnostic detail is for the compiler and tools, not necessarily the source syntax.
6. **Target Rust/C++-class performance.** Optimize for real execution cost, not merely absence of a collector. Data layout, cache locality, bounds checks, dispatch, allocation strategies, code generation and compilation mode all matter.
7. **Retain .NET as the execution platform.** Build on DotKt's CIL backend while developing a dedicated C#/.NET frontend; keep the inherited Kotlin frontend during migration. Preserve the option of CoreCLR/JIT and investigate NativeAOT. Permit managed interoperability only through contracts or boundaries that do not undermine the checked subset.
8. **Support agent-driven development.** Provide deterministic diagnostics, source locations, actionable lifetime/effect explanations, compile-fail tests and, where useful, structured output consumable by an agent.

## Non-goals

- Full source or binary compatibility with Kotlin/JVM or C# at the expense of safety or performance.
- Replacing the CLR, rewriting the entire compiler, or disabling the GC at the outset.
- Claiming that any existing .NET assembly obeys ownership or allocation constraints by default.
- Requiring explicit malloc/free for every object regardless of cost or readability.
- Proving arbitrary semantic correctness, termination, or leak freedom solely through a borrow checker.
- Advertising performance parity or a GC-free runtime before measurement and validation.

## Technology foundation

[ADR 0001](adr/0001-dotkt-and-dotnet.md) records the choice of DotKt and .NET. The inherited pipeline is Kotlin frontend/IR → BIR → CIR → CIL, documented in [the inherited architecture](../specs/compiler/architecture.md). [ADR 0002](adr/0002-dotnet-frontend.md) chooses a C#/.NET frontend with direct target-reference metadata and the same backend; see [the frontend foundation](frontend-foundation.md) for the staged migration and its limits. The placement of ownership/effect checks, required IR extensions, layout and ABI choices must follow the architecture audit ([#4](https://github.com/AlexeyShirshov/kolt-lang/issues/4)). Reuse of DotKt is not a promise that its current standard library or CLR representations already satisfy Kolt's planned guarantees.

## Measuring success

| Dimension | Target and verification |
|---|---|
| Memory safety | Compile-fail tests for dangling borrows, invalid aliasing, use-after-move/free, double-free and unchecked escapes; positive tests for valid programs |
| Resource safety | Explicit resource obligations and tests for acquisition, transfer, consumption and cleanup across supported control flow |
| Allocation behavior | Managed allocation counts/bytes, separately measured native allocations, boxing/copy inspection and checked allocation effects |
| GC overhead | Collection counts, GC time, latency distributions and peak memory; distinguish zero managed allocation on a path from zero GC in a process |
| Performance | Equivalent algorithms, inputs and outputs against C#, Rust and C++; throughput, latency, memory and relevant code size; separate JIT and AOT results |
| Readability | Human review of representative source, clarity of ownership and resource transitions, and minimal nonessential annotations |
| Agent usability | Actionable diagnostics with source spans and useful explanations; reproducible tests and machine-readable diagnostics where appropriate |

Establish a baseline before changes to the compiler ([#5](https://github.com/AlexeyShirshov/kolt-lang/issues/5)). Record workload, hardware, OS, SDK/compiler versions, optimization settings, warmup, iterations and measurement limits. [#46](https://github.com/AlexeyShirshov/kolt-lang/issues/46) establishes the mandatory minimum 0.2.0 target: no worse than C# in elapsed time and managed allocation on each original benchmark workload. Achievement requires measured evidence; Rust/C++-class performance remains the longer-term objective.

## Open design questions

- Should ordinary values be copyable, affine, or linear by default, and how should heap allocation be expressed?
- Which ownership transfers and resource obligations must appear explicitly in source? Which can be inferred or lowered to deterministic cleanup?
- How should borrowing and lifetime contracts interact with generics, exceptions, closures, coroutines and concurrency?
- How are managed references, pinning, FFI, callbacks, and shared ownership isolated or verified?
- What precisely counts as an allocation for a checked function, including native allocations, boxing, external calls and cold initialization?
- Which CLR representations, metadata and ABI can support the model without modifying the runtime? What remains feasible with NativeAOT?
- Can a useful GC-free execution profile reclaim memory safely without breaking runtime invariants?

These are deliberate open questions, not already accepted language syntax or implementation choices. See [design principles](design-principles.md), [roadmap](roadmap.md) and [decision records](adr/README.md).
