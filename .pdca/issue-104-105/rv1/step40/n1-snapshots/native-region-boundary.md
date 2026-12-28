# Step 40 — admissible native-region boundary (sample)

This document describes the boundary *chosen for this sample*. It does not describe, and does not prove, a general automatic partitioner, eligibility checker, or lend contract.

## The sample

`samples/mixedsync.kolt` (actual Kolt source, compiled by
`compiler/kolt_mixed_native.py`):

```kotlin
import InteropProbe.SyncProbe

fun kernel(seed: Int): Int {
    val mid = SyncProbe.Adjust(seed)
    return mid * 2 + 5
}

fun caller(seed: Int): Int {
    return kernel(seed)
}
```

## Inside the admissible native region (executed as generated LLVM)

Everything the generated synchronous kernel (`@caller` / `@kernel` in
the LLVM IR) executes directly:

- straight-line `Int` arithmetic over parameters, locals and `i32`
  literals (`+`, `-`, `*`, unary `-`, parentheses) — e.g. `mid * 2 + 5`;
- calls to other `Int` functions defined in the same Kolt program
  (`caller` calls `kernel`), acyclic;
- the single explicit adapter call shape `SyncProbe.Adjust(expr)`,
  lowered by the compiler to the generated transition stub
  `@kolt_mixed_adjust_transition`, which calls the managed callback
  pointer registered through the generated setter
  `@kolt_mixed_set_adjust_callback`.

The native continuation after the callback is generated code: the IR
calls `@kolt_mixed_trace(2, mid)` immediately after the transition
returns, then evaluates `mid * 2 + 5` and traces/returns the result.
The final value is therefore computed in native code from the value
the callback returned, in the same synchronous call.

## Outside the region — available only through an explicit adapter

The following are *not* in the native region of this sample and are
rejected by the compiler (`unsupported`, exit 1, no output) when they
appear in the Kolt source: `await`/`suspend`/coroutines and `Task`
types; references to managed objects, allocation/GC-object access;
string or IO operations; exceptions/try/catch; control flow
(`if`/loops); `lend`/`lend mutable`; and any managed member other
than the one metadata-bound adapter declaration
`InteropProbe.SyncProbe.Adjust(int): int`.

Such managed operations are available in this architecture only
through an *explicit adapter*: a declaration bound by compiler-checked
metadata (the inspector-produced descriptor of the actual
`InteropProbe.dll`), implemented on the managed side by the host
callback registered with the generated stub (the host adapter delegates
to the fixture's `SyncProbe.Adjust`). Adding a new adapter operation
means adding a new bound declaration and a new generated stub — the
compiler does not infer, partition, or check eligibility of arbitrary
managed code, and this sample makes no such claim.

## Transition shapes

- **managed → native (link 1→2):** ordinary P/Invoke. The managed
  caller in the generated host IL calls the exported native `caller`
  via `[DllImport("libmixedsync.so", EntryPoint="caller",
  CallingConvention=Cdecl, SuppressGCTransition=false)]` — explicitly
  not suppressing the GC transition.
- **native → managed (link 2→3):** reverse P/Invoke. The generated
  transition stub calls a Cdecl unmanaged function pointer that the
  host obtained with `Marshal.GetFunctionPointerForDelegate` for its
  rooted `AdjustCallback` delegate and registered through the
  generated setter. The delegate is rooted in a static field.
- **native continuation (link 3→4):** the generated kernel resumes
  (in the same synchronous activation, same OS thread) and consumes
  the returned `mid` in `mid * 2 + 5`.
- **native → managed return (link 4→5):** the P/Invoke returns the
  final `Int` to the original managed caller, which observes and
  asserts it.

## Non-claims

Timing comparisons per #62 (with/without forced blocking GC),
`lend`/`lend mutable`, full eligibility checking, exception
containment on failure paths, concurrent ABA safety, and cleanup
safety under forced GC are **not** claimed or measured by this step.
