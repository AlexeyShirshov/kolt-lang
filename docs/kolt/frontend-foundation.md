# .NET frontend foundation — 0.2.0

Status: accepted design contract for the first .NET frontend slice, not a claim of implementation.
Decision: [ADR 0002](adr/0002-dotnet-frontend.md). Implementation: #59–#62. Performance gate: #46. Language-specific ownership: #6–#14, beginning in 0.3.0.

## Current and target architecture

![Parallel frontend paths and the common backend during migration.](diagrams/frontend-migration.svg)

The [inherited architecture](../specs/compiler/architecture.md) is the current Kotlin/JVM contract. Keep that documentation and the legacy compiler functional during the migration. The target architecture uses the same BIR/CIR boundary and one backend. No new CLR emitter or runtime is introduced.

| Stage | Owns | Must not own |
|---|---|---|
| SDK / driver | Exact resolved compile references, runtime assets, source list, frontend choice, inputs and outputs | Language binding or lifetime proofs |
| Lexer / parser | Kolt grammar, tokens, complete parse, recovery and syntax diagnostics | Type/ownership semantics |
| AST | Kolt source constructs, source identity and authored spans | Physical CLR types or call shapes |
| Reference importer | Validated declaration facts from the exact target universe; source metadata and stable identities | Executing foreign code or choosing a call for the binder |
| Semantic binder | Symbols, scopes, type checking and bounded inference, exact overload selection, logical types and call targets | CLR storage/layout decisions |
| Bound model / CFG | Explicit control flow and value/declaration identity; definite assignment and return checks; reusable facts for later static verification | Runtime ownership bookkeeping or unsupported semantics disguised as ordinary copying |
| BIR emitter | Serialize the validated semantic result using existing schemas, source spans and selected identities | Repeating resolution, CLR call-shape decisions, emitting BIR after errors |
| bir2cir | Existing physical CLR representation, metadata binding, substitutions and lowering | Source-level overload resolution or reconstructing omitted ownership facts |
| ilemit | Mechanical CIR → CIL against the target references | Source-level inference or stdlib policy |

The location and granularity of internal C# classes are implementation choices. In particular, this does not mandate a separate executable for every logical phase. Prefer one testable frontend core with a small CLI/SDK adapter, reusable compiler data structures, and a single source of truth for the BIR contract.

## First executable subset

This is a deliberately small vertical slice to validate the toolchain, not a replacement for the full existing Kotlin implementation. Support the following in executable compilation (not merely parsing):

| Area | Required in 0.2.0 |
|---|---|
| Files and declarations | Authored .kolt files directly; package/import declarations; top-level functions in multiple files/projects; a supported Unit-returning main entry point; parameter and result declarations; ordinary local val/var |
| Types and values | Int, Boolean, Unit; integer/boolean literals; IntArray for the bounded array workload; explicit types and unambiguous local inference from an initializer; implicit Unit where applicable; no universal generic inference or arbitrary object model |
| Expressions | Arithmetic, comparisons and boolean operators for the defined primitive types, including short-circuit semantics; name lookup, assignments, calls, primitive array creation, size, indexed read/write; if expressions where the branch types are supported |
| Statements and flow | Blocks, if/else, while, return; reachable CFG edges, scope, definite assignment, return completeness, immutable local assignment rejection; no source-order approximation of control flow |
| Calls | Recursion and ordinary top-level functions; overload selection for the supported types (including same arity/different parameter types); selected stdlib operations (println(Int), primitive array operations); an imported public static CLR method using supported primitive signatures |
| Separate compilation | A small Kolt library and a consuming application using the selected source declaration and exact target reference, plus a referenced .NET library; no name/arity-only resolution |
| Diagnostics | Deterministic source-located syntax, unsupported-feature, binding and flow errors; no BIR or successful assembly output for erroneous source |

The exact supported syntax of loops, array calls and imports is fixed by the #59/#61 fixtures and published with the SDK; shared Kotlin constructs must preserve their documented behavior. For example, the following illustrates the required numeric kernel (not evidence it compiles today):

```kotlin
fun sumSquares(n: Int): Int {
    val values = IntArray(n)
    var i = 0
    var total = 0
    while (i < values.size) {
        values[i] = i * i
        total = total + values[i]
        i = i + 1
    }
    return total
}

fun main() {
    println(sumSquares(10))
}
```

The expected output for this program is 285; use the existing Fib(10) = 55 sample and matched C#/legacy compiler fixtures as well. Include same-arity Int/Boolean overloads and two projects, with an imported .NET method whose actual signature is selected by metadata, rather than a hardcoded library name. A local variable name or a file-facade name is not a declaration identity.

