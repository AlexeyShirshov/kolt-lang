#!/usr/bin/env python3
"""Assemble Step 52 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S52 = WT + "/.pdca/issue-104-105/rv1/step52"
OUT = S52 + "/check-packet-step52-pending-attestation.md"
DO = S52 + "/do-report-step52.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step52-boundary.md"
assert sha(PLAN) == "0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16"
SES = os.environ.get("OPENCODE_SESSION_ID", "ses_d45af9554fferSYfsYNFVkWvcI")
BA = "ab6a065526311bfe0130f5ba88750e291fa2f85017ef0bf144c0a8966b090989"

do_report = f"""# DO report — Step 52 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=52/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step52-boundary.md` sha256 `0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16`.
Boundary pair opened against: `{BA}` (primary-attested, cmp exit 0, 2448734/2448734; superseding dfdc7cbe pair).
Accepted basis: Step 51 closed N=51/r=1/n=1/3 @ `6cadaabeaa2047fdda4be02d4378d018bb59565a`; Steps 47/49 callback-fault/missing slices (sentinel-in-payload ABI) are the direct predecessor mechanism this step replaces with a separate outcome channel; Steps 26–51 artifacts preserved (verify52 pins step40/46/47/48/49/51 observations+compilers+samples; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step52.md` sha256 `{sha(S52+'/observation-step52.md')}` — separate-channel outcome ABI on both boundaries (code 0/1/2 + payload out-parameters, no payload comparisons anywhere): former sentinels -2147483647 (seed -2147483648) and -2147483648 (seed -715827883) delivered as successful data callback->native and native->caller with outcome 0; fault seed13 -> outcome 1 refusal; missing seeds 7/-715827883 -> outcome 2 refusal with would-be extreme not delivered; no unwinding through C ABI; handle exactly-once (see observation §0–5).
- `samples/outcomesync.kolt` sha256 `{sha(S52+'/samples/outcomesync.kolt')}` (identity kernel `return mid` variant of the Step 40/49 sample; adapter statement/regions/forwarding unchanged); probes `samples/r-*.kolt`, `samples/rejected-triple.kolt`.
- `compiler/kolt_outcome_native.py` sha256 `{sha(S52+'/compiler/kolt_outcome_native.py')}` (successor of Step 49 kolt_missing_native.py: eligibility 105-S4/parser/metadata unchanged; Step 52 shape check + separate-channel outcome emission on both boundaries); `bridge/bridge.c` sha256 `{sha(S52+'/bridge/bridge.c')}` (Step 49 successor, same stages).
- `fixture/SyncProbe.cs` sha256 `{sha(S52+'/fixture/SyncProbe.cs')}` (*3+1 unchecked wrap body + controlled fault seed 13 step52); `host/Program.cs` sha256 `{sha(S52+'/host/Program.cs')}` (loader/owner only, registered|missing modes, no kernel P/Invoke); `host/OutcomeHost.csproj`.
- `inspector/Program.cs` sha256 `{sha(S52+'/inspector/Program.cs')}`; `inspector/Step52Inspector.csproj`.
- Generated: `build/generated/ManagedCaller.cs` sha256 `{sha(S52+'/build/generated/ManagedCaller.cs')}` + `build/generated/OutcomeGenerated.csproj` sha256 `{sha(S52+'/build/generated/OutcomeGenerated.csproj')}`; `build/outcome.ll` sha256 `{sha(S52+'/build/outcome.ll')}`; capability `build/outcome-capability.json` sha256 `{sha(S52+'/build/outcome-capability.json')}`; `build/outcome.o` sha256 `{sha(S52+'/build/outcome.o')}`; `build/liboutcome.so` sha256 `{sha(S52+'/build/liboutcome.so')}`.
- Drivers/verifier: `run_step52.py` sha256 `{sha(S52+'/run_step52.py')}`; `verify52.py` sha256 `{sha(S52+'/verify52.py')}`; `collect_compat52.py` sha256 `{sha(S52+'/collect_compat52.py')}`; `open_status52.py` sha256 `{sha(S52+'/open_status52.py')}`; `freeze_status52.py` sha256 `{sha(S52+'/freeze_status52.py')}`; `copy_checkpoint_freeze52.py` sha256 `{sha(S52+'/copy_checkpoint_freeze52.py')}`; `build_packet52.py` (this script; identity is the frozen file at attestation); splice helpers `make_run52.py`, `splice_compiler52.py`, `emit_ir52.txt`, `emit_managed52.txt`, `check_*52.txt`, `runs52.txt`.
- Build artifacts: `build/liboutcome.so` + `build/outcome.o` under `build/` (canonical, reproducible from sources above); host/generated binaries under `build/*-out` (reproducible).

## Result in numbers

- Success extremes (fresh processes, exit 0, stderr empty, single pid/osTid, invocation=1 linked): seed -2147483648 -> fixture CALLBACK current payload -2147483647 with adapter outcome 0 -> stub stage11 value -2147483647 -> kernel stage2/3 -> LINK5 outcome 0 payload -2147483647 -> LOADER_RETURN payload -2147483647 (former fault sentinel as data on both boundaries); seed -715827883 -> same chain with payload -2147483648 (former missing sentinel as data); seed 7 -> payload 22. RESULT=OK outcome=0 traceCalls=5 handle 1/1 in all three.
- Refusals on same protocol: fault seed13 -> FIXTURE THROW InvalidOperationException_map -> adapter catch outcome 1 dummy payload 0 -> stages 12/13 -> LINK5 outcome 1 nativeReturned=true -> exactly one MixedFaultException; would-be 40 not delivered; no stages 11/2/3. Missing seeds 7 and -715827883 -> stub stage14 before any call -> stage15 outcome 2 -> LINK5 outcome 2 -> exactly one MixedMissingCallbackException; would-be 22 / -2147483648 not delivered (discriminating pair: same -2147483648 delivered with outcome 0 when registered, refused with outcome 2 when missing); adapter/fixture invocations 0; handle 0/0. No managed unwinding through C ABI (fault caught inside managed adapter; refusals thrown by generated caller after native return); acquired handle released exactly once before exit in registered runs.
- Generated/IL/IR: kernel `void(seed, code_out, payload_out)`, stub returns code with payload via out-slot, callback global `i32 (i32,i32*)*`; kernel branches code==2 then code==0; generated source/IR contain no -2147483647/-2147483648 literals and no payload comparisons (verify52 checks); inspector shows Native_kernel PinvokeImpl rva=0 ordinary Cdecl, host has no kernel P/Invoke. Compiler probes 9/9 exit 1 no outputs; usage exit 2 x4.
- Verification: `verify52.py` **174/174 PASS exit 0** (`logs/verify-step52.log` sha256 `{sha(S52+'/logs/verify-step52.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step52.log` sha256 `{sha(S52+'/logs/compat-step52.log')}`). First-failed preserved: runner1 (inspector csproj name), runner2 (LLVM typed-pointer), verify1 (verifier global-search bug) under `logs/first-failed/`. Context7 (/dotnet/runtime reverse P/Invoke, GetFunctionPointerForDelegate, blittable out-parameter delegate) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the exercised scenario (one identity-kernel sample, one bound adapter, single thread/process, exercised seeds). No lend -21 discrimination, no other exception types (narrow catch only), no async retired-token paths, no concurrent ABA, no cleanup under forced GC, no exhaustive Int enumeration (representation property from contract/IR/IL; runs exercise former conflicting values). #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
# fix accidental wording artifacts before freezing text
do_report = do_report.replace("InvalidOperationException_map", "InvalidOperationException")
do_report = do_report.replace("CALLBACK current payload", "FIXTURE_ADJUST_RETURN payload")
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S52 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

identity = [
    ("observation-step52.md", J("observation-step52.md")),
    ("do-report-step52.md", sha(DO)),
    ("samples/outcomesync.kolt", J("samples", "outcomesync.kolt")),
    ("samples/rejected-triple.kolt", J("samples", "rejected-triple.kolt")),
    ("samples/r-adjust-nested.kolt", J("samples", "r-adjust-nested.kolt")),
    ("samples/r-await.kolt", J("samples", "r-await.kolt")),
    ("samples/r-managed-adjust.kolt", J("samples", "r-managed-adjust.kolt")),
    ("samples/r-stringtype.kolt", J("samples", "r-stringtype.kolt")),
    ("samples/r-unannotated.kolt", J("samples", "r-unannotated.kolt")),
    ("samples/r-unknown-call.kolt", J("samples", "r-unknown-call.kolt")),
    ("compiler/kolt_outcome_native.py", J("compiler", "kolt_outcome_native.py")),
    ("splice_compiler52.py", J("splice_compiler52.py")),
    ("emit_ir52.txt", J("emit_ir52.txt")),
    ("emit_managed52.txt", J("emit_managed52.txt")),
    ("bridge/bridge.c", J("bridge", "bridge.c")),
    ("fixture/SyncProbe.cs", J("fixture", "SyncProbe.cs")),
    ("fixture/InteropProbe.csproj", J("fixture", "InteropProbe.csproj")),
    ("host/Program.cs", J("host", "Program.cs")),
    ("host/OutcomeHost.csproj", J("host", "OutcomeHost.csproj")),
    ("inspector/Program.cs", J("inspector", "Program.cs")),
    ("inspector/Step52Inspector.csproj", J("inspector", "Step52Inspector.csproj")),
    ("build/generated/ManagedCaller.cs", J("build", "generated", "ManagedCaller.cs")),
    ("build/generated/OutcomeGenerated.csproj", J("build", "generated", "OutcomeGenerated.csproj")),
    ("build/outcome.ll", J("build", "outcome.ll")),
    ("build/outcome-capability.json", J("build", "outcome-capability.json")),
    ("build/outcome.o", J("build", "outcome.o")),
    ("build/liboutcome.so", J("build", "liboutcome.so")),
    ("build/metadata-descriptor.json", J("build", "metadata-descriptor.json")),
    ("run_step52.py", J("run_step52.py")),
    ("make_run52.py", J("make_run52.py")),
    ("check_success52.txt", J("check_success52.txt")),
    ("check_fault52.txt", J("check_fault52.txt")),
    ("check_missing52.txt", J("check_missing52.txt")),
    ("runs52.txt", J("runs52.txt")),
    ("verify52.py", J("verify52.py")),
    ("collect_compat52.py", J("collect_compat52.py")),
    ("open_status52.py", J("open_status52.py")),
    ("freeze_status52.py", J("freeze_status52.py")),
    ("copy_checkpoint_freeze52.py", J("copy_checkpoint_freeze52.py")),
    ("build_packet52.py", J("build_packet52.py")),
    ("runs/run-registered-seed7.log", J("runs", "run-registered-seed7.log")),
    ("runs/run-registered-seed-2147483648-extreme.log", J("runs", "run-registered-seed-2147483648-extreme.log")),
    ("runs/run-registered-seed-715827883-extreme.log", J("runs", "run-registered-seed-715827883-extreme.log")),
    ("runs/run-registered-seed13-fault.log", J("runs", "run-registered-seed13-fault.log")),
    ("runs/run-missing-seed7.log", J("runs", "run-missing-seed7.log")),
    ("runs/run-missing-seed-715827883.log", J("runs", "run-missing-seed-715827883.log")),
    ("runs/run-usage-noargs.log", J("runs", "run-usage-noargs.log")),
    ("runs/run-usage-noseed.log", J("runs", "run-usage-noseed.log")),
    ("runs/run-usage-badmode.log", J("runs", "run-usage-badmode.log")),
    ("runs/run-usage-badseed.log", J("runs", "run-usage-badseed.log")),
    ("logs/verify-step52.log", J("logs", "verify-step52.log")),
    ("logs/compat-step52.log", J("logs", "compat-step52.log")),
    ("logs/task-start-compat-step52.log", J("logs", "task-start-compat-step52.log")),
    ("logs/outcome-summary.log", J("logs", "outcome-summary.log")),
    ("logs/metadata-inspector-generated.log", J("logs", "metadata-inspector-generated.log")),
    ("logs/metadata-inspector-host.log", J("logs", "metadata-inspector-host.log")),
    ("logs/il-inspector-generated.log", J("logs", "il-inspector-generated.log")),
    ("logs/il-inspector-host.log", J("logs", "il-inspector-host.log")),
    ("logs/nm-outcome.log", J("logs", "nm-outcome.log")),
    ("logs/first-failed/verify1.log", J("logs", "first-failed", "verify1.log")),
]
id_lines = "\n".join(f"- {name} {h}" for name, h in identity)

header = f"""# CHECK packet — Step 52 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 52: {SES},
N=52/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step52-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: {BA}.

## Candidate identity (exact files CHECK must judge)

{id_lines}

## Evidence index

- runs/run-registered-seed-2147483648-extreme.log + run-registered-seed-715827883-extreme.log (each: FIXTURE_ADJUST_RETURN payload=former sentinel -> CALLBACK_ADAPTER_RETURN outcome=0 payload=same -> stub stage11 value=same -> stages 2/3 -> LINK5_MANAGED_CALLER_RETURN outcome=0 payload=same -> LOADER_RETURN payload=same -> RESULT=OK outcome=0; one pid/osTid/invocation per run; both boundaries delivered the extreme as data) + run-registered-seed7.log ordinary control (payload 22)
- runs/run-registered-seed13-fault.log (FIXTURE_ADJUST_THROW controlled InvalidOperationException -> CALLBACK_ADAPTER_CATCH outcome=1 payload=0 -> stages 12/13 -> LINK5 outcome=1 nativeReturned=true -> exactly one MixedFaultException; would-be 40 notDelivered; no stages 11/2/3; handle released once after LINK5 before RESULT)
- runs/run-missing-seed7.log + run-missing-seed-715827883.log (CALLBACK_NOT_REGISTERED -> LINK1/stage1/stage10 -> stage14 -> stage15 outcome=2 -> LINK5 outcome=2 nativeReturned=true -> exactly one MixedMissingCallbackException; adapter/fixture invocations 0; would-be 22 / -2147483648 notDelivered; HANDLE_NOT_ACQUIRED once; discriminating pair vs registered extreme run on same would-be -2147483648)
- build/outcome.ll + build/outcome-capability.json (outcomeAbi 0/1/2 separate-channel; stub null-check before call returns 2; call.cb branches on code==0 only; kernel void(i32, code_out*, payload_out*) branches code==2 then code==0 storing codes 2/propagated/0; no -2147483647/-2147483648 literals or payload icmp in IR)
- build/generated/ManagedCaller.cs + logs/il-inspector-generated.log (AbiOutcome 0/1/2; delegate (int,out int)->int; adapter returns Success/Fault only, payload=Body result or dummy 0; caller branches only on outcomeCode, missing before fault, success returns payload; no outcomePayload comparisons and no sentinel literals in generated source; Native_kernel PinvokeImpl rva=0 ordinary Cdecl, no suppress callconv)
- logs/metadata-inspector-generated.log + logs/metadata-inspector-host.log + logs/il-inspector-host.log (host: GCHandle/GetFunctionPointerForDelegate/generated managedCaller calls, no Native_kernel, no EntryPoint=kernel)
- logs/nm-outcome.log (kernel/transition/setter T; undefined only kolt_mixed_trace); logs/opt-verify-outcome.log + logs/llc-outcome.log exit 0
- logs/compile-probe-*.log (9 probes exit 1 no outputs) + runs/run-usage-*.log (exit 2 x4); logs/generated-source.log; logs/first-failed/ (runner1/runner2/verify1 preserved failures)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step52.log (174/174 PASS); logs/compat-step52.log + logs/task-start-compat-step52.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- ABI-OUTCOME-1: contract is in capability outcomeAbi + IR + generated source/IL: outcome code (0/1/2) and payload travel in separate channels on BOTH boundaries (callback returns code + out payload; kernel void with code_out/payload_out stores); every branch (stub call.cb, kernel missing/checkfault, generated caller) compares only the code variable (IR icmp on %code/kernel code, C# outcomeCode ==/!=), never %payload/outcomePayload; IR and generated source contain no -2147483647/-2147483648 at all, so no payload value is treated specially or excluded. CHECK should confirm no payload comparison exists in IR/generated/IL and that the code domain produced is exactly {{0,1,2}} (adapter {{0,1}}, stub adds 2, kernel propagates/stores 0).
- ABI-OUTCOME-2: two fresh registered runs deliver former sentinels as data at both boundaries with full linkage: seed -2147483648 -> payload -2147483647 (fixture return -> adapter outcome0/payload -> stub stage11 -> kernel stages2/3 -> LINK5 outcome0/payload -> loader payload, same pid/osTid/invocation) and seed -715827883 -> payload -2147483648 identically; ordinary seed7 -> 22 shows the chain computes (fixture *3+1 wrap) rather than echoing the seed. Prior seeds are not relied on (all runs are this candidate's).
- ABI-OUTCOME-3: same protocol controls: fault seed13 (real InvalidOperationException from fixture body, caught only inside generated adapter -> outcome1, stages12/13, exactly one generated fault exception after native return, would-be 40 not delivered, no success stages) and missing seeds 7/-715827883 (no delegate/handle/setter, stub stage14 before any call -> outcome2, exactly one generated missing exception, adapter/fixture invocations 0, would-be values not delivered); discriminating pair on would-be -2147483648 (outcome0 delivered vs outcome2 refused); trace order catch->native stages->LINK5 proves no unwinding through C ABI; registered handle acquired before call and released exactly once after LINK5 before RESULT, missing handle never acquired/released.
- Compatibility: verify52.py + collect_compat52.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step52 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
