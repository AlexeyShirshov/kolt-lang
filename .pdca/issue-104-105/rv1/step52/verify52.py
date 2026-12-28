#!/usr/bin/env python3
"""Step 52 independent verifier: re-checks outcome-ABI evidence from
persisted sources/IR/capability/logs/runs only (does not rerun the
candidate). Exit 0 iff all checks PASS. Writes logs/verify-step52.log."""
import hashlib, json, os, re, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = WT + "/.pdca/issue-104-105/rv1"
STEP = RV1 + "/step52"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"

checks = []
def ck(label, cond, detail=""):
    checks.append((label, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'} {label} {detail}" if detail else f"{'PASS' if cond else 'FAIL'} {label}")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.isfile(p) else "MISSING"

def read(p):
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""

def log_exit(p):
    m = re.search(r"^exit=(-?\d+)$", read(p), re.M)
    return int(m.group(1)) if m else None

def log_stdout_stderr(p):
    t = read(p)
    a = t.find("--- stdout ---\n"); b = t.find("--- stderr ---\n")
    if a < 0 or b < 0:
        return "", ""
    return t[a + len("--- stdout ---\n"):b], t[b + len("--- stderr ---\n"):]

def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None

def hits(lines, prefix):
    return [ln for ln in lines if ln.startswith(prefix)]

def order_ok(lines, prefixes):
    idx = []
    for pre in prefixes:
        h = [i for i, ln in enumerate(lines) if ln.startswith(pre)]
        if len(h) != 1:
            return False
        idx.append(h[0])
    return idx == sorted(idx)

def block(text, label, next_label):
    i = text.find(label)
    if i < 0:
        return ""
    j = text.find(next_label, i + len(label)) if next_label else -1
    return text[i:j if j >= 0 else i + 2500]

def one(lines, prefix):
    h = hits(lines, prefix)
    return h[0] if len(h) == 1 else ""

def wrap32(x):
    return ((x + (1 << 31)) % (1 << 32)) - (1 << 31)

# pins / identity
PINS = {
    "plan-step52-boundary.md": "0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step51/observation-step51.md": "54f51ea5bf67bc0e13118fbde46c7ebb1db5a3b3569359d30b47e70bd4b768e4",
    "step49/observation-step49.md": "8307b4672ef51a6374892494876f303a507cb81e9d9b79226f2b6504b93f40ed",
    "step49/compiler/kolt_missing_native.py": "ea2200b40226e253bbd19dd0943bb4010813e00057c50631782184075683f66a",
    "step49/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
    "step47/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
    "step48/observation-step48.md": "993d80d4c3937b7b280854fd0431f40abde162c215552756404d070f0b7b0108",
    "step48/compiler/kolt_eligibility_native.py": "a9b6121732c28c79f575b5f699a97f959f4a93d185a53d312dc68d7f60f6bed6",
    "step48/eligibility-rule-105-S4.md": "8471af60b1ea59db6e444afebafe71497a475717460e227d1be6f06277906c53",
    "step40/observation-step40.md": "18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1",
    "step40/compiler/kolt_mixed_native2.py": "96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69",
    "step46/observation-step46.md": "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576",
    "step46/samples/lendbuf.kolt": "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef",
}
for rel, want in PINS.items():
    ck(f"pin {rel}", sha(os.path.join(RV1, rel)) == want)
sample52 = read(STEP + "/samples/outcomesync.kolt")
ck("step52 sample is identity-kernel variant (return mid, one adapter val)",
   "val mid = SyncProbe.Adjust(seed)" in sample52 and "return mid" in sample52
   and "mid * 2 + 5" not in sample52)

# compiler static properties
comp = read(STEP + "/compiler/kolt_outcome_native.py")
for s, lab in [('RULE_ID = "105-S4"', "compiler RULE_ID unchanged"),
               ("OUTCOME_SUCCESS = 0", "compiler outcome success const"),
               ("OUTCOME_CALLBACK_FAULT = 1", "compiler outcome fault const"),
               ("OUTCOME_MISSING_CALLBACK = 2", "compiler outcome missing const"),
               ("def check_eligibility", "compiler eligibility pass"),
               ("def check_step52_shape", "compiler step52 shape check"),
               ("MixedMissingCallbackException", "compiler generated missing exception"),
               ("MixedFaultException", "compiler generated fault exception"),
               ("AbiOutcome", "compiler generated AbiOutcome")]:
    ck(lab, s in comp)
ck("compiler has NO former payload-sentinel outcome constants",
   "ABI_MISSING_CALLBACK = -2147483648" not in comp and "ABI_CALLBACK_FAULT = -2147483647" not in comp)
ck("compiler orders eligibility before metadata binding",
   comp.index("check_eligibility(funcs") < comp.index("check_metadata(descriptor"))
ck("compiler orders shape check before emission",
   comp.index("check_step52_shape(funcs)") < comp.index("ir = emit_ir(funcs"))

# fixture semantics
fix = read(STEP + "/fixture/SyncProbe.cs")
ck("fixture Adjust exists (*3+1 unchecked, fault seed 13)", "public static int Adjust(int value)" in fix and "value * 3 + 1" in fix and "FaultSeed = 13" in fix)
ck("fixture Adjust really throws controlled fault", 'throw new InvalidOperationException(FaultMessage)' in fix and "controlled-fault-step52" in fix)
ck("fixture Triple exists (*10+9, unbound)", "public static int Triple(int value)" in fix and "value * 10 + 9" in fix)
meta_fix = read(LOGS + "/metadata-inspector-fixture.log")
ck("fixture metadata Adjust blob", "Method=Adjust" in meta_fix and "SignatureBlobHex=00010808" in meta_fix)
desc = json.load(open(BUILD + "/metadata-descriptor.json")) if os.path.isfile(BUILD + "/metadata-descriptor.json") else {}
ck("descriptor exact Adjust binding",
   desc.get("signatureBlobHex") == "00010808" and desc.get("parameterCount") == 1
   and desc.get("type") == "InteropProbe.SyncProbe" and desc.get("method") == "Adjust")

# capability + IR
cap = json.load(open(BUILD + "/outcome-capability.json")) if os.path.isfile(BUILD + "/outcome-capability.json") else {}
fns = cap.get("functions", {})
ck("capability ruleId 105-S4", cap.get("ruleId") == "105-S4")
abi = cap.get("outcomeAbi", {})
ck("capability outcomeAbi separate codes 0/1/2",
   abi.get("success") == 0 and abi.get("callbackFault") == 1 and abi.get("missingCallback") == 2
   and "never compared" in str(abi.get("payloadChannel", "")) and "no successful payload value is excluded" in str(abi.get("payloadChannel", "")))
k = fns.get("kernel", {})
ck("kernel decision native-eligible", k.get("decision") == "native-eligible")
routes = k.get("adapterRoutes") or []
ck("kernel one ADAPTER_ROUTE to stub",
   len(routes) == 1 and routes[0].get("route") == "ADAPTER_ROUTE"
   and routes[0].get("stub") == "@kolt_mixed_adjust_transition"
   and routes[0].get("boundDeclaration") == "InteropProbe.SyncProbe.Adjust(int):int")
ck("managedCaller generated name OutcomeGenerated", "OutcomeGenerated.ManagedCaller.managedCaller" in str(fns.get("managedCaller", {}).get("generatedManaged")))

ir = read(BUILD + "/outcome.ll")
ck("IR step52 kernel decision comment", "kolt.step52.function kernel" in ir and "decision=native-eligible" in ir)
ck("IR kernel void with separate code/payload out params",
   "define void @kernel(i32 %p0, i32* %code_out, i32* %payload_out)" in ir)
ck("IR transition returns code, payload via out-slot",
   "define i32 @kolt_mixed_adjust_transition(i32 %arg, i32* %payload_out)" in ir)
ck("IR callback global is code-returning out-param function pointer",
   "@kolt_mixed_adjust_cb = global i32 (i32, i32*)* null" in ir
   and "define void @kolt_mixed_set_adjust_callback(i32 (i32, i32*)* %cb)" in ir)
ck("IR stub null-checks callback before any call",
   "icmp ne i32 (i32, i32*)* %cb, null" in ir
   and ir.index("icmp ne i32 (i32, i32*)* %cb, null") < ir.index("call i32 %cb("))
miss_blk = block(ir, "missing.cb:", "call.cb:")
ck("IR missing.cb traces stage14, writes dummy payload, returns code 2",
   "kolt_mixed_trace(i32 14" in miss_blk and "store i32 0, i32* %payload_out" in miss_blk and "ret i32 2" in miss_blk)
ck("IR missing.cb does NOT call the callback pointer", "call i32 %cb" not in miss_blk)
call_blk = block(ir, "call.cb:", "}")
ck("IR call.cb calls callback with out-slot and branches on CODE == 0",
   "%code = call i32 %cb(i32 %arg, i32* %slot)" in call_blk
   and "icmp eq i32 %code, 0" in call_blk and "%is.ok" in call_blk)
ck("IR stub branches on outcome code, never on payload value",
   "icmp" in call_blk and "%payload" not in "\n".join(ln for ln in call_blk.splitlines() if "icmp" in ln))
ck("IR contains NO former sentinel values anywhere (no payload compares possible)",
   "-2147483647" not in ir and "-2147483648" not in ir)
kernel_ir = ir[ir.index("define void @kernel("):]
ck("IR kernel compares CODE with 2 (missing) then 0 (success), in that order",
   "icmp eq i32" in kernel_ir
   and kernel_ir.index("icmp eq i32") < kernel_ir.index("icmp eq i32", kernel_ir.index("icmp eq i32") + 1)
   and re.search(r"icmp eq i32 %v\d+, 2\n", kernel_ir) is not None
   and kernel_ir.index(re.search(r"icmp eq i32 %v\d+, 2\n", kernel_ir).group(0))
       < kernel_ir.index(re.search(r"icmp eq i32 %v\d+, 0\n", kernel_ir).group(0)))
kmiss = block(ir, "kernel.missing1:", "kernel.checkfault1:")
ck("IR kernel.missing stores code 2 + dummy payload, traces stage15, returns void (no arithmetic)",
   "kolt_mixed_trace(i32 15" in kmiss and "store i32 2, i32* %code_out" in kmiss and "ret void" in kmiss and "mul i32" not in kmiss and "add i32" not in kmiss)
kfault = block(ir, "kernel.fault1:", "kernel.ok1:")
ck("IR kernel.fault stores propagated code, traces stage13, returns void",
   "kolt_mixed_trace(i32 13" in kfault and ", i32* %code_out" in kfault and "ret void" in kfault)
kok = block(ir, "kernel.ok1:", "}")
ck("IR kernel.ok traces stage2, stores code 0 + computed payload",
   "kolt_mixed_trace(i32 2" in kok and "store i32 0, i32* %code_out" in kok and "store i32" in kok and "%payload_out" in kok)
ck("IR miss/fault blocks precede ok block in kernel",
   ir.index("kernel.missing1:") < ir.index("kernel.fault1:") < ir.index("kernel.ok1:"))
ck("opt verify exit0", log_exit(LOGS + "/opt-verify-outcome.log") == 0)
ck("llc exit0", log_exit(LOGS + "/llc-outcome.log") == 0)
nm = read(LOGS + "/nm-outcome.log")
ck("nm kernel T", " T kernel" in nm)
ck("nm transition+setter T", " T kolt_mixed_adjust_transition" in nm and " T kolt_mixed_set_adjust_callback" in nm)
undef = sorted(set(re.findall(r"\bU (\S+)", nm)))
ck("nm undefined only bridge trace", undef == ["kolt_mixed_trace"], f"undef={undef}")

# generated managed source + IL
gen = read(BUILD + "/generated/ManagedCaller.cs")
ck("generated PInvoke kernel liboutcome void+outs", 'EntryPoint = "kernel"' in gen and "liboutcome.so" in gen
   and "private static extern void Native_kernel(int seed, out int outcomeCode, out int outcomePayload);" in gen)
ck("generated AbiOutcome codes 0/1/2", "public const int Success = 0;" in gen
   and "public const int CallbackFault = 1;" in gen and "public const int MissingCallback = 2;" in gen)
ck("generated delegate carries payload via out parameter",
   "public delegate int AdjustCallback(int value, out int payload);" in gen)
ck("generated adapter ContainedAdjust(value, out payload) catches InvalidOperationException",
   "ContainedAdjust(int value, out int payload)" in gen and "catch (InvalidOperationException" in gen and "Body(value)" in gen)
ck("generated adapter returns Success/Fault codes, never Missing",
   "return AbiOutcome.Success;" in gen and "return AbiOutcome.CallbackFault;" in gen
   and "return AbiOutcome.MissingCallback" not in gen)
ck("generated adapter writes payload only from Body result; fault writes dummy 0",
   "payload = result;" in gen and "payload = 0;" in gen)
ck("generated caller branches ONLY on outcomeCode (missing, fault, success)",
   "if (outcomeCode == AbiOutcome.MissingCallback)" in gen
   and "if (outcomeCode == AbiOutcome.CallbackFault)" in gen
   and "if (outcomeCode != AbiOutcome.Success)" in gen
   and "throw new MixedMissingCallbackException(outcomeCode, outcomePayload);" in gen
   and "throw new MixedFaultException(outcomeCode, outcomePayload);" in gen
   and "return outcomePayload;" in gen)
ck("generated caller never compares payload with outcome codes/sentinels",
   "outcomePayload ==" not in gen and "outcomePayload !=" not in gen)
ck("generated source contains NO former sentinel literals",
   "-2147483647" not in gen and "-2147483648" not in gen)
ck("generated caller checks missing before fault",
   gen.index("AbiOutcome.MissingCallback") < gen.index("throw new MixedMissingCallbackException")
   and gen.index("throw new MixedMissingCallbackException") < gen.index("throw new MixedFaultException"))
gmeta = read(LOGS + "/metadata-inspector-generated.log")
ck("generated metadata types/methods", "Method=managedCaller" in gmeta and "Method=ContainedAdjust" in gmeta
   and "AbiOutcome" in gmeta and "MixedFaultException" in gmeta and "MixedMissingCallbackException" in gmeta and "PinvokeImpl" in gmeta)
gil = read(LOGS + "/il-inspector-generated.log")
ck("generated IL EntryPoint+Native+CallConvCdecl", "EntryPoint=kernel" in gil and "Native_kernel" in gil and "CallConvCdecl" in gil)
ck("generated IL no suppress-GC callconv", "CallConvSuppressGCTransition" not in gil)
ck("generated IL ContainedAdjust present", "ContainedAdjust" in gil)

host_src = read(STEP + "/host/Program.cs")
ck("host registers Adjust only (never Triple as Body)",
   "CallbackAdapter.Body = SyncProbe.Adjust;" in host_src and "Body = SyncProbe.Triple" not in host_src)
ck("host source has no kernel PInvoke entrypoints", 'EntryPoint = "kernel"' not in host_src)
ck("host missing mode logs CALLBACK_NOT_REGISTERED", "CALLBACK_NOT_REGISTERED" in host_src and "setterCalled=false" in host_src)
ck("host catches generated missing+fault exceptions (loader only)",
   "catch (MixedMissingCallbackException" in host_src and "catch (MixedFaultException" in host_src)
ck("host has no catch around fixture body type", "catch (InvalidOperationException" not in host_src)
hil = read(LOGS + "/il-inspector-host.log")
ck("host IL calls generated managedCaller", "OutcomeGenerated.ManagedCaller.managedCaller" in hil)
ck("host IL rooting calls", "GetFunctionPointerForDelegate" in hil and "GCHandle.Alloc" in hil and "GCHandle.Free" in hil)
ck("host IL has no kernel PInvoke", "Native_kernel" not in hil and "EntryPoint=kernel;" not in hil)
ck("host IL observes both generated exception types", "MixedMissingCallbackException" in hil and "MixedFaultException" in hil)

bridge = read(STEP + "/bridge/bridge.c")
ck("bridge stage14/15 names", "transition-missing-callback-detected" in bridge and "kernel-missing-callback-return" in bridge)

SUCCESS_SEQ = ["HANDLE_ACQUIRED ", "CALLBACK_REGISTERED ", "BRIDGE_BEGIN_CALL ", "LOADER_ENTER ",
    "LINK1_MANAGED_CALLER_ENTER ", "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
    "CALLBACK_ADAPTER_ENTER ", "FIXTURE_ADJUST_ENTER ", "FIXTURE_ADJUST_RETURN ", "CALLBACK_ADAPTER_RETURN ",
    "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ", "NATIVE_TRACE callId=1 stage=3 ",
    "LINK5_MANAGED_CALLER_RETURN ", "LOADER_RETURN ", "CALLBACK_CLEARED ", "HANDLE_RELEASED ",
    "BRIDGE_END_CALL ", "RESULT="]

def check_success(p, seed, expect_payload, lab):
    out, err = log_stdout_stderr(p); lines = out.splitlines()
    ck(f"{lab} exit0 + stderr empty", log_exit(p) == 0 and err.strip() == "")
    ck(f"{lab} core order (one call, both boundaries in sequence)", order_ok(lines, SUCCESS_SEQ))
    link = one(lines, "LINK5_MANAGED_CALLER_RETURN ")
    loader = one(lines, "LOADER_RETURN ")
    adret = one(lines, "CALLBACK_ADAPTER_RETURN ")
    fixret = one(lines, "FIXTURE_ADJUST_RETURN ")
    s11 = one(lines, "NATIVE_TRACE callId=1 stage=11 ")
    s3 = one(lines, "NATIVE_TRACE callId=1 stage=3 ")
    ck(f"{lab} LINKED payload at every receiver (fixture=adapter=stage11=stage3=LINK5=loader={expect_payload})",
       fld(fixret, "result") == str(expect_payload) and fld(adret, "payload") == str(expect_payload)
       and fld(adret, "outcome") == "0" and fld(s11, "value") == str(expect_payload)
       and fld(s3, "value") == str(expect_payload) and fld(link, "payload") == str(expect_payload)
       and fld(link, "outcome") == "0" and fld(link, "result") == str(expect_payload)
       and fld(loader, "payload") == str(expect_payload) and fld(loader, "outcome") == "0")
    ck(f"{lab} no refusal/fault/missing events",
       not hits(lines, "NATIVE_TRACE callId=1 stage=12 ") and not hits(lines, "NATIVE_TRACE callId=1 stage=14 ")
       and not hits(lines, "CALLBACK_ADAPTER_CATCH ") and not hits(lines, "FIXTURE_ADJUST_THROW ")
       and not hits(lines, "MISSING_CALLBACK_OBSERVED ") and not hits(lines, "CALLER_FAILURE_OBSERVED ")
       and not hits(lines, "LINK5_MANAGED_CALLER_ERROR_RETURN ") and not hits(lines, "LINK5_MANAGED_CALLER_MISSING_RETURN "))
    pidset = {fld(ln, "pid") for ln in lines if fld(ln, "pid")}
    tidset = {fld(ln, "osTid") for ln in lines if fld(ln, "osTid")}
    adinv = fld(adret, "invocation"); fixinv = fld(fixret, "invocation")
    ck(f"{lab} single pid/osTid + same invocation linkage", len(pidset) == 1 and len(tidset) == 1
       and adinv == "1" and fixinv == "1", f"pids={pidset}")
    rl = one(lines, "RESULT=")
    ck(f"{lab} RESULT OK outcome0 payload-delivered fields",
       rl.startswith("RESULT=OK ") and fld(rl, "outcome") == "0" and fld(rl, "payload") == str(expect_payload)
       and fld(rl, "result") == str(expect_payload) and fld(rl, "seed") == str(seed)
       and fld(rl, "adapterInvocations") == "1" and fld(rl, "fixtureAdjustInvocations") == "1"
       and fld(rl, "missingObservations") == "0" and fld(rl, "faultObservations") == "0"
       and fld(rl, "traceCalls") == "5" and fld(rl, "handleAcquired") == "1"
       and fld(rl, "handleReleased") == "1" and fld(rl, "failures") == "0")
    ck(f"{lab} handle exactly once around call",
       len(hits(lines, "HANDLE_ACQUIRED ")) == 1 and len(hits(lines, "HANDLE_RELEASED ")) == 1
       and fld(one(lines, "HANDLE_RELEASED "), "releaseCount") == "1"
       and fld(one(lines, "HANDLE_RELEASED "), "beforeExit") == "true"
       and "CHECK_FAIL" not in out and "Unhandled exception" not in out)

check_success(STEP + "/runs/run-registered-seed7.log", 7, 22, "success seed7")
# former fault sentinel as successful payload (105-ABI-OUTCOME-2, both boundaries)
ck("extreme seed arithmetic: wrap32(-2147483648*3+1) == -2147483647", wrap32(-2147483648 * 3 + 1) == -2147483647)
check_success(STEP + "/runs/run-registered-seed-2147483648-extreme.log", -2147483648, -2147483647,
              "extreme payload -2147483647")
# former missing sentinel as successful payload (105-ABI-OUTCOME-2, both boundaries)
ck("extreme seed arithmetic: wrap32(-715827883*3+1) == -2147483648", wrap32(-715827883 * 3 + 1) == -2147483648)
check_success(STEP + "/runs/run-registered-seed-715827883-extreme.log", -715827883, -2147483648,
              "extreme payload -2147483648")

# --- fault control (105-ABI-OUTCOME-3) ---
p = STEP + "/runs/run-registered-seed13-fault.log"
out, err = log_stdout_stderr(p); lines = out.splitlines()
ck("fault exit0 + stderr empty", log_exit(p) == 0 and err.strip() == "")
ck("fault order throw->catch->12->13->LINK5error->observed (no unwinding: native stages between catch and LINK5)",
   order_ok(lines, ["FIXTURE_ADJUST_THROW ", "CALLBACK_ADAPTER_CATCH ", "NATIVE_TRACE callId=1 stage=12 ",
    "NATIVE_TRACE callId=1 stage=13 ", "LINK5_MANAGED_CALLER_ERROR_RETURN ", "CALLER_FAILURE_OBSERVED "]))
ck("fault outcome=1 on separate channel at every receiver, dummy payload 0",
   fld(one(lines, "CALLBACK_ADAPTER_CATCH "), "outcome") == "1"
   and fld(one(lines, "CALLBACK_ADAPTER_CATCH "), "payload") == "0"
   and fld(one(lines, "LINK5_MANAGED_CALLER_ERROR_RETURN "), "outcome") == "1"
   and fld(one(lines, "LINK5_MANAGED_CALLER_ERROR_RETURN "), "nativeReturned") == "true"
   and fld(one(lines, "CALLER_FAILURE_OBSERVED "), "outcome") == "1"
   and fld(one(lines, "CALLER_FAILURE_OBSERVED "), "code") == "1"
   and fld(one(lines, "CALLER_FAILURE_OBSERVED "), "exceptionType") == "OutcomeGenerated.MixedFaultException"
   and fld(one(lines, "CALLER_FAILURE_OBSERVED "), "count") == "1")
ck("fault no success/missing events; would-be 40 not delivered",
   not hits(lines, "NATIVE_TRACE callId=1 stage=11 ") and not hits(lines, "NATIVE_TRACE callId=1 stage=2 ")
   and not hits(lines, "NATIVE_TRACE callId=1 stage=14 ") and not hits(lines, "MISSING_CALLBACK_OBSERVED ")
   and not hits(lines, "LOADER_RETURN ")
   and fld(one(lines, "LOADER_FAULT_RETURN "), "successResultWouldBe") == "40"
   and fld(one(lines, "LOADER_FAULT_RETURN "), "notDelivered") == "true")
rl = one(lines, "RESULT=")
ck("fault RESULT fields (outcome1, payload dummy 0, handle once)",
   rl.startswith("RESULT=FAULT_CONTAINED ") and fld(rl, "outcome") == "1" and fld(rl, "payload") == "0"
   and fld(rl, "faultObservations") == "1" and fld(rl, "missingObservations") == "0"
   and fld(rl, "traceCalls") == "4" and fld(rl, "handleReleased") == "1" and fld(rl, "failures") == "0")
ck("fault handle exactly once before exit", len(hits(lines, "HANDLE_ACQUIRED ")) == 1
   and len(hits(lines, "HANDLE_RELEASED ")) == 1 and fld(one(lines, "HANDLE_RELEASED "), "beforeExit") == "true")

# --- missing controls (105-ABI-OUTCOME-3) ---
for seed, logname in [(7, "run-missing-seed7.log"), (-715827883, "run-missing-seed-715827883.log")]:
    p = STEP + f"/runs/{logname}"
    out, err = log_stdout_stderr(p); lines = out.splitlines()
    lab = f"missing seed{seed}"
    would_be = wrap32(seed * 3 + 1)
    ck(f"{lab} exit0 + stderr empty", log_exit(p) == 0 and err.strip() == "")
    ck(f"{lab} executed-refusal order (LINK1/stage1/stage10 before stage14: not host guard, not link error)",
       order_ok(lines, ["CALLBACK_NOT_REGISTERED ", "LOADER_ENTER ", "LINK1_MANAGED_CALLER_ENTER ",
        "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
        "NATIVE_TRACE callId=1 stage=14 ", "NATIVE_TRACE callId=1 stage=15 ",
        "LINK5_MANAGED_CALLER_MISSING_RETURN ", "MISSING_CALLBACK_OBSERVED ", "LOADER_MISSING_RETURN "]))
    ck(f"{lab} no callback body executed",
       not hits(lines, "CALLBACK_ADAPTER_ENTER ") and not hits(lines, "FIXTURE_ADJUST_ENTER ")
       and not hits(lines, "CALLBACK_ADAPTER_CATCH "))
    ck(f"{lab} outcome=2 at LINK5/receiver, dummy payload 0, would-be {would_be} not delivered",
       fld(one(lines, "LINK5_MANAGED_CALLER_MISSING_RETURN "), "outcome") == "2"
       and fld(one(lines, "LINK5_MANAGED_CALLER_MISSING_RETURN "), "payload") == "0"
       and fld(one(lines, "LINK5_MANAGED_CALLER_MISSING_RETURN "), "nativeReturned") == "true"
       and fld(one(lines, "MISSING_CALLBACK_OBSERVED "), "outcome") == "2"
       and fld(one(lines, "MISSING_CALLBACK_OBSERVED "), "exceptionType") == "OutcomeGenerated.MixedMissingCallbackException"
       and fld(one(lines, "MISSING_CALLBACK_OBSERVED "), "count") == "1"
       and fld(one(lines, "LOADER_MISSING_RETURN "), "successResultWouldBe") == str(would_be)
       and fld(one(lines, "LOADER_MISSING_RETURN "), "notDelivered") == "true"
       and fld(one(lines, "NATIVE_TRACE callId=1 stage=15 "), "value") == "0")
    ck(f"{lab} no success/fault stages 11/12/13/2/3",
       not hits(lines, "NATIVE_TRACE callId=1 stage=11 ") and not hits(lines, "NATIVE_TRACE callId=1 stage=12 ")
       and not hits(lines, "NATIVE_TRACE callId=1 stage=13 ") and not hits(lines, "NATIVE_TRACE callId=1 stage=2 ")
       and not hits(lines, "NATIVE_TRACE callId=1 stage=3 "))
    ck(f"{lab} no handle acquired/released/cleared; HANDLE_NOT_ACQUIRED once",
       not hits(lines, "HANDLE_ACQUIRED ") and not hits(lines, "HANDLE_RELEASED ")
       and len(hits(lines, "HANDLE_NOT_ACQUIRED ")) == 1
       and fld(one(lines, "HANDLE_NOT_ACQUIRED "), "handleAcquired") == "0"
       and fld(one(lines, "HANDLE_NOT_ACQUIRED "), "beforeExit") == "true")
    pidset = {fld(ln, "pid") for ln in lines if ln.startswith(("LINK1_", "NATIVE_TRACE", "LINK5_", "MISSING_", "LOADER_", "CALLBACK_NOT_")) and fld(ln, "pid")}
    ck(f"{lab} single pid across registration-check/native/refusal", len(pidset) == 1, f"pids={pidset}")
    rl = one(lines, "RESULT=")
    ck(f"{lab} RESULT refused fields (outcome2, adapter/fixture 0, traceCalls 4, handle 0/0)",
       rl.startswith("RESULT=MISSING_CALLBACK_REFUSED ") and fld(rl, "outcome") == "2"
       and fld(rl, "payload") == "0" and fld(rl, "successResultWouldBe") == str(would_be)
       and fld(rl, "adapterInvocations") == "0" and fld(rl, "fixtureAdjustInvocations") == "0"
       and fld(rl, "missingObservations") == "1" and fld(rl, "faultObservations") == "0"
       and fld(rl, "traceCalls") == "4" and fld(rl, "handleAcquired") == "0" and fld(rl, "handleReleased") == "0"
       and fld(rl, "failures") == "0")
    ck(f"{lab} no CHECK_FAIL/Unhandled", "CHECK_FAIL" not in out and "Unhandled exception" not in out)

# discriminative closure: same numeric value -2147483648 is SUCCESS payload in one run, would-be-not-delivered in missing run
out_ok, _ = log_stdout_stderr(STEP + "/runs/run-registered-seed-715827883-extreme.log")
out_ms, _ = log_stdout_stderr(STEP + "/runs/run-missing-seed-715827883.log")
ck("DISCRIMINATION: payload -2147483648 DELIVERED with outcome 0 (registered) party vs NOT delivered with outcome 2 (missing) on same would-be value",
   "payload=-2147483648" in out_ok and "outcome=0" in out_ok
   and "successResultWouldBe=-2147483648" in out_ms and "outcome=2" in out_ms and "notDelivered=true" in out_ms)

# probes
PROBES = {
    "rejected-triple": ["ELIGIBILITY_REJECT", "operation=SyncProbe.Triple", "reason=no-applicable-adapter"],
    "r-stringtype": ["ELIGIBILITY_REJECT", "reason=non-Int-type-not-native-eligible"],
    "r-unannotated": ["ELIGIBILITY_REJECT", "reason=missing-or-unknown-region-marking"],
    "r-managed-adjust": ["ELIGIBILITY_REJECT", "reason=managed-region-adapter-call-forbidden"],
    "r-adjust-nested": ["ELIGIBILITY_REJECT", "reason=adapter-route-shape-not-whole-val"],
    "r-unknown-call": ["unsupported"],
    "r-await": ["unsupported"],
    "tampered-descriptor": ["unsupported"],
    "no-descriptor": ["unsupported"],
}
for tag, markers in PROBES.items():
    p = LOGS + f"/compile-probe-{tag}.log"
    _o, err = log_stdout_stderr(p)
    ck(f"probe {tag} exit1", log_exit(p) == 1)
    ck(f"probe {tag} markers", all(m in err for m in markers), f"err={err.strip()[:160]}")
    ck(f"probe {tag} no outputs",
       not os.path.isfile(BUILD + f"/probe-{tag}.ll")
       and not os.path.isfile(BUILD + f"/probe-{tag}-capability.json")
       and not os.path.isfile(BUILD + f"/probe-managed-{tag}/ManagedCaller.cs"))
for tag in ["run-usage-noargs", "run-usage-noseed", "run-usage-badmode", "run-usage-badseed"]:
    ck(f"usage {tag} exit2", log_exit(STEP + f"/runs/{tag}.log") == 2)

# preserved first failures
ck("first-failed runner1 build-inspector preserved exit1",
   log_exit(LOGS + "/first-failed/runner1/build-inspector.log") == 1)
ck("first-failed runner2 opt-verify preserved exit1",
   log_exit(LOGS + "/first-failed/runner2/opt-verify-outcome.log") == 1)

# env + compat + git confinement (independent)
for name in ["env-git-toplevel", "env-opt-version", "env-dotnet-version", "env-gcc-version", "env-llc-version"]:
    ck(f"env {name} exit0", log_exit(LOGS + f"/{name}.log") == 0)
ck("compat vs HEAD PASS", "RESULT=PASS" in read(LOGS + "/compat-step52.log"))
ck("task-start compat PASS", "RESULT=PASS" in read(LOGS + "/task-start-compat-step52.log"))
def gitout(*args):
    p = subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout
rc, out = gitout("diff", "--name-only", "HEAD")
paths = [x for x in out.splitlines() if x.strip()]
ck("git diff HEAD confined to .pdca/", rc == 0 and all(x.startswith(".pdca/") for x in paths), f"n={len(paths)}")
rc, out = gitout("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4", "HEAD")
paths = [x for x in out.splitlines() if x.strip()]
ck("cumulative diff confined to .pdca/", rc == 0 and len(paths) > 0 and all(x.startswith(".pdca/") for x in paths), f"n={len(paths)}")

passed = sum(1 for _l, ok, _d in checks if ok)
total = len(checks)
with open(LOGS + "/verify-step52.log", "w", encoding="utf-8") as fh:
    fh.write("# verify step52 (independent, persisted artifacts only)\n")
    for label, ok, detail in checks:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n")
    fh.write(f"RESULT {'PASS' if passed == total else 'FAIL'} {passed}/{total}\n")
print(f"RESULT {'PASS' if passed == total else 'FAIL'} {passed}/{total}")
sys.exit(0 if passed == total else 1)
