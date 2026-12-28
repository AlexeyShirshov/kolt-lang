#!/usr/bin/env python3
"""Assemble Step 47 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S47 = WT + "/.pdca/issue-104-105/rv1/step47"
OUT = S47 + "/check-packet-step47-pending-attestation.md"
DO = S47 + "/do-report-step47.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step47-boundary.md"
assert sha(PLAN) == "8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4"
SES = os.environ.get("OPENCODE_SESSION_ID", "ses_d45ee0a58ffeRttJZlVzrjVa5U")

do_report = f"""# DO report — Step 47 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=47/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step47-boundary.md` sha256 `8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4`.
Boundary pair opened against: `28005ad822fe3925327ce912b0ad3b36a962e47970d9ac674e31be524dc3df4a` (primary-attested, cmp exit 0, 2225365/2225365).
Accepted basis: Step 46 closed N=46/r=1/n=1/3 @ `00642baf0b5dedd0f98350fd99bdc1575273cd77`; Steps 26–46 artifacts preserved (verify47 pins step40/step46 observation+sample+compiler; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step47.md` sha256 `{sha(S47+'/observation-step47.md')}` — one controlled InvalidOperationException is caught by the generated adapter, returned to native as ABI sentinel -2147483647, and only the generated caller throws exactly one MixedFaultException after native returns; success path preserved (see §4–5 of observation).
- `samples/faultsync.kolt` sha256 `{sha(S47+'/samples/faultsync.kolt')}` (byte-identical to accepted Step 40 sample); probes `samples/u-await.kolt`, `u-unannotated.kolt`, `u-managed-adjust.kolt`, `u-adjust-in-return.kolt`, `u-managed-local.kolt`.
- `compiler/kolt_fault_native.py` sha256 `{sha(S47+'/compiler/kolt_fault_native.py')}`; `bridge/bridge.c` sha256 `{sha(S47+'/bridge/bridge.c')}`.
- `fixture/SyncProbe.cs` sha256 `{sha(S47+'/fixture/SyncProbe.cs')}`; `fixture/InteropProbe.csproj`.
- `host/Program.cs` sha256 `{sha(S47+'/host/Program.cs')}`; `host/FaultHost.csproj`.
- `inspector/Program.cs` sha256 `{sha(S47+'/inspector/Program.cs')}`; `inspector/Step47Inspector.csproj`.
- Generated (by compiler from sample): `build/generated/ManagedCaller.cs` sha256 `{sha(S47+'/build/generated/ManagedCaller.cs')}`; `build/generated/FaultGenerated.csproj` sha256 `{sha(S47+'/build/generated/FaultGenerated.csproj')}`; `build/faultsync.ll` sha256 `{sha(S47+'/build/faultsync.ll')}`; `build/faultsync-capability.json` sha256 `{sha(S47+'/build/faultsync-capability.json')}`; `build/metadata-descriptor.json`.
- Drivers/verifier: `run_step47.py` sha256 `{sha(S47+'/run_step47.py')}`; `verify47.py` sha256 `{sha(S47+'/verify47.py')}`; `collect_compat47.py` sha256 `{sha(S47+'/collect_compat47.py')}`; `open_status47.py` sha256 `{sha(S47+'/open_status47.py')}`; `freeze_status47.py`; `copy_checkpoint_freeze47.py`; `build_packet47.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/faultsync.o` sha256 `{sha(S47+'/build/faultsync.o')}`; `build/libfaultsync.so` sha256 `{sha(S47+'/build/libfaultsync.so')}`; host/generated binaries under `build/*-out` (reproducible sources above).

## Result in numbers (from `runs/run-fault-seed13.log` sha256 `{sha(S47+'/runs/run-fault-seed13.log')}`, `runs/run-success-seed7.log`, `runs/run-success-seed1000.log`)

- Fault run seed=13, exit 0, stderr empty: HANDLE_ACQUIRED/CALLBACK_REGISTERED before LINK1; native stages 1(value13)→10(13); adapter ENTER invocation=1 arg=13; fixture ENTER+THROW invocation=1 `System.InvalidOperationException`/`controlled-fault-step47`; adapter CATCH invocation=1 abiError=-2147483647; native stage12→stage13 (value=-2147483647, traceCalls=4); LINK5_MANAGED_CALLER_ERROR_RETURN nativeReturned=true; exactly one CALLER_FAILURE_OBSERVED (FaultGenerated.MixedFaultException, code=-2147483647); success would-be 85 explicitly notDelivered; then CALLBACK_CLEARED count=1, HANDLE_RELEASED releaseCount=1 beforeExit=true, BRIDGE_END_CALL, RESULT=FAULT_CONTAINED failures=0. No stage 11/2/3, no fixture/adapter return, no success LINK5/LOADER_RETURN.
- Success preserved: seed7→49, seed1000→6007 (stages 1,10,11,2,3; traceCalls=5; RESULT=OK; handle acquired/cleared/released exactly once each). Usage exit 2 ×2. Compiler probes 7/7 exit 1 no outputs.
- Verification: `verify47.py` **67/67 PASS exit 0** (`logs/verify-step47.log` sha256 `{sha(S47+'/logs/verify-step47.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step47.log` sha256 `{sha(S47+'/logs/compat-step47.log')}`). First-failed preserved: runner1 host-out copy FileNotFoundError (`logs/first-failed/runner1/`), verify1 verifier-accounting substring (`logs/first-failed/verify1.log`, 66/67). Context7 (/dotnet/runtime GetFunctionPointerForDelegate, GCHandle Alloc/Free, KeepAlive) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Containment proven only for the single exercised controlled InvalidOperationException (narrow catch in generated adapter). No claim for all exceptions, missing-callback or acquire-denied paths (missing sentinel exists in stub, not exercised), full eligibility acceptance, static ownership, concurrent ABA, or cleanup under forced GC; no production ownership syntax, no movable-CLR-storage/#34 GC claim, no crossover/full 105-S2. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

header = f"""# CHECK packet — Step 47 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 47: {SES},
N=47/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step47-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: 28005ad822fe3925327ce912b0ad3b36a962e47970d9ac674e31be524dc3df4a.

## Candidate identity (exact files CHECK must judge)

- observation-step47.md {sha(S47+'/observation-step47.md')}
- do-report-step47.md {sha(DO)}
- samples/faultsync.kolt {sha(S47+'/samples/faultsync.kolt')}
- samples/u-await.kolt {sha(S47+'/samples/u-await.kolt')}
- samples/u-unannotated.kolt {sha(S47+'/samples/u-unannotated.kolt')}
- samples/u-managed-adjust.kolt {sha(S47+'/samples/u-managed-adjust.kolt')}
- samples/u-adjust-in-return.kolt {sha(S47+'/samples/u-adjust-in-return.kolt')}
- samples/u-managed-local.kolt {sha(S47+'/samples/u-managed-local.kolt')}
- compiler/kolt_fault_native.py {sha(S47+'/compiler/kolt_fault_native.py')}
- bridge/bridge.c {sha(S47+'/bridge/bridge.c')}
- fixture/SyncProbe.cs {sha(S47+'/fixture/SyncProbe.cs')}
- fixture/InteropProbe.csproj {sha(S47+'/fixture/InteropProbe.csproj')}
- host/Program.cs {sha(S47+'/host/Program.cs')}
- host/FaultHost.csproj {sha(S47+'/host/FaultHost.csproj')}
- inspector/Program.cs {sha(S47+'/inspector/Program.cs')}
- inspector/Step47Inspector.csproj {sha(S47+'/inspector/Step47Inspector.csproj')}
- build/generated/ManagedCaller.cs {sha(S47+'/build/generated/ManagedCaller.cs')}
- build/generated/FaultGenerated.csproj {sha(S47+'/build/generated/FaultGenerated.csproj')}
- build/faultsync.ll {sha(S47+'/build/faultsync.ll')}
- build/faultsync-capability.json {sha(S47+'/build/faultsync-capability.json')}
- build/metadata-descriptor.json {sha(S47+'/build/metadata-descriptor.json')}
- run_step47.py {sha(S47+'/run_step47.py')}
- verify47.py {sha(S47+'/verify47.py')}
- collect_compat47.py {sha(S47+'/collect_compat47.py')}
- open_status47.py {sha(S47+'/open_status47.py')}
- freeze_status47.py {sha(S47+'/freeze_status47.py')}
- copy_checkpoint_freeze47.py {sha(S47+'/copy_checkpoint_freeze47.py')}
- build_packet47.py {sha(S47+'/build_packet47.py')}
- build/faultsync.o {sha(S47+'/build/faultsync.o')}
- build/libfaultsync.so {sha(S47+'/build/libfaultsync.so')}
- runs/run-fault-seed13.log {sha(S47+'/runs/run-fault-seed13.log')}
- runs/run-success-seed7.log {sha(S47+'/runs/run-success-seed7.log')}
- runs/run-success-seed1000.log {sha(S47+'/runs/run-success-seed1000.log')}
- runs/run-usage-noargs.log {sha(S47+'/runs/run-usage-noargs.log')}
- runs/run-usage-badseed.log {sha(S47+'/runs/run-usage-badseed.log')}
- logs/verify-step47.log {sha(S47+'/logs/verify-step47.log')}
- logs/compat-step47.log {sha(S47+'/logs/compat-step47.log')}
- logs/task-start-compat-step47.log {sha(S47+'/logs/task-start-compat-step47.log')}
- logs/inspector-generated.log {sha(S47+'/logs/metadata-inspector-generated.log') if False else sha(S47+'/logs/metadata-inspector-generated.log')}
- logs/metadata-inspector-host.log {sha(S47+'/logs/metadata-inspector-host.log')}
- logs/il-inspector-generated.log {sha(S47+'/logs/il-inspector-generated.log')}
- logs/il-inspector-host.log {sha(S47+'/logs/il-inspector-host.log')}
- logs/nm-faultsync.log {sha(S47+'/logs/nm-faultsync.log')}
- logs/nm-lib-faultsync.log {sha(S47+'/logs/nm-lib-faultsync.log')}
- logs/first-failed/verify1.log {sha(S47+'/logs/first-failed/verify1.log')}
- logs/first-failed/runner1/runner-traceback.log {sha(S47+'/logs/first-failed/runner1/runner-traceback.log')}

## Evidence index

- runs/run-fault-seed13.log (argv/env/UTC header; HANDLE_ACQUIRED→CALLBACK_REGISTERED→BRIDGE_BEGIN→LOADER_ENTER→LINK1→stage1/10→adapter ENTER→fixture ENTER/THROW→adapter CATCH abiError=-2147483647→stage12/13→LINK5 error nativeReturned=true→exactly one CALLER_FAILURE_OBSERVED MixedFaultException code=-2147483647→LOADER_FAULT_RETURN would-be 85 notDelivered→CALLBACK_CLEARED→HANDLE_RELEASED beforeExit→BRIDGE_END→RESULT=FAULT_CONTAINED, exit 0, stderr empty)
- runs/run-success-seed{{7,1000}}.log (Step 40 path preserved: stages 1,10,11,2,3, results 49/6007, RESULT=OK, handle exactly-once); runs/run-usage-*.log (exit 2)
- logs/compile-probe-*.log + logs/unsupported-summary.log (7 probes exit 1, no IR/generated outputs, incl. Adjust-in-return)
- logs/metadata-inspector-*.log + logs/il-inspector-*.log (executed metadata: Native_kernel PInvokeImpl RVA0 ordinary DllImport/Cdecl; managedCaller/ContainedAdjust managed; host GetFunctionPointerForDelegate+GCHandle.Alloc/Free, no kernel P/Invoke)
- logs/generated-managed-source.log (generated C# + capability verbatim); logs/nm-faultsync.log (undefined = kolt_mixed_trace only), logs/nm-lib-faultsync.log, logs/objdump-*.log
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step47.log (67/67); logs/compat-step47.log + logs/task-start-compat-step47.log; logs/first-failed/ (runner1 host-out copy, verify1 accounting 66/67)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- SYNC-FAULT-1: IR stub/kernel + generated source link Kolt sample → generated caller P/Invoke → native kernel → generated transition stub → reverse P/Invoke generated adapter → fixture body; fault log binds same invocation=1/arg=13/pid/osTid across ENTER/THROW/CATCH. Missing-callback sentinel (-2147483648) is distinct in IR and not exercised; no host-substituted code (catch is generated, code flows adapter→stub→kernel→caller).
- SYNC-FAULT-2: order THROW→CATCH(abiError=-2147483647)→stage12→stage13→LINK5_MANAGED_CALLER_ERROR_RETURN(nativeReturned=true)→exactly one CALLER_FAILURE_OBSERVED; absence of stages 11/2/3 and success returns proves success branch skipped and 85 not delivered; post-catch native traces + exit 0/stderr empty prove no unwinding through C ABI / no crash for this controlled exception.
- SYNC-FAULT-3: HANDLE_ACQUIRED before LINK1, CALLBACK_CLEARED→HANDLE_RELEASED(releaseCount=1, beforeExit=true) after LINK5 and before RESULT in fault and both success runs; verify47 recomputes order/counts from saved logs; host IL shows GCHandle.Alloc/Free/GetFunctionPointerForDelegate.
- Compatibility: verify47.py + collect_compat47.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step47 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
