#!/usr/bin/env python3
"""Assemble Step 58 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S58 = WT + "/.pdca/issue-104-105/rv1/step58"
OUT = S58 + "/check-packet-step58-pending-attestation.md"
DO = S58 + "/do-report-step58.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step58-boundary.md"
assert sha(PLAN) == "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
assert SES.startswith("ses_"), SES
BA = "6ac48acf17419dc5b70e1949ff83c57a829f416d7a0c14a6fa87c0b6ef7be1bd"

do_report = f"""# DO report — Step 58 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=58/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step58-boundary.md` sha256 `3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281`.
Boundary pair opened against: `{BA}` (primary-attested, cmp exit 0, 2753493/2753493; superseding 7ad7ae99 pair).
Accepted basis: Step 57 closed N=57/r=1/n=1/3 @ `6fe6470f5170045f29fd5507e88dc31d06967f9d` (seed 29 FormatException narrow-catch containment accepted; Steps 47+57 narrow handlers in different variants are not one unified boundary; A->B migration proof remains step 29); Steps 26–57 artifacts preserved (verify58 pins step47/52/56/57 observations+compilers+samples/bridge; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step58.md` sha256 `{sha(S58+'/observation-step58.md')}` — successor of the Step 52/57 separate-channel outcome protocol with ONE common containment handler: generated native region really enters the registered callback through reverse P/Invoke on ONE build; fixture seed 29 throws System.FormatException and seed 30 throws System.InvalidOperationException; the single generated adapter catch (System.Exception) handler (naming neither fixture type) converts either escape to fault outcome=1 (dummy payload 0) before returning through the C ABI; native stages 12/13 refuse by code (no success stages, would-be 88/91 not delivered); exactly one caller error after native return in each case; handle exactly once (see observation §0–5).
- `samples/unifiedfaultsync.kolt` sha256 `{sha(S58+'/samples/unifiedfaultsync.kolt')}` (byte-identical to Step 57 otherfaultsync.kolt identity kernel); probes `samples/r-*.kolt`, `samples/rejected-triple.kolt`.
- `compiler/kolt_unifiedfault_native.py` sha256 `{sha(S58+'/compiler/kolt_unifiedfault_native.py')}` (successor of Step 57 kolt_otherfault_native.py: eligibility 105-S4/parser/metadata/shape unchanged; Step 58 unified containment catch (Exception)/containmentRule + exceptionTypesExercisedOnThisBuild/containmentScope); `transform58.py` sha256 `{sha(S58+'/transform58.py')}`; `bridge/bridge.c` sha256 `{sha(S58+'/bridge/bridge.c')}` (byte-identical to Step 57 bridge, same stages).
- `fixture/SyncProbe.cs` sha256 `{sha(S58+'/fixture/SyncProbe.cs')}` (*3+1 unchecked wrap body + FormatException seed 29 and InvalidOperationException seed 30 on one build; no catch); `host/Program.cs` sha256 `{sha(S58+'/host/Program.cs')}` (loader/owner only, no kernel P/Invoke, no catch of either fixture type); `host/UnifiedFaultHost.csproj` sha256 `{sha(S58+'/host/UnifiedFaultHost.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S58+'/inspector/Program.cs')}`; `inspector/Step58Inspector.csproj` sha256 `{sha(S58+'/inspector/Step58Inspector.csproj')}`.
- Generated: `build/generated/ManagedCaller.cs` sha256 `{sha(S58+'/build/generated/ManagedCaller.cs')}` (catch (Exception ex); zero FormatException/InvalidOperationException strings) + `build/generated/UnifiedFaultGenerated.csproj` sha256 `{sha(S58+'/build/generated/UnifiedFaultGenerated.csproj')}`; `build/unifiedfault.ll` sha256 `{sha(S58+'/build/unifiedfault.ll')}`; capability `build/unifiedfault-capability.json` sha256 `{sha(S58+'/build/unifiedfault-capability.json')}`; `build/unifiedfault.o` sha256 `{sha(S58+'/build/unifiedfault.o')}`; `build/libunifiedfault.so` sha256 `{sha(S58+'/build/libunifiedfault.so')}`.
- Drivers/verifier: `run_step58.py` sha256 `{sha(S58+'/run_step58.py')}`; `verify58.py` sha256 `{sha(S58+'/verify58.py')}`; `collect_compat58.py` sha256 `{sha(S58+'/collect_compat58.py')}`; `transform58.py` sha256 `{sha(S58+'/transform58.py')}`; `open_status58.py` sha256 `{sha(S58+'/open_status58.py')}`; `freeze_status58.py` sha256 `{sha(S58+'/freeze_status58.py')}`; `copy_checkpoint_freeze58.py` sha256 `{sha(S58+'/copy_checkpoint_freeze58.py')}`; `build_packet58.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/libunifiedfault.so` + `build/unifiedfault.o` under `build/` (canonical, reproducible from sources above); host/generated binaries under `build/*-out` (reproducible).

## Result in numbers

- Target A (fresh process, exit 0, stderr empty, single pid/osTid, invocation=1): seed 29 -> HANDLE_ACQUIRED -> LINK1 -> stages 1/10 -> CALLBACK_ADAPTER_ENTER -> FIXTURE_ADJUST_ENTER -> FIXTURE_ADJUST_THROW exceptionType=System.FormatException message=controlled-unified-fault-step58-format -> CALLBACK_ADAPTER_CATCH same type/message/invocation outcome=1 payload=0 (before C-ABI return) -> stages 12/13 (dummy 0, no 11/2/3) -> LINK5 outcome=1 nativeReturned=true -> exactly one UnifiedFaultGenerated.MixedFaultException -> LOADER_FAULT_RETURN wouldBe=88 notDelivered=true -> CALLBACK_CLEARED/HANDLE_RELEASED exactly once before RESULT=FAULT_CONTAINED (traceCalls=4, failures=0). Target A stdout contains no InvalidOperationException (verifier checks).
- Target B (fresh process, exit 0, stderr empty, single pid/osTid, invocation=1, SAME build/host/lib): seed 30 -> same chain with FIXTURE_ADJUST_THROW exceptionType=System.InvalidOperationException message=controlled-unified-fault-step58-invalidoperation -> CALLBACK_ADAPTER_CATCH same type/message/invocation outcome=1 payload=0 via the SAME common handler -> stages 12/13 -> LINK5 outcome=1 -> exactly one MixedFaultException -> wouldBe=91 notDelivered=true -> handle exactly once -> RESULT=FAULT_CONTAINED (traceCalls=4). Target B stdout contains no FormatException (verifier checks). Same-build binding: summary same_build_single_compile=true with lib/compiler/generated/fixture/ll/host-exe hashes re-verified by verify58 against current artifacts; both run argv lines name the same host exe (only seed differs) with identical LD_LIBRARY_PATH.
- Preserved success (fresh processes, exit 0): seed 7 -> payload 22 outcome=0; seed -2147483648 -> payload -2147483647 outcome=0 at both boundaries (traceCalls=5, handle 1/1 each). Missing control seed 7 -> outcome=2, stage14 before any call, adapter/fixture 0, would-be 22 not delivered (distinct from fault outcome=1).
- Generated/IL/IR: kernel `void(seed, code_out, payload_out)`, stub returns code with payload via out-slot; generated adapter ONE catch (Exception ex) with scope comment (common handler named no fixture type; generated source contains zero FormatException/InvalidOperationException strings); capability outcomeAbi.containmentRule (catch System.Exception, no type-name matching) + exceptionTypesExercisedOnThisBuild=[FormatException, InvalidOperationException] + containmentScope (supported callback body ordinary catchable only); no sentinel literals or payload comparisons in IR/generated (verify58 checks); inspector shows Native_kernel PinvokeImpl rva=0 ordinary Cdecl, host has no kernel P/Invoke and no fixture-type catch. Compiler probes 9/9 exit 1 no outputs; usage exit 2 x4.
- Verification: `verify58.py` **196/196 PASS exit 0** (`logs/verify-step58.log` sha256 `{sha(S58+'/logs/verify-step58.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step58.log` sha256 `{sha(S58+'/logs/compat-step58.log')}`). Runner first run clean (failures=[]). Verify first run 195/196 (verifier phrase vs docstring line-wrap only; candidate unchanged) preserved under `logs/first-pass/verify-step58-first-195of196.log` with runner summary/target copies; verifier whitespace-normalization fix only, rerun 196/196. Context7 (/dotnet/runtime reverse P/Invoke, GetFunctionPointerForDelegate, blittable out-parameter delegate, GCHandle rooting, unmanaged-to-managed exception boundary) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the exercised scenario (one Step 52 identity-kernel sample, one bound adapter, one common catch (System.Exception) handler, two exercised ordinary BCL types on seeds 29/30 of one build, single thread/process). The common rule's generality rests on its representation (one catch on the base type naming no concrete type in compiler/generated/capability), exercised by both types; not claimed: fatal process failures, other ABI paths, general CLR exception lowering, async failure paths, concurrent release/ABA, cleanup under forced-GC overlap, static ownership guarantees. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S58 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

identity = [
    ("observation-step58.md", J("observation-step58.md")),
    ("do-report-step58.md", sha(DO)),
    ("samples/unifiedfaultsync.kolt", J("samples", "unifiedfaultsync.kolt")),
    ("samples/rejected-triple.kolt", J("samples", "rejected-triple.kolt")),
    ("samples/r-adjust-nested.kolt", J("samples", "r-adjust-nested.kolt")),
    ("samples/r-await.kolt", J("samples", "r-await.kolt")),
    ("samples/r-managed-adjust.kolt", J("samples", "r-managed-adjust.kolt")),
    ("samples/r-stringtype.kolt", J("samples", "r-stringtype.kolt")),
    ("samples/r-unannotated.kolt", J("samples", "r-unannotated.kolt")),
    ("samples/r-unknown-call.kolt", J("samples", "r-unknown-call.kolt")),
    ("compiler/kolt_unifiedfault_native.py", J("compiler", "kolt_unifiedfault_native.py")),
    ("transform58.py", J("transform58.py")),
    ("bridge/bridge.c", J("bridge", "bridge.c")),
    ("fixture/SyncProbe.cs", J("fixture", "SyncProbe.cs")),
    ("fixture/InteropProbe.csproj", J("fixture", "InteropProbe.csproj")),
    ("host/Program.cs", J("host", "Program.cs")),
    ("host/UnifiedFaultHost.csproj", J("host", "UnifiedFaultHost.csproj")),
    ("inspector/Program.cs", J("inspector", "Program.cs")),
    ("inspector/Step58Inspector.csproj", J("inspector", "Step58Inspector.csproj")),
    ("build/generated/ManagedCaller.cs", J("build", "generated", "ManagedCaller.cs")),
    ("build/generated/UnifiedFaultGenerated.csproj", J("build", "generated", "UnifiedFaultGenerated.csproj")),
    ("build/unifiedfault.ll", J("build", "unifiedfault.ll")),
    ("build/unifiedfault-capability.json", J("build", "unifiedfault-capability.json")),
    ("build/unifiedfault.o", J("build", "unifiedfault.o")),
    ("build/libunifiedfault.so", J("build", "libunifiedfault.so")),
    ("build/metadata-descriptor.json", J("build", "metadata-descriptor.json")),
    ("run_step58.py", J("run_step58.py")),
    ("verify58.py", J("verify58.py")),
    ("collect_compat58.py", J("collect_compat58.py")),
    ("open_status58.py", J("open_status58.py")),
    ("freeze_status58.py", J("freeze_status58.py")),
    ("copy_checkpoint_freeze58.py", J("copy_checkpoint_freeze58.py")),
    ("build_packet58.py", J("build_packet58.py")),
    ("runs/run-registered-seed29-unified-fault-format.log", J("runs", "run-registered-seed29-unified-fault-format.log")),
    ("runs/run-registered-seed30-unified-fault-invalidoperation.log", J("runs", "run-registered-seed30-unified-fault-invalidoperation.log")),
    ("runs/run-registered-seed7.log", J("runs", "run-registered-seed7.log")),
    ("runs/run-registered-seed-2147483648-extreme.log", J("runs", "run-registered-seed-2147483648-extreme.log")),
    ("runs/run-missing-seed7.log", J("runs", "run-missing-seed7.log")),
    ("runs/run-usage-noargs.log", J("runs", "run-usage-noargs.log")),
    ("runs/run-usage-noseed.log", J("runs", "run-usage-noseed.log")),
    ("runs/run-usage-badmode.log", J("runs", "run-usage-badmode.log")),
    ("runs/run-usage-badseed.log", J("runs", "run-usage-badseed.log")),
    ("logs/verify-step58.log", J("logs", "verify-step58.log")),
    ("logs/compat-step58.log", J("logs", "compat-step58.log")),
    ("logs/task-start-compat-step58.log", J("logs", "task-start-compat-step58.log")),
    ("logs/unifiedfault-summary.log", J("logs", "unifiedfault-summary.log")),
    ("logs/metadata-inspector-generated.log", J("logs", "metadata-inspector-generated.log")),
    ("logs/metadata-inspector-host.log", J("logs", "metadata-inspector-host.log")),
    ("logs/il-inspector-generated.log", J("logs", "il-inspector-generated.log")),
    ("logs/nm-unifiedfault.log", J("logs", "nm-unifiedfault.log")),
    ("logs/first-pass/verify-step58-first-195of196.log", J("logs", "first-pass", "verify-step58-first-195of196.log")),
    ("logs/first-pass/unifiedfault-summary.log", J("logs", "first-pass", "unifiedfault-summary.log")),
]
id_lines = "\n".join(f"- {name} {h}" for name, h in identity)

header = f"""# CHECK packet — Step 58 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 58: {SES},
N=58/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step58-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: {BA}.

## Candidate identity (exact files CHECK must judge)

{id_lines}

## Evidence index

- runs/run-registered-seed29-unified-fault-format.log (TARGET A: HANDLE_ACQUIRED -> LINK1/stage1/stage10 -> CALLBACK_ADAPTER_ENTER -> FIXTURE_ADJUST_ENTER -> FIXTURE_ADJUST_THROW System.FormatException controlled-unified-fault-step58-format invocation=1 arg=29 -> CALLBACK_ADAPTER_CATCH same type/invocation outcome=1 payload=0 -> stages12/13 -> LINK5 outcome=1 nativeReturned=true -> exactly one UnifiedFaultGenerated.MixedFaultException -> would-be 88 notDelivered -> CALLBACK_CLEARED/HANDLE_RELEASED once -> RESULT=FAULT_CONTAINED exit0 stderr empty; stdout has no InvalidOperationException)
- runs/run-registered-seed30-unified-fault-invalidoperation.log (TARGET B on the SAME build: identical chain, System.InvalidOperationException controlled-unified-fault-step58-invalidoperation invocation=1 arg=30, would-be 91 notDelivered, RESULT=FAULT_CONTAINED; stdout has no FormatException)
- logs/unifiedfault-summary.log (same_build_single_compile=true; lib/compiler/generated/fixture/ll/host-exe hashes; both target tags ok=True exit0 in one runner invocation)
- runs/run-registered-seed7.log + run-registered-seed-2147483648-extreme.log (success preserved: payload 22 / -2147483647 outcome=0 at both boundaries, traceCalls=5, handle 1/1)
- runs/run-missing-seed7.log (control only: stage14 before any call -> outcome=2 distinct from fault outcome=1, adapter/fixture 0, HANDLE_NOT_ACQUIRED)
- build/unifiedfault.ll + build/unifiedfault-capability.json (outcomeAbi 0/1/2 separate-channel; containmentRule ONE common catch (System.Exception) handler, no fixture type-name matching, before C-ABI return; exceptionTypesExercisedOnThisBuild=[System.FormatException, System.InvalidOperationException]; containmentScope supported-callback-body ordinary catchable only, fatal/other-ABI/lowering outside)
- build/generated/ManagedCaller.cs + logs/il-inspector-generated.log (adapter ONE catch (Exception ex) naming NEITHER fixture type — generated source contains zero FormatException/InvalidOperationException strings; returns Success/Fault only; caller branches only on outcomeCode; Native_kernel PinvokeImpl rva=0 ordinary Cdecl, no suppress callconv)
- logs/metadata-inspector-generated.log + logs/metadata-inspector-host.log + logs/il-inspector-host.log (host: GCHandle/GetFunctionPointerForDelegate/generated managedCaller, no Native_kernel, no catch of either fixture type)
- logs/nm-unifiedfault.log (kernel/transition/setter T; undefined only kolt_mixed_trace); logs/opt-verify-unifiedfault.log + logs/llc-unifiedfault.log exit 0
- logs/compile-probe-*.log (9 probes exit 1 no outputs) + runs/run-usage-*.log (exit 2 x4); logs/first-pass/ (runner first run clean; verify first run 195/196 verifier-phrase preserved, candidate unchanged)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step58.log (196/196 PASS); logs/compat-step58.log + logs/task-start-compat-step58.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- 105-SYNC-CONTAIN-1: sample/compiler/fixture/generated/IR + BOTH target traces link the generated native region (stage1/stage10, stub call) to actual callback entry (CALLBACK_ADAPTER_ENTER/FIXTURE_ADJUST_ENTER invocation=1) and to each thrown type (seed29 FormatException, seed30 InvalidOperationException). CHECK should confirm ONE build: single compile log, summary hashes == current lib/compiler/generated/fixture/ll/host-exe, both run argv/log lines name the same host exe with identical LD_LIBRARY_PATH, each target stdout absent the other type/message; callback pointer is the registered rooted delegate (HANDLE_ACQUIRED/CALLBACK_REGISTERED before LINK1, host IL GetFunctionPointerForDelegate + generated setter); throws are in the fixture body (fixture source, seeds 29/30); host catches neither fixture type (no host-substituted status).
- 105-SYNC-CONTAIN-2: common rule is in generated adapter source/IL + capability: ONE catch (Exception ex) handler converting to outcome=1/dummy before C-ABI return, naming no concrete exception type (generated source contains zero FormatException/InvalidOperationException occurrences — conversion cannot depend on matching the two fixture names); capability containmentRule/containmentScope state rule and limits (supported callback body ordinary catchable exceptions only; fatal process failures/other ABI paths/general CLR lowering outside scope). Trace order throw->catch->stage12->stage13->LINK5(nativeReturned=true)->exactly one caller fault in BOTH traces proves native handled the refusal (no stages 11/2/3, would-be 88/91 notDelivered) and no unwinding through the ABI (no CHECK_FAIL/Unhandled, host exit 0 with RESULT, not a crash/nonzero code alone). Two runs alone do not prove generality; judge the rule representation in compiler/generated/capability/IR.
- 105-SYNC-CONTAIN-3: handle history in both targets + success runs (acquired before LINK1, cleared+released once after LINK5 before RESULT, beforeExit=true) with opaque rooted handle (GCHandle nonzero in trace/inspector); success path preserved on the same binary/protocol (seed7 and extreme payload outcome=0 at both boundaries); reproducible argv/versions/exits in logs.
- Compatibility: verify58.py + collect_compat58.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step58 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
