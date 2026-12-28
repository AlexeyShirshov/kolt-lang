# DO report — Step 66 (105-EARLY-CANCEL-1..3), candidate frozen pending attestation

Status: DO candidate for independent CHECK; no verdict (CHECK owns it).
Counters: N=66/r=1/n=1/3. Evidence root: `.pdca/issue-104-105/rv1/step66/`.
Full evidence narrative: `observation-step66.md` in this directory.

## What was delivered

One reproducible cancellation in the `before` ordering, reusing the
accepted Step 32/65 compiler/bridge/fixture byte-identically
(`compiler/kolt_cancel_native.py` sha256 `0fafaa4d…d131f232`,
`bridge/bridge.c` sha256 `0cca1b9f…00f33101`, pre-lowering IR sha256
`555425a1…dbb48b` identical to Step 32; `fixture-cancel/Reader.cs`
sha256 `c8514fb5…9deb5`, TCS with `RunContinuationsAsynchronously` +
`CancellationTokenSource` registered `TrySetCanceled`):

- Host delta `host/Program.cs` (sha256 `6a4b3225…a40edc3`, via
  `adapt_host66.py`/`adapt_host66b.py`/`adapt_host66c.py` on the
  accepted Step 65 host): new mode `cancelbefore` only, mirroring the
  accepted Step 62 `faultbefore` block. After native ramp return
  (`HOST_YIELD_OBSERVED` Pending/outcome=0/acked=0) the SAME Task is
  canceled BEFORE yield ack; its CLR continuation publishes the
  outcome through the native C ABI trampoline (stage=4 deferred,
  acked=0/claim=0/resume=0, no extraction, no release); only then ack
  claims (origin=2) and resumes the same frame on thread A, where the
  cancel branch extracts the terminal Canceled exactly once and the
  native caller receives exactly one terminal canceled.
  cancel/cancelmig/fault/after ack-first paths unchanged (their gate
  observation was made race-tolerant only; see Verification).

## Runs (all exit 0, stderr empty)

- cancelbefore seed7 ×2 + seed0: ramp return → gate before ack
  (`acked=0`) → same Task `Canceled` → continuation stage1/stage4
  deferred (no resume/extraction/release) →
  `HOST_DEFERRED_OBSERVED_BEFORE_ACK outcome=1 acked=0 claim=0
  cancelExtracts=0 bridgeRelease=0` → ack claim origin=2 → probe_after
  on thread A → `TASK_CANCEL_EXTRACT … cancelCode=32031` on A →
  `RESULT=OK mode=cancelbefore result=-987654322 outcomeKind=3
  outcomeCode=32031 cancelFlag=1 earlyCancel=1 deferredBeforeAck=1
  continuationResult=-2147483647 ack_result=-987654322 origin=2`,
  destroys=2, tokenRelease=1/0, retired refused, releaseCount=1.
- Regressions on the same library: cancelmig (Step 65 after-ordering,
  origin=1, migration to B), cancel (Step 32, ×4), faultreg (31031),
  after (42/35, outcomeKind=0), fastcompleted and obtain controls.
- Predicate `earlycancel_predicate66.py` (sha256 `3f7c2aba…f7e49`):
  7 accept / 23 reject receipts (cross-mode traces incl.
  cancelbefore↔cancel/cancelmig distinguished by stage4/stage5 +
  origin, and controls rejected).
- Sensitivity: call (cancelbefore) invocations=1/code 32031/
  earlyCancel=1 vs nocall invocations=0. Integer slice 19/-7 and
  51/11. 10 unsupported probes exit 1, no output.

## Verification

- Runner `run_step66.py` first pass exit 1 (preserved in
  `logs/first-failed-runner/`): credited cancelbefore traces were
  RESULT=OK/exit 0, but order lists put the gate-done print before
  continuation-enter and ack-first gate observations raced with the
  B-thread continuation (extract+release before A's status print →
  Missing). Fixes confined to host ack-first gate observation
  (status captured once; Canceled/Faulted-or-Missing accepted, terminal
  binding still via fixture return + antecedentStatus + extract) and
  helper partial orders; cancelbefore block unchanged. Second pass
  exit 1 only because the new gate messages contained the
  `TASK_CANCEL_EXTRACT`/`TASK_FAULT_EXTRACT` substrings the helpers
  count (preserved in `logs/first-failed-runner-pass2/`); messages
  reworded. Final runner exit 0, `failures=[]`
  (`logs/earlycancel-summary.log` sha256 `d740ddd0…68ef155`).
- Verifier `verify_step66.py` first pass 224/225 (sole failure its own
  first-pass preservation check; snapshot
  `logs/first-failed/verify-step66-firstpass.log` sha256
  `f165999c…a9068`); final 225/225 PASS exit 0
  (`logs/verify-step66.log` sha256 `fe0723c7…20f4ed1`). Candidate
  unchanged between verifier passes.
- Compat vs HEAD and cumulative vs task-start `a35bd10c…`: PASS,
  confined to `.pdca/` (backward-compatible).
- Steps 24–32/64/65 artifacts hash-checked unchanged (runner pins +
  verifier §1).

## Environment / limits

Pinned user-local LLVM 14.0.0 absolute paths with recorded
`LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0, target
`x86_64-pc-linux-gnu`; Context7 (`/dotnet/runtime`:
RunContinuationsAsynchronously / TrySetCanceled) consulted before the
async-harness change, codegraph first for production C#; no
provisioning/downloads/sudo; no production, normal-build or
existing-test edits; no commit before acceptance.

Not claimed: inline cancellation, migration in before/inline, a new
completion/cancellation race, concurrent ABA, or cleanup under forced
GC; A->B acceptance remains with the separately checked after
scenarios. #105 whole remains open.
Accepted #104 and Steps 26–65 artifacts preserved.