Out of scope for this slice: production ownership/borrow/resource/effect semantics, user-defined class/aggregate/value-type layout, full nullable/generic inference, arbitrary overloaded operators, extension/context receivers, default/named arguments, inline/non-local returns, closures, exceptions, coroutines, full MPP, and general object/interop support. The grammar may recognize them; executable compilation must reject unsupported semantics explicitly. Metadata shapes that the subset cannot safely interpret must be rejected if used, not silently simplified. Ordinary libraries may contain unsupported declarations that the program never uses. No blanket full Kotlin-source compatibility promise follows.

## Metadata and declaration identity

### Evidence and chosen boundary

Use the exact MSBuild target compile reference set (ReferencePathWithRefAssemblies, or the documented ReferencePath fallback); keep runtime assets and the compiler's own runtime separate. This is the existing [target-reference universe contract](../specs/compiler/build/target-references.md) and [DLL-to-KLIB input contract](../specs/legacy/dll2klib.md#inputs-and-outputs). KLIB is a source-declaration view, not a second physical binding database.

Concrete existing code to reuse/evaluate (paths are relative to the repository root):

- [ManagedReferenceCatalog](../../src/compiler/ir/ref-common/ManagedReferenceCatalog.cs) models already-resolved files and their assembly identities, creates exact metadata-load contexts and handles stdlib twins.
- [RawSignatureTypeProvider](../../src/compiler/ir/ref-common/RawSignatureTypeProvider.cs) reads raw ECMA-335 declaration/signature keys, including owner scopes, generic frames and byref/array shapes.
- [ReferenceMetadataSnapshot](../../src/compiler/dll2klib/ReferenceMetadataSnapshot.cs) opens a metadata-only PE snapshot. [ReferenceMetadataReader](../../src/compiler/bir2cir/Metadata/ReferenceMetadataReader.cs) scans slots, members, types, declaration identities and executable carriers. Factor shared metadata decoding rather than copying a tool-specific implementation or making the new frontend depend on the backend's lowering pipeline.
- The spike's [StdlibIdentity](../../experiments/csharp-frontend/src/Kolt.Frontend.Prototype/Backend/StdlibIdentity.cs) reads the bir-msgpack/1 KotlinDeclarationIdentity carrier from Kolt.Private.Stdlib.dll. Its first one-parameter println lookup is evidence that the carrier is accessible, **not** a general overload-selection algorithm. Its own [BIR emitter](../../experiments/csharp-frontend/src/Kolt.Frontend.Prototype/Backend/BirEmitter.cs) uses an experimental name/arity identity; that encoding must not be reused for production declarations.

A general KLIB reader would reproduce a substantial Kotlin declaration projection and consumer, then still need CLR identities. Direct CLR metadata can already expose the following; the remaining source-language facts are explicitly inventoried:

