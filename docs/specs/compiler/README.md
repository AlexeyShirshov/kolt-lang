# Compiler contracts

[Specifications](../README.md)

## Architecture and compilation

- [Current pipeline and invariants](architecture.md) — inherited and shared compiler boundaries.
- [Frontend foundation](../../kolt/frontend-foundation.md) — target migration contract; [ADR 0002](../../kolt/adr/0002-dotnet-frontend.md) selects the new frontend architecture; #65 evaluates its implementation language.
- [Build modes and stdlib artifacts](build/compilation.md).
- [Exact target reference universe](build/target-references.md).

## Intermediate representation and lowering

- [BIR/CIR specification](ir/bir-cir-spec.md) and [machine-readable schema](ir/bir-cir.schema.json).
- [Source metadata schema](ir/kotlin-typealias.schema.json), used by the current IR and metadata tooling.
- [Lowering phase contracts](lowering/phase-contracts.md) and [lowering state ownership](lowering/state-ownership.md). The latter describes the compiler's own state, not Kolt's user-language ownership.

## CLR representation and interop

- [Primitive, string and function values](representation/values.md) and [collections](representation/collections.md).
- [Properties](interop/properties.md) and [events](interop/events.md).
- [Source metadata carriers](metadata/source-carriers.md) and [projected generic constraints](metadata/generic-constraints.md).

These describe current implementation rules. The representation choices and source-specific metadata must be evaluated against the allocation/performance gate #46 and the new frontend design; they are not promises of Kotlin compatibility.

## Verification

- [NUnit test infrastructure](testing.md).
- [Baseline performance](../../kolt/benchmarks-baseline.md), [architecture audit](../../kolt/architecture-audit.md), [build and CI](../../kolt/baseline-build.md).
