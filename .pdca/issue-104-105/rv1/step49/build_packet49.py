#!/usr/bin/env python3
"""Assemble Step 49 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S49 = WT + "/.pdca/issue-104-105/rv1/step49"
OUT = S49 + "/check-packet-step49-pending-attestation.md"
DO = S49 + "/do-report-step49.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step49-boundary.md"
assert sha(PLAN) == "add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4"
SES = os.environ.get("OPENCODE_SESSION_ID", "ses_d45d14ce5ffe5EmYDFZdm1z5Gd")

do_report = f"""# DO report — Step 49 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=49/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step49-boundary.md` sha256 `add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4`.
Boundary pair opened against: `0849e20d8526a57158de562753e466323e1a80e95e9d100331cafb1d73359c81` (primary-attested, cmp exit 0, 2314204/2314204).
Accepted basis: Step 48 closed N=48/r=1/n=1/3 @ `a872a144efc970e46057519eae1281200d7161d7`; Steps 26–48 artifacts preserved (verify49 pins step40/step46/step47/step48 observation+sample+compiler; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step49.md` sha256 `{sha(S49+'/observation-step49.md')}` — missing-callback detection before the call in the generated stub/kernel/caller (stage14/15, ABI -2147483648, exactly one MixedMissingCallbackException after normal ABI return), with registered success and called-callback fault controls preserved (see observation §0–5).
- `eligibility-rule-105-S4.md` sha256 `{sha(S49+'/eligibility-rule-105-S4.md')}` (rule unchanged from Step 48; R1–R4).
- `samples/mixedsync.kolt` sha256 `{sha(S49+'/samples/mixedsync.kolt')}` (byte-identical to accepted Step 40 sample); `samples/rejected-triple.kolt` sha256 `{sha(S49+'/samples/rejected-triple.kolt')}`; probes `samples/r-*.kolt`.
- `compiler/kolt_missing_native.py` sha256 `{sha(S49+'/compiler/kolt_missing_native.py')}` (successor of Step 48 eligibility compiler + Step 47 fault containment; derivation in `transform_compiler49.py` + `emit_managed49_snippet.txt`); `bridge/bridge.c` sha256 `{sha(S49+'/bridge/bridge.c')}` (stages 14/15 added).
- `fixture/SyncProbe.cs` sha256 `{sha(S49+'/fixture/SyncProbe.cs')}` (Adjust bound with controlled fault seed 13; Triple real-but-unbound); `fixture/InteropProbe.csproj`.
- `host/Program.cs` sha256 `{sha(S49+'/host/Program.cs')}` (registered|missing loader; missing mode creates no delegate/handle/setter call and still invokes generated caller); `host/MissingHost.csproj`.
- `inspector/Program.cs` sha256 `{sha(S49+'/inspector/Program.cs')}`; `inspector/Step49Inspector.csproj`.
- Generated: `build/generated/ManagedCaller.cs` sha256 `{sha(S49+'/build/generated/ManagedCaller.cs')}` + `build/generated/MissingGenerated.csproj` sha256 `{sha(S49+'/build/generated/MissingGenerated.csproj')}`; `build/missing.ll` sha256 `{sha(S49+'/build/missing.ll')}`; capability `build/missing-capability.json` sha256 `{sha(S49+'/build/missing-capability.json')}`; `build/metadata-descriptor.json` sha256 `{sha(S49+'/build/metadata-descriptor.json')}`; canonical `build/missing.o` sha256 `{sha(S49+'/build/missing.o')}`.
- Drivers/verifier: `run_step49.py` sha256 `{sha(S49+'/run_step49.py')}`; `verify49.py` sha256 `{sha(S49+'/verify49.py')}`; `collect_compat49.py` sha256 `{sha(S49+'/collect_compat49.py')}`; `open_status49.py` sha256 `{sha(S49+'/open_status49.py')}`; `freeze_status49.py` sha256 `{sha(S49+'/freeze_status49.py')}`; `copy_checkpoint_freeze49.py` sha256 `{sha(S49+'/copy_checkpoint_freeze49.py')}`; `build_packet49.py` (this script; identity is the frozen file at attestation); `transform_compiler49.py` sha256 `{sha(S49+'/transform_compiler49.py')}`; `emit_managed49_snippet.txt` sha256 `{sha(S49+'/emit_managed49_snippet.txt')}`.
- Build artifacts: `build/libmissing.so` + `build/missing.o` under `build/` (canonical, reproducible from sources above); host/generated binaries under `build/*-out` (reproducible).

## Result in numbers

- Missing seeds 7 and 0 (fresh processes, no registration): BRIDGE_BEGIN→CALLBACK_NOT_REGISTERED(callId=1,seed,setterCalled=false,handleAcquired=0)→LOADER_ENTER mode=missing→LINK1→stage1 value=seed→stage10→stage14 transition-missing-callback-detected value=seed→stage15 kernel-missing-callback-return value=-2147483648→LINK5_MANAGED_CALLER_MISSING_RETURN nativeReturned=true→exactly one MISSING_CALLBACK_OBSERVED (MixedMissingCallbackException, code=-2147483648, afterNativeReturn=true)→LOADER_MISSING_RETURN would-be 49/7 notDelivered=true→HANDLE_NOT_ACQUIRED→RESULT=MISSING_CALLBACK_REFUSED, traceCalls=4, adapter/fixture/Triple invocations 0, exit 0, stderr empty. No stages 11/12/13/2/3, no adapter/fixture events.
- Registered controls preserved: seed7 success 7→22→49 (stages 1,10,11,2,3, traceCalls=5, RESULT=OK); seed13 fault (fixture THROW controlled-fault-step49→adapter CATCH abiError=-2147483647→stages12/13→LINK5 error→exactly one MixedFaultException, traceCalls=4, RESULT=FAULT_CONTAINED). Missing outcome (-2147483648/MixedMissingCallbackException/stage14-15) is distinct from both success (49/7) and called-callback fault (-2147483647/MixedFaultException/stage12-13) on the exercised seeds.
- Eligibility preserved: capability ruleId 105-S4, kernel native-eligible + one ADAPTER_ROUTE to blob 00010808; IR missing.cb contains trace14+ret -2147483648 and NO call to %cb, call.cb calls %cb; probes 9/9 exit 1 no outputs (rejected-triple ELIGIBILITY_REJECT reached, distinct from runtime refusal). Usage exit 2 x4. Cleanup: registered handle acquired/cleared/freed exactly once before exit; missing mode never creates a handle (HANDLE_NOT_ACQUIRED, 0/0).
- Verification: `verify49.py` **163/163 PASS exit 0** (`logs/verify-step49.log` sha256 `{sha(S49+'/logs/verify-step49.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step49.log` sha256 `{sha(S49+'/logs/compat-step49.log')}`). No first-failed runs (runner/verifier passed first attempt). Context7 (/dotnet/runtime GetFunctionPointerForDelegate, GCHandle Alloc/Free; no new APIs beyond Steps 40/47/48) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on exercised sample/seeds (one eligible sample, one bound adapter Adjust, whole-val shape, synchronous single process/thread; missing seeds 7/0, fault seed 13). No ordinary-caller acquire-denied claim, no whole-Int sentinel non-collision, no containment of other exceptions, no concurrent ABA, no cleanup under forced GC, no general automatic partitioner. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S49 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

header = f"""# CHECK packet — Step 49 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 49: {SES},
N=49/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step49-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: 0849e20d8526a57158de562753e466323e1a80e95e9d100331cafb1d73359c81.

## Candidate identity (exact files CHECK must judge)

- observation-step49.md {J('observation-step49.md')}
- eligibility-rule-105-S4.md {J('eligibility-rule-105-S4.md')}
- do-report-step49.md {sha(DO)}
- samples/mixedsync.kolt {J('samples','mixedsync.kolt')}
- samples/rejected-triple.kolt {J('samples','rejected-triple.kolt')}
- samples/r-stringtype.kolt {J('samples','r-stringtype.kolt')}
- samples/r-unannotated.kolt {J('samples','r-unannotated.kolt')}
- samples/r-managed-adjust.kolt {J('samples','r-managed-adjust.kolt')}
- samples/r-adjust-nested.kolt {J('samples','r-adjust-nested.kolt')}
- samples/r-unknown-call.kolt {J('samples','r-unknown-call.kolt')}
- samples/r-await.kolt {J('samples','r-await.kolt')}
- compiler/kolt_missing_native.py {J('compiler','kolt_missing_native.py')}
- bridge/bridge.c {J('bridge','bridge.c')}
- fixture/SyncProbe.cs {J('fixture','SyncProbe.cs')}
- fixture/InteropProbe.csproj {J('fixture','InteropProbe.csproj')}
- host/Program.cs {J('host','Program.cs')}
- host/MissingHost.csproj {J('host','MissingHost.csproj')}
- inspector/Program.cs {J('inspector','Program.cs')}
- inspector/Step49Inspector.csproj {J('inspector','Step49Inspector.csproj')}
- build/generated/ManagedCaller.cs {J('build','generated','ManagedCaller.cs')}
- build/generated/MissingGenerated.csproj {J('build','generated','MissingGenerated.csproj')}
- build/missing.ll {J('build','missing.ll')}
- build/missing-capability.json {J('build','missing-capability.json')}
- build/missing.o {J('build','missing.o')}
- build/libmissing.so {J('build','libmissing.so')}
- build/metadata-descriptor.json {J('build','metadata-descriptor.json')}
- run_step49.py {J('run_step49.py')}
- verify49.py {J('verify49.py')}
- collect_compat49.py {J('collect_compat49.py')}
- open_status49.py {J('open_status49.py')}
- freeze_status49.py {J('freeze_status49.py')}
- copy_checkpoint_freeze49.py {J('copy_checkpoint_freeze49.py')}
- build_packet49.py {J('build_packet49.py')}
- transform_compiler49.py {J('transform_compiler49.py')}
- emit_managed49_snippet.txt {J('emit_managed49_snippet.txt')}
- runs/run-registered-seed7.log {J('runs','run-registered-seed7.log')}
- runs/run-registered-seed13-fault.log {J('runs','run-registered-seed13-fault.log')}
- runs/run-missing-seed7.log {J('runs','run-missing-seed7.log')}
- runs/run-missing-seed0.log {J('runs','run-missing-seed0.log')}
- runs/run-usage-noargs.log {J('runs','run-usage-noargs.log')}
- runs/run-usage-noseed.log {J('runs','run-usage-noseed.log')}
- runs/run-usage-badmode.log {J('runs','run-usage-badmode.log')}
- runs/run-usage-badseed.log {J('runs','run-usage-badseed.log')}
- logs/verify-step49.log {J('logs','verify-step49.log')}
- logs/compat-step49.log {J('logs','compat-step49.log')}
- logs/task-start-compat-step49.log {J('logs','task-start-compat-step49.log')}
- logs/metadata-inspector-fixture.log {J('logs','metadata-inspector-fixture.log')}
- logs/metadata-inspector-generated.log {J('logs','metadata-inspector-generated.log')}
- logs/il-inspector-generated.log {J('logs','il-inspector-generated.log')}
- logs/metadata-inspector-host.log {J('logs','metadata-inspector-host.log')}
- logs/il-inspector-host.log {J('logs','il-inspector-host.log')}
- logs/nm-missing.log {J('logs','nm-missing.log')}

## Evidence index

- runs/run-missing-seed{{7,0}}.log (CALLBACK_NOT_REGISTERED callId=1→LOADER_ENTER mode=missing→LINK1→stage1→stage10→stage14 missing value=seed→stage15 value=-2147483648→LINK5_MANAGED_CALLER_MISSING_RETURN nativeReturned=true→exactly one MISSING_CALLBACK_OBSERVED MixedMissingCallbackException code=-2147483648 afterNativeReturn=true→LOADER_MISSING_RETURN would-be 49/7 notDelivered=true→HANDLE_NOT_ACQUIRED→RESULT=MISSING_CALLBACK_REFUSED traceCalls=4 adapter/fixture=0 handle 0/0, exit 0, stderr empty; no adapter/fixture/stage11-13/2/3 events)
- runs/run-registered-seed7.log (success control 49, stages 1,10,11,2,3, traceCalls=5, RESULT=OK, handle exactly-once) + runs/run-registered-seed13-fault.log (fault control: THROW→CATCH abiError=-2147483647→stages12/13→LINK5 error→exactly one MixedFaultException, RESULT=FAULT_CONTAINED) — both distinguish the missing outcome from success and from a called-callback exception
- logs/compile-probe-*.log + logs/unsupported-summary.log (9 probes exit 1 no outputs; rejected-triple ELIGIBILITY_REJECT/no-applicable-adapter without `unsupported syntax` — compile-time eligibility distinct from runtime missing refusal)
- logs/metadata-inspector-fixture.log (Adjust+Triple both blob 00010808 — Triple exists but unbound); logs/metadata-inspector-generated.log + logs/il-inspector-generated.log (Native_kernel PInvokeImpl ordinary Cdecl, ContainedAdjust calls Body with catch, both exception types, no suppress callconv); logs/il-inspector-host.log (generated managedCaller called, GetFunctionPointerForDelegate+GCHandle.Alloc/Free present as registered-branch call sites, no kernel PInvoke — runtime logs prove missing branch did not execute them)
- build/missing-capability.json (ruleId 105-S4, kernel native-eligible, one ADAPTER_ROUTE stub+boundDeclaration; managedCaller managed-caller-entry-not-native) + build/missing.ll (stub null-check before call, missing.cb trace14+ret -2147483648 with NO call to %cb, call.cb call+fault compare, kernel missing1 stage15/fault1 stage13/ok1 stage2 order); logs/generated-managed-source.log; logs/nm-missing.log (undefined=kolt_mixed_trace only)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step49.log (163/163); logs/compat-step49.log + logs/task-start-compat-step49.log; no first-failed runs

## Proving routes suggested for CHECK (CHECK owns the verdict)

- MISSING-CALLBACK-1: eligible sample mixedsync.kolt (byte-identical Step 40) passes eligibility (capability decision native-eligible + ADAPTER_ROUTE to exact Adjust blob 00010808, descriptor from actual fixture dll) and compiles; generated ManagedCaller enters native region (LINK1/stage1/stage10 in missing runs) where the generated stub detects the absent registration (stage14 after null-check, before any call in IR and in execution). Executed refusal is distinguished from linking error (process reaches kernel/stub), from a host guard (host invokes generated caller unconditionally in missing mode; no HANDLE_ACQUIRED/CALLBACK_REGISTERED events, yet LINK1/stages execute), and from a merely present IR branch (stage14/15 execute in both missing runs).
- MISSING-CALLBACK-2: in missing runs there is no CALLBACK_ADAPTER_*/FIXTURE_* event and IR missing.cb has no call to %cb (no attempted call, no body execution; adapter/fixture counts 0); after normal ABI return (LINK5 nativeReturned=true, post-CATCH-equivalent native continuation stages 14/15 before LINK5) the caller throws exactly one MixedMissingCallbackException (code -2147483648) — distinct by code/type/LINK5-event/stages from success (49/7, stage11/2/3, LINK5 return) and from called-callback fault (registered seed13: -2147483647, MixedFaultException, stages12/13); no success arithmetic (no stage2/3, would-be not delivered), no crash (exit 0, stderr empty, RESULT=MISSING_CALLBACK_REFUSED). Registration-check (CALLBACK_NOT_REGISTERED), native return (stage15/LINK5) and refusal handling (MISSING_CALLBACK_OBSERVED) share callId=1/pid/osTid/seed.
- MISSING-CALLBACK-3: registered runs acquire rooted handle before call and clear+free exactly once after LINK5 before RESULT; missing runs never create a handle (handleAcquired=0/handleReleased=0, HANDLE_NOT_ACQUIRED beforeExit=true, no CALLBACK_CLEARED/HANDLE_RELEASED) — actually acquired resources released once, never-created handle not released. Registered success+fault controls prove the adapter route was not disabled wholesale.
- Compatibility: verify49.py + collect_compat49.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step49 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
