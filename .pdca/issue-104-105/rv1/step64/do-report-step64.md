# DO report — Step 64 (105-FAULT-MIGRATION-1..4), candidate frozen pending attestation

Status: DO candidate for independent CHECK; no verdict (CHECK owns it).
Counters: N=64/r=1/n=1/3. Evidence root: `.pdca/issue-104-105/rv1/step64/`.
Full evidence narrative: `observation-step64.md` in this directory.

## What was delivered

One reproducible fault-path migration scenario from the actual Kolt
`await`, reusing the accepted Step 31/61/62/63 compiler/bridge
byte-identically (`compiler/kolt_fault_native.py` sha256
`0f5554bc…1b31a0`, `bridge/bridge.c` sha256 `e1834584…fca4f5`;
pre-lowering IR sha256 `5a365b6d…fafad` identical to Steps
31/61/62/63; library `build/libfaultawait.so` sha256 `e875a999…5aeba5c1`
identical to Steps 61/62/63). No new fixture: faultmig uses the
accepted plain-fault fixture surface (TCS with
RunContinuationsAsynchronously, `FaultPending()` → 31031) on the
existing FaultHost binary.

- Host delta `host/Program.cs` (sha256 `924626a8…16ff5`, via
  `adapt_host64.py` on the accepted Step 63 host): new mode
  `faultmig` taking the plain-fault ack-first path as `faultMode`,
  plus `_faultExtractOsTid` recorded in the fault-code callback
  (invoked from the resumed segment on B), an explicit faultmig
  probe_after Expect (distinct continuation thread B + extraction
  thread == probe_after TID), and `faultMig`/`faultExtractOsTid`
  RESULT fields. All other modes unchanged.
- Predicate `faultmig_predicate64.py` (sha256 `c2160860…863a98`,
  via `adapt_predicate64.py` on the accepted Step 63 predicate):
  faultmig additionally requires what Steps 31–63 predicates did
  not require on the fault path — probe_after TID distinct from
  probe_before/A (`distinct=1`, `match_a=1`), `aTid==beforeTid`,
  `faultMig=1` with `earlyFault=inlineFault=0`,
  `faultExtractOsTid`/`TASK_FAULT_EXTRACT osTid == probe_after`,
  A alive at continuation enter and at probe_after, stage=6 claim
  trace on B for the same token, and gate/continuation/extract
  handle+taskId binding for the same Task.

## Runs (all exit 0, stderr empty)

- faultmig seed7 ×2 + seed0: pending query (`completed=False`,
  `WaitingForActivation`) → `CORO_PROBE_BEFORE` inside the
  generated coroutine on A (seq=1, match_a=1) → genuine suspension
  (parentDone=0) → `HOST_YIELD_ACK` stage11/stage5 deferred
  (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`) → 3 loop dispatches
  while Pending → `HOST_FAULTING_GATE`/`HOST_FAULT_GATE_DONE`
  same Task Faulted after ack (faultRet=1) → `CLR_CONTINUATION_ENTER`
  antecedentStatus=Faulted on distinct B →
  `THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True` →
  stage1/stage6 claim origin=1 → `CORO_PROBE_AFTER` distinct TID B,
  same token/childframe, `a_alive=1` (bridge /proc check) →
  `TASK_FAULT_EXTRACT` exactly once on B (code 31031, no
  `Task.Result` access, no getter attempt) → stage2/3 →
  `RESULT=OK mode=faultmig result=-987654321 faultKind=2
  faultCode=31031 origin=1 faultMig=1`, destroys=2,
  tokenRelease=1/0, retired refused, releaseCount=1.
  Example run1 TIDs: A=1580390 (probe_before), B=1580407
  (probe_after = continuation = fault extract), A alive at resume.
- Regressions on the same library: faultinline (Step 63, origin=2,
  same-thread A), faultbefore (Step 62, origin=2), faultdiag
  (Step 61, origin=1, 31061), plain fault (31031), after seed7/seed0
  (42/35, faultKind=0), fastcompleted and obtain controls.
- Predicate: 8 accept / 31 reject receipts; faultmig rejects
  same-thread faultbefore/faultinline traces (distinctness/origin/
  stage), after-success traces, faultdiag traces and controls.
- Sensitivity: call (faultmig, fault host) invocations=1/code 31031
  vs nocall invocations=0. Integer slice 19/-7 and 51/11.
  10 unsupported probes exit 1, no output.

## Verification

- Runner `run_step64.py` first pass exit 0, `failures=[]`
  (`logs/fault-summary.log` sha256 `4aa8e1b5…103fe386a`).
  Adapt-script anchor assert stopped adapt_runner64 before any
  candidate write (anchor fixed in adapt script only; recorded in
  observation §6).
- Verifier `verify_step64.py` first pass 223/224 (sole failure its
  own first-pass preservation check; preserved verbatim in
  `logs/first-failed/verify-step64-firstpass.log` sha256
  `903f86d6…14e5` via `preserve_firstpass64.py`; candidate traces/
  host/fixture/IR unchanged between passes). Final 224/224 PASS
  exit 0 (`logs/verify-step64.log` sha256 `46caa72c…6564d`).
- Compat vs HEAD and cumulative vs task-start `a35bd10c…`: PASS,
  confined to `.pdca/` (backward-compatible).
- Steps 24–31/56/61/62/63 artifacts hash-checked unchanged
  (runner pins + verifier §1).

## Environment / limits

Pinned user-local LLVM 14.0.0 absolute paths with recorded
`LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0, target
`x86_64-pc-linux-gnu`; Context7 (`/dotnet/runtime`: TCS with
RunContinuationsAsynchronously never runs continuations inline on
the completing thread, they are scheduled asynchronously;
ContinueWithCore with TaskScheduler.Default schedules on the
thread pool) consulted before the async-harness change, codegraph
first for production C#; no provisioning/downloads/sudo; no
production, normal-build or existing-test edits; no commit before
acceptance.

Not claimed: migration in before/inline orderings, cancellation on
B or its discrimination, other diagnostic accessors, concurrent
ABA, or cleanup under forced GC; migration at every await is not
required and the accepted success check `7 + 35 = 42` is not
replaced. #105 whole remains open.
Accepted #104 and Steps 26–63 artifacts preserved.
