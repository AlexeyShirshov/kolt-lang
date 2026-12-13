# Technical specifications

[Documentation home](../index.md)

This is the engineering reference for compiler contributors. You do not need these documents to learn ownership or write your first program.

## Pipeline

Begin with the [current architecture](../architecture.md). For the selected migration direction, read [ADR 0002](../kolt/adr/0002-dotnet-frontend.md) and the [frontend foundation contract](../kolt/frontend-foundation.md); the implementation-language experiment is tracked in [#65](https://github.com/AlexeyShirshov/kolt-lang/issues/65).

| Topic | Technical contract |
|---|---|
| Intermediate representation | [BIR/CIR specification](../bir-cir-spec.md), [schema](../bir-cir.schema.json) |
| CLR lowering | [Phase contracts](../bir2cir-phase-contracts.md), [internal graph/state ownership](../bir2cir-state-ownership.md) (compiler implementation, not user-language ownership) |
| Exact target references | [Target-reference universe](../design-target-reference-emission.md) |
| Build modes | [Compiler modes](../design-compiler-modes.md), [stdlib compilation](../design-stdlib-compilation.md) |
| Source semantics | [Inherited semantics](../kolt-semantics.md) |

## Metadata and interop

- [DLL-to-KLIB projection (legacy path)](../design-dll2klib.md)
- [Kotlin metadata carriers](../design-kotlin-metadata-attributes.md), [typealias schema](../kotlin-typealias.schema.json)
- [Generic constraints](../design-projected-generic-constraints.md)
- [Properties](../design-clr-property-model.md), [events](../design-clr-event-model.md), [collections](../design-clr-collection-binding.md)
- [Primitive representations](../design-primitive-dual-representation.md), [CharSequence/string](../design-charsequence-clr-string.md), [function values](../design-function-value-representation.md)
- [Coroutine ABI](../coroutine-abi.md), [Task bridge](../design-coroutine-cold-core-task-bridge.md)
- [Multiplatform SDK](../design-ktproj-mpp.md), [NUnit harness](../design-nunit-test-harness.md)

## Evidence and development

[Architecture audit](../kolt/architecture-audit.md) · [Benchmark baseline](../kolt/benchmarks-baseline.md) · [Kotlin frontend upgrade playbook](../kotlin-frontend-bump-playbook.md) · [Build and contribution workflow](../project/index.md)

These inherited contracts deliberately retain their established paths and meanings. New design records may supersede particular contracts explicitly; do not infer that an old design is current for a new frontend merely because the file remains here. Do not move schemas or build-consumed specifications without checking every consumer.

This repository-only catalog is excluded from the DocFX site. Existing canonical specification paths are preserved because build tools, schema validation and tests consume them. Physical relocation requires a separate audited migration.
