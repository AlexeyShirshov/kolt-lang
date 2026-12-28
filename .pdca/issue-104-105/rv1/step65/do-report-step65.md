# DO report — Step 65 (105-CANCEL-MIGRATION-1..4), candidate frozen pending attestation

Status: DO candidate for independent CHECK; no verdict (CHECK owns it).
Counters: N=65/r=1/n=1/3. Evidence root: `.pdca/issue-104-105/rv1/step65/`.
Full evidence narrative: `observation-step65.md` in this directory.

## What was delivered

One reproducible cancellation-path migration scenario from the actual
Kolt `await`, reusing the accepted Step 32 cancel compiler/bridge
byte-identically (`compiler/kolt_cancel_native.py` sha256
`0fafaa4d…f232`, `bridge/bridge.c` sha256 `0cca1b9f…0100`;
pre-lowering IR sha256 `555425a1…48bb` and library
`build/libcancelawait.so` sha256 `75976784…fc0de` identical to
Step 32; lowered IR differs only in the ModuleID path comment).
No new fixture: cancelmig uses the accepted Step 32 cancel fixture
surface (TCS with RunContinuationsAsynchronously +
CancellationTokenSource registered `TrySetCanceled(cts.Token)`,
`RequestCancelPending()` → 32031) on the existing CancelHost binary.

- Host delta `host/Program.cs` (sha256 `205ccfc9…4ded`, via
  `adapt_host65.py` on the accepted Step 32 host): new mode
  `cancelmig` taking the Step 32 cancel ack-first path as
  `cancelMode`, plus `_cancelExtractOsTid` recorded in the
  cancel-code callback (invoked from the resumed segment on B), an
  explicit cancelmig probe_after Expect (distinct continuation
  thread B + extraction thread == probe_after TID), and
  `cancelMig`/`cancelExtractOsTid` RESULT fields. All other modes
  unchanged.
- Predicate `cancelmig_predicate65.py` (sha256
  `82dc4e9d…511b`, via `adapt_predicate65.py` on the accepted
  Step 32 predicate): cancelmig additionally requires what the
  Step 32 predicate did not require on the cancellation path —
  probe_after TID distinct from probe_before/A (`distinct=1`,
  `match_a=1`), `aTid==beforeTid`, `cancelMig=1`,
  `cancelExtractOsTid`/`TASK_CANCEL_EXTRACT osTid == probe_after`,
  A alive at continuation enter and at probe_after, stage=6 claim
  trace on B for the same token, and gate/continuation/extract
  handle+taskId binding for the same Task. Checked pre-run on the
  accepted Step 32 cancel trace: PASS under `cancel`, FAIL exit 1
  under `cancelmig` — the original traces earn no migration credit.

## Runs (all exit 0, stderr empty)

- cancelmig seed7 ×2 + seed0: pending query (`completed=False`,
  `WaitingForActivation`) → `CORO_PROBE_BEFORE` inside the
  generated coroutine on A (seq=1, match_a=1) → genuine suspension
  (parentDone=0) → `HOST_YIELD_ACK` stage11/stage5 deferred
  (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`) → 3 loop dispatches
  while Pending → `HOST_CANCEL_REQUESTING`/`HOST_CANCEL_REQUEST_RETURNED`
  same Task Canceled after ack (cancelRet=1) → `CLR_CONTINUATION_ENTER`
  antecedentStatus=Canceled on distinct B →
  `THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True` →
  stage1/stage6 claim origin=1 → `CORO_PROBE_AFTER` distinct TID B,
  same token/childframe, `a_alive=1` (bridge /proc check) →
  `TASK_CANCEL_EXTRACT` exactly once on B (code 32031, no
  `Task.Result` access) → stage2/3 →
  `RESULT=OK mode=cancelmig result=-987654322 outcomeKind=3
  outcomeCode=32031 cancelFlag=1 origin=1 cancelMig=1`, destroys=2,
  tokenRelease=1/0, retired refused, releaseCount=1.
  Example run1 TIDs: A=1605461 (probe_before), B=1605462
  (probe_after = continuation = cancel extract), A alive at resume.
- Regressions on the same library: cancel (Step 32, seed7×2/0/10,
  no cancelMig fields), faultreg (31031), after seed7/seed0
  (42/35, outcomeKind=0), fastcompleted and obtain controls.
- Predicate: 5 accept / 14 reject receipts; cancelmig rejects the
  original Step 32 cancel traces, fault/after traces and controls.
- Sensitivity: call (cancelmig, cancel host) invocations=1/code
  32031/cancelMig=1 vs nocall invocations=0. Integer slice 19/-7
  and 51/11. 10 unsupported probes exit 1, no output.

## Verification

- Runner `run_step65.py` first pass exit 0, `failures=[]`
  (`logs/cancelmig-summary.log` sha256 `4b9d3e85…cb84`).
- Verifier `verify_step65.py` first pass 182/183 (sole failure its
  own first-pass preservation check; preserved verbatim in
  `logs/first-failed/verify-step65-firstpass.log` sha256
  `4949a808…706f` via `preserve_firstpass65.py`; a runner-summary
  filename rename in the adapt step was corrected in the verifier
  before its first run; candidate traces/host/fixture/IR unchanged
  between verifier passes). Final 183/183 PASS exit 0
  (`logs/verify-step65.log` sha256 `259bd4d7…1c5`).
- Compat vs HEAD and cumulative vs task-start `a35bd10c…`: PASS,
  confined to `.pdca/` (backward-compatible).
- Steps 24–32/64 artifacts hash-checked unchanged
  (runner pins + verifier §1).

## Environment / limits

Pinned user-local LLVM 14.0.0 absolute paths with recorded
`LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0, target
`x86_64-pc-linux-gnu`; Context7 (`/dotnet/runtime`: TCS with
RunContinuationsAsynchronously never runs continuations inline on
the completing thread (canInlineContinuations=false, scheduled
asynchronously); `TrySetCanceled(token)` transitions the Task to
Canceled) consulted before the async-harness change, codegraph
first for production C#; no provisioning/downloads/sudo; no
production, normal-build or existing-test edits; no commit before
acceptance.

Not claimed: migration in before/inline orderings, cancellation/
completion races, concurrent ABA, or cleanup under forced GC;
migration at every await is not required and the accepted success
check `7 + 35 = 42` is not replaced. #105 whole remains open.
Accepted #104 and Steps 26–64 artifacts preserved.
