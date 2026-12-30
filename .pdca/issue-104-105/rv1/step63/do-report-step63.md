# DO report — Step 63 (105-INLINE-FAULT-1..3), candidate frozen pending attestation

Status: DO candidate for independent CHECK; no verdict (CHECK owns it).
Counters: N=63/r=1/n=1/3. Evidence root: `.pdca/issue-104-105/rv1/step63/`.
Full evidence narrative: `observation-step63.md` in this directory.

## What was delivered

One reproducible inline-fault scenario from the actual Kolt `await`,
reusing the accepted Step 31/61/62 compiler/bridge byte-identically
(`compiler/kolt_fault_native.py` sha256 `0f5554bc…1b31a0`,
`bridge/bridge.c` sha256 `e1834584…ca4f5`; pre-lowering IR sha256
`5a365b6d…5afad` identical to Steps 31/61/62; library
`build/libfaultawait.so` sha256 `e875a999…5c1` identical to Steps 61/62):

- New fixture `fixture-faultinline/Reader.cs` (sha256 `bc3f937d…a1342fd`,
  derived from the accepted Step 61/62 faultdiag fixture by
  `scaffold63.py`): same `ReadAsync(): Task<int>` declaration and same
  `BadMessageException` (throwing `Message` getter), but the TCS is
  created WITHOUT `RunContinuationsAsynchronously` and the secondary
  text is step63-specific
  (`second-exception-from-Message-getter-step63-diag`), so an
  `ExecuteSynchronously` continuation registered on the already-faulted
  task runs inline on the registering thread during `ContinueWith`.
- Host delta `host/Program.cs` (sha256 `50d33338…c41fac`, via
  `adapt_host63.py` on the accepted Step 62 host): new mode
  `faultinline` only, built by the new `host-inline/FaultInlineHost`
  against the faultinline fixture. Inside the still-unreturned
  registration callback on thread A (after the generated code observed
  the same Task pending and selected the pending branch) the host
  faults that Task with `BadMessageException` BEFORE `ContinueWith`;
  the CLR continuation then runs inline during registration on A and
  publishes through the native C ABI trampoline (stage=4 deferred,
  acked=0/claim=0/resume=0, no claim/resume/extraction of the active
  frame); only after the genuine suspension returns and yield is
  acknowledged does the single ack claim (origin=2) resume the same
  frame, where the protected `Message` read (unchanged from Step 61)
  actually throws the step63 secondary exception, is caught
  (`caught-threw`, code 31061), and exactly one terminal native fault
  for the original Task is delivered. faultbefore/faultdiag/fault/after
  paths unchanged on the fault host.

## Runs (all exit 0, stderr empty)

- faultinline seed7 ×2 + seed0: pending query (`completed=False`,
  `WaitingForActivation`) → `REGISTER_INLINE_GATE_BEFORE` (still
  pending) → same Task `Faulted` inside the active registration call →
  `CLR_CONTINUATION_ENTER antecedentStatus=Faulted` on thread A
  strictly before `CONTINUATION_REGISTERED`
  (`continuationEnterSoFar=1`) → stage1/stage4 deferred on A (no
  resume/extraction) → suspend return →
  `HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True outcome=1 acked=0
  claim=0 faultExtracts=0` → ack claim origin=2 → probe_after on A →
  getter attempt exactly once after ack on A →
  `TASK_FAULT_EXTRACT … faultCode=31061` →
  `RESULT=OK mode=faultinline result=-987654321 faultKind=2
  faultCode=31061 origin=2 inlineFault=1 inlineAlready=1`, destroys=2,
  tokenRelease=1/0, retired refused, releaseCount=1.
- Regressions on the same library: faultbefore (Step 62 before-ordering,
  origin=2, pool continuation, 31061), faultdiag (Step 61 after-ordering,
  origin=1, 31061), plain fault seed7/seed0 (31031, no getter attempt),
  after seed7/seed0 (42/35, faultKind=0), fastcompleted and obtain
  controls.
- Predicate `inlinefault_predicate63.py`: 6 accept / 19 reject receipts
  (cross-mode traces incl. inline↔before/faultdiag distinguished by gate
  markers, inline timing and origin, and controls rejected).
- Sensitivity: call (faultinline, inline host) invocations=1/code 31061
  vs nocall invocations=0. Integer slice 19/-7 and 51/11. 10 unsupported
  probes exit 1, no output.

## Verification

- Runner `run_step63.py` first pass exit 0, `failures=[]`
  (`logs/fault-summary.log` sha256 `e9feac88…5eab`). Adapt-script anchor
  asserts that stopped earlier runs touched no candidate files (asserts
  before any write; recorded in observation §6).
- Verifier `verify_step63.py` first pass 181/183 (preserved verbatim in
  `logs/first-failed/verify-step63-firstpass.log` sha256
  `b7b77596…514041`): failures were its own expected predicate-reject
  count (18 vs actual 19; DO arithmetic in the verifier expectation) and
  its first-pass preservation check; fixed verifier-only by
  `fix_verify63.py` (count 18→19 + snapshot), candidate traces/host/
  fixture/IR unchanged between verifier passes. Final 183/183 PASS
  exit 0 (`logs/verify-step63.log` sha256 `743616b2…553f05f`).
- Compat vs HEAD and cumulative vs task-start `a35bd10c…`: PASS,
  confined to `.pdca/` (backward-compatible).
- Steps 24–31/56/61/62 artifacts hash-checked unchanged (runner pins +
  verifier §1).

## Environment / limits

Pinned user-local LLVM 14.0.0 absolute paths with recorded
`LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0, target
`x86_64-pc-linux-gnu`; Context7 (`/dotnet/runtime`: ContinueWithCore
ExecuteSynchronously may run before registration returns on an
already-completed antecedent; RunContinuationsAsynchronously makes
canInlineContinuations false, without it continuations may inline)
consulted before the async-harness change, codegraph first for
production C#; no provisioning/downloads/sudo; no production,
normal-build or existing-test edits; no commit before acceptance.

Not claimed: migration on the fault path (A→B acceptance remains Step
29's after-yield scenario; inline does not extend it), cancellation
discrimination, other diagnostic accessors, concurrent ABA, or cleanup
under forced GC. #105 whole remains open.
Accepted #104 and Steps 26–62 artifacts preserved.
