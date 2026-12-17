# ADR 0003: Reuse Kotlin common sources and separate ownership contracts from platform bindings

Status: Accepted (architectural direction, implementation and validation pending).

Related issue [#100](https://github.com/AlexeyShirshov/kolt-lang/issues/100). This complements [ADR 0001](0001-dotkt-and-dotnet.md) and [ADR 0002](0002-dotnet-frontend.md). Neither is superseded.

## Context and evidence

Kolt needs familiar Kotlin library behavior on .NET and predictable ownership for tracked values. The same algorithm may work over a CLR array or a native buffer. A CLR method that requires an array object imposes stronger requirements than an operation that only reads elements.

The 2026-12-17 audit compared the [Kotlin 2.4.21 source archive](https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-stdlib/2.4.21/kotlin-stdlib-2.4.21-sources.jar) (SHA-256 `1e29c0668b0aa555e7b154e5da2e8094e1b755cfee25737839195bbbdad8a4a2`) with [Kolt ee594fa](https://github.com/AlexeyShirshov/kolt-lang/tree/ee594faf60ff5a3e2ccef272999a06a9a6896727/src/stdlib).

| Source set | Files | Approximate lines excluding blanks and comments |
|---|---:|---:|
| Common, handwritten | 170 | 11,701 |
| Common, generated | 36 | 29,481 |
| JVM, handwritten | 195 | 11,342 |
| JVM, generated | 15 | 3,741 |

All 206 common files have counterparts. Git blob hashes matched for 194 files. The other 12 differed by 37 added and 27 removed lines after stripping comments, blank lines and surrounding whitespace. Differences concern unsigned types and arrays, version reporting, Sequence, collection indices and the coroutine suspension sentinel. The existing CLR layer contains 147 Kotlin files and roughly 13,000 lines. File matches establish provenance. Compilation, binding resolution and runtime behavior require separate evidence.

## Decision

1. Keep JetBrains common sources, including generated overloads, aligned with a pinned upstream version. Preserve notices and attribution. Maintain a small reviewed patch set with reasons and rerun the comparison on upgrades. Prefer generating repetitive changes from a single rule.
2. Keep the existing CLR library and its bindings for ordinary Kotlin calls. Preserve Kotlin observable behavior, including null rendering, exceptions and mutation. Reuse common algorithms wherever their storage requirements allow it.
3. Describe ownership in separately maintained, trusted metadata keyed by exact declaration identity and signature. Distinguish receiver, arguments, callbacks and result. Record borrow mode, transfer, retention, result lifetime and allocation effects independently. Validate contracts across module boundaries. Missing or mismatched evidence cannot authorize a tracked operation that depends on it. Ordinary unmarked Kotlin calls retain their existing semantics.
4. Keep ownership tracking independent of storage. Select an implementation after semantic resolution. Use a shared algorithm, a storage-specific implementation or a verified CLR adapter. Never silently materialize a tracked buffer as a managed array, lose ownership or extend a borrow to satisfy a binding. Require an explicit permitted conversion or diagnose an unsupported call.
5. For compatible contiguous storage, a native caller may pass an address and length to a managed adapter that constructs a scoped `ReadOnlySpan<T>` or `Span<T>` inside managed code. Validate element layout, bounds, lifetime and exclusivity. Keep the owner live. Pin movable managed storage for the entire raw-pointer use when necessary. Reject retention beyond the borrow. A span is not a native calling convention.

The exact metadata encoding, native ABI and allocator remain open. A borrowed input can coexist with an allocated result. Measure boxing, temporary allocations and copies separately.

## Representative cases

| Operation | Current evidence | Tracked contract to validate |
|---|---|---|
| `IntArray.sum()` | Common loop | Shared borrow, scalar result |
| `IntArray.sort()` | CLR library calls Kotlin quicksort | Exclusive mutable borrow, in-place mutation |
| Array copy | CLR binding to `System.Array.Copy` | Check destination exclusivity and overlap semantics. Provide a compatible path for native storage |
| `println(numbers[0])` | [ConsoleClr.kt](../../../src/stdlib/clr/kotlin/io/ConsoleClr.kt) routes through `Any?` | Only the scalar crosses the boundary. Check boxing and preserve `println(null)` output |
| Eager `filter` | Builds a result collection | Define whether elements are borrowed, copied or transferred |
| Lazy `Sequence.filter` | Stores the source and predicate | Tie the result lifetime to retained borrows or reject invalid capture |

## Alternatives and consequences

Rewriting the library would duplicate upstream algorithms and generated overloads. Editing every common declaration would increase upgrade conflicts. Mapping every operation directly to the BCL would couple Kotlin semantics to CLR object representation. Separate contracts reduce source drift but require a version check and tests for stale bindings, overload identity and aliasing.

## Validation and delivery

In 0.3.0, #100 verifies upstream drift and prototypes contracts alongside the #80 inventory and #86 metadata work. Check positive and negative examples, including mismatched overloads, retained borrows and ordinary managed behavior. Classify intrinsic placeholders separately from unresolved implementations. Record unsupported paths explicitly.

Later ownership-aware library work (#24–#26) must test both storage paths, compare observable behavior and measure allocations and copies. Full source compatibility remains in #92. The preliminary 5,300–11,300 changed or new library lines are a planning estimate only, excluding compiler changes, tests, full reflection and coroutines. Re-estimate after the prototype.
