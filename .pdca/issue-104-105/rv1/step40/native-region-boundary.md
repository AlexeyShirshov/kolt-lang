# Step 40 — admissible native-region boundary (sample, corrected n=2)

This document describes the boundary *chosen for this sample*. It does not describe, and does not prove, a general automatic partitioner, eligibility checker, or lend contract. Its transition description was corrected at n=2 to match the executed artifact metadata exactly (CHECK key `105-mixed-sync-boundary-dllimport-mismatch`).

## The sample

`samples/mixedsync.kolt` (actual Kolt source, compiled by
`compiler/kolt_mixed_native2.py`):

```kotlin
import InteropProbe.SyncProbe

@native
fun kernel(seed: Int): Int {
    val mid = SyncProbe.Adjust(seed)
    return mid * 2 + 5
}

@managed
fun managedCaller(seed: Int): Int {
    return kernel(seed)
}
```

Every function declares its region. `@managed` functions are compiled
to managed IL; `@native` functions are compiled to the synchronous
LLVM kernel. The n=1 form, in which the managed caller was handwritten
C# in the host, is superseded (CHECK key
`105-mixed-sync-managed-caller-not-from-kolt`; n=1 snapshots preserved
under `n1-snapshots/`).

## Generated managed caller (provenance)

The compiler emits `build/generated/ManagedCaller.cs` (and
`MixedGenerated.csproj`) from the `@managed` function. The generated
assembly `MixedGenerated.dll` contains
`MixedGenerated.ManagedCaller.managedCaller`. The handwritten host
only loads and invokes that generated entry and registers the adapter
callback; it contains no P/Invoke of the native kernel and does not
implement the managed caller. Provenance evidence:
`logs/generated-managed-source.log` (generated sources with hashes),
`logs/il-inspector-generated.log` (the generated assembly: the
`managedCaller` IL calls the `Native_kernel` P/Invoke) and
`logs/il-inspector-host.log` (`Program.Main` IL calls
`MixedGenerated.ManagedCaller.managedCaller` and contains no
kernel P/Invoke of its own).

## Transition shapes (exact executed metadata)

- **managed → native (links 1→2).** The generated managed caller
  contains exactly this declaration (verbatim from
  `build/generated/ManagedCaller.cs`):

  ```csharp
  [DllImport("libmixedsync.so", EntryPoint = "kernel", CallingConvention = CallingConvention.Cdecl)]
  [UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]
  private static extern int Native_kernel(int seed);
  ```

  `DllImportAttribute` has no `SuppressGCTransition` named argument,
  and none is present in the generated source or claimed here. The
  only call-convention attribute applied is `CallConvCdecl`; the
  suppress-GC-transition callconv type does not appear in the
  generated source or in the IL attribute dump. Inspector evidence
  (`logs/il-inspector-generated.log`): `DllImportAttribute` with
  `EntryPoint=kernel`, `CallingConvention=2` (Cdecl), and
  `UnmanagedCallConvAttribute` with `CallConvs=[CallConvCdecl]`.
  This is ordinary P/Invoke without GC-transition suppression.
- **native → managed (link 2→3).** Reverse P/Invoke: the generated
  transition stub `@kolt_mixed_adjust_transition` calls the Cdecl
  unmanaged function pointer registered through the generated setter
  `@kolt_mixed_set_adjust_callback`
  (`Marshal.GetFunctionPointerForDelegate` of the host's rooted
  `AdjustCallback` delegate, which delegates to the fixture's
  `SyncProbe.Adjust`).
- **native continuation (link 3→4).** The generated kernel resumes
  in the same synchronous activation (same OS thread) and consumes
  the returned `mid` in `mid * 2 + 5`; the IR order is transition
  return, continuation trace carrying `mid`, then `mul`/`add`.
- **native → managed return (link 4→5).** The P/Invoke returns the
  final `Int` to the generated managed caller, which traces LINK5
  and returns it to the loader/original managed caller, which
  observes and asserts it.

## Inside the admissible regions (executed as generated code)

- **Native region** (`@native`): straight-line `Int` arithmetic over
  parameters, locals and `i32` literals (`+`, `-`, `*`, unary `-`,
  parentheses) — e.g. `mid * 2 + 5`; calls to other `@native`
  functions in the same Kolt program; and the single explicit
  adapter call shape `SyncProbe.Adjust(expr)`, lowered to the
  generated transition stub.
- **Managed region** (`@managed`): exactly one whole-return call
  forwarding its own parameters in order to a `@native` function.
  Generated from this shape is the managed caller (`LINK1`, the
  P/Invoke above, `LINK5`). Locals, arithmetic and adapter calls
  inside `@managed` are rejected by the compiler in this subset.

## Outside the regions — available only through an explicit adapter

Rejected by the compiler (`unsupported`, exit 1, no IR and no
generated managed source) when they appear in the Kolt source:
unannotated functions; `await`/`suspend`/coroutines and `Task`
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

## Non-claims

Timing comparisons per #62 (with/without forced blocking GC),
`lend`/`lend mutable`, full eligibility checking, exception
containment on failure paths, concurrent ABA safety, and cleanup
safety under forced GC are **not** claimed or measured by this step.
