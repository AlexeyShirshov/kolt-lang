# Architecture decision records (ADRs)

ADRs record consequential decisions for Kolt. An accepted decision is a project direction or contract, not evidence that it has already been implemented. Record the issue, context, options, rationale, consequences and validation conditions. Design alternatives remain open until explicitly agreed; preserve superseded decisions with a link to their replacement.

## Decisions

| ADR | Status | Decision |
|---|---|---|
| [0001](0001-dotkt-and-dotnet.md) | Accepted (foundation; frontend amended by 0002) | Build on DotKt and target .NET |
| [0002](0002-dotnet-frontend.md) | Accepted (implementation pending) | Own the C#/.NET frontend; retain the DotKt backend |
| [0003](0003-stdlib-reuse.md) | Accepted (validation pending) | Reuse Kotlin common sources and separate ownership contracts from platform bindings |
| [0004](0004-async-interop.md) | Proposed (experiments pending) | Infer suspension and resume native coroutines from CLR tasks |
| [0005](0005-memory-domains.md) | Accepted (placement model, reclamation experiment pending) | Separate Unmanaged, Managed NoEscape and Managed Escape without heap selectors |

## Open decision areas

- Type and memory model, copy/move semantics, ownership and borrowing defaults (#6–#14).
- Linear/affine resource obligations and cleanup semantics (#15–#17, #21).
- Allocation effects and trusted contracts (#18–#20).
- Native layout, allocator implementation, ABI, managed interop and production runtime selection (#7, #21–#23, #27–#35).

The open areas above are not accepted decisions. Record specific proposals once their prerequisites have been investigated.

## ADR template

    # NNNN: Short decision title

    Status: Proposed | Accepted | Superseded | Rejected
    Related issue:
    Context:
    Decision:
    Alternatives considered:
    Consequences and limitations:
    Validation and success criteria:
    Supersedes / superseded by:
