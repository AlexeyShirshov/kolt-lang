# Kolt design principles

Status: design requirements and candidate mechanisms. Not a language specification.

These principles guide future design and implementation. An accepted ADR or specification must resolve concrete language rules. Existing DotKt semantics remain the current implementation until a checked change replaces them.

The diagrams below are conceptual illustrations of the planned guarantees. They do not specify accepted syntax, concrete memory representations or features already implemented.

## 1. Human-readable source, strict compiler

A reviewer should be able to understand business logic, ownership transfers and resource obligations without reconstructing hidden runtime behavior. Keep Kotlin-derived syntax where it supports that goal. Prefer inference for facts that can be proven unambiguously, and explicit syntax or contracts where they communicate important intent. An agent may handle complex reasoning; its output must still be reviewable.

The compiler must conservatively reject unverifiable operations in the checked subset. Unsupported behavior is not implicitly safe. Do not weaken a check to satisfy an agent or rely on prompts, tests alone, or naming conventions as a proof.

The intended development loop keeps the agent outside the trusted safety boundary. Human review remains necessary for business logic and design; compiler acceptance is not a proof of arbitrary program correctness.

```mermaid
flowchart TD
    H["Human: specify intent and review code"] --> A["Agent: write or revise code"]
    A --> S["Readable Kolt source"]
    S --> C["Compiler: verify static contracts"]
    C --> Q{"Contracts proven?"}
    Q -->|No| D["Actionable diagnostics"]
    D --> A
    Q -->|Yes| E["Lower and emit executable code"]
    S --> H
```

## 2. Avoid allocating before optimizing reclamation

Treat allocation elimination, memory layout and lifetime management as distinct optimizations. Value representations, inlining, specialization and borrowed views are candidates. Value semantics alone do not guarantee stack placement or zero boxing. Heap allocation must be identifiable; the location of physically stored data is a backend decision subject to the language contract.

Zero GC time alone is not evidence of fast execution: native allocation/free, reference counts, copies, synchronization and poor locality also incur costs. Optimize using measured workloads.

## 3. Ownership and borrowing

The planned checked model distinguishes ownership from temporary access. An ownership transfer changes who may consume a value; borrowing must not extend its lifetime or implicitly create another owner. Shared and exclusive mutable access must obey statically checked aliasing rules. Shared ownership, if supported, needs an explicit lifetime and reclamation policy; cycles and leak behavior must be specified.

For example, in abstract pseudocode (not Kolt syntax):

    owner = acquire()
    inspect(borrow owner)     // temporary access under a checked contract
    consume(move owner)       // transfer responsibility
    inspect(owner)            // must be rejected after transfer

A separately compiled callee may retain a reference only when its contract and verified lifetime permit that behavior. An annotation alone does not prove the implementation. Unknown external code must not receive unchecked access to owned storage under a safe contract.

Track control flow, branch joins, loops, partial moves and exceptional paths as required by the chosen model. Specify the semantics before adding syntax.

### Ownership transfer and temporary access

This example illustrates a single-owner model, not a finalized lifetime algorithm or syntax. The owner may be transferred or destroyed only when doing so is compatible with all outstanding borrows.

```mermaid
flowchart TD
    A["Acquire value"] --> O["Owner A"]
    O --> B["Borrow for a checked operation"]
    B --> R["Borrow ends"]
    B --> X["Retain borrow beyond its valid lifetime"]
    X --> XERR["Rejected by compiler"]
    R --> M["Move ownership"]
    M --> N["Owner B"]
    M --> OLD["Use moved-from Owner A"]
    OLD --> ERR["Rejected by compiler"]
    N --> F["Consume or transfer value"]
    F --> Z["Ownership obligation discharged or transferred"]
```

For shared and mutable borrowing, the candidate Rust-inspired rule is multiple compatible read-only borrows or one exclusive mutable borrow, with the exact aliasing and lifetime rules still to be specified.

## 4. Resource obligations

Use a consistent model for memory and non-memory resources. Some resources have a simple destruction operation; others have a protocol, such as commit or rollback before releasing a transaction. Define ownership transfer, consumption, typestate where needed, and cleanup behavior on supported error paths.

Memory safety and leak freedom are different properties. The design must explicitly state which leaks and incomplete obligations are rejected, which are outside the checked subset, and how abort/nontermination are treated. Decide explicit consumption versus compiler-generated cleanup by resource type and contract, not by assuming a particular destructor syntax.

### Example: a transaction obligation

A resource can have a protocol beyond simply releasing memory. The following illustrative state machine assumes a transaction must be finalized before its resource obligation is discharged. The real adapter must specify the effects of failures during commit, rollback and cleanup.

```mermaid
flowchart TD
    A["Acquire transaction"] --> B["Active transaction"]
    B -->|Success path| C["Commit"]
    B -->|Error path| R["Rollback or specified recovery"]
    C --> F["Finalize and release as required"]
    R --> F
    F --> D["Obligation discharged"]
    B -->|Exit without transfer or cleanup| X["Unresolved obligation: reject"]
    D -->|Use consumed transaction| Y["Invalid resource use: reject"]
```

## 5. Allocation effects and observable cost

Investigate a static effect system for managed allocations, native allocations and other relevant operations. Candidate contracts such as noalloc and nogc are placeholders until their exact scope is specified.

