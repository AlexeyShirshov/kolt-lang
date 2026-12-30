# DO report — Step 67 (105-INLINE-CANCEL-1..3), candidate frozen pending attestation

Status: DO candidate for independent CHECK; no verdict (CHECK owns it).
Counters: N=67/r=1/n=1/3. Evidence root: `.pdca/issue-104-105/rv1/step67/`.
Full evidence narrative: `observation-step67.md` in this directory.

## What was delivered

One reproducible inline cancellation in the `inline` ordering, reusing
the accepted Step 32/65/66 compiler/bridge byte-identically
(`compiler/kolt_cancel_native.py` sha256 `0fafaa4d…d131f232`,
`bridge/bridge.c` sha256 `0cca1b9f…00f33101`, pre-lowering IR sha256
`555425a1…dbb48b` identical to Step 32):

- New fixture `fixture-cancelinline/Reader.cs` (sha256
  `b25f04a3…6880f`, derived by `scaffold67.py` from the accepted Step 66
  cancel fixture): same `ReadAsync(): Task<int>` declaration, CTS
  registered `TrySetCanceled`, `RequestCancelPending()` returning 1 only
  on observed `IsCanceled`; the only behavioral change is the TCS is
  created WITHOUT `RunContinuationsAsynchronously`.
- Host delta `host/Program.cs` (sha256 `21f900df…cdf30`, via
  `adapt_host67.py` on the accepted Step 66 host): new mode `cancelinline`
  compiled into the separate `host-cancelinline` host against the new
  fixture, mirroring the accepted Step 63 `faultinline` gate/order on the
  cancel path. Inside the still-unreturned registration callback on
  thread A (before `ContinueWith`) the host prints
  `REGISTER_INLINE_GATE_BEFORE` (pending), calls
  `RequestCancelPending()` on the SAME Task, prints
  `REGISTER_INLINE_GATE_DONE` (Canceled); the `ExecuteSynchronously`
  continuation then runs nested inline on A during `ContinueWith`
  (before `CONTINUATION_REGISTERED`/`BRIDGE_EXIT`, stage4 deferred,
  acked=0/claim=0/resume=0, no extraction/release); only after genuine
  suspension + `HOST_DEFERRED_OBSERVED_INLINE` does ack claim (origin=2)
  resume the same frame on A, where the cancel branch extracts the
  terminal Canceled exactly once. cancel/cancelmig/cancelbefore/fault/
  after paths unchanged.

## Runs (all exit 0, stderr empty)

- cancelinline seed7 ×2 + seed0: pending query → registration-enter →
  inline gate (pending→Canceled on A) → continuation nested on A
  (antecedentStatus=Canceled, stage1/stage4 deferred) →
  `CONTINUATION_REGISTERED antecedentCompleted=True
  continuationEnterSoFar=1` → probe_before → genuine suspend (ramp return
  Completed/outcome=1/acked=0) → `HOST_DEFERRED_OBSERVED_INLINE
  inlineAlready=True … cancelExtracts=0 bridgeRelease=0` → ack claim
  origin=2 → probe_after on A → `TASK_CANCEL_EXTRACT … cancelCode=32031`
  on A → `RESULT=OK mode=cancelinline result=-987654322 outcomeKind=3
  outcomeCode=32031 cancelFlag=1 inlineCancel=1 inlineAlready=1
  inlineGateRet=1 earlyCancel=0 continuationResult=-2147483647
  ack_result=-987654322 origin=2`, destroys=2, tokenRelease=1/0, retired
  refused, releaseCount=1. Example run1: A=1676412 throughout.
- Regressions on the same library: cancelbefore (Step 66, before-ordering
  on the cancel host), cancelmig (Step 65 after-ordering, origin=1,
  migration to B), cancel (Step 32, ×4), faultreg (31031), after
  (42/35, outcomeKind=0), fastcompleted and obtain controls.
- Predicate `inlinecancel_predicate67.py` (sha256 `81c3dd51…04c1`):
  9 accept / 34 reject receipts (cross-mode traces incl.
  cancelinline↔cancelbefore/cancel/cancelmig distinguished by inline
  gate markers + stage4 timing + origin, and controls rejected).
- Sensitivity: call (cancelinline) invocations=1/code 32031/
  inlineCancel=1/inlineAlready=1/inlineGateRet=1 vs nocall
  invocations=0 on the same cancelinline host binary. Integer slice
  19/-7 and 51/11. 10 unsupported probes exit 1, no output.

## Verification

- Runner `run_step67.py` first pass exit 1 (preserved in
  `logs/first-failed-runner/` via `preserve_runner67_firstpass.py`):
  `NameError: STEP66` in the env-pin list before any build/run; cause was
  the STEP66-variable insertion anchor in `adapt_runner67.py`; fix
  confined to the adapt script (asserted anchor), runner restored from
  the accepted Step 66 copy and re-adapted; candidate fixture/host/
  compiler files unchanged by the failure. Final runner exit 0,
  `failures=[]` (`logs/inlinecancel-summary.log` sha256
  `89cf84bc…6594af`). Adapt-script anchor stops before any candidate
  write (plus one runner summary-note regex corruption, restored and
  fixed with a lambda replacement) are recorded in observation §6.
- Verifier `verify_step67.py` first pass 270/271 (sole failure its own
  first-pass preservation check; snapshot
  `logs/first-failed/verify-step67-firstpass.log` sha256
  `4da6a89a…bef186`); final 271/271 PASS exit 0
  (`logs/verify-step67.log` sha256 `b6750a8c…f947`). Candidate unchanged
  between verifier passes.
- Compat vs HEAD and cumulative vs task-start `a35bd10c…`: PASS,
  confined to `.pdca/` (backward-compatible).
- Steps 24–32/64/65/66 artifacts hash-checked unchanged (runner pins +
  verifier §1).

## Environment / limits

Pinned user-local LLVM 14.0.0 absolute paths with recorded
`LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0, target
`x86_64-pc-linux-gnu`; Context7 (`/dotnet/runtime`: ContinueWith with
ExecuteSynchronously on an already-completed antecedent may run before
ContinueWith returns; TCS without RunContinuationsAsynchronously admits
inline continuations, with it canInlineContinuations=false) consulted
before the async-harness change, codegraph first for production C#; no
provisioning/downloads/sudo; no production, normal-build or
existing-test edits; no commit before acceptance.

Not claimed: migration in before/inline (inline TID proves registration
ordering only), loop progress in before, a completion/cancellation race,
concurrent ABA, or cleanup under forced GC; A->B acceptance remains with
the separately checked after scenarios. #105 whole remains open.
Accepted #104 and Steps 26–66 artifacts preserved.
