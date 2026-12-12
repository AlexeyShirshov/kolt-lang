# ADR 0001: Build on DotKt and target .NET

Status: Accepted (project foundation, not an implementation guarantee). The long-term frontend strategy is amended by [ADR 0002](0002-dotnet-frontend.md); this record preserves the original foundation decision.
Related issues: [#1](https://github.com/AlexeyShirshov/kolt-lang/issues/1), [#4](https://github.com/AlexeyShirshov/kolt-lang/issues/4).

## Context

Kolt aims to combine Kotlin-derived readability, statically checked ownership and resource management, allocation control and performance comparable to Rust/C++. A new language and compiler semantics are required, but a new compiler and execution platform need not be built from scratch.

The project is a fork of [DotKt](https://github.com/tmyt/dotkt) at baseline [8789727](https://github.com/tmyt/dotkt/commit/8789727b89241c08a08bbf16b073495f686dcb1c), with the upstream Apache-2.0 license and provenance retained.

## Decision

Use DotKt as Kolt's initial compiler foundation, with Kotlin-derived syntax and .NET as the target execution platform. Reuse the existing frontend and BIR/CIR/CIL pipeline where practical, but allow deliberate language and compiler modifications to support Kolt's guarantees.

Do not require compatibility with arbitrary Kotlin or .NET code if it conflicts with the new checked model. The Kotlin compiler frontend may depend on a JDK; the target applications are .NET applications, not JVM applications.

## Alternatives considered

- **Extend C# / Roslyn:** strong .NET integration, but preserving ordinary C# reference semantics and compatibility while adding fundamental ownership guarantees constrains the design.
- **Fork Kotlin/Native:** familiar frontend and native backend, but does not retain .NET as the execution platform.
- **Build a new frontend and native backend:** maximal freedom at the cost of recreating compiler, tooling and platform integration infrastructure.
- **Use DotKt:** an existing Kotlin frontend and CLR backend offer a practical foundation while leaving the language free to evolve.

## Consequences and limitations

Existing DotKt features and runtime behavior are inherited, not automatically verified by Kolt's intended ownership model. The Kotlin frontend uses version-pinned internal APIs, and changing the language may require changes in multiple compiler layers. Existing BCL and standard-library types may allocate, retain references, and depend on GC.

CoreCLR/JIT is the initial execution context; NativeAOT support and a genuinely GC-free profile require investigation. No decision has been made to fork the CLR, choose a particular native object representation, or disable GC. Those choices depend on evidence.

Preserve upstream attribution and separate Kolt release/package identities before publication. Keep upstream technical documentation available.

## Validation

The foundation milestone must establish a reproducible baseline and audit frontend, IR, lowering, metadata, runtime and interop extension points. Subsequent accepted designs must identify the owning layer, testable safety guarantees and performance evidence. If the audit exposes a blocker, revisit the relevant architectural choices through another ADR.
