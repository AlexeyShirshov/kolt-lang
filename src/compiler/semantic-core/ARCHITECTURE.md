# Architecture evaluation (A-02) — Kolt semantic core at `7c3ffa76`

Step-16 observation and documentation only. No semantics, engine, IDE/LSP,
incremental implementation or backend change is made or claimed here.
Every statement below is bound to code operating at
`release/0.2.0@7c3ffa7646cffa9c7fcc3f46d525fab5e2548280` (accepted Step 15),
not to ADR intentions. File:line references are to that revision.

Evidence for this evaluation (full logs under `.pdca/issue-61/rv1/step-16/`):

- `S16-R02c-static-architecture-probe.log` — static inventory and negative
  searches (no session class, no concurrency primitives, exactly two cache
  fields, phase order, layer-import checks), exit 0, 25 PASS. Retained
  failed probe runs `S16-R02`/`S16-R02b` had probe-script bugs only.
- `S16-R03b-run-sh.log` — existing semantic-core gate
  `tests/semantic-core/run.sh`, exit 0 GREEN (54 cases, tripwire clean;
  `S16-R03` retained: JAVA_HOME unset in the spawning shell).
- `S16-R04-run-stage1.log` — stage-1 gate `run-stage1.sh`, exit 0 GREEN,
  including ref-order-identical model+BIR and refusal-without-artifact cases.
- `S16-R05-determinism-probe.log` — focused determinism probe: repeat,
  reversed input order and reversed 170-reference order all produce
  byte-identical model stdout and BIR (`main.bir.json` sha256 `5ebda362…`,
  `math.bir.json` sha256 `62014bc2…` in all four runs).

## S-16.1 Boundaries on the accepted revision

### Who owns state, and for how long (session lifetime)

There is **no explicit session object**. Ownership is implicit and layered:

1. **Process / CLI invocation** — `Main.kt:819` `main()` parses
   `--compile-refs` / `--emit-bir` / `--emit-bir-dir`, reads every input file
   fully into memory (`Main.kt:898-904`), then makes exactly one call
   `analyzeSources(inputs, compileReferencePaths)` (`Main.kt:905`). The
   process is the session: one-shot, single compilation, then exit.
2. **One `AstBinder` per compilation** — `analyzeSources` constructs a fresh
   `AstBinder` and discards it after `bind()` returns
   (`AstBinder.kt:2248-2251`). All mutable working state lives on that
   instance: diagnostics, current file path/text, module function/package
   tables, used-declaration lists, the two resolution caches and the
   definite-assignment lists (`AstBinder.kt:67-89`). Nothing survives into a
   second compilation; there is no cross-compilation reuse.
3. **Per-body transient state** — each function body gets a fresh parameter
   scope/tower and resets definite-assignment state
   (`AstBinder.kt:1011-1027`); branch binding snapshots and merges those
   lists (`AstBinder.kt:1189-1245`).

Consequence: an `AstBinder` instance is **not thread-safe and not reentrant**
(mutable `currentSourcePath`/`currentSourceText`/`currentFileState` fields,
`AstBinder.kt:72-74`). The headers already record this omission:
"session-dependent scope copying are omitted" (`FirScope.kt:8-9`),
"FIR sessions are omitted" (`FirImportScope.kt:16-17`), and the symbol
model omits "lazy resolve phases" (`Symbols.kt:10-11`).

### Inputs and semantic facts at each boundary

