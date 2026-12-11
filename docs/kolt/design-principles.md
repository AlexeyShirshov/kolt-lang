# Kolt design principles

Status: design requirements and candidate mechanisms. Not a language specification.

These principles guide future design and implementation. An accepted ADR or specification must resolve concrete language rules. Existing DotKt semantics remain the current implementation until a checked change replaces them.

## 1. Human-readable source, strict compiler

A reviewer should be able to understand business logic, ownership transfers and resource obligations without reconstructing hidden runtime behavior. Keep Kotlin-derived syntax where it supports that goal. Prefer inference for facts that can be proven unambiguously, and explicit syntax or contracts where they communicate important intent. An agent may handle complex reasoning; its output must still be reviewable.

The compiler must conservatively reject unverifiable operations in the checked subset. Unsupported behavior is not implicitly safe. Do not weaken a check to satisfy an agent or rely on prompts, tests alone, or naming conventions as a proof.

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

## 4. Resource obligations

Use a consistent model for memory and non-memory resources. Some resources have a simple destruction operation; others have a protocol, such as commit or rollback before releasing a transaction. Define ownership transfer, consumption, typestate where needed, and cleanup behavior on supported error paths.

Memory safety and leak freedom are different properties. The design must explicitly state which leaks and incomplete obligations are rejected, which are outside the checked subset, and how abort/nontermination are treated. Decide explicit consumption versus compiler-generated cleanup by resource type and contract, not by assuming a particular destructor syntax.

## 5. Allocation effects and observable cost

Investigate a static effect system for managed allocations, native allocations and other relevant operations. Candidate contracts such as noalloc and nogc are placeholders until their exact scope is specified.

A no-allocation contract must account for transitive calls, boxing, closures, generics, virtual dispatch, error paths and unknown external effects. Compiler/JIT initialization and runtime allocations must be addressed in the scope of the guarantee. Unknown effects require rejection, a narrower contract or an explicitly trusted boundary.

A no-managed-allocation method does not imply a GC-free process, and neither contract by itself guarantees that another thread cannot trigger a GC pause. Document and test what the contract actually guarantees.

## 6. Checked and managed boundaries

.NET compatibility is useful but not a reason to relax ownership. Managed references cannot be stored as untracked raw pointers in native storage and assumed to remain valid. Evaluate suitable representations, handles, copying, pinning and adapters with precise lifetime contracts.

The safe subset must not silently pass owned memory or nonescaping borrows to arbitrary foreign code. Imports, exports, callbacks and separate compilation need explicit, validated contracts or a clearly marked unsafe/trusted boundary. Document all trusted components and their obligations.

## 7. Compiler and runtime responsibilities

The compiler proves the static guarantees and lowers accepted programs. Runtime checks may still be necessary for bounds, dynamic behavior or external inputs; they must be part of the stated contract, not hidden surprises. Avoid production ownership-tracking overhead when static proofs suffice.

Preserve the inherited division of responsibility between frontend, BIR, CLR lowering and IL emission until an accepted design establishes a different contract. The frontend must not invent physical CLR representations, and the IL emitter must not reconstruct missing source-level lifetime facts. Carry required semantic information across lowering and module boundaries.

Do not assume ordinary CLR objects can be manually freed. Explore CLR value representations and native allocation before considering a runtime fork. Keep the full GC-free runtime question separate from reducing managed allocations.

## 8. Evidence and agent workflow

Every new guarantee requires positive tests and compile-fail tests, including adversarial escape and error-path cases. Verify relevant emitted IL and measure allocation effects and performance in controlled configurations. Use stable diagnostic codes, source spans, and explanations suitable for both human review and agent feedback.

Track architecture decisions in [ADRs](adr/README.md). Follow the [roadmap](roadmap.md) and issue dependencies. Do not silently expand an issue into unapproved implementation work or present proposed capabilities as current functionality.
