# ADR 0005. Memory placement and reclamation in Kolt

**Status** — Accepted for the placement model and terminology. Early reclamation of CLR objects is experimental. Adoption of a modified collector requires a separate decision.

**Related work** — [Experiment #34](https://github.com/AlexeyShirshov/kolt-lang/issues/34), [CLR interoperability](../../language/standard/interop.md), [ownership transfer](../../language/standard/ownership.md), [suspension and loans](0004-async-interop.md).

## Context

A sort can operate on a native buffer through a span, require a real CLR array, or precede a call that retains the array. These uses impose different constraints on the same allocation. The compiler must preserve identity, contents and valid access throughout the value's lifetime.

## Decision

Use three logical memory domains. In the experiment one Microsoft standalone collector manages both CLR domains. Native storage has its own allocator. This model does not require three physical heaps.

| Domain | Placement | When storage can be reused |
|---|---|---|
| **Unmanaged** | Kolt-owned native storage, such as a contiguous buffer passed through a scoped span | Kolt releases the storage deterministically after ownership ends and all accesses finish. |
| **Managed NoEscape** | Real CLR objects in a dedicated region of the experimental collector. Start with `int[]`. | Kolt signals the end of ownership. Only a collector that can establish safe reclamation may reuse storage early. |
| **Managed Escape** | Ordinary CLR heap under the same collector's normal tracing policy | The collector determines when the object is unreachable and reclaims it. Local last use alone is insufficient. |

### Language boundary

`tracked` describes compiler tracking of ownership, loans and obligations. It does not name a heap. A tracked value can require native or managed storage. A transfer with `give` preserves tracking under a new owner.

No heap selector is added to the grammar. [D008](../../language/decisions/index.md) and [§ 8](../../language/standard/interop.md) define the source contracts. Explicit or inferred `managed` constrains representation. A loan constrains access. The analysis fact `noescape` applies to an individual call. A parameter marked `managed escaped T` accepts `escape x`, which ends local ownership even if the callee does not retain the reference.

### Placement before allocation

1. Resolve the overload and validate access rights for each use. A type such as `int[]` alone cannot establish a temporary loan. Reject an unverified borrow in safe code. Choosing ordinary managed storage cannot authorize an unsafe call.
2. Combine constraints across reachable paths and ownership transfers for the same allocation. An explicit escape on even one path requires ordinary managed storage from creation. Where retention cannot be excluded for an otherwise permitted CLR use, use the ordinary tracing policy. Preserve normal allocation for library objects.
3. If a CLR object is required and all relevant accesses are bounded by verified or explicitly trusted contracts, the allocation is a candidate for Managed NoEscape. Use ordinary CLR collection when the region is unavailable or safe early reuse cannot be proved. This fallback grants no additional access rights.
4. When no CLR representation is required, eligible native buffers may use Unmanaged. A span alone does not require a CLR array. Never reinterpret a native allocation as a CLR object.

### Example. Sorting one buffer

| Uses of the same buffer | Placement decision |
|---|---|
| Only a verified synchronous `MemoryExtensions.Sort<int>(Span<int>)` | Native storage is eligible. |
| Trusted `Array.Sort<int>(int[])` followed by a read by the owner | Managed NoEscape candidate. Return from the sort ends the loan. The owner still needs the array. |
| The same sort followed by `External.Save(escape numbers)` | Managed Escape from creation, even if the save is conditional. The sort itself still has a temporary loan. |

For the native span control, [lesson 4](../../guide/ownership/04-borrowing.md) describes a reverse P/Invoke adapter. The transition direction does not select the memory domain. A direct [P/Invoke declaration](../../user/using-dotnet-from-kotlin.md) calls native code from managed code.

## Consequences and limits

A borrow ending, a cancellation request or an ownership-end signal alone cannot authorize early reuse. Account for live JIT roots, interior references, pins, handles, outstanding asynchronous operations and concurrent collection. If any could still reach the storage, prohibit early reclamation. Reclaiming storage does not satisfy a resource protocol such as commit or rollback.

## Alternatives considered

- Native storage alone cannot supply the identity of a real CLR array.
- Ordinary tracing for every CLR object is the conservative baseline. It gives no deterministic reuse guarantee.
- Exposing heap names in source would couple programs to experimental runtime choices. Representation and access contracts already express the relevant constraints.
- Pooling live arrays and disabling collection do not establish safe reclamation.

## Validation

[Issue #34](https://github.com/AlexeyShirshov/kolt-lang/issues/34) owns the experiment on unmodified CoreCLR, JIT and BCL. Record collector identity, domain and allocation ID. Verify the owner can read the sorted array after the loan, then demonstrate exactly one reclamation and allocator reuse before the next tracing collection. Report a fallback separately. Test exceptional exits, forced collections and a retained ordinary array that remains readable. Compare with stock GC and the native span control. Distinguish allocator reuse from returning pages to the OS. A safety blocker is a valid result. Stress tests alone cannot establish safety.