| Boundary | Inputs available there | Facts produced / available |
|---|---|---|
| CLI → binder | `List<SourceInput>` (path + full text, read by `Main`), `compileReferencePaths` (explicit `;`-separated paths, `Main.kt:871-882`) | — |
| Admission (#59 AST) | source text + path per file, in path-sorted order (`AstBinder.kt:244-263`, `566`) | typed `SourceFile` via `KoltFrontend.CheckExecutable` (`AstBinder.kt:572`); any admission diagnostic aborts the whole compilation with `BindResult(null, …)` (`AstBinder.kt:599-601`). No partial model. |
| Signature pass | all files' `FunctionDecl` ASTs | module-wide function symbols with span-bound deterministic ids `kolt-source-v1:<path>#<logicalName>@<start>:<length>` (`AstBinder.kt:890-891`); cross-file duplicate detection by logical name + parameter types (`AstBinder.kt:624-649`). Forward/recursive/cross-file calls therefore resolve to exact declarations independent of input order. |
| Import / metadata | each file's import ASTs, module packages, exact reference paths | per-file bindings classified source / stdlib / Kolt-library-metadata / CLR (`AstBinder.kt:651-753`); CLR families resolved in one bulk scan (`resolveClrImports`, `AstBinder.kt:755-756`; `ClrMetadata.kt:412`); stdlib and Kolt-library families resolved on demand per `package|name` and cached (`AstBinder.kt:334-354`); `kotlin.IntArray` facts loaded lazily on first use (`AstBinder.kt:164-168`). Metadata is read with `PEReader`/`MetadataReader` only — imported code is never loaded or executed (`ClrMetadata.kt:427-431`). |
| Body resolution | bound signatures of **all** files, per-file import bindings + `FirImportScope`, parameters in a fresh local scope, tower of local scopes | bound statements/expressions with resolved declaration identity, logical type on every expression (`Model.kt:17-20`), spans, and flow facts (`canCompleteNormally`, `Model.kt:164-169`, computed by `ReturnTypeChecker.kt:44-74`). Name lookup walks scopes innermost-first (`TowerDataElementsForName.kt:41-57`); call selection order is declared → source import → stdlib import → metadata import → CLR candidates → `IntArray` → default `kotlin.io` (`AstBinder.kt:2102-2215`), refusing when there is not exactly one applicable declaration. |
| Bound model | — | `BoundCompilation(files, stdlibFunctions, metadataFunctions)` (`Model.kt:206-210`): files with functions/imports (`Model.kt:196-204`), used stdlib/metadata declarations actually selected, diagnostics. Model, binder and importer reference no BIR/CIR types (probe `S16-R02c`); only the CLI adapter `Main.kt:13` imports the bridge entry point. |
| Bridge | one `BoundFile` at a time via `emitBir(model, outputPath)` (`BirAdapter.kt:507`; called from `Main.kt:915`, `936` only after a fully successful bind) | BIR JSON carrying already-selected identities verbatim: source `declarationId`, carrier `declarationId` for stdlib/metadata calls, `nativeMethodKey` = selected `clrDeclarationKey` for CLR calls (`BirAdapter.kt:313`, `357`, `383`, `420`), IntArray declaration ids (`BirAdapter.kt:304`). The bridge performs no resolution, no flow analysis and no lowering (`BirAdapter.kt:19-22`). |

There is **no separate dependency-analysis phase or dependency-graph
output**. The closest records are the per-file import bindings in the model
and the `usedStdlibFunctions`/`usedMetadataFunctions` accumulations
(`AstBinder.kt:80-83`, emitted in `BoundCompilation`). Which entity a fact
depends on is implicit in the binder's control flow, not reified.

### Fitness for future incremental queries without a second engine

Usable seams (same binder/model/importers, no parallel engine needed):

- `analyzeSources(inputs, referencePaths)` is a clean whole-compilation
  entry point (`AstBinder.kt:2248`); a future session facade can own a set
  of `SourceInput`s and re-invoke it per snapshot.
- Admission is isolated per file (`CheckExecutable` in the first loop), and
  the metadata importers are pure functions of explicit reference paths
  (`resolveClrImports`, `ClrMetadata.kt:412`; `resolveStdlibFunctionFamily`,
  `StdlibMetadata.kt:940`; `resolveMetadataFunctionFamily`,
  `KoltLibraryMetadata.kt:259`; `resolveIntArrayDeclarations`,
  `StdlibMetadata.kt:477`) — natural session-level cache units.
- Stable fact keys already exist: span-bound source declaration ids,
  producer carrier ids, and `identityKey`/`clrDeclarationKey`
  (`ClrMetadata.kt:65-67`, `162-190`), so a future fact cache has keys to
  build on.
- The bound model is consumable directly by non-BIR clients; the bridge is
  the only BIR-aware file (`BirAdapter.kt:1-23`).

Gaps that future incremental work must close inside this same core:

- no session/snapshot object, version or identity for a compilation state;
- `bind()` is all-or-nothing (any diagnostic ⇒ `compilation == null`,
  `AstBinder.kt:876-879`) — no partial model for editor scenarios;
- no per-file/per-declaration entry point: every body is always bound;
- binder state is monolithic and mutable, so one instance cannot serve
  concurrent queries;
- metadata references are re-scanned per uncached family resolution;
- no dependency graph or invalidation: correctness today relies on full
  rebind per invocation.

Boundary warts found by observation (knowledge, not defects of the slice):

- Assembly-level coupling: `Main.kt` (the CLI adapter inside the semantic
  sources) imports `Kolt.Bridge.emitBir` (`Main.kt:13`). File-level
  layering is intact — model/binder/importers never import the bridge
  (probe `S16-R02c`) — but the assembled core depends on the bridge file.
- Snapshot defence: `BoundFile`/`BoundCompilation` expose the very
  `MutableList` instances built during binding (`Model.kt:196-210`,
  constructed `AstBinder.kt:862-879`); a future snapshot API must copy or
  freeze them before handing them out.

## S-16.2 Evaluation of the listed techniques

| Technique | Status on `7c3ffa76` | Basis (evidence) | Trade-off / reason for deferral in this slice |
|---|---|---|---|
| Phased and on-demand resolution | **Partial** | Explicit phases in `bind()`: admission → signatures → imports → CLR bulk resolution → bodies (`AstBinder.kt:565-879`, order verified by probe `S16-R02c`). On-demand elements: name lookup by name during body binding; stdlib/metadata family resolution per import, cached (`AstBinder.kt:334-354`); lazy IntArray loading (`AstBinder.kt:164-168`). | Deferred: per-declaration lazy resolve phases (explicitly omitted, `Symbols.kt:10-11`) and query-driven demand. All bodies are always bound; fine for a one-shot compiler slice, not yet for editor latency. |
| Queryable semantic facts | **Partial** | Facts exist as data after a whole bind: resolved symbols/types/spans on every `Bound*` node (`Model.kt:17-210`), flow fact `canCompleteNormally`, import bindings, used-declaration lists. | No query API and no fact cache keyed by declaration: consumers walk the model (the CLI prints it, `Main.kt:667-790`), and resolution re-scans candidate lists per call (`AstBinder.kt:265-275`, `2122-2163`). A query layer can be added over `BoundCompilation` without a second engine. |
| Immutable snapshots and structural sharing | **Partial** | Scope/tower values are functionally immutable: `storeVariable`/`storeFunction`/`addLocalScope` return new objects and never mutate the receiver (`FirLocalScope.kt:18-38`, `FirTowerDataContext.kt:17-40`); model classes expose only `val` fields (`Model.kt`, `Symbols.kt` — the only `var`s are method locals, probe `S16-R02c`). | No snapshot/version identity, no persistent collections: stores copy lists (O(n) per store), and the model hands out live `MutableList`s (see wart above). Sharing exists only as shared scope/symbol objects inside one compilation. |
| Session ownership | **Absent (implicit)** | No session class anywhere (probe `S16-R02c`: the only two `session` mentions are the omission notes `FirScope.kt:9`, `FirImportScope.kt:16`). Lifetime = one process invocation owning one discarded `AstBinder` (`Main.kt:819-905`, `AstBinder.kt:2248-2251`). | Deferred deliberately for the bounded slice: single-shot CLI compilation needs no session. A future session must wrap `AstBinder` (or its successor) and own inputs, references, caches and diagnostics explicitly. |
| Dependency tracking and invalidation | **Absent as mechanism; partial records** | No invalidation/dirty/dependency-graph code (probe `S16-R02c` negative search). Records that exist: per-file import bindings with spans/targets in the model (`Model.kt:171-204`) and used-declaration accumulations (`AstBinder.kt:80-83`). | Deferred: with no reuse across compilations there is nothing to invalidate — full rebind is the (trivially sound) strategy. Presence of dependency records must not be read as invalidation support. |
| Cache reuse | **Partial (minimal, intra-compilation)** | Exactly two field caches: stdlib and Kolt-library family resolutions keyed `package|name` (`AstBinder.kt:81-83`, `334-354`), plus the lazy one-shot IntArray resolution (`AstBinder.kt:75-77`, `164-168`) and candidate de-duplication by `identityKey` (`ClrMetadata.kt:328-338`). | No cross-compilation cache and no reader cache: each uncached family resolution re-opens and re-scans every reference (`StdlibMetadata.kt:951`, `KoltLibraryMetadata.kt:268`); CLR bulk scans all references once per `bind()`. Caches die with the `AstBinder` instance. |
| Deterministic parallel processing of independent work | **Determinism applied; parallelism absent** | Deterministic: inputs sorted by path (`AstBinder.kt:244-263`), span-bound ids, candidate de-duplication, ambiguity refused instead of order-picked; probe `S16-R05` shows byte-identical model+BIR under repeat, reversed inputs and reversed references, and `S16-R04` GREEN includes the same order-independence assertions. Parallelism: no Thread/Task/async/Parallel/Concurrent primitive anywhere (probe `S16-R02c`); all loops are sequential `while`s over one mutable binder. | Deferred: parallelising would require removing shared mutable binder state first. Determinism ≠ parallel execution — only the former is claimed. Sequential full-rebind cost is the accepted trade-off of this slice. |

No technique above is claimed beyond its evidence: partial application is
recorded as partial (dependencies recorded ≠ invalidation; deterministic ≠
parallel; two intra-compilation caches ≠ cache reuse across compilations;
immutable scope stores ≠ snapshot system).

## What this does and does not close

This document establishes, on the accepted revision, where the boundaries
actually are and how each listed technique stands, with the deferral reason
for each gap. It does not by itself implement a session, snapshot,
invalidation or query layer, and it makes no claim about A-09, the #46
gate, or performance.
