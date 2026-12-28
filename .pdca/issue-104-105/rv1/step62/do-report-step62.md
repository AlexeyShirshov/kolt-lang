# DO report — Step 62 (105-EARLY-FAULT-1..3), candidate frozen pending attestation

Status: DO candidate for independent CHECK; no verdict (CHECK owns it).
Counters: N=62/r=1/n=1/3. Evidence root: `.pdca/issue-104-105/rv1/step62/`.
Full evidence narrative: `observation-step62.md` in this directory.

## What was delivered

One reproducible async fault in the `before` ordering, reusing the
accepted Step 31/61 compiler/bridge byte-identically
(`compiler/kolt_fault_native.py` sha256 `0f5554bc…1b31a0`,
`bridge/bridge.c` sha256 `e1834584…ca4f5`; pre-lowering IR sha256
`5a365b6d…5afad` identical to Steps 31/61) and the accepted Step 61
fixture byte-identically (`fixture-faultdiag/Reader.cs` sha256
`92dd4a60…ac28a`: `BadMessageException` whose `Message` getter throws
a second ordinary exception, faulted onto the same pending
`Task<int>` via `FaultPendingBadMessage()`):

- Host delta `host/Program.cs` (sha256 `cd6d43c8…faa214`, via
  `adapt_host62.py` on the accepted Step 61 host): new mode
  `faultbefore` only. After native ramp return
  (`HOST_YIELD_OBSERVED` Pending/outcome=0/acked=0) the SAME Task is
  faulted BEFORE yield ack; its CLR continuation publishes the fault
  through the native C ABI trampoline (stage=4 deferred,
  acked=0/claim=0/resume=0, no extraction); only then ack claims
  (origin=2) and resumes the same frame on thread A, where the
  protected `Message` read (unchanged from Step 61) actually throws,
  is caught (`caught-threw`, code 31061), and exactly one terminal
  native fault is delivered. faultdiag/fault/after paths unchanged.

## Runs (all exit 0, stderr empty)

- faultbefore seed7 ×2 + seed0: ramp return → gate before ack
  (`acked=0`) → same Task `Faulted` → continuation stage1/stage4
  deferred (no resume/extraction) →
  `HOST_DEFERRED_OBSERVED_BEFORE_ACK outcome=1 acked=0 claim=0
  faultExtracts=0` → ack claim origin=2 → probe_after on thread A →
  getter attempt exactly once after ack on A →
  `TASK_FAULT_EXTRACT … faultCode=31061` →
  `RESULT=OK mode=faultbefore result=-987654321 faultKind=2
  faultCode=31061 origin=2 earlyFault=1 deferredBeforeAck=1`,
  destroys=2, tokenRelease=1/0, retired refused, releaseCount=1.
- Regressions on the same library: faultdiag (Step 61 after-ordering,
  origin=1, 31061), plain fault seed7/seed0 (31031, no getter
  attempt), after seed7/seed0 (42/35, faultKind=0), fastcompleted and
  obtain controls.
- Predicate `earlyfault_predicate62.py`: 5 accept / 9 reject receipts
  (cross-mode traces incl. faultbefore↔faultdiag distinguished by
  stage4/stage5 + origin, and controls rejected).
- Sensitivity: call (faultbefore) invocations=1/code 31061 vs nocall
  invocations=0. Integer slice 19/-7 and 51/11. 10 unsupported probes
  exit 1, no output.

## Verification

- Runner `run_step62.py` first pass exit 1 (preserved in
  `logs/first-failed-runner/`: completed-host build CS0117 from the
  unguarded gate call in the shared host); fix was a
  `#if COMPLETED_FIXTURE` guard only (same form as Step 61 gate).
  Final runner exit 0, `failures=[]`
  (`logs/fault-summary.log` sha256 `daebf5ba…11f5c95f0`).
- Verifier `verify_step62.py` first pass 136/137 (sole failure its own
  first-pass preservation check; snapshot
  `logs/first-failed/verify-step62-firstpass.log` sha256
  `9be63c87…21203`); final 137/137 PASS exit 0
  (`logs/verify-step62.log` sha256 `0739001a…4565cc473`). Candidate
  unchanged between verifier passes.
- Compat vs HEAD and cumulative vs task-start `a35bd10c…`: PASS,
  confined to `.pdca/` (backward-compatible).
- Steps 24–31/61 artifacts hash-checked unchanged (runner pins +
  verifier §1).

## Environment / limits

Pinned user-local LLVM 14.0.0 absolute paths with recorded
`LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0, target
`x86_64-pc-linux-gnu`; Context7 (`/dotnet/runtime`:
RunContinuationsAsynchronously / TrySetException) consulted before the
async-harness change, codegraph first for production C#; no
provisioning/downloads/sudo; no production, normal-build or
existing-test edits; no commit before acceptance.

Not claimed: inline-fault delivery, migration on the fault path,
arbitrary diagnostic accessors, concurrent ABA, or new cleanup
guarantees under forced GC. #105 whole remains open.
Accepted #104 and Steps 26–61 artifacts preserved.