A no-allocation contract must account for transitive calls, boxing, closures, generics, virtual dispatch, error paths and unknown external effects. Compiler/JIT initialization and runtime allocations must be addressed in the scope of the guarantee. Unknown effects require rejection, a narrower contract or an explicitly trusted boundary.

A no-managed-allocation method does not imply a GC-free process, and neither contract by itself guarantees that another thread cannot trigger a GC pause. Document and test what the contract actually guarantees.

### Transitive allocation checking

The proposed checker must account for the complete contract of a call, not only the allocations visible in the caller's source. The example below shows a candidate no-dynamic-allocation contract within its specified verification scope.

```mermaid
flowchart TD
    A["Function requesting noalloc"] --> B["Inspect direct operations"]
    A --> C["Inspect reachable call effects"]
    B --> J["Combine allocation effects"]
    C --> J
    J --> Q{"All effects proven allocation-free?"}
    Q -->|Yes| P["Accept checked contract"]
    Q -->|No or unknown| F["Reject or require a narrower or trusted contract"]
```

The same approach could distinguish managed allocations from native allocations, but their exact effect definitions and trust rules remain open.

## 6. Checked and managed boundaries

.NET compatibility is useful but not a reason to relax ownership. Managed references cannot be stored as untracked raw pointers in native storage and assumed to remain valid. Evaluate suitable representations, handles, copying, pinning and adapters with precise lifetime contracts.

The safe subset must not silently pass owned memory or nonescaping borrows to arbitrary foreign code. Imports, exports, callbacks and separate compilation need explicit, validated contracts or a clearly marked unsafe/trusted boundary. Document all trusted components and their obligations.

### Interoperability trust boundary

The checked model must remain sound even if an ordinary .NET library retains references or invokes callbacks later. The boundary below describes the intended policy, not an existing Kolt runtime or a fixed adapter ABI.

```mermaid
flowchart TD
    subgraph K["Proposed checked Kolt subset"]
        O["Owned values and native storage"]
        B["Lifetime-checked borrows"]
        O --> B
    end
    subgraph I["Explicit interop boundary"]
        V["Verified contracts or trusted adapters"]
        U["Unsupported or unsafe escape"]
    end
    subgraph N["Existing managed .NET"]
        L["BCL and third-party assemblies"]
        G["Managed heap and GC"]
        L --> G
    end
    B -->|"Only with valid lifetime contract"| V
    O -->|"Copy or explicitly managed conversion"| V
    V <-->|"Controlled interop"| L
    B -->|"Unverified retention or escape"| U
    U --> X["Reject in safe code"]
```

A trusted adapter is part of the safety assumptions, not automatically a verified library implementation. Keeping native storage outside the managed heap also does not prevent process-wide GC pauses if managed code is present.

## 7. Compiler and runtime responsibilities

The compiler proves the static guarantees and lowers accepted programs. Runtime checks may still be necessary for bounds, dynamic behavior or external inputs; they must be part of the stated contract, not hidden surprises. Avoid production ownership-tracking overhead when static proofs suffice.

Preserve the inherited division of responsibility between frontend, BIR, CLR lowering and IL emission until an accepted design establishes a different contract. The frontend must not invent physical CLR representations, and the IL emitter must not reconstruct missing source-level lifetime facts. Carry required semantic information across lowering and module boundaries.

Do not assume ordinary CLR objects can be manually freed. Explore CLR value representations and native allocation before considering a runtime fork. Keep the full GC-free runtime question separate from reducing managed allocations.

### Compiler and execution architecture

Solid links show the inherited DotKt compilation path. Dashed links identify proposed Kolt responsibilities or targets that still require design and validation. The exact location of the checks, the IR representation and the runtime integration are intentionally not fixed.

```mermaid
flowchart TD
    S["Kotlin-derived source"] --> F["Kotlin frontend / IR"]
    F --> B["BIR"]
    B --> L["bir2cir: CLR lowering"]
    L --> C["CIR"]
    C --> E["ilemit: CIL emission"]
    E --> J[".NET / CoreCLR JIT"]
    E -.-> N["NativeAOT: validate feasibility"]
    V["Proposed static ownership, lifetime, resource and effect verification"]
    F -.-> V
    V -.->|"Preserve verified facts through lowering"| L
    V -.-> D["Compile-time diagnostics"]
    J -.-> M["Candidate native storage and deterministic cleanup"]
    N -.-> M
```

See the [inherited compiler architecture](../architecture.md) for the actual stage responsibilities and [ADR 0001](adr/0001-dotkt-and-dotnet.md) for the agreed foundation. The proposed checks are logical compiler responsibilities; the diagram does not prescribe a new standalone compiler phase.

## 8. Evidence and agent workflow

Every new guarantee requires positive tests and compile-fail tests, including adversarial escape and error-path cases. Verify relevant emitted IL and measure allocation effects and performance in controlled configurations. Use stable diagnostic codes, source spans, and explanations suitable for both human review and agent feedback.

Track architecture decisions in [ADRs](adr/README.md). Follow the [roadmap](roadmap.md) and issue dependencies. Do not silently expand an issue into unapproved implementation work or present proposed capabilities as current functionality.
