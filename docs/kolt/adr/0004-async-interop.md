# ADR 0004: Infer suspension and resume native coroutines from CLR tasks

Status: Proposed. Cross-thread resumption is required for the experiment. Production ABI and backend adoption remain open.

Related experiments [#104](https://github.com/AlexeyShirshov/kolt-lang/issues/104) and [#105](https://github.com/AlexeyShirshov/kolt-lang/issues/105). See the [English guide](../../guide/async.md) and [Russian guide](../../ru/guide/async.md).

## Context

A caller should be able to read data sequentially or start multiple CLR operations before waiting. Native code needs a way to yield without blocking a worker per outstanding request. A CLR task can complete before registration, during suspension or on another thread. We need an explicit lifetime contract at each boundary.

## Language decision under evaluation

- Declare `suspend` on bodyless suspending contracts. Infer the effect from resolved calls and await operations through the call graph to a fixed point, including recursive groups. Use declared function types for indirect calls. Propagate to the calling function only when it can itself suspend. Creating a callback or returning a task alone does not propagate the effect.
- Preserve explicit Kotlin suspend declarations. Inference for unmarked functions is a Kolt extension. Reject a suspending implementation of a synchronous contract. Export both inferred and declared effects in module metadata. Diagnose changes to a published effect as potential ABI breaks. A suspending entry point needs a host that drives it to completion.
- The frontend records these facts in BIR. Target lowering chooses the representation. The emitter must not reconstruct effects from names such as `ReadAsync`. This follows [ADR 0002](0002-dotnet-frontend.md).
- Direct CLR imports preserve `Task` and `ValueTask`. Kolt's `await()` adapter consumes one layer, yielding `T` or `Unit`. Preserve fault and cancellation as distinct outcomes. A CLR-facing suspending export can expose `Task<T>` or `Task`. Exact naming, generic ownership and ValueTask interop require separate validation.
- For managed CIL, evaluate [.NET Runtime Async](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/runtime-async) on supported targets. Its preview status and target requirements matter. Native machine code needs its own suspension mechanism.

## Native execution

1. **Native I/O.** Generate [LLVM coroutine IR](https://llvm.org/docs/Coroutines.html) directly. A [libuv file request](https://docs.libuv.org/en/v1.x/fs.html) provides completion. File work may use libuv workers. Keep loop-affine operations on the owning thread.
2. **Managed task.** Root the task in a managed adapter. If complete, consume its outcome immediately. Otherwise register a [continuation](https://learn.microsoft.com/en-us/dotnet/api/system.runtime.compilerservices.taskawaiter.oncompleted) without requiring a return to the original context. Do not poll, block a worker or create a Kolt thread pool. A continuation can run inline. [ConfigureAwait(false)](https://devblogs.microsoft.com/dotnet/configureawait-faq/) does not force migration.
3. **Handoff.** Keep a stable operation record alive for both sides. Publish the outcome and suspension acknowledgement independently with release/acquire synchronization. The caller of the native entry or resume function acknowledges suspension only after that function yields. Whichever side observes both facts claims the single resume right atomically. A completion during registration must never enter an executing frame. If registration fails, settle the operation once and revoke outstanding callbacks safely.
4. **Resume.** A managed continuation or existing CLR worker may call a native C ABI trampoline via [P/Invoke](https://learn.microsoft.com/en-us/dotnet/standard/native-interop/pinvoke). The trampoline validates the operation token and resumes the suspended LLVM frame. Pass plain values or rooted opaque handles across the ABI. Catch exceptions on their originating side. No managed exception may unwind through native frames. A loop-affine fallback can queue records and signal [uv_async_send](https://docs.libuv.org/en/v1.x/async.html). Drain the queue because signals can coalesce. This fallback alone cannot prove migration.
5. **Lifetime.** Preserve live values in stable storage. Reject unsupported stack borrows and thread-affine captures across migration. Exclusive loans remain live until the producer relinquishes access. Cancellation requests do not authorize freeing memory. Retire tokens, release roots and destroy the frame exactly once after all users have finished. Guard against stale callbacks and token reuse.

## Alternatives and consequences

Automatic waiting on every task would make composition with [WhenAny](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.task.whenany) awkward. Explicit suspension markers everywhere would make API changes visible but repeat information along every call chain. Returning all continuations to the original loop simplifies affinity but prevents general migration. Direct resumption requires synchronization and can occupy a CLR worker until the next yield. Measure this cost before adoption.

## Validation

- #104 isolates LLVM and libuv without Kolt or CLR. Compare direct and indirect calls at O0 and O2. Measure stack and persistent frame sizes separately, allocation behavior, cleanup and resume overhead.
- #105 must compile actual Kolt source. Demonstrate a pending task, progress while suspended, and the same coroutine executing on distinct live OS threads before and after await. Cover inline completion, registration races, errors, cancellation, concurrent completions and forced GC. Record resource counts and transition costs.
- Neither prototype alone establishes static ownership safety or production compatibility. Keep the self-hosting audit in #85 separate.
