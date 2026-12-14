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


---

## 2026-12-14 — Incremental self-hosting

Status: Accepted.

### Decision

Following [experiment #65](https://github.com/AlexeyShirshov/kolt-lang/issues/65), the owner chooses incremental self-hosting: implement the new compiler core in Kolt. This decision supersedes the C# semantic frontend and permanent shared-backend choices in the original decisions 1 and 2 above. Earlier entries remain historical records.

- Keep the C# ANTLR lexer/parser, typed AST builder and syntax diagnostics delivered by #59. Build them as a .NET library consumed by the Kolt core through typed CLR APIs. Keep reusable CLR metadata infrastructure (#60) and suitable low-level .NET helpers in C#. Self-hosting does not require rewriting these dependencies.
- Write the binder, symbols and types, bound model, CFG, static analyses, ownership/lifetime checks, lowering and code-generation orchestration in Kolt. Initially compile these components into .NET assemblies using the existing JVM-based compiler.
- Retain the inherited JVM → BIR → CIR → CIL pipeline as the working bootstrap compiler and differential oracle. Do not remove BIR/CIR now. Develop the successor backend in parallel: typed bound model → lowering passes → lowered representation → CIL/PE emission, in one .NET process, without mandatory BIR/CIR serialization or legacy backend executables.
- Permit an explicitly selected, temporary typed-bound-model-to-BIR adapter for incremental integration and the first executable subset. Do not make BIR/CIR the permanent model of the successor or introduce silent fallback. Reuse proven lowering algorithms, metadata readers and emission helpers where practical.
- #61 delivers the Kolt semantic core; #62 packages prebuilt components for explicit JVM-free consumer compilation. Java remains permissible for the initial source bootstrap and pinned ANTLR regeneration, not for successor consumer compilation.

### Rationale and validation

#65 demonstrated a Kolt-authored semantic component running on .NET without Java after stage-0 compilation, but did not demonstrate self-compilation. The promoted #59 parser supplies typed syntax infrastructure; its consumption by the Kolt core must be tested. Keeping the legacy pipeline operational decouples bootstrap from backend replacement and lets actual compiler development drive language growth.

Progress from stage 0 (legacy compiler builds the successor) to stage 1 (successor compiles supported user programs without Java), then stage 2 (successor rebuilds its own Kolt components and eventually its complete Kolt core and required standard-library artifacts). Demonstrate repeatable rebuilds and correctness before claiming full self-hosting. Do not retire the legacy compiler until its replacement and remaining dependencies are validated.

The original exact target-reference metadata policy, source-located diagnostics, bounded 0.2.0 executable subset, #46 performance gate and existing correctness gates remain in force. Verify typed cross-language APIs, separate compilation, generated IL and negative cases. Measure compiler resource costs separately from generated-program performance. Audit serialized metadata and inline/default body carriers before removing legacy contracts.


---

## 2026-12-14 — Direct CLR metadata consumption in Kolt

Status: Accepted.

### Decision

The owner revises the metadata infrastructure decision in the preceding incremental self-hosting entry. Do not introduce a separate C# abstraction over `System.Reflection.Metadata` for the successor compiler. The Kolt semantic core references the standard .NET assembly directly and implements the metadata-to-symbol mapping required by its supported semantic slice. Grow this implementation with actual binder needs rather than designing a general-purpose metadata API in advance.

- Cancel #60 as a standalone task and transfer its necessary target-reference selection, declaration identity, interop and validation requirements to #61. #61 owns the complete bounded semantic slice, including metadata import; #62 depends on #61 rather than #60.
- Demonstrate direct CLR interop from Kolt. If an actual limitation is found, reproduce it and fix the smallest general language/toolchain capability needed. Do not introduce a temporary C# metadata adapter without evidence and an explicit decision.
- Preserve the exact target compile-reference policy, metadata-only reading, existing declaration carriers where sufficient, separate-compilation tests, explicit diagnostics for missing facts, and narrowly justified transitional manifest policy. The historical reference to #60 for validating metadata gaps now refers to #61.
- The C# ANTLR parser/typed AST, stage-0 bootstrap, temporary explicit BIR bridge, independent successor backend direction and #46 performance gate remain unchanged.

### Rationale

The standard .NET library already provides low-level metadata reading. The language-specific mapping into Kolt symbols belongs with the semantic core. A separately designed C# facade would add a premature abstraction and could conceal gaps in Kolt's CLR interop. This decision does not claim that every required API is already callable from Kolt; #61 must demonstrate that with real code and report or resolve actual blockers.


---

## 2026-12-14 — Port the K2 semantic frontend; use Roslyn as the compiler performance baseline

Status: Accepted.

### Decision

The owner chooses JetBrains Kotlin K2/FIR as the primary implementation source for the successor Kolt semantic frontend, and Microsoft Roslyn (C#) as its compiler-performance reference. This revises the earlier assumption that the semantic engine will be implemented independently. Port and adapt upstream source to Kolt/.NET instead of reimplementing mature Kotlin semantics from scratch or translating them through C# first. This is a selective source port, not a requirement to embed the upstream JVM compiler or deliver full Kotlin compatibility.

- Start from the pinned Kotlin revision used by the inherited bootstrap compiler; identify and record the exact upstream revision, source paths, dependency closure, provenance and Apache-2.0/third-party notice obligations. Prefer direct reuse of relevant FIR model and semantic algorithms and their tests. Document necessary changes for CLR, Kolt language semantics, memory/performance and unavailable interop; avoid importing unrelated IDE, JVM or multiplatform infrastructure wholesale.
- Retain the generated ANTLR parser/typed AST from #59. Adapt this AST into the ported semantic representation instead of porting PSI/LightTree or changing grammar unnecessarily. Import external declarations directly from Kolt via `System.Reflection.Metadata`, as agreed above.
- Preserve useful boundaries for phased and on-demand resolution, session/snapshot isolation, dependency tracking and invalidation, and queryable semantic results. The same semantic core should serve compilation and future IDE/analysis tools. Keep the first executable subset bounded; full incremental analysis, IDE integration, and full Kotlin parity are not prerequisites for #61.
- Initially compile the Kolt sources with stage 0; use the explicit temporary BIR bridge for stage 1. The new backend remains independent and may develop in parallel. No silent JVM fallback.

### Performance objective and validation

Roslyn is the baseline, not K1 or K2. The long-term target is that Kolt is no slower than Roslyn on equivalent supported C#/Kolt workloads (Kolt/Roslyn elapsed-time ratio <= 1.00), with allocated bytes and peak memory also tracked against Roslyn and optimized to be no worse on comparable work. K2 remains a semantic reference and the inherited compiler a bootstrap/differential oracle, not the performance target.

Establish reproducible compiler benchmarks beginning with #61. Pin the compiler/runtime versions, hardware/OS, equivalent source semantics and target reference sets, optimization/debug settings, diagnostics and emitted artifacts. Exclude package restore, Gradle/MSBuild orchestration and stage-0 construction of the compiler from stage-1 compiler measurements. Measure cold compilation (including startup), warm compilation, semantic analysis, allocation bytes and peak memory separately; compare equivalent edit/query scenarios for incremental analysis when actually implemented. Use repeated measurements and report per-workload ratios, conditions, unsupported cases and uncertainty. Do not count unimplemented paths or incomparable work as passes. Report inherited backend/bridge costs separately where possible.

#61 establishes the first measured baseline and the gap to Roslyn; full performance parity is a subsequent optimization objective, not a new #61 closure gate. The independent #46 generated-program execution/allocation release gate is unchanged. This decision is a performance target, not evidence that a port already matches Roslyn.

### Architectural techniques to evaluate and adopt

Use both compiler projects as engineering references, not just as sources of algorithms or benchmark numbers. From K2/FIR, prioritize phased resolution, explicit semantic state, reusable symbol/type and control-flow infrastructure, and on-demand resolution for tooling. From Roslyn, evaluate immutable compilation/source snapshots, structural sharing, fine-grained semantic queries, dependency-driven incremental computation and invalidation, and deterministic parallel processing of independent work. Adapt these techniques to Kolt's ownership/lifetime semantics and .NET execution model; do not copy JVM or IDE infrastructure just to retain an upstream implementation detail. Keep mutable construction state private to a compilation/session where appropriate; ensure published results are coherent and reusable. Require evidence for performance trade-offs rather than assuming that every upstream optimization transfers unchanged. #61 establishes the necessary boundaries and a bounded working implementation; later tasks can add and measure full incremental compilation and tooling without replacing the semantic core.


---

## 2026-12-14 — Kotlin source-compatible superset and language-parity release gate

Status: Accepted.

The owner sets Kotlin source compatibility as an explicit product requirement. This supersedes the earlier statement that Kolt is not a Kotlin compatibility product. The bounded 0.2.0 executable subset remains unchanged; 0.3.0 must achieve language parity and JVM-free self-hosting before introducing new ownership/linear-type semantics in 0.4.0.

- Kolt must accept unchanged valid Kotlin source, including ordinary .kt files, for the pinned K2 revision and corresponding language-version/feature settings, with available .NET target dependencies, and preserve observable Kotlin behavior. No mandatory Kolt-specific annotations, syntax changes, ownership rules or source workarounds for existing Kotlin programs.
- Cover the complete applicable language grammar and semantics, feature interactions, portable Kotlin standard-library contracts and separate compilation. The #80 compatibility matrix and #90 release gate require original applicable upstream tests and representative unmodified Kotlin projects to compile and execute correctly on .NET; zero known unresolved in-scope compatibility defects at acceptance.
- Java/JVM, Android, JS, Native-specific APIs/binaries and third-party compiler plugins are distinct external platform/dependency compatibility concerns, not grounds to omit a Kotlin language feature. Inventory and report these gaps explicitly; do not claim arbitrary platform-specific applications run on CLR without their dependencies. The pinned version, supported target contracts and test coverage must be stated; future upstream versions are not automatically covered.
- Subsequent Kolt syntax and semantics must be additive or explicitly opt-in where necessary. Preserve ordinary Kotlin programs and keep the compatibility test suite as a regression gate for every new ownership, linear-type or other extension.

The source-compatibility goal does not replace the Roslyn compiler-performance target, #46 generated-code gates, direct CLR metadata decision or incremental self-hosting architecture. This is a requirement and release criterion, not a claim that compatibility has already been achieved.


---

## 2026-12-14 — Prioritize JVM-free self-hosting; defer complete Kotlin compatibility until after 0.8.0

Status: Accepted.

The owner revises the milestone sequencing in the preceding Kotlin-superset entry, not the long-term compatibility objective. 0.3.0 is JVM-free self-hosting: the real Kolt-authored compiler and required standard library must rebuild from source on .NET using a declared compiler seed, and the resulting compiler must repeat the build. Ordinary development builds and consumer compilation must not require JVM, Gradle, koltc/JVM or KLIB projection. Generated C# ANTLR and ordinary CLR dependencies remain permitted; optional upstream differential testing and maintainer-only parser regeneration may use Java.

- #80 inventories actual compiler/stdlib source requirements; #81–#87 deliver the required semantic, metadata, library and executable lowering slices. #88 starts incremental bootstrap as early as possible and drives remaining blockers. Unused language features (including coroutines if not required) are not 0.3.0 gates. #89 measures compiler performance against Roslyn and #90 validates self-hosting, not full language parity.
- 0.3.1 (#91) remains a mandatory runtime and allocation parity checkpoint against C# on all five original workloads, with all needed missing features implemented as necessary; no dependency on full Kotlin compatibility. Preserve the existing #46 gate.
- Proceed to ownership/linear types and borrow checking in 0.4.0, resource verification, allocation effects, deterministic memory management and ownership-aware standard library through 0.8.0. Preserve already supported Kotlin semantics; new features should be additive or opt-in where needed.
- Complete pinned-version Kotlin source compatibility after 0.8.0, planned as a dedicated 0.8.1 checkpoint (#92), before 0.9.0. The earlier full language, portable library, unchanged .kt source and conformance requirements remain the acceptance contract for that later checkpoint. No claim of full parity before its validation.

This supersedes earlier milestone-specific parity and ownership prerequisites while retaining the chosen K2/FIR port, direct CLR metadata consumption, Roslyn performance target and historical decisions above.
