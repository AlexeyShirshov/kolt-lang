# ADR 0002: Own the Kolt frontend on .NET

Status: Accepted (architectural direction; implementation and migration gates pending).
Related: [#58](https://github.com/AlexeyShirshov/kolt-lang/issues/58), #46, #48, #49, #59–#62, #6–#14.
Amends [ADR 0001](0001-dotkt-and-dotnet.md) for the frontend only. Its choice of DotKt as the initial foundation, .NET execution, and preservation of upstream attribution remains accepted.

## Context and evidence

Kolt is a Kotlin-derived language, not a Kotlin compatibility product. Its intended linear/affine types, ownership, lifetime, resource and allocation-effect rules change language semantics. The inherited compiler delegates parsing and semantic analysis to the Kotlin compiler on the JVM. The user of the present compiler therefore needs Java as well as .NET to compile, although generated programs run on .NET.

Two experiments on the 0.2.0 release branch tested different approaches:

- [#48: FIR ownership checker](../../../experiments/fir-ownership/README.md), including the [follow-up in #63](https://github.com/AlexeyShirshov/kolt-lang/pull/63), demonstrates that resolved FIR symbols, parameter annotations and extension diagnostics are useful for cheap intraprocedural checks. The original join discarded possible terminal states; the original borrow state lost its owner. The follow-up records five previously accepted invalid cases, six new negative tests and 139 passing compile-fail cases in total. Sets of possible states and last-use/origin tracking fixed those cases, not general lifetime soundness. In particular the source-offset liveness approximation, single borrow origin at joins and unmodeled control-flow shapes must not become production contracts. [Review notes for #10](https://github.com/AlexeyShirshov/kolt-lang/issues/10#issuecomment-7657291309) record the remaining hypothesis and regression requirements.
- [#49: generated C# frontend](../../../experiments/csharp-frontend/README.md) demonstrates a pinned Kotlin ANTLR grammar, generated C# parser, small handwritten AST/binder, and BIR emission. Its report records nine passing tests on a machine without Java and execution of Fib (55) and OwnershipSyntax (42) with the unchanged backend and prebuilt stdlib artifacts. Ownership modifiers in that spike are syntax only, not checked semantics. The experiment reads one external declaration identity from the reference stdlib; general metadata import, overload resolution and JVM-free stdlib bootstrap remain unimplemented.

These are reported experimental results, not a fresh execution of the tests in this ADR. They establish feasibility, not Kotlin parity, safe native reclamation, or a JVM-free clean build.

## Decision

1. Build and own a C#/.NET frontend under the compiler tree. Adopt a versioned Kotlin-derived grammar, generated C# lexer/parser, Kolt AST, bound semantic model, reusable control-flow facts and BIR emitter. Use ANTLR and its checked-in generated C# sources as the initial parser strategy; use public Roslyn text/span/diagnostic APIs where useful. Do not fork Roslyn or Kotlin for production ownership.
2. Retain the existing BIR → bir2cir → CIR → ilemit → CIL backend and .NET runtime. BIR conveys selected source declarations and semantic facts; physical layout, substitutions, boxing, and exact CLR call shapes stay in bir2cir. ilemit remains mechanical. Revise the internal IR/ABI only through explicit versioned contracts and tests; no compatibility guesses or benchmark special cases.
3. Make direct, target-aware CLR declaration metadata and existing compiler carriers the primary import path for the new frontend. Reuse/extract appropriate shared reference and carrier readers. KLIB remains the legacy Kotlin frontend's format, not a required intermediate representation for the new path. Where the current reference assemblies lack essential source-level stdlib facts, allow a narrowly scoped, deterministic, version-matched build-time declaration manifest; demonstrate the gap and exact contents in #60. Do not introduce a general .NET KLIB reader by default. See the [metadata contract and evidence](../frontend-foundation.md#metadata-and-declaration-identity).
4. In 0.2.0 ship an explicit, opt-in .NET-only SDK compilation path for a bounded executable subset, using the matching prebuilt reference/runtime stdlib. Retain the legacy JVM path as the current default and differential oracle for shared semantics. Never fall back silently from the .NET frontend to Java. Unsupported syntax, semantics, imports and ownership markers must receive source-located errors. #59–#62 deliver this slice; full cutover is not required in this milestone.
5. Production type categories, linear/affine ownership and moves (#6–#11, 0.3.0), then borrow/lifetime verification (#12–#14), resource obligations and effects belong to the new semantic frontend. Build on the CFG/dataflow foundations of #61. The FIR spike is disposable evidence and regression input, not a second production ownership implementation. Do not silently ignore a checked-language modifier on either new executable path.
6. Require #46's C# execution and managed-allocation parity gate on every original workload before 0.2.0 releases. Frontend migration must not discard the optimized backend/stdlib or dilute this gate. The new path must additionally prove correctness and no avoidable codegen/allocation regressions on its shared supported workloads; unsupported workloads are not counted as passes.

The [frontend foundation contract](../frontend-foundation.md) defines the first executable subset, layering, metadata decisions, task handoffs, integration and cutover criteria. The [roadmap](../roadmap.md) reflects consolidation of the former 0.2.1 plan into 0.2.0.

## Alternatives considered

| Approach | Decision and rationale |
|---|---|
| Continue with Kotlin FIR extensions | Retain only as experiment/oracle. Cheap access to existing binding, but restricted syntax and semantics, JVM and internal API coupling, and risk of two safety implementations. |
| Fork Kotlin compiler | Not selected. Greater control but large maintenance burden and no automatic JVM independence. |
| Fork Roslyn / translate Kolt to C# | Not selected. The stock C# semantic model does not implement Kolt semantics; a fork or translation would add coupling and risk erasing language-specific guarantees. Public text/diagnostic APIs and design patterns are useful without a fork. |
| Own a C# frontend and reuse DotKt backend | Selected. #49 demonstrated the parser-to-BIR-to-CIL seam. Own the semantic engine, not an unnecessary second code generator. |
| Consume KLIB for all new imports | Not selected as the primary design. CLR assemblies already carry declaration metadata and substantial source-language carriers, while KLIB projection adds Kotlin-specific modeling. Any missing facts must be demonstrated, not inferred from erased CLR signatures. |

## Consequences and unresolved questions

We take responsibility for parsing, name resolution, type inference, overloads, source semantics, separate compilation and diagnostics for every supported Kolt feature. Owning a grammar is much cheaper than implementing all of that semantics. We deliberately scope support rather than claim full Kotlin compatibility.

The direct import decision is architectural, not proof that every source declaration can already be reconstructed from the two stdlib DLLs. #60 must validate exact declaration identity, coverage and trust, especially frontend-only declarations, source slot roles, erased types and default/inline metadata; document blockers rather than introducing unchecked inference. The identity encoding for newly authored declarations, exact future ownership syntax, full source compatibility policy and eventual stdlib migration are not finalized here.

The existing stdlib bootstrap still depends on koltc/JVM; ANTLR regeneration may use Java in a pinned maintainer-only step. Consumer compilation and ordinary new frontend builds must not. Full JVM retirement additionally requires new stdlib bootstrap and validated migration of supported library features. Keep upstream common source alignment until a later explicit migration decision changes it.

## Validation

The ADR is fulfilled as a decision record, not as completed compiler work. #59–#62 must satisfy the executable subset and release gates in the companion contract. #46 is an independent hard release blocker. No code, packages, ownership guarantee, runtime change, or release is implied by acceptance of this document.
