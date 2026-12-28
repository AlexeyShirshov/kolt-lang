# DO report — Step 61 (105-ASYNC-DIAG-1..3), candidate frozen pending attestation

Status: DO candidate for independent CHECK; no verdict (CHECK owns it).
Counters: N=61/r=1/n=1/3. Evidence root: `.pdca/issue-104-105/rv1/step61/`.
Full evidence narrative: `observation-step61.md` in this directory.

## What was delivered

One reproducible async fault after a confirmed yield, reusing the
accepted Step 31 compiler/bridge byte-identically
(`compiler/kolt_fault_native.py` sha256 `0f5554bc…1b31a0`,
`bridge/bridge.c` sha256 `e1834584…ca4f5`; pre-lowering IR identical
to Step 31):

- New fixture `fixture-faultdiag/Reader.cs` (sha256 `92dd4a60…ac28a`):
  `InteropProbe.BadMessageException` (Message getter prints
  `DIAG_MESSAGE_GETTER_ATTEMPT` and throws a second ordinary
  `InvalidOperationException`) faulted onto the same pending
  `Task<int>` via `FaultPendingBadMessage()`; `ReadAsync` metadata,
  `FaultPending()` and `CompletePending()` unchanged.
- Host delta `host/Program.cs` (sha256 `76fe3328…3fed93d`): mode
  `faultdiag`; `OnFaultCodeCallback` reads `Message` only inside a
  local try/catch — on a throw it records `caught-threw`, binds code
  31061 to the original exception type, and never throws through the
  C ABI; the plain fault path (31031, `messageDiag=ok`) is unchanged.

## Runs (all exit 0, stderr empty)

- faultdiag seed7 ×2 + seed0: genuine suspension → ack
  (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`) → 3 Pending loop
  dispatches → same Task `Faulted` → continuation → getter attempt
  exactly once on the continuation thread →
  `TASK_FAULT_EXTRACT … faultCode=31061` → one claim/resume →
  `RESULT=OK mode=faultdiag result=-987654321 faultKind=2
  faultCode=31061 faultMessageDiag(caught-threw)`, destroys=2,
  tokenRelease=1/0, retired refused, releaseCount=1.
- Regressions on the same library: plain fault seed7/seed0
  (31031, no getter attempt), after seed7/seed0 (42/35,
  faultKind=0), fastcompleted and obtain controls.
- Predicate `diag_predicate61.py`: 4 accept / 6 reject receipts
  (cross-mode and control traces rejected).
- Sensitivity: call (faultdiag) invocations=1/code 31061 vs nocall
  invocations=0. Integer slice 19/-7 and 51/11. 10 unsupported probes
  exit 1, no output.

## Verification

- Runner `run_step61.py` first and only pass: exit 0, `failures=[]`.
- Verifier `verify_step61.py` first pass 98/99 (sole failure its own
  first-pass preservation check; snapshot
  `logs/first-failed/verify-step61-firstpass.log` sha256
  `e2079ecd…3806`); final 99/99 PASS exit 0
  (`logs/verify-step61.log` sha256 `08506f1c…dac1f8`). Candidate
  unchanged between passes.
- Compat vs HEAD and cumulative vs task-start `a35bd10c…`: PASS,
  confined to `.pdca/` (backward-compatible).
- Steps 24–31/59–60 artifacts hash-checked unchanged (runner pins +
  verifier §1).

## Environment / limits

Pinned user-local LLVM 14.0.0 absolute paths with recorded
`LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0, target
`x86_64-pc-linux-gnu`; no provisioning/downloads/sudo; no production,
normal-build or existing-test edits; no commit before acceptance.

Not claimed: other async orderings (`before`/`inline`), migration on
the fault path, arbitrary diagnostic accessors, concurrent ABA, or
general cleanup safety under forced GC. #105 whole remains open.
Accepted #104 and Steps 26–60 artifacts preserved.
