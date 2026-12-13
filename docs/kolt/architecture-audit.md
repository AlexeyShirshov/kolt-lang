# Architecture audit: where ownership and allocation control can live

Status: audit of the inherited DotKt pipeline as renamed in
[#1](naming.md), performed before any ownership design. Tracked in
[#4](https://github.com/AlexeyShirshov/kolt-lang/issues/4). Baseline tree:
upstream `tmyt/dotkt@8789727b89241c08a08bbf16b073495f686dcb1c` plus the #1
identity rename; no compiler semantics were changed by the rename.

Companion documents: [compiler architecture](../specs/compiler/architecture.md) (binding
stage contracts), [BIR/CIR spec](../specs/compiler/ir/bir-cir-spec.md),
[compiler modes](../specs/compiler/build/compilation.md#compiler-build-modes),
[coroutine ABI](../specs/legacy/coroutines.md#kotlin-suspend-to-clr-abi),
[release-target emission](../specs/compiler/build/target-references.md).

## 1. Architecture map

```text
CLR reference DLLs -> dll2klib -> reference KLIBs --+
                                                     v
Kotlin source (+ .kolt) + stdlib frontend KLIB --> koltc -> BIR -> bir2cir -> CIR -> ilemit -> CIL
MSBuild (Kolt.Sdk / eng/KotlinClr.targets) drives koltc/bir2cir/ilemit and dll2klib.
```

| Stage | Path | Owns | Must not own |
|---|---|---|---|
| `koltc` | `src/compiler/koltc/src/main/kotlin/koltc/{Main,pipeline,frontend,backend,bir}` | Kotlin PSI/FIR/IR → BIR in Kotlin vocabulary; frontend facts (identities, annotations carry-through, source spans) | CLR member/type/call-shape decisions |
| `bir2cir` | `src/compiler/bir2cir/{Binding,Lowering,Metadata,IR,Pipeline}`, `Program.cs` | Kotlin→CLR physical representation: type substitution, exact member binding, closures/coroutines/collections lowering, CIR production; modes `app|metadata|runtime` (`--build-stdlib=metadata|runtime`) | Frontend symbol resolution |
| `ilemit` | `src/compiler/ilemit` (`Emitter.Resolve.cs`, `Emitter.Assembly.cs`) | CIR → CIL one-to-one via `System.Reflection.Emit` (`PersistedAssemblyBuilder`); exact compile-reference resolution, no runtime fallback | Overload selection, Kotlin semantics, stdlib ABI inference |
| `dll2klib` | `src/compiler/dll2klib/Program.cs`, shared readers in `src/compiler/ir/ref-common` | One CLR assembly → metadata-only KLIB (signatures, generic constraints, Kotlin carrier metadata survive; bodies are not the contract) | Physical lowering of bodies |
| Shared models | `src/compiler/ir/bir-common` (BIR/CIR types, carrier codecs, `CompilerCarrierCatalog.cs`), `src/compiler/ir/cir-common` | Serialized vocabularies + `Kolt.Runtime.CompilerServices` carrier *names* | Stage policy |
| Stdlib | three artifacts from `src/stdlib/{common,clr,frontend,src,unsigned}` via `scripts/build-stdlib-{klib,ref,rt}.sh` + `scripts/lib.sh` `need_*` | Frontend KLIB (kotc `-classpath`), `Kolt.Private.Stdlib.dll` (compile-time `@Clr*` binding metadata for bir2cir), `Kolt.Stdlib.dll` (shipping bodies) | — |
| MSBuild/packaging | `packaging/Kolt.Sdk`, `packaging/Kolt.Toolchain/build/Kolt.Toolchain.targets`, `src/compiler/msbuild` (`Kolt.Build.dll` tasks) | Reference-set resolution, `dll2klib` response files, koltc argfiles, bir2cir/ilemit invocation, reference-assembly production | Language semantics |

Model generation: BIR/CIR types are generated from `docs/specs/compiler/ir/bir-cir.schema.json`
by `scripts/generate-ir-model.py` (outputs in `src/compiler/koltc/.../bir` and
`src/compiler/ir/bir-common`); source-metadata models from
`docs/specs/compiler/ir/kotlin-typealias.schema.json`. Any new cross-stage fact (e.g. an
allocation/effect annotation) must enter through the schema, not as a side
channel — the schema/sanity gates enforce this.

## 2. Boundary-by-boundary findings

### 2.1 Control flow and type checking (frontend)

`koltc` runs the stock Kotlin pipeline (configuration → FIR →
`Fir2IrActualizedResult` → owned `ClrBackendPhase` emitting BIR,
`src/compiler/koltc/src/main/kotlin/koltc/pipeline/ClrCliPipeline.kt`,
`.../backend/ClrBackendPhase.kt`). Kolt already registers custom FIR
extensions: `ClrAttributeArguments` is a `FirAdditionalCheckersExtension`
(`pipeline/ClrAttributeArguments.kt:29-33`, registered in
`pipeline/ClrAppFrontendPipelinePhase.kt:106`) and `ClrStaticVisibility`
registers a status transformer (`pipeline/ClrStaticVisibility.kt:57-63`).
IR-generation extensions are wrapped by `PluginCallSites.guard`
(`frontend/PluginCallSites.kt`) around user/compiler-plugin extensions, with
`PluginCallableSources` (`backend/PluginCallableSources.kt:33`) as an owned
`IrGenerationExtension`.

Consequences for ownership work:

- A **source-level checker on Kotlin semantics** (moves, borrows, lifetimes,
  definite assignment, escape) has a precedent home: a
  `FirAdditionalCheckersExtension` beside `ClrAttributeArguments`, running on
  FIR where Kotlin types and control flow are still first-class. This respects
  layer ownership: FIR knows Kotlin meaning; it must not decide CLR layout.
- A checker that needs post-resolution facts (suspend points, inline
  expansion results) may belong at IR level instead; IR extensions exist but
  are guarded/wrapped for plugin interop — an owned IR checker should follow
  the `PluginCallableSources` pattern, not user-plugin registration.
- **No lifetime/escape/borrow analysis exists today** in the frontend
  (text search over `src/compiler/koltc/src`: no `lifetime|escape|borrow|
  ownership` analyses; `BirEmitterInline.kt:545` and
  `BirEmitterCalls.kt:1247` explicitly note cases where no escape analysis is
  performed). Nothing to reuse; the CFG must be built (FIR bodies already
  carry resolved control flow, so a purpose-built analysis is feasible but
  net-new).

### 2.2 Lowering (bir2cir)

`bir2cir` is where every physical decision lives (`Program.cs:1-5`,
`Lowering/Values/ValueRepresentationLowering`, `PhysicalValueCoercion.cs`):

- **Generics/boxing.** Generic value types stay unboxed in generic slots;
  boxing occurs at edges (value → interface/`Any` slots, returns, stores) and
  `PhysicalValueCoercion.cs:32-52` names those edges explicitly, including
  "boxing and checked casts are not supported" failures for inexact native
  values. Any allocation contract must count these edges: they are currently
  neither reported nor avoidable from source.
- **Closures.** Captured mutable variables become heap ref-cells synthesized
  as classes (`Lowering/Closures/SharedSyntheticSynthesis.Typed.cs`
  `BuildRefCell`, `ClosureSynthesis.cs`, `LocalFunctionLowering.Frames.cs`).
  Capturing is an allocation today; a no-alloc subset must either forbid
  mutable captures or prove capture-free closures (non-capturing lambdas
  already get shared/static forms via `CanonicalDelegateSynthesis.cs`).
- **Coroutines.** Suspend lowering is a real state-machine transformation
  with its own liveness analysis (`Lowering/Coroutines/SuspendLiveness.cs`,
  `ContinuationErasure.cs`, `SuspendColdLowering/`). State-machine fields are
  heap objects in the cold ABI (`docs/specs/legacy/coroutines.md`); a no-alloc claim
  for suspend functions is false by construction today.
- **Collections/arrays/strings.** Array and generic storage lowering
  (`Lowering/Collections/GenericArrayStorageLowering.cs`), CharSequence↔String
  bridges (`Lowering/Values/CharSeqStringLowering.cs`) allocate/copy at
  representation boundaries the source does not show.
- **Exceptions.** Typed protected regions and escaping-finally handling
  (`Lowering/ControlFlow/TypedProtectedRegions.cs`,
  `TypedEscapingFinally.cs`) duplicate finally bodies along edges — relevant
  because resource cleanup obligations must be checked on *all* paths,
  including exceptional ones; the lowering already restructures those paths.

Physical representation for ownership (stack buffers, untracked native
memory, scoped borrows of CLR structs) belongs here and only here. A frontend
checker can forbid escapes in *Kotlin* terms; it cannot by itself guarantee
that a `Span<T>`-like value does not escape through a CLR call — that
guarantee needs bir2cir's representation facts (see §3).

### 2.3 Cross-module metadata

Facts cross assemblies through two channels, both precedented:

1. **Kotlin-visible metadata** in KLIBs (stdlib frontend KLIB; `dll2klib`
   projections) — declaration annotations, signatures, typealiases.
2. **CLR carrier attributes** emitted into assemblies under
   `Kolt.Runtime.CompilerServices` (`KotlinTypeMetadataAttribute`,
   `KotlinDeclarationIdentityAttribute`, `KotlinMemberMetadataAttribute`,
   `KotlinSlotMetadataAttribute` — codecs in `src/compiler/ir/bir-common`,
   catalogued in `CompilerCarrierCatalog.cs`), read back by
   `bir2cir/Metadata/ReferenceMetadataReader.cs` and round-tripped by
   `dll2klib` when they are compiler-produced.

An allocation/ownership *effect contract* on a declaration is exactly this
kind of fact: it must be carried by one of these channels to be usable across
assemblies (separate compilation). The carrier channel has the advantage of
being compiler-owned ABI (no upstream alignment constraint); the KLIB channel
is visible to frontend checkers. A design will likely need both: frontend
checker consumes KLIB-visible contracts; bir2cir consumes carrier facts.

Constraint — **upstream alignment**: common stdlib/coroutines/atomicfu
sources must stay byte-aligned with upstream (gate:
`tests/stdlib-common-upstream`). Contracts therefore cannot be annotations
added to common sources. Precedent solution already in tree: binding facts
for common declarations live in the CLR layer (`Kolt.Private.Stdlib.dll`
`@Clr*` metadata read by bir2cir, `Metadata/ReferenceMetadataReader.cs:1640-1656`),
keyed by declaration identity, not by name. Ownership contracts for common
declarations should follow the same pattern (platform-layer metadata), which
also keeps "no name-keyed special cases" intact.

### 2.4 Generics, virtual dispatch, metadata round-trip

Selected-member identity is preserved exactly across assemblies (bir2cir
binds the FIR-selected declaration to one physical CLR member before erasure
can collide; `docs/specs/compiler/architecture.md` binding invariants 9–11, enforced by
corpus/schema gates). This matters for ownership design in both directions:

- Contracts keyed by *selected declaration identity* are implementable —
  the identity survives the pipeline today.
- Inherited/overridden members mean a contract on a base declaration must
  compose with overrides (allocating override breaks a no-alloc base
  contract). Virtual dispatch also defeats purely local effect inference:
  the checker must treat unknown overrides conservatively (§4).

Reference assemblies strip bodies but keep signatures, constraints and Kotlin
metadata (project principle; `dll2klib`, and the SDK's
`ProduceReferenceAssembly` path uses the same resolved declaration graph).
So contracts survive body stripping by construction if they live in metadata.

### 2.5 ilemit

`ilemit` resolves external members only against the exact target
compile-reference set (`Emitter.Resolve.cs:477-509`), with the residual
by-name-lookup gate `tests/ir/check-emitter-residual.sh` keeping it honest.
Ownership/layout work needs **no ilemit change** unless CIR gains new node
kinds; any new physical representation must be expressible in CIR and emitted
one-to-one. This is a hard constraint on designs: exotic representations
(untracked memory handles, scoped ref structs as *fields*) must survive as
ordinary CIR types/members.

## 3. CLR value types, native allocation, copy/move

What exists today that an ownership design can build on:

- **Value types are real.** Kotlin value classes/inline classes and CLR
  structs map to unboxed storage in generic/local slots (§2.2). A
  `struct`-backed buffer type can live on the stack or inline in another
  object without a separate heap allocation — but only while it does not
  cross a boxing edge or get captured.
- **`Span<T>`/`StackBuffer<T>` precedent.** Scoped, non-escaping stack
  memory already exists as compiler vocabulary: declarations in
  `src/stdlib/clr/kotlin/clr/CompilerIntrinsics.kt:48-63`, BIR typing
  in `src/compiler/bir2cir/IR/BirNodeType.cs:63-64`, well-known roles in
  `ClrMemberResolution.WellKnown.cs:44`. The non-escape rule is currently a
  *documented UB boundary* (AGENTS.md "User-Program Undefined Behavior"),
  not a checked guarantee. It is the closest existing model for
  region/stack-scoped owned memory: the mechanism is proven; the checker is not.
- **`ClrRef<T>`/`byref` precedent.** Managed-reference parameters are emitted
  as real CLR `ref` parameters (`CompilerIntrinsics.kt:9-63`, lowering in
  `MemberCallSubstitution.Calls.Source.cs:606-612`). This shows the pipeline
  can already represent "borrowed mutable location" at the ABI level — but
  only in the documented narrow forms; storing/capturing is UB, unchecked.
- **Copy behaviour is unmanaged.** Nothing tracks copies of values today;
  a struct with a native pointer is freely copyable in source semantics
  unless a checker forbids it. CLR itself offers no move semantics: any
  "move" is a checker-level fiction that bir2cir must realize by nulling/
  invalidating the source slot where the representation allows it (locals
  yes; fields/parameters need representation support).

Preventing managed references inside untracked memory: the CLR type system
already prevents a *stack-only* `ref struct` from being a field — but a
plain struct containing a native pointer can hold no managed references by
construction only if its fields are unmanaged. The compiler knows field
types at bir2cir time, so "no managed refs in untracked storage" is
checkable for compiler-emitted types; for foreign structs it depends on
metadata (`IsNonDynamic`/`IsUnmanaged` attributes are present in CLR
metadata and readable via the same reflection readers bir2cir already uses).

Native allocation itself (`Marshal.AllocHGlobal`, `NativeMemory.Alloc`) is
available through ordinary CLR interop today; deterministic release without
GC involvement is possible for such blocks. What does *not* exist is any
lifetime enforcement connecting acquire/release obligations to the checker.

## 4. Interop with precompiled .NET libraries

- `dll2klib` projects each referenced assembly independently and completely
  (no dependency graph in KLIBs); the frontend sees declarations only.
  Foreign code therefore arrives **contract-free**: no allocation, ownership
  or escape facts exist for it, and none can be inferred from bodies (bodies
  are stripped/not present).
- Escape risks at the boundary: passing a borrowed/stack value to unknown
  code (stored in a field, captured by a delegate, used after return),
  callbacks that retain arguments, and generic instantiation with
  reference types where the contract assumed value semantics. The existing
  UB list (ClrRef capture, StackBuffer escape) names the sharpest cases.
- Safe adapters must be explicit: a foreign API becomes usable inside the
  checked subset only through a contract-bearing wrapper (platform-layer
  declaration with `@Clr*`-style metadata, §2.3) or an `unsafe`/unchecked
  boundary that the checker treats as escaping+allocating.
- Exported ABI: everything emitted is an ordinary CLR signature. A library
  compiled for the checked subset exports *no* ownership information in its
  CLR signature today; consumers in another assembly can only honor
  contracts carried in the metadata channels of §2.3. Changing CLR signatures
  to encode ownership (e.g. `in`/`ref readonly` parameters, ref structs) is
  possible selectively — `in` signatures already round-trip (§2.2, #2342-era
  work) — but is an ABI decision per declaration, not a global switch.

## 5. Transitive allocation effects: what can and cannot be guaranteed

Feasible:

- **Direct effects** (this function allocates: heap object construction,
  boxing edge, closure ref-cell, delegate allocation, string concat, array
  creation) are enumerable at bir2cir lowering time, where representations
  are concrete. A per-function summary computed there and stored in metadata
  carriers is implementable.
- **Transitive effects within a module** via call-graph summaries over
  selected declarations, *if* virtual dispatch is treated soundly
  (unknown override ⇒ worst-case effect, unless the contract is on the
  base declaration and overrides are checked against it at their own
  compile time — the metadata channel makes that possible).
- **Cross-module effects** only via stored contracts (§2.3). Inference does
  not cross assembly boundaries; bodies are unavailable by design.

Not statically guaranteeable (must be documented as such):

- Foreign/precompiled calls without contracts (default: allocating +
  escaping).
- JIT/runtime behaviour: tiered compilation, type initialization, GC
  pauses, and `System.Reflection` costs are outside the compiler's model.
  "Zero managed allocation on this path" is achievable and measurable;
  "zero GC in the process" is not a compiler property while CoreCLR hosts
  the process (vision.md already separates these).
- Reflection/dynamic code paths (`Kolt.Runtime.CompilerServices` star
  runtime, expression-quote trees) allocate by design; contracts must mark
  them, not hide them.

## 6. NativeAOT and the runtime-fork question

NativeAOT is already exercised, narrowly: `PublishAot=true` fixtures exist
(`tests/roundtrip/bidirectional/aot-fixed-slot`,
`tests/special/aot-equality`, `tests/special/aot-exception-suppression`),
and the toolchain switches bir2cir to `--reflection-restricted` mode when
`PublishAot`/`PublishTrimmed` is set
(`packaging/Kolt.Toolchain/build/Kolt.Toolchain.targets:311-314`, with its
own incremental stamp). No `TrimMode`/`RdXml` configuration was found in
tests/scripts/packaging; AOT support is per-fixture evidence, not a blanket
guarantee, and the star-projection reflection runtime is the known
reflection-restricted edge (warning `KOLTSTAR001`).

Assessment:

- **No runtime fork is needed** for ownership checking, allocation control,
  or a no-managed-allocation subset: all are compiler/metadata properties,
  and NativeAOT (when used) already removes JIT variance from measurements.
- A runtime fork would only be on the table for a genuinely GC-free process
  profile (roadmap 0.11 research). That decision needs the runtime
  dependency audit (what allocates during startup, type init, threading)
  before any fork discussion is meaningful. Forking CoreCLR to chase
  GC-freedom before that audit would be unmeasured and irreversible-feeling;
  the audit-first order in the roadmap is correct.

## 7. Upstream-dependency risks

- The frontend pins `kotlin-compiler-embeddable:2.4.21`
  (`src/compiler/koltc/build.gradle.kts:13`) and uses opt-in/experimental
  compiler APIs throughout (`ExperimentalCompilerApi`,
  `PipelineArtifact.CliPipelineInternals`, FIR extension internals). Every
  Kotlin upgrade is a deliberate migration with a playbook
  (`docs/specs/legacy/frontend-upgrade.md`); a checker built on FIR
  extension APIs inherits that coupling. Mitigation: keep checker logic on
  stable FIR/IR surface where possible and isolate version-sensitive
  registration in the pipelinephase glue.
- Common stdlib alignment (§2.3) constrains contract placement permanently.
- Generated-model discipline (§1) means new cross-stage facts are schema
  work with corpus/sanity gate updates — budget for it in any design.

## 8. Candidate approaches (for the 0.2.0–0.4.0 designs to decide)

| Approach | Where guarantees live | Strengths | Risks/limits |
|---|---|---|---|
| **A. Contracts + frontend checker, CLR representations unchanged** | `FirAdditionalCheckersExtension` in koltc; contracts in KLIB/platform metadata | Incremental; no ABI break; layer-clean (Kotlin semantics checked in Kotlin vocabulary); separate compilation via metadata | Guarantees only as strong as contracts; boxing/capture edges in bir2cir can still allocate silently unless bir2cir also reports them; foreign code needs wrappers |
| **B. New physical representations in bir2cir** (stack/arena-backed owned types, move realization in slots) | bir2cir lowering + CIR; checker consumes representation facts | Real allocation elimination for owned types; measurable vs #5 baseline | Largest change; must remain CIR-expressible for ilemit; ABI decisions per type; interacts with generics/boxing edges |
| **C. Scoped-region stdlib patterns** (generalize StackBuffer/Span precedent into checked region types) | Stdlib clr actuals + checker enforcing non-escape (turn today's UB boundary into a checked rule) | Mechanism already proven in-tree; scoped lifetimes match CLR `ref struct` rules | Region types cannot be fields/heap values — API shape is restrictive; escape-through-foreign-calls still needs §4 wrappers |

These compose: A is the enforcement skeleton, C is the first representation,
B is the long-term optimization. None of them makes ordinary CLR references
ownership-tracked — that assumption would be unsound (§3, §5).

## 9. Minimal vertical proof of concept

One slice that exercises every layer, sized for the 0.2.0 milestone:

1. **Type/model (0.2.0):** define the semantics for one owned buffer type
   backed by stack/native memory in the platform layer (not common), with
   copy forbidden by the checker and move defined for locals.
2. **Checker (prototype):** a `FirAdditionalCheckersExtension` in koltc that
   (a) rejects copying the owned type, (b) rejects escaping it from its
   scope (return/store/capture/foreign call), with compile-fail fixtures
   for each rejection and positive fixtures for valid use.
3. **Lowering:** bir2cir realizes the type with its chosen representation
   (building on the Span/StackBuffer machinery); no ilemit change expected —
   if one is needed, that is a finding, not a footnote.
4. **Interop edge:** one foreign consumer call shown to be rejected (or
   forced through a wrapper) by the checker.
5. **Measurement:** the PoC workload added to the #5 benchmark suite;
   allocation claim verified by measurement, not assertion.

Testable success criteria: compile-fail suite green for the negative
fixtures; positive fixtures run with expected output; BIR/CIR schema +
sanity gates green; packaged-SDK template using the type builds from the
local feed; benchmark shows the allocation difference vs the current
heap-backed equivalent on the same workload.

## 10. Follow-up decomposition

Mapped to the existing roadmap issues where they already exist; items marked
(new) are candidates to file when their milestone starts, not prerequisites
for 0.1.0 completion.

- **0.2.0 Type system & memory model** (#6–#8): value/reference semantics
  for owned tracked types; candidate CLR layout (approach B/C decision);
  minimal lowering prototype (§9). Inputs from §3 of this audit.
- **0.3.0 Ownership & move** (#9–#11): move/consume semantics in the
  checker; separate-compilation contract carriage (§2.3 channels).
- **0.4.0 Borrow checker & lifetimes** (#12–#14): aliasing/lifetime rules;
  foreign-call boundaries (§4); exception-path obligations (§2.2).
- **(new) Allocation-effect summaries**: bir2cir-computed per-declaration
  effects stored in carriers; transitive composition rules and the
  virtual-dispatch/foreign defaults of §5. Natural home: 0.6.0 (#18–#20)
  once contracts exist.
- **(new) Frontend diagnostic path fidelity for `.kolt`** — shadow-path
  diagnostics noted in [naming.md](naming.md); fix by remapping at the
  message-collector layer once a checker exists (the checker will need
  correct paths anyway).
- **(new) AOT coverage expansion**: promote per-fixture AOT evidence toward
  a documented support matrix (with 0.10.0, #30–#32); include trim
  configuration decisions the current tree avoids.
- **0.11.0 GC-free research** (#33–#35): runtime dependency audit first
  (§6); no fork commitment before it.

## 11. Open questions carried into the designs

- Default copying: copyable, affine, or linear per type category? (§9 picks
  one type only.)
- Where do contracts live for common stdlib declarations so the frontend
  checker and bir2cir read the same fact (§2.3)?
- How do contracts compose across inheritance and generic instantiation
  (§2.4) — who is allowed to weaken an effect?
- What counts as "allocation" for a checked function: boxing edges, closure
  ref-cells, coroutine state machines, delegate allocations, and foreign
  calls must be enumerated before any threshold is meaningful (§2.2, §5).
- Can a useful GC-free profile exist without a runtime fork (§6)? Audit
  first; hypothesize later.
