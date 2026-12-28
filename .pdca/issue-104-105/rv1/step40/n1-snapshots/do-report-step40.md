# DO report — Step 40 (mixed synchronous chain, N=40/r=1/n=1/3)

Candidate frozen for independent CHECK; no verdict claimed by DO.
Full evidence: `observation-step40.md`; boundary: `native-region-boundary.md`.

## Changed (task-owned, isolated under step40/)

- `samples/mixedsync.kolt` — actual Kolt sample (`kernel` calls
  `SyncProbe.Adjust(seed)`, returns `mid * 2 + 5`; `caller` tail-calls
  `kernel`); plus rejected probes `u-await.kolt`,
  `u-unknown-managed.kolt`, `u-no-import.kolt`.
- `compiler/kolt_mixed_native.py` — new isolated synchronous
  Kolt→LLVM compiler with metadata-descriptor binding to
  `InteropProbe.SyncProbe.Adjust(int):int` (blob `00010808`).
  Generates `@kernel`, `@caller`, the transition stub
  `@kolt_mixed_adjust_transition` and setter
  `@kolt_mixed_set_adjust_callback`.
- `bridge/bridge.c` — logging/correlation adapter only
  (`kolt_mixed_trace/begin_call/end_call`); no kernel arithmetic,
  no stub definition.
- `fixture/SyncProbe.cs` (`InteropProbe` assembly) — managed
  environment declaration bound by the descriptor; computes only
  `Adjust(x)=3x+1`.
- `host/Program.cs` (`MixedHost`) — managed caller/environment:
  ordinary P/Invoke `caller` (`DllImport` Cdecl +
  `UnmanagedCallConv(CallConvCdecl)`, no suppress callconv),
  reverse-P/Invoke callback via rooted delegate +
  `Marshal.GetFunctionPointerForDelegate` registered through the
  generated setter; one synchronous call per process.
- `inspector-il/Program.cs` — semantic inspector: fixture/host
  metadata, P/Invoke attributes, IL call-token resolution.
- `run_step40.py`, `verify_step40.py`, `collect_compat40.py`,
  fix scripts, `open_status40.py`, this report, `logs/**`,
  `build/**` (descriptor, capability, IR, object, library, DLLs).

## Completed actions / evidence (all logs under step40/logs/)

- Runner `run_step40.py` exit 0, `failures=[]`:
  builds fixture/inspector/host exit 0; descriptor from actual
  fixture DLL blob `00010808`; IL inspection shows Main→NativeCaller
  P/Invoke, `CallConvCdecl` without suppress, callback→SyncProbe.Adjust;
  5 expected-negative probes exit 1 with no output;
  compile/opt-verify/llc/gcc-link exit 0
  (`build/libmixedsync.so` sha256
  `ab9b351373d2d2f001cb6d857fe329c9691cabf1ada509e55137c1f3acbd10ee`);
  two single-call runs exit 0 — seed 7 → mid 22 → final 49;
  seed 1000 → mid 3001 → final 6007 — each with ordered
  LINK1→native→LINK3→native-continuation→LINK5 events, same
  callId/pid/osTid, callback=1, fixture=1, traces=7;
  usage runs exit 2 (declared expected-negative).
- `collect_compat40.py` exit 0 PASS (vs HEAD and cumulative from
  task-start `a35bd10c…`: tracked delta only under `.pdca/`).
- `verify_step40.py` exit 0, 113/113 PASS
  (`logs/verify-step40.log`).
- Preserved failed attempts: `logs/first-failed/` (DllImport
  property error + inspector API errors), `logs/first-failed2/`
  (blob length + IL-null attribute skip), `logs/first-failed3/`
  (pre-expansion green copies), `logs/first-failed4/` (first
  verifier 110/113). Fixes recorded in the `fix_*40.py` scripts.
- Pinned LLVM 14 absolute paths + recorded `LD_LIBRARY_PATH`,
  dotnet 10.0.401, gcc 11.4.0, target `x86_64-pc-linux-gnu`;
  no provisioning/downloads/sudo. Context7 consulted for the
  P/Invoke/callconv and delegate-rooting APIs before use.
  code-graph-mcp CLI not on PATH; no production C# touched;
  semantic C# facts via the inspector (metadata + IL tokens).

## Blockers

None for DO completion of the n=1 candidate.

## Unfinished / explicitly not claimed

- CHECK not run in this dispatch; candidate frozen pending primary
  attestation of the freeze checkpoint pair, then CHECK.
- No #62 timing comparisons with/without forced blocking GC, no
  `lend`/`lend mutable`, no full eligibility checking, no exception
  containment claim on failure paths, no concurrent ABA claim, no
  cleanup-safety-under-forced-GC claim. Sample region boundary only,
  not a general automatic partitioner. #105 whole remains open.
- No commit/push/PR/fetch/publication in this dispatch.
