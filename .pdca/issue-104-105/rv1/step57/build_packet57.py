#!/usr/bin/env python3
"""Assemble Step 57 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S57 = WT + "/.pdca/issue-104-105/rv1/step57"
OUT = S57 + "/check-packet-step57-pending-attestation.md"
DO = S57 + "/do-report-step57.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step57-boundary.md"
assert sha(PLAN) == "b1e3d33bfe5a8a57a6fe60469799d9d2a34ab7a06c17bb3aa9981766b95daddf"
SES = os.environ.get("OPENCODE_SESSION_ID", "ses_d456b4cb1ffeCA8gxTnjeAlwNP")
BA = "d2a472dd4fa001e038a6631ed7bc0798fdf5940cea4aad77751d44c7e3ae15ea"

do_report = f"""# DO report — Step 57 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=57/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step57-boundary.md` sha256 `b1e3d33bfe5a8a57a6fe60469799d9d2a34ab7a06c17bb3aa9981766b95daddf`.
Boundary pair opened against: `{BA}` (primary-attested, cmp exit 0, 2704526/2704526; superseding 2d2bebba pair).
Accepted basis: Step 56 closed N=56/r=1/n=1/3 @ `19d408acc6d628d0db354660b4fe0c69cb4f0bb3` (early-payload before/inline accepted; A→B migration in before/inline NOT accepted, mandatory proof remains step 29); Steps 47/52 proved synchronous callback fault only with InvalidOperationException; Steps 26–56 artifacts preserved (verify57 pins step47/52/56 observations+compilers+samples/bridge; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step57.md` sha256 `{sha(S57+'/observation-step57.md')}` — successor of the Step 52 separate-channel outcome protocol with containment of a DIFFERENT exception type: generated native region really enters the registered callback through reverse P/Invoke; fixture seed 29 throws System.FormatException; generated adapter catches FormatException only on the managed side and returns fault outcome=1 (dummy payload 0) before returning through the C ABI; native stages 12/13 refuse by code (no success stages, would-be 88 not delivered); exactly one caller error after native return; handle exactly once (see observation §0–5).
- `samples/otherfaultsync.kolt` sha256 `{sha(S57+'/samples/otherfaultsync.kolt')}` (byte-identical to Step 52 outcomesync.kolt identity kernel); probes `samples/r-*.kolt`, `samples/rejected-triple.kolt`.
- `compiler/kolt_otherfault_native.py` sha256 `{sha(S57+'/compiler/kolt_otherfault_native.py')}` (successor of Step 52 kolt_outcome_native.py: eligibility 105-S4/parser/metadata/shape unchanged; Step 57 containment catch/scope + capability containedException/containmentScope/previousCheckedException); `transform57.py` sha256 `{sha(S57+'/transform57.py')}`; `bridge/bridge.c` sha256 `{sha(S57+'/bridge/bridge.c')}` (byte-identical to Step 52 bridge, same stages).
- `fixture/SyncProbe.cs` sha256 `{sha(S57+'/fixture/SyncProbe.cs')}` (*3+1 unchecked wrap body + FormatException seed 29 step57; no InvalidOperationException throw, no catch); `host/Program.cs` sha256 `{sha(S57+'/host/Program.cs')}` (loader/owner only, no kernel P/Invoke, no catch of fixture type); `host/OtherFaultHost.csproj` sha256 `{sha(S57+'/host/OtherFaultHost.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S57+'/inspector/Program.cs')}`; `inspector/Step57Inspector.csproj` sha256 `{sha(S57+'/inspector/Step57Inspector.csproj')}`.
- Generated: `build/generated/ManagedCaller.cs` sha256 `{sha(S57+'/build/generated/ManagedCaller.cs')}` + `build/generated/OtherFaultGenerated.csproj` sha256 `{sha(S57+'/build/generated/OtherFaultGenerated.csproj')}`; `build/otherfault.ll` sha256 `{sha(S57+'/build/otherfault.ll')}`; capability `build/otherfault-capability.json` sha256 `{sha(S57+'/build/otherfault-capability.json')}`; `build/otherfault.o` sha256 `{sha(S57+'/build/otherfault.o')}`; `build/libotherfault.so` sha256 `{sha(S57+'/build/libotherfault.so')}`.
- Drivers/verifier: `run_step57.py` sha256 `{sha(S57+'/run_step57.py')}`; `verify57.py` sha256 `{sha(S57+'/verify57.py')}`; `collect_compat57.py` sha256 `{sha(S57+'/collect_compat57.py')}`; `transform57.py` sha256 `{sha(S57+'/transform57.py')}`; `open_status57.py` sha256 `{sha(S57+'/open_status57.py')}`; `freeze_status57.py` sha256 `{sha(S57+'/freeze_status57.py')}`; `copy_checkpoint_freeze57.py` sha256 `{sha(S57+'/copy_checkpoint_freeze57.py')}`; `build_packet57.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/libotherfault.so` + `build/otherfault.o` under `build/` (canonical, reproducible from sources above); host/generated binaries under `build/*-out` (reproducible).

## Result in numbers

- Target (fresh process, exit 0, stderr empty, single pid/osTid, invocation=1): seed 29 -> HANDLE_ACQUIRED -> LINK1 -> stages 1/10 -> CALLBACK_ADAPTER_ENTER -> FIXTURE_ADJUST_ENTER -> FIXTURE_ADJUST_THROW exceptionType=System.FormatException message=controlled-other-fault-step57 -> CALLBACK_ADAPTER_CATCH same type/message/invocation outcome=1 payload=0 (before C-ABI return) -> stages 12/13 (dummy 0, no 11/2/3) -> LINK5 outcome=1 nativeReturned=true -> exactly one OtherFaultGenerated.MixedFaultException -> LOADER_FAULT_RETURN wouldBe=88 notDelivered=true -> CALLBACK_CLEARED/HANDLE_RELEASED exactly once before RESULT=FAULT_CONTAINED (traceCalls=4, failures=0). Target stdout contains no InvalidOperationException (verifier checks).
- Preserved success (fresh processes, exit 0): seed 7 -> payload 22 outcome=0; seed -2147483648 -> payload -2147483647 outcome=0 at both boundaries (traceCalls=5, handle 1/1 each). Missing control seed 7 -> outcome=2, stage14 before any call, adapter/fixture 0, would-be 22 not delivered (distinct from fault outcome=1).
- Generated/IL/IR: kernel `void(seed, code_out, payload_out)`, stub returns code with payload via out-slot; generated adapter catch (FormatException only) with scope comment (only FormatException caught; Steps 47/52 type neither thrown nor caught here); capability outcomeAbi.containedException=System.FormatException + containmentScope + previousCheckedException; no sentinel literals or payload comparisons in IR/generated (verify57 checks); inspector shows Native_kernel PinvokeImpl rva=0 ordinary Cdecl, host has no kernel P/Invoke and no fixture-type catch. Compiler probes 9/9 exit 1 no outputs; usage exit 2 x4.
- Verification: `verify57.py` **168/168 PASS exit 0** (`logs/verify-step57.log` sha256 `{sha(S57+'/logs/verify-step57.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step57.log` sha256 `{sha(S57+'/logs/compat-step57.log')}`). First-pass preserved under `logs/first-pass/` (build-artifact naming outcome.ll→otherfault.ll only; lib hash dad67d10 identical before/after; clean rerun). No verify first-failure (168/168 first run). Context7 (/dotnet/runtime reverse P/Invoke, GetFunctionPointerForDelegate, blittable out-parameter delegate, GCHandle rooting) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the exercised scenario (one Step 52 identity-kernel sample, one bound adapter, one exception type System.FormatException on seed 29, narrow catch of that type only, single thread/process). No containment of all CLR exceptions (other types outside scope, not exercised), no async failure paths, no concurrent ABA, no cleanup under forced-GC overlap, no static ownership guarantees. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S57 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

identity = [
    ("observation-step57.md", J("observation-step57.md")),
    ("do-report-step57.md", sha(DO)),
    ("samples/otherfaultsync.kolt", J("samples", "otherfaultsync.kolt")),
    ("samples/rejected-triple.kolt", J("samples", "rejected-triple.kolt")),
    ("samples/r-adjust-nested.kolt", J("samples", "r-adjust-nested.kolt")),
    ("samples/r-await.kolt", J("samples", "r-await.kolt")),
    ("samples/r-managed-adjust.kolt", J("samples", "r-managed-adjust.kolt")),
    ("samples/r-stringtype.kolt", J("samples", "r-stringtype.kolt")),
    ("samples/r-unannotated.kolt", J("samples", "r-unannotated.kolt")),
    ("samples/r-unknown-call.kolt", J("samples", "r-unknown-call.kolt")),
    ("compiler/kolt_otherfault_native.py", J("compiler", "kolt_otherfault_native.py")),
    ("transform57.py", J("transform57.py")),
    ("bridge/bridge.c", J("bridge", "bridge.c")),
    ("fixture/SyncProbe.cs", J("fixture", "SyncProbe.cs")),
    ("fixture/InteropProbe.csproj", J("fixture", "InteropProbe.csproj")),
    ("host/Program.cs", J("host", "Program.cs")),
    ("host/OtherFaultHost.csproj", J("host", "OtherFaultHost.csproj")),
    ("inspector/Program.cs", J("inspector", "Program.cs")),
    ("inspector/Step57Inspector.csproj", J("inspector", "Step57Inspector.csproj")),
    ("build/generated/ManagedCaller.cs", J("build", "generated", "ManagedCaller.cs")),
    ("build/generated/OtherFaultGenerated.csproj", J("build", "generated", "OtherFaultGenerated.csproj")),
    ("build/otherfault.ll", J("build", "otherfault.ll")),
    ("build/otherfault-capability.json", J("build", "otherfault-capability.json")),
    ("build/otherfault.o", J("build", "otherfault.o")),
    ("build/libotherfault.so", J("build", "libotherfault.so")),
    ("build/metadata-descriptor.json", J("build", "metadata-descriptor.json")),
    ("run_step57.py", J("run_step57.py")),
    ("verify57.py", J("verify57.py")),
    ("collect_compat57.py", J("collect_compat57.py")),
    ("open_status57.py", J("open_status57.py")),
    ("freeze_status57.py", J("freeze_status57.py")),
    ("copy_checkpoint_freeze57.py", J("copy_checkpoint_freeze57.py")),
    ("build_packet57.py", J("build_packet57.py")),
    ("runs/run-registered-seed29-otherfault.log", J("runs", "run-registered-seed29-otherfault.log")),
    ("runs/run-registered-seed7.log", J("runs", "run-registered-seed7.log")),
    ("runs/run-registered-seed-2147483648-extreme.log", J("runs", "run-registered-seed-2147483648-extreme.log")),
    ("runs/run-missing-seed7.log", J("runs", "run-missing-seed7.log")),
    ("runs/run-usage-noargs.log", J("runs", "run-usage-noargs.log")),
    ("runs/run-usage-noseed.log", J("runs", "run-usage-noseed.log")),
    ("runs/run-usage-badmode.log", J("runs", "run-usage-badmode.log")),
    ("runs/run-usage-badseed.log", J("runs", "run-usage-badseed.log")),
    ("logs/verify-step57.log", J("logs", "verify-step57.log")),
    ("logs/compat-step57.log", J("logs", "compat-step57.log")),
    ("logs/task-start-compat-step57.log", J("logs", "task-start-compat-step57.log")),
    ("logs/otherfault-summary.log", J("logs", "otherfault-summary.log")),
    ("logs/metadata-inspector-generated.log", J("logs", "metadata-inspector-generated.log")),
    ("logs/metadata-inspector-host.log", J("logs", "metadata-inspector-host.log")),
    ("logs/il-inspector-generated.log", J("logs", "il-inspector-generated.log")),
    ("logs/il-inspector-host.log", J("logs", "il-inspector-host.log")),
    ("logs/nm-otherfault.log", J("logs", "nm-otherfault.log")),
    ("logs/first-pass/otherfault-summary.log", J("logs", "first-pass", "otherfault-summary.log")),
]
id_lines = "\n".join(f"- {name} {h}" for name, h in identity)

header = f"""# CHECK packet — Step 57 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 57: {SES},
N=57/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step57-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: {BA}.

## Candidate identity (exact files CHECK must judge)

{id_lines}

## Evidence index

- runs/run-registered-seed29-otherfault.log (TARGET: HANDLE_ACQUIRED -> LINK1/stage1/stage10 -> CALLBACK_ADAPTER_ENTER -> FIXTURE_ADJUST_ENTER -> FIXTURE_ADJUST_THROW System.FormatException controlled-other-fault-step57 invocation=1 arg=29 -> CALLBACK_ADAPTER_CATCH same type/invocation outcome=1 payload=0 -> stages12/13 -> LINK5 outcome=1 nativeReturned=true -> exactly one OtherFaultGenerated.MixedFaultException -> would-be 88 notDelivered -> CALLBACK_CLEARED/HANDLE_RELEASED once -> RESULT=FAULT_CONTAINED exit0 stderr empty; stdout has no InvalidOperationException)
- runs/run-registered-seed7.log + run-registered-seed-2147483648-extreme.log (success preserved: payload 22 / -2147483647 outcome=0 at both boundaries, traceCalls=5, handle 1/1)
- runs/run-missing-seed7.log (control only: stage14 before any call -> outcome=2 distinct from fault outcome=1, adapter/fixture 0, HANDLE_NOT_ACQUIRED)
- build/otherfault.ll + build/otherfault-capability.json (outcomeAbi 0/1/2 separate-channel; containedException=System.FormatException; containmentScope FormatException-only before C-ABI return, other types outside; previousCheckedException InvalidOperationException Steps 47/52)
- build/generated/ManagedCaller.cs + logs/il-inspector-generated.log (adapter catch FormatException only with scope comment; returns Success/Fault only; caller branches only on outcomeCode; Native_kernel PinvokeImpl rva=0 ordinary Cdecl, no suppress callconv)
- logs/metadata-inspector-generated.log + logs/metadata-inspector-host.log + logs/il-inspector-host.log (host: GCHandle/GetFunctionPointerForDelegate/generated managedCaller, no Native_kernel, no fixture-type catch)
- logs/nm-otherfault.log (kernel/transition/setter T; undefined only kolt_mixed_trace); logs/opt-verify-otherfault.log + logs/llc-otherfault.log exit 0
- logs/compile-probe-*.log (9 probes exit 1 no outputs) + runs/run-usage-*.log (exit 2 x4); logs/first-pass/ (naming-only fix preserved, lib hash identical)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step57.log (168/168 PASS); logs/compat-step57.log + logs/task-start-compat-step57.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- 105-CALLBACK-OTHER-FAULT-1: sample/compiler/fixture/generated/IR + target trace link the generated native region (stage1/stage10, stub call) to actual callback entry (CALLBACK_ADAPTER_ENTER/FIXTURE_ADJUST_ENTER invocation=1) and to the thrown type (FIXTURE_ADJUST_THROW System.FormatException). CHECK should confirm the callback pointer is the registered rooted delegate (HANDLE_ACQUIRED/CALLBACK_REGISTERED before LINK1, host IL GetFunctionPointerForDelegate + generated setter), that the throw is in the fixture body (fixture source throw line, seed 29), and that no InvalidOperationException throw/catch or stdout occurrence exists in the target (not a repetition, not missing-callback: adapter/fixture invocations are 1, not 0).
- 105-CALLBACK-OTHER-FAULT-2: containment is in generated adapter source/IL + capability scope: catch (FormatException only) converts to outcome=1/dummy before C-ABI return; order throw->catch->stage12->stage13->LINK5(nativeReturned=true)->exactly one caller fault proves native handled the refusal (no stages 11/2/3, would-be 88 notDelivered) and no unwinding through the ABI (no CHECK_FAIL/Unhandled, host exit 0 with RESULT, not a crash/nonzero code alone). Scope: only FormatException caught; previous Step 47/52 type neither thrown nor caught; other types outside scope/not exercised.
- 105-CALLBACK-OTHER-FAULT-3: handle history in target + success runs (acquired before LINK1, cleared+released once after LINK5 before RESULT, beforeExit=true) with opaque rooted handle (GCHandle nonzero in trace/inspector); success path preserved on same binary/protocol (seed7 and extreme payload outcome=0 at both boundaries); reproducible argv/versions/exits in logs.
- Compatibility: verify57.py + collect_compat57.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step57 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
