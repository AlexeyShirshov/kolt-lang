# DO report — Step 40 corrective n=2 (N=40/r=1/n=2/3)

Candidate frozen for recheck; no verdict claimed by DO.
Full evidence: `observation-step40.md`; boundary: `native-region-boundary.md`;
CHECK r1: `check-report-step40-r1.md`; n=1 snapshots: `n1-snapshots/`.

## Changed (corrective, task-owned under step40/)

- `samples/mixedsync.kolt` — two-region sample: `@native kernel`
  (Adjust then `mid * 2 + 5`) and `@managed managedCaller`
  (whole-return `kernel(seed)`); probes updated/added
  (`u-unannotated`, `u-managed-adjust`, `u-managed-nontail`).
- `compiler/kolt_mixed_native2.py` — successor compiler generating
  BOTH the LLVM native kernel/transition stub AND the C# managed
  caller (`build/generated/ManagedCaller.cs` + csproj) from the
  Kolt sample; n=1 compiler preserved unchanged in snapshots.
- `host/Program.cs` + `MixedHost.csproj` — loader/adapter
  environment only: registers the reverse callback, invokes
  `MixedGenerated.ManagedCaller.managedCaller(seed)`, asserts the
  result; no kernel P/Invoke, no `NativeCaller`.
- `native-region-boundary.md` — transition description corrected
  to exact executed metadata (DllImport EntryPoint/CallingConvention
  + UnmanagedCallConv CallConvCdecl; no absent argument claimed).
- `run_step40_n2.py`, `verify_step40_n2.py`,
  `corrective_open40_n2.py`, `preserve_n1_40.py`,
  `fix_n2_first40.py`, `check-report-step40-r1.md` (pinned CHECK),
  regenerated `build/**` (descriptor, capability, IR, generated
  sources/dll, library, host dll) and `logs/**`.

## Completed actions / evidence (logs under step40/logs/)

- Runner `run_step40_n2.py` exit 0, `failures=[]`: fixture/
  inspector/generated/host builds exit 0; descriptor blob
  `00010808`; 8 probes exit 1 with no IR and no generated managed
  source; compile/opt-verify/llc/gcc-link exit 0
  (`libmixedsync.so` sha256
  `c43a509e1701718386627f0bb61db4c00a3046983b227979e47a3cf08f0da9a4`);
  generated IL: `managedCaller` calls `Native_kernel` P/Invoke
  EntryPoint=kernel Cdecl/CallConvCdecl, no suppress callconv;
  host IL: Main calls only the generated entry, no kernel
  EntryPoint/NativeCaller; runs seed7 (7→22→49) and seed1000
  (1000→3001→6007) through the generated caller, one process/
  one thread each, callback=fixture=1, traceCalls=5; usage
  negatives exit 2.
- `collect_compat40.py` exit 0 PASS (HEAD + cumulative from
  task-start `a35bd10c…`, tracked delta only under `.pdca/`).
- `verify_step40_n2.py` exit 0, 150/150 PASS.
- Preserved failures: n=1 `logs/first-failed*/`; n=2 first attempt
  in `logs/first-failed-n2/` (NETSDK1022 duplicate Compile items
  in generated csproj + 63-char pin; fixed by
  `fix_n2_first40.py` with `EnableDefaultCompileItems=false`).
- Pinned LLVM 14 + recorded `LD_LIBRARY_PATH`, dotnet 10.0.401,
  gcc 11.4.0, target x86_64-pc-linux-gnu; Context7 re-consulted;
  code-graph-mcp CLI absent from PATH (recorded), no production
  C# touched, semantic facts via inspector.

## Blockers

None for DO completion of the n=2 candidate.

## Unfinished / explicitly not claimed

- Recheck CHECK not run in this dispatch; candidate frozen pending
  primary attestation of the freeze pair, then ready receipt + CHECK.
- No #62 timing, lend, eligibility, exception-containment,
  concurrent-ABA or forced-GC cleanup claims; sample boundary only.
  #105 whole remains open. No commit/push/PR/fetch/publication.