| Fact | Source for the new frontend | Validation / boundary |
|---|---|---|
| Assembly and exact type/member owner | ECMA-335 TypeDef/TypeRef/forwarder and target catalog; exact nested owners and generic arity | Do not flatten distinct owners or resolve from compiler runtime assemblies |
| Signature, overload, visibility, generic slots | ECMA-335 signatures, attributes and constraints, plus source carrier facts when representation erased them | Distinguish same-arity overloads; unsupported shape or ambiguous binding is an error |
| Kolt top-level declaration | File-facade role and source facts in KotlinTypeMetadata / KotlinMemberMetadata; selected KotlinDeclarationIdentity | A physical FileKt name or erased signature is not proof of source identity |
| Ordinary foreign CLR declaration | Exact native metadata definition and constructed owner/signature; existing BIR external-reference contract | Do not require or fabricate a Kotlin carrier on ordinary .NET code |
| Stdlib logical type, intrinsic or alias | Reference stdlib binding metadata (ClrTypeAlias, ClrIntrinsic, related declarations), source carriers and version-matched frontend facts as needed | Preserve logical type and declaration selection; only bir2cir chooses representation/substitution |
| Source nullability, erased slots, receiver roles | Nullable metadata plus KotlinSlotMetadata and related type/member carriers | Read authored source slots where necessary; do not infer missing facts from System.Object or physical parameter count |
| Typealiases, default expressions, inline/reified semantics | Existing KotlinTypeAlias, KotlinDeclarationIdentity, KotlinDefault/inline and associated carrier contracts where available | Not all are supported in the initial slice; no silent erasure or reimplementation of backend inline lowering |
| Ownership, borrowing, effects | Future versioned, validated Kolt contracts (#11, #14, #18–#20) | Ordinary CLR signatures and arbitrary annotations do not prove safety |

See the actual [source metadata inventory](../specs/compiler/metadata/source-carriers.md) and [BIR/CIR contract](../specs/compiler/ir/bir-cir-spec.md). The direct path is chosen based on those existing readers/contracts and #49's demonstrated import, not on an assumption that reflection reconstructs all Kotlin semantics.

### Producer and consumer contract (#60)

- Import declaration-only facts into a logical symbol catalog, including source-visible name, scope, source type/signature and generic information as applicable, exact target assembly/owner/member, and source identity when present. Resolve exact names and signatures within the catalog; the binder, not bir2cir, selects overloads. Keep logical source identities distinct from physical CLR identities, reference tokens and temporary file paths.
- For existing Kolt declarations, decode and carry their exact trusted current-format declarationId and required source/physical-owner facts through BIR. Do not recompute from an erased signature or derive from method bodies. Validate carrier format, required fields, duplicate/conflicting identities and reference provenance; a recognized marker is a format indicator, not proof of future ownership contracts.
- For newly authored declarations, specify a deterministic, collision-resistant, versioned declaration-identity scheme. Reuse the current kolt-declaration-v1 contract if the required source facts are available; otherwise propose an explicit compatible or versioned contract change with backend/reference-assembly tests. Include module/namespace/owner, declaration kind, source name, generic frame and complete logical signature as required to distinguish declarations. Never use the spike's name/arity key, process-local hash, source line, or CLR token alone. The declaration and every selected use must agree. Test separate compilation and same-arity overloads.
- For ordinary CLR libraries, carry exact scoped foreign declaration facts through the existing external BIR contract; do not invent a KotlinDeclarationIdentity attribute. Retain exact constructed owner/signature/receiver information and verify the selected CLR member end to end. The backend must not guess a missing overload.
- The stdlib has distinct frontend KLIB, reference binding DLL and runtime DLL. #60 must demonstrate the required initial declarations (primitive types/IntArray, selected println, a Kolt library function and a CLR static method) from reference metadata and existing contracts. Inventory which necessary facts are present in the reference DLLs versus available only in the frontend KLIB/source. Prefer direct carriers or a small build-time declaration manifest generated from authoritative source/KLIB metadata when necessary, packaged alongside the matching compiler and stdlib; its format must be explicit, deterministic and validated against exact version/reference identities. No per-consumer Java, generated KLIB projection, hand-maintained name table or silent fallback. If essential information is missing, report a concrete blocker in #60 and agree an explicit schema/carrier/manifest change before extending support.
- Maintain the compiler's internal ABI policy: exact current-version artifacts, no guesses from old names or binary layouts; verify producer/reference/runtime twin identities, not merely package version strings. Do not silently accept malformed current-format metadata. Use the same selected target references at binding and lowering; copy-local runtime assets remain deployment inputs.

The first metadata tests must cover same-arity overloads, same-named types in distinct assemblies/owners, conflicting/absent carrier facts, missing or ambiguous references, reference vs runtime twin selection and a real two-project call. General source metadata parity and trust contracts remain future work. If the manifest becomes necessary, treat it as a transitional compiler artifact, not a second physical binding database or a new user-visible language ABI.

## Migration and developer contract

### Stage A — 0.2.0 foundation (#59–#62)

1. Promote the C# parser/AST into a maintained component under src/compiler; retain pinned grammar provenance, reproducible regeneration and generated C# input. A normal .NET build must not run the ANTLR Java tool. Evaluate compatible pinned ANTLR runtime and generator versions; Roslyn's public SourceText/TextSpan/Diagnostic APIs are enough for the initial text/diagnostic infrastructure.
2. Build the metadata/catalog and semantic/BIR path described above against one shared backend. Use one compiler contract rather than cloning the lowering/emitter. Preserve source paths and spans; no temporary .kt shadow file on this path.
3. Ship the new component in the existing five matching NuGet packages through an explicit SDK selector. Adopt `<KoltFrontend>DotNet</KoltFrontend>` for the opt-in path and `Kotlin` for the legacy choice; absent selector remains Kotlin for this release. Unknown values fail configuration. #62 implements the corresponding SDK/direct-driver choice, documentation and validation; the selector is a design contract, not an existing property. Use explicit selection in tests; do not choose based on Java presence, file extension or syntax. Keep the old build unchanged for legacy projects.
4. With DotNet selected, compilation/restore must not invoke Java, Gradle, koltc or dll2klib/KLIB projection, including during incremental builds. The packaged path gets all required metadata and reference/runtime stdlib from matching packages, not the repository or a local build cache. Include the frontend identity, version, options and resolved input fingerprints in the build's incremental invalidation; switching modes or target references must not reuse stale BIR or output. Unsupported MPP or other settings fail explicitly. No hidden fallback.
5. Keep the existing production gates and #46 benchmark gate. The new path gets its own required tests with a genuine Java-free environment. A source build of the complete package set may still require Java to build the inherited stdlib and legacy compiler.

### Stage B — 0.3.0 and later, language semantics

Production value/reference categories, linear/affine types and ownership go on the new frontend (#6–#11); lifetime and borrowing follow (#12–#14), resource obligations/effects thereafter. The bound model must expose stable symbol/value identity and a reusable CFG for fixed-point dataflow, not rely on source-order offsets to prove execution paths. Carry future verified semantic facts into BIR and metadata only through explicit contracts. #48 and its fixes are test evidence for this work; do not port the checker mechanically or add new production rules to the legacy frontend. Do not claim ownership safety until the corresponding feature is specified, implemented and validated.

### Stage C — stdlib bootstrap and default cutover (follow-up planning)

- Inventory the supported legacy feature corpus and necessary stdlib declarations, body/inline/default dependencies, upstream-alignment gates and toolchain packaging. Prioritize language constructs needed by the stdlib rather than full Kotlin compatibility for its own sake. Decide deliberately which upstream features are supported, adapted or excluded.
- Extend the .NET frontend, metadata producer and BIR contracts in bounded increments. Build reference/runtime stdlib from source without koltc; preserve the split between binding metadata and executable bodies, exact identities, tested semantics and upstream common-source alignment unless an accepted migration decision changes that requirement. Compare clean bootstrap against existing artifacts and validate consumers, including separate compilation and physical runtime linking.
- Retire any transitional declaration manifest when native producer metadata is sufficient. Remove KLIB projection from the new path; delete legacy koltc/dll2klib and Gradle only after no supported build depends on them. Keep grammar regeneration as a pinned explicit maintainer step; if complete removal of Java even from regeneration is required, separately evaluate a .NET-native generator or checked-in deterministic generation strategy.
- Before default cutover, require a published supported-language/compatibility matrix, migration instructions, full applicable correctness/negative/interop/IL/packaging gates, exact target metadata/identity parity, no silently unsupported semantics, and all original benchmark workloads passing the unchanged #46 criteria on the replacement default frontend. A clean .NET-only source bootstrap and SDK restore/compile/run must succeed without hidden JVM use; preserve any intentionally retained legacy path until an explicit retirement decision. Do not promise a cutover version before this evidence exists.

## Task handoff and tests

| Task | Deliverable / dependency |
|---|---|
| #59 | Parser, AST and diagnostics with source spans; reproducible .NET build; reject unimplemented ownership syntax in executable mode. |
| #60 | General target-aware metadata catalog and stable identities, validated direct import plus any documented bounded transitional artifact. Depends on the ADR; coordinate symbol interfaces with #59/#61. |
| #61 | Bound model, supported semantic rules, CFG and BIR emission; uses #59/#60; verify Fib, loop/array kernel, cross-file/project and external calls. |
| #62 | SDK selector, distribution, incremental inputs and required no-Java packaged-consumer lane, after the vertical slice is working. |
| #46 | Independent backend/stdlib performance gate; coordinate shared physical contracts and measure again on integration. |

Use unit tests for lexer/parser/AST, binder and control flow, negative tests for malformed input, unknown/ambiguous declarations, type mismatch, writes to val, invalid entry point, unsupported constructs and missing metadata. Use BIR schema/identity assertions, existing IL validation and executable checks; compare legacy/new outputs on deliberately shared semantics. Tests must prove errors are real diagnostic failures, not crashes, invalid IL, stale output, skipped work or fallback. Run the new packaged consumer lane with exact versioned packages from an isolated feed, clean intermediates, no checkout artifacts or Java available (verify executable absence and no alternate JVM invocation). Do not count skipped artifact-dependent tests as passed. Test switching frontend/compile-reference sets, and failures after a successful build.

## Release exit criteria

All are required before releasing 0.2.0:

- #46 passes all original five workloads independently with median elapsed-time and managed-allocation ratios to C# no greater than 1.00, equivalent idiomatic programs and controlled paired measurements. Preserve the original workload/checksum and no-unmeasured-native-allocation rules. Rust/C++-class performance remains the long-term goal.
- #59–#62 deliver the executable subset, including separate compilation, selected stdlib and ordinary CLR calls, and required diagnostics. The new path produces valid CIL and executes expected output from a packaged SDK on a genuine .NET-only consumer. No skipped required tests or silent fallback.
- On the supported shared subset, compare emitted code/allocation metrics and execution to the optimized legacy path and C# using matched workloads. No avoidable regression is accepted; demonstrate C# parity on the comparable new-path kernel rather than substituting it for #46's five original workloads.
- Existing full correctness, package and release gates remain green; document precise unsupported features and remaining JVM dependencies. No production linear-type guarantee or fully JVM-free toolchain is advertised in 0.2.0 solely on the strength of the prototypes.

Issue completion and release follow the [release process](release-process.md). Only the repository owner merges a milestone release into main.
