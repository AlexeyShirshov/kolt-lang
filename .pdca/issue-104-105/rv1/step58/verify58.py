#!/usr/bin/env python3
"""Step 58 independent verifier: re-checks unified containment evidence
from persisted sources/IR/capability/logs/runs only (does not rerun the
candidate). Exit 0 iff all checks PASS. Writes logs/verify-step58.log."""
import hashlib, json, os, re, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = WT + "/.pdca/issue-104-105/rv1"
STEP = RV1 + "/step58"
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

def one(lines, prefix):
    h = hits(lines, prefix)
    return h[0] if len(h) == 1 else ""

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

def wrap32(x):
    return ((x + (1 << 31)) % (1 << 32)) - (1 << 31)

# pins / identity
PINS = {
    "plan-step58-boundary.md": "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step57/observation-step57.md": "e761db691e00d55515c8d165bb5b03d3eaf9c7f377c019918c72a3218d83f60f",
    "step57/compiler/kolt_otherfault_native.py": "c3705060ab8f1d18b5019f8555b229abe8527cd2449b9d169633709bb3510ce2",
    "step57/fixture/SyncProbe.cs": "b324fca2c84beddf2da6610c0afdfcacff0e5013945b1c8199a86fd00c4224bb",
    "step57/host/Program.cs": "6e21f10fc551115f12ab41835fda5629b1c0f1e0b8514570319279a15f937fe6",
    "step57/bridge/bridge.c": "cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2",
    "step57/samples/otherfaultsync.kolt": "8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21",
    "step56/observation-step56.md": "16bdea24dd1eb65132417637957b528ed88bb0de31b7b3adbf03fa291a649e2a",
    "step52/observation-step52.md": "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044",
    "step52/compiler/kolt_outcome_native.py": "ba7fe5ae152517e82adbd8abb727b95e732ac0d9b65ca15ef126343886caba6d",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
    "step47/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
}
for rel, want in PINS.items():
    ck(f"pin {rel}", sha(os.path.join(RV1, rel)) == want)
ck("bridge byte-identical to step57 (same stages/logic)",
   sha(STEP + "/bridge/bridge.c") == PINS["step57/bridge/bridge.c"])
ck("sample byte-identical to step57 otherfaultsync (identity kernel)",
   open(STEP + "/samples/unifiedfaultsync.kolt", "rb").read() == open(RV1 + "/step57/samples/otherfaultsync.kolt", "rb").read())
sample = read(STEP + "/samples/unifiedfaultsync.kolt")
ck("sample shape: one whole-val Adjust, return mid, managed forward",
   "val mid = SyncProbe.Adjust(seed)" in sample and "return mid" in sample and "@native" in sample and "@managed" in sample)

# compiler static properties + unified containment rule/scope
comp = read(STEP + "/compiler/kolt_unifiedfault_native.py")
for s, lab in [('RULE_ID = "105-S4"', "compiler RULE_ID unchanged"),
               ("OUTCOME_SUCCESS = 0", "compiler outcome success const"),
               ("OUTCOME_CALLBACK_FAULT = 1", "compiler outcome fault const (separate channel)"),
               ("OUTCOME_MISSING_CALLBACK = 2", "compiler outcome missing const"),
               ("def check_eligibility", "compiler eligibility pass"),
               ("def check_step58_shape", "compiler step58 shape check"),
               ("MixedMissingCallbackException", "compiler generated missing exception"),
               ("MixedFaultException", "compiler generated fault exception"),
               ("AbiOutcome", "compiler generated AbiOutcome")]:
    ck(lab, s in comp)
ck("compiler has ONE common handler catch (Exception ex)",
   "catch (Exception ex)" in comp)
ck("compiler has NO narrow fixture-type catch (neither exercised type named in a catch)",
   "catch (FormatException" not in comp and "catch (InvalidOperationException" not in comp
   and "catch (FormatException ex)" not in comp)
ck("compiler n=2 fix: Message diagnostic read is PROTECTED (try/catch fallback, no unprotected ex.Message on conversion path)",
   "try { message = ex.Message; }" in comp and "catch (Exception) { message = " in comp
   and "<message-getter-threw>" in comp and "exceptionMessage={ex.Message}" not in comp)
ck("compiler documents unified rule (common handler, no type-name matching, before C-ABI return)",
   " ".join(comp.split()).count("ONE common handler") >= 1
   and "does NOT match on any fixture exception type name" in " ".join(comp.split())
   and "BEFORE returning through the C ABI" in " ".join(comp.split()))
ck("compiler capability carries containmentRule + exercised types + scope (no single containedException)",
   '"containmentRule"' in comp and '"exceptionTypesExercisedOnThisBuild"' in comp
   and '"containmentScope"' in comp and '"containedException"' not in comp)
ck("compiler has NO former payload-sentinel outcome constants",
   "ABI_MISSING_CALLBACK = -2147483648" not in comp and "ABI_CALLBACK_FAULT = -2147483647" not in comp)
ck("compiler orders eligibility before metadata binding",
   comp.index("check_eligibility(funcs") < comp.index("check_metadata(descriptor"))
ck("compiler orders shape check before emission",
   comp.index("check_step58_shape(funcs)") < comp.index("ir = emit_ir(funcs"))

# fixture semantics: actually-entered body throws BOTH ordinary types on one build
fix = read(STEP + "/fixture/SyncProbe.cs")
ck("fixture Adjust exists (*3+1 unchecked, two fault seeds 29/30)",
   "public static int Adjust(int value)" in fix and "value * 3 + 1" in fix
   and "FormatFaultSeed = 29" in fix and "InvalidOperationFaultSeed = 30" in fix)
ck("fixture really throws FormatException on seed 29 (ordinary BCL)",
   "throw new FormatException(FormatFaultMessage);" in fix
   and "controlled-unified-fault-step58-format" in fix
   and "typeof(FormatException).FullName" in fix)
ck("fixture really throws InvalidOperationException on seed 30 (ordinary BCL)",
   "throw new InvalidOperationException(InvalidOperationFaultMessage);" in fix
   and "controlled-unified-fault-step58-invalidoperation" in fix
   and "typeof(InvalidOperationException).FullName" in fix)
ck("fixture contains no catch (body never contains its own escapes)",
   "catch (" not in fix)
ck("fixture Triple exists (*10+9, unbound)", "public static int Triple(int value)" in fix and "value * 10 + 9" in fix)
meta_fix = read(LOGS + "/metadata-inspector-fixture.log")
ck("fixture metadata Adjust blob", "Method=Adjust" in meta_fix and "SignatureBlobHex=00010808" in meta_fix)
desc = json.load(open(BUILD + "/metadata-descriptor.json")) if os.path.isfile(BUILD + "/metadata-descriptor.json") else {}
ck("descriptor exact Adjust binding",
   desc.get("signatureBlobHex") == "00010808" and desc.get("parameterCount") == 1
   and desc.get("type") == "InteropProbe.SyncProbe" and desc.get("method") == "Adjust")

# capability + IR
cap = json.load(open(BUILD + "/unifiedfault-capability.json")) if os.path.isfile(BUILD + "/unifiedfault-capability.json") else {}
fns = cap.get("functions", {})
ck("capability ruleId 105-S4", cap.get("ruleId") == "105-S4")
abi = cap.get("outcomeAbi", {})
ck("capability outcomeAbi separate codes 0/1/2",
   abi.get("success") == 0 and abi.get("callbackFault") == 1 and abi.get("missingCallback") == 2
   and "never compared" in str(abi.get("payloadChannel", "")))
rule = str(abi.get("containmentRule", ""))
ck("capability containmentRule is the common System.Exception handler (no type-name matching)",
   "catch (System.Exception)" in rule and "does not match any fixture exception type name" in rule
   and "before return through the C ABI" in rule and "CallbackFault=1" in rule
   and "containedException" not in abi)
ck("capability containmentRule states protected Message read (throwing getter cannot interrupt conversion)",
   "Message diagnostic read is protected" in rule and "try/catch around ex.Message" in rule
   and "<message-getter-threw>" in rule)
ck("capability exercised types on THIS build are exactly [FormatException, InvalidOperationException]",
   abi.get("exceptionTypesExercisedOnThisBuild") == ["System.FormatException", "System.InvalidOperationException"])
scope = str(abi.get("containmentScope", ""))
ck("capability containmentScope limits to supported callback body ordinary catchable exceptions",
   "ordinary catchable managed exceptions escaping the supported synchronous callback body only" in scope
   and "fatal process failures" in scope and "not exercised or claimed" in scope)
k = fns.get("kernel", {})
ck("kernel decision native-eligible", k.get("decision") == "native-eligible")
routes = k.get("adapterRoutes") or []
ck("kernel one ADAPTER_ROUTE to stub",
   len(routes) == 1 and routes[0].get("route") == "ADAPTER_ROUTE"
   and routes[0].get("stub") == "@kolt_mixed_adjust_transition"
   and routes[0].get("boundDeclaration") == "InteropProbe.SyncProbe.Adjust(int):int")
ck("managedCaller generated name UnifiedFaultGenerated", "UnifiedFaultGenerated.ManagedCaller.managedCaller" in str(fns.get("managedCaller", {}).get("generatedManaged")))

ir = read(BUILD + "/unifiedfault.ll")
ck("IR step58 kernel decision comment", "kolt.step58.function kernel" in ir and "decision=native-eligible" in ir)
ck("IR ModuleID step58.unifiedfault", "ModuleID = 'kolt-step58.unifiedfault'" in ir)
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
ck("IR contains NO former sentinel values anywhere", "-2147483647" not in ir and "-2147483648" not in ir)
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
ck("opt verify exit0", log_exit(LOGS + "/opt-verify-unifiedfault.log") == 0)
ck("llc exit0", log_exit(LOGS + "/llc-unifiedfault.log") == 0)
nm = read(LOGS + "/nm-unifiedfault.log")
ck("nm kernel T", " T kernel" in nm)
ck("nm transition+setter T", " T kolt_mixed_adjust_transition" in nm and " T kolt_mixed_set_adjust_callback" in nm)
undef = sorted(set(re.findall(r"\bU (\S+)", nm)))
ck("nm undefined only bridge trace", undef == ["kolt_mixed_trace"], f"undef={undef}")

# generated managed source + IL: ONE common handler, naming no fixture type
gen = read(BUILD + "/generated/ManagedCaller.cs")
ck("generated PInvoke kernel libunifiedfault void+outs", 'EntryPoint = "kernel"' in gen and "libunifiedfault.so" in gen
   and "private static extern void Native_kernel(int seed, out int outcomeCode, out int outcomePayload);" in gen)
ck("generated AbiOutcome codes 0/1/2", "public const int Success = 0;" in gen
   and "public const int CallbackFault = 1;" in gen and "public const int MissingCallback = 2;" in gen)
ck("generated delegate carries payload via out parameter",
   "public delegate int AdjustCallback(int value, out int payload);" in gen)
ck("generated adapter ContainedAdjust has catch (Exception ex) common handler",
   "ContainedAdjust(int value, out int payload)" in gen and "catch (Exception ex)" in gen and "Body(value)" in gen)
ck("generated adapter names NEITHER fixture exception type anywhere (no type-name matching possible)",
   "FormatException" not in gen and "InvalidOperationException" not in gen
   and "catch (FormatException" not in gen and "catch (InvalidOperationException" not in gen)
ck("generated adapter scope comment (ONE common System.Exception handler, before C ABI, names no fixture type)",
   "ONE common handler catches" in gen and "names no fixture type" in gen
   and "no fixture type-name matching" in gen and "before any return through the C ABI" in gen)
ck("generated adapter PROTECTS Message read (n=2 fix: try/catch fallback <message-getter-threw>, no unprotected {ex.Message})",
   "try { message = ex.Message; }" in gen and 'catch (Exception) { message = "<message-getter-threw>"; }' in gen
   and "exceptionMessage={ex.Message}" not in gen and "exceptionMessage={message}" in gen
   and "The Message diagnostic read is protected" in gen)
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
ck("host fault-seed predicate covers BOTH fixture seeds (29 Format, 30 InvalidOperation)",
   "seed == SyncProbe.FormatFaultSeed || seed == SyncProbe.InvalidOperationFaultSeed" in host_src)
ck("host source has no kernel PInvoke entrypoints", 'EntryPoint = "kernel"' not in host_src)
ck("host loads libunifiedfault.so only", "libunifiedfault.so" in host_src and "libotherfault" not in host_src)
ck("host missing mode logs CALLBACK_NOT_REGISTERED", "CALLBACK_NOT_REGISTERED" in host_src and "setterCalled=false" in host_src)
ck("host catches generated missing+fault exceptions (loader only)",
   "catch (MixedMissingCallbackException" in host_src and "catch (MixedFaultException" in host_src)
ck("host does NOT contain the exception (no catch of either fixture type in host)",
   "catch (FormatException" not in host_src and "catch (InvalidOperationException" not in host_src)
hil = read(LOGS + "/il-inspector-host.log")
ck("host IL calls generated managedCaller", "UnifiedFaultGenerated.ManagedCaller.managedCaller" in hil)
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

check_success(STEP + "/runs/run-registered-seed7.log", 7, 22, "success seed7 (preserved path)")
ck("extreme seed arithmetic: wrap32(-2147483648*3+1) == -2147483647", wrap32(-2147483648 * 3 + 1) == -2147483647)
check_success(STEP + "/runs/run-registered-seed-2147483648-extreme.log", -2147483648, -2147483647,
              "extreme payload -2147483647 (preserved separate-channel success)")

# --- TARGETS: unified containment (105-SYNC-CONTAIN-1..3), SAME build, two types ---
def check_target(p, seed, exctype, message, wouldbe, other_type, other_msg, lab):
    out, err = log_stdout_stderr(p); lines = out.splitlines()
    ck(f"{lab} exit0 + stderr empty (no process crash)", log_exit(p) == 0 and err.strip() == "")
    ck(f"{lab} order: native enters callback -> throw -> adapter catch -> stages12/13 -> LINK5 error -> caller",
       order_ok(lines, ["HANDLE_ACQUIRED ", "CALLBACK_REGISTERED ", "BRIDGE_BEGIN_CALL ", "LOADER_ENTER ",
        "LINK1_MANAGED_CALLER_ENTER ", "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
        "CALLBACK_ADAPTER_ENTER ", "FIXTURE_ADJUST_ENTER ", "FIXTURE_ADJUST_THROW ", "CALLBACK_ADAPTER_CATCH ",
        "NATIVE_TRACE callId=1 stage=12 ", "NATIVE_TRACE callId=1 stage=13 ", "LINK5_MANAGED_CALLER_ERROR_RETURN ",
        "CALLER_FAILURE_OBSERVED ", "LOADER_FAULT_RETURN ", "CALLBACK_CLEARED ", "HANDLE_RELEASED ",
        "BRIDGE_END_CALL ", "RESULT="]))
    ck(f"{lab} thrown type is {exctype} (same invocation/arg as catch)",
       fld(one(lines, "FIXTURE_ADJUST_THROW "), "exceptionType") == exctype
       and fld(one(lines, "FIXTURE_ADJUST_THROW "), "exceptionMessage") == message
       and fld(one(lines, "FIXTURE_ADJUST_THROW "), "invocation") == "1"
       and fld(one(lines, "FIXTURE_ADJUST_THROW "), "arg") == str(seed)
       and fld(one(lines, "CALLBACK_ADAPTER_CATCH "), "exceptionType") == exctype
       and fld(one(lines, "CALLBACK_ADAPTER_CATCH "), "exceptionMessage") == message
       and fld(one(lines, "CALLBACK_ADAPTER_CATCH "), "invocation") == "1"
       and fld(one(lines, "CALLBACK_ADAPTER_CATCH "), "arg") == str(seed)
       and fld(one(lines, "CALLBACK_ADAPTER_ENTER "), "arg") == str(seed)
       and fld(one(lines, "FIXTURE_ADJUST_ENTER "), "arg") == str(seed))
    ck(f"{lab} stdout contains NO other fixture type/message ({other_type} absent from this run)",
       other_type not in out and other_msg not in out and exctype in out)
    ck(f"{lab} adapter converts to fault outcome=1 BEFORE C-ABI return (dummy payload 0)",
       fld(one(lines, "CALLBACK_ADAPTER_CATCH "), "outcome") == "1"
       and fld(one(lines, "CALLBACK_ADAPTER_CATCH "), "payload") == "0")
    ck(f"{lab} native handles refusal: stages12/13 dummy, no success stages, would-be {wouldbe} not delivered",
       fld(one(lines, "NATIVE_TRACE callId=1 stage=12 "), "value") == "0"
       and fld(one(lines, "NATIVE_TRACE callId=1 stage=13 "), "value") == "0"
       and not hits(lines, "NATIVE_TRACE callId=1 stage=11 ") and not hits(lines, "NATIVE_TRACE callId=1 stage=2 ")
       and not hits(lines, "NATIVE_TRACE callId=1 stage=3 ")
       and not hits(lines, "FIXTURE_ADJUST_RETURN ") and not hits(lines, "CALLBACK_ADAPTER_RETURN ")
       and fld(one(lines, "LOADER_FAULT_RETURN "), "successResultWouldBe") == str(wouldbe)
       and fld(one(lines, "LOADER_FAULT_RETURN "), "seed") == str(seed)
       and fld(one(lines, "LOADER_FAULT_RETURN "), "notDelivered") == "true")
    ck(f"{lab} caller receives exactly one error outcome AFTER native return",
       fld(one(lines, "LINK5_MANAGED_CALLER_ERROR_RETURN "), "outcome") == "1"
       and fld(one(lines, "LINK5_MANAGED_CALLER_ERROR_RETURN "), "nativeReturned") == "true"
       and fld(one(lines, "CALLER_FAILURE_OBSERVED "), "count") == "1"
       and fld(one(lines, "CALLER_FAILURE_OBSERVED "), "exceptionType") == "UnifiedFaultGenerated.MixedFaultException"
       and fld(one(lines, "CALLER_FAILURE_OBSERVED "), "outcome") == "1"
       and fld(one(lines, "CALLER_FAILURE_OBSERVED "), "afterNativeReturn") == "true"
       and len(hits(lines, "CALLER_FAILURE_OBSERVED ")) == 1)
    ck(f"{lab} no missing/success events (not missing path, not substituted status)",
       not hits(lines, "NATIVE_TRACE callId=1 stage=14 ") and not hits(lines, "NATIVE_TRACE callId=1 stage=15 ")
       and not hits(lines, "MISSING_CALLBACK_OBSERVED ") and not hits(lines, "LINK5_MANAGED_CALLER_MISSING_RETURN ")
       and not hits(lines, "LOADER_RETURN ") and not hits(lines, "CALLBACK_NOT_REGISTERED "))
    _chain = ["FIXTURE_ADJUST_THROW ", "CALLBACK_ADAPTER_CATCH ", "NATIVE_TRACE callId=1 stage=12 ",
              "NATIVE_TRACE callId=1 stage=13 ", "LINK5_MANAGED_CALLER_ERROR_RETURN ", "CALLER_FAILURE_OBSERVED "]
    _pids = {fld(ln, "pid") for ln in lines if any(ln.startswith(x) for x in _chain) and fld(ln, "pid")}
    _tids = {fld(ln, "osTid") for ln in lines if any(ln.startswith(x) for x in _chain) and fld(ln, "osTid")}
    ck(f"{lab} single pid/osTid links throw->catch->native->caller (same call)", len(_pids) == 1 and len(_tids) == 1, f"pids={_pids} tids={_tids}")
    rl = one(lines, "RESULT=")
    ck(f"{lab} RESULT FAULT_CONTAINED fields (outcome1, dummy0, handle once)",
       rl.startswith("RESULT=FAULT_CONTAINED ") and fld(rl, "outcome") == "1" and fld(rl, "payload") == "0"
       and fld(rl, "seed") == str(seed) and fld(rl, "successResultWouldBe") == str(wouldbe)
       and fld(rl, "faultObservations") == "1" and fld(rl, "missingObservations") == "0"
       and fld(rl, "adapterInvocations") == "1" and fld(rl, "fixtureAdjustInvocations") == "1"
       and fld(rl, "traceCalls") == "4" and fld(rl, "handleAcquired") == "1" and fld(rl, "handleReleased") == "1"
       and fld(rl, "callbackCleared") == "1" and fld(rl, "failures") == "0")
    ck(f"{lab} handle: acquired before LINK1, cleared+released exactly once after LINK5 before RESULT/exit",
       len(hits(lines, "HANDLE_ACQUIRED ")) == 1 and len(hits(lines, "HANDLE_RELEASED ")) == 1
       and len(hits(lines, "CALLBACK_CLEARED ")) == 1
       and fld(one(lines, "HANDLE_RELEASED "), "releaseCount") == "1"
       and fld(one(lines, "HANDLE_RELEASED "), "beforeExit") == "true"
       and order_ok(lines, ["HANDLE_ACQUIRED ", "LINK1_MANAGED_CALLER_ENTER ", "LINK5_MANAGED_CALLER_ERROR_RETURN ",
                             "CALLBACK_CLEARED ", "HANDLE_RELEASED ", "RESULT="]))
    ck(f"{lab} no CHECK_FAIL/Unhandled in stdout", "CHECK_FAIL" not in out and "Unhandled exception" not in out)
    return out

out29 = check_target(STEP + "/runs/run-registered-seed29-unified-fault-format.log",
                     29, "System.FormatException", "controlled-unified-fault-step58-format", 88,
                     "InvalidOperationException", "controlled-unified-fault-step58-invalidoperation",
                     "targetA seed29 FormatException")
out30 = check_target(STEP + "/runs/run-registered-seed30-unified-fault-invalidoperation.log",
                     30, "System.InvalidOperationException", "controlled-unified-fault-step58-invalidoperation", 91,
                     "FormatException", "controlled-unified-fault-step58-format",
                     "targetB seed30 InvalidOperationException")

# --- SAME-BUILD binding: one compile, one host/lib identity for both targets ---
summary = read(LOGS + "/unifiedfault-summary.log")
def sumfield(key):
    m = re.search(rf"^{re.escape(key)}=(\S+)$", summary, re.M)
    return m.group(1) if m else None
ck("same-build: summary lib sha == current build/libunifiedfault.so sha",
   sumfield("libunifiedfault_sha256") == sha(BUILD + "/libunifiedfault.so") and sumfield("libunifiedfault_sha256") != "MISSING")
ck("same-build: summary compiler sha == current compiler sha",
   sumfield("compiler_sha256") == sha(STEP + "/compiler/kolt_unifiedfault_native.py"))
ck("same-build: summary generated_cs sha == current generated sha",
   sumfield("generated_cs_sha256") == sha(BUILD + "/generated/ManagedCaller.cs"))
ck("same-build: summary fixture sha == current fixture sha",
   sumfield("fixture_sha256") == sha(STEP + "/fixture/SyncProbe.cs"))
ck("same-build: summary ll sha == current unifiedfault.ll sha",
   sumfield("unifiedfault_ll_sha256") == sha(BUILD + "/unifiedfault.ll"))
ck("same-build: summary host_exe sha == current host binary sha",
   sumfield("host_exe_sha256") == sha(BUILD + "/host-out/UnifiedFaultHost") and sumfield("host_exe_sha256") != "MISSING")
ck("same-build: summary declares single compile + both seeds + common handler",
   "same_build_single_compile=true" in summary
   and "29(System.FormatException),30(System.InvalidOperationException)" in summary
   and "common_handler=catch(System.Exception)" in summary)
ck("same-build: both target tags ok=True exit0 in ONE runner summary",
   "registered-seed29-unified-fault-format exit=0 ok=True" in summary
   and "registered-seed30-unified-fault-invalidoperation exit=0 ok=True" in summary)
ck("same-build: single compile log exit0 (one compiler invocation for the build)",
   log_exit(LOGS + "/compile-unifiedfaultsync.log") == 0)
def argv_of(p):
    m = re.search(r"^argv=(\[.*\])$", read(p), re.M)
    return m.group(1) if m else ""
a29 = argv_of(STEP + "/runs/run-registered-seed29-unified-fault-format.log")
a30 = argv_of(STEP + "/runs/run-registered-seed30-unified-fault-invalidoperation.log")
ck("same-build: both target runs invoke the SAME host exe path (only seed differs)",
   "step58/build/host-out/UnifiedFaultHost" in a29 and "step58/build/host-out/UnifiedFaultHost" in a30
   and "'registered', '29'" in a29 and "'registered', '30'" in a30)
ck("same-build: both target run logs share the same LD_LIBRARY_PATH env line",
   bool(re.search(r"^env_LD_LIBRARY_PATH=\S*step58/build:", read(STEP + "/runs/run-registered-seed29-unified-fault-format.log"), re.M))
   and re.search(r"^env_LD_LIBRARY_PATH=(\S+)$", read(STEP + "/runs/run-registered-seed29-unified-fault-format.log"), re.M).group(1)
       == re.search(r"^env_LD_LIBRARY_PATH=(\S+)$", read(STEP + "/runs/run-registered-seed30-unified-fault-invalidoperation.log"), re.M).group(1))

# --- missing control: outcome 2 distinct from both fault outcome 1 ---
p = STEP + "/runs/run-missing-seed7.log"
out, err = log_stdout_stderr(p); lines = out.splitlines()
ck("missing control exit0 + stderr empty", log_exit(p) == 0 and err.strip() == "")
ck("missing control order (stub stage14 before any call)",
   order_ok(lines, ["CALLBACK_NOT_REGISTERED ", "LOADER_ENTER ", "LINK1_MANAGED_CALLER_ENTER ",
    "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
    "NATIVE_TRACE callId=1 stage=14 ", "NATIVE_TRACE callId=1 stage=15 ",
    "LINK5_MANAGED_CALLER_MISSING_RETURN ", "MISSING_CALLBACK_OBSERVED ", "LOADER_MISSING_RETURN "]))
ck("missing control no callback body executed",
   not hits(lines, "CALLBACK_ADAPTER_ENTER ") and not hits(lines, "FIXTURE_ADJUST_ENTER ")
   and not hits(lines, "CALLBACK_ADAPTER_CATCH ") and not hits(lines, "FIXTURE_ADJUST_THROW "))
ck("missing control outcome=2 (distinct channel value from fault outcome=1), would-be 22 not delivered",
   fld(one(lines, "LINK5_MANAGED_CALLER_MISSING_RETURN "), "outcome") == "2"
   and fld(one(lines, "LINK5_MANAGED_CALLER_MISSING_RETURN "), "nativeReturned") == "true"
   and fld(one(lines, "MISSING_CALLBACK_OBSERVED "), "outcome") == "2"
   and fld(one(lines, "MISSING_CALLBACK_OBSERVED "), "exceptionType") == "UnifiedFaultGenerated.MixedMissingCallbackException"
   and fld(one(lines, "LOADER_MISSING_RETURN "), "successResultWouldBe") == "22"
   and fld(one(lines, "LOADER_MISSING_RETURN "), "notDelivered") == "true")
ck("missing control no handle acquired/released; HANDLE_NOT_ACQUIRED once",
   not hits(lines, "HANDLE_ACQUIRED ") and not hits(lines, "HANDLE_RELEASED ")
   and len(hits(lines, "HANDLE_NOT_ACQUIRED ")) == 1)
rl = one(lines, "RESULT=")
ck("missing control RESULT fields (outcome2, adapter/fixture 0, handle 0/0)",
   rl.startswith("RESULT=MISSING_CALLBACK_REFUSED ") and fld(rl, "outcome") == "2"
   and fld(rl, "adapterInvocations") == "0" and fld(rl, "fixtureAdjustInvocations") == "0"
   and fld(rl, "missingObservations") == "1" and fld(rl, "faultObservations") == "0"
   and fld(rl, "handleAcquired") == "0" and fld(rl, "handleReleased") == "0" and fld(rl, "failures") == "0")

# discriminative closure across outcome channel + unified rule
out_ok, _ = log_stdout_stderr(STEP + "/runs/run-registered-seed-2147483648-extreme.log")
out_ms, _ = log_stdout_stderr(STEP + "/runs/run-missing-seed7.log")
ck("DISCRIMINATION: Format fault=1 AND InvalidOperation fault=1 (same common handler) vs missing=2 vs success payload -2147483647=0",
   "exceptionType=System.FormatException" in out29 and "outcome=1" in out29
   and "exceptionType=System.InvalidOperationException" in out30 and "outcome=1" in out30
   and "outcome=2" in out_ms and "payload=-2147483647" in out_ok and "outcome=0" in out_ok
   and "FormatException" not in gen and "InvalidOperationException" not in gen)

# --- n=1 snapshot preservation + n=2 corrective diagnostic (same seed-41 scenario) ---
snap_manifest = read(STEP + "/n1-snapshots/manifest.log")
snap_ok = True
snap_n = 0
for ln in snap_manifest.splitlines():
    m = re.match(r"^([0-9a-f]{64})  (\S+)$", ln)
    if m and "/n1-snapshots/" in m.group(2) and not m.group(2).endswith("manifest.log"):
        snap_n += 1
        rel = m.group(2).split("/step58/", 1)[-1]
        if sha(os.path.join(STEP, rel)) != m.group(1):
            snap_ok = False
ck("n=2 snapshot: manifest hashes match all preserved n=1 snapshot files", snap_ok and snap_n >= 12, f"files={snap_n}")
ck("n=2 snapshot: negative seed-41 diagnostic trace preserved verbatim (sha256 0082adf0…)",
   sha(STEP + "/evidence-round1/runs/run-diag-seed41-badmessage.log") == "0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96"
   and sha(STEP + "/n1-snapshots/run-diag-seed41-badmessage-negative-n1.log") == "0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96")
ck("n=2 snapshot: n=1 compiler preserved (pin bf76af19…) and differs from corrected compiler (fix applied)",
   sha(STEP + "/n1-snapshots/kolt_unifiedfault_native-n1.py") == "bf76af19a88d9d20e88219395cb29ecde3d57789b3839f373c9008d0b41a458e"
   and sha(STEP + "/compiler/kolt_unifiedfault_native.py") != "bf76af19a88d9d20e88219395cb29ecde3d57789b3839f373c9008d0b41a458e")

p = STEP + "/evidence-round2/runs/run-diag-seed41-badmessage.log"
out_r2, err_r2 = log_stdout_stderr(p); lines_r2 = out_r2.splitlines()
ck("round2 diag exit0 + stderr empty (conversion completed, no crash)", log_exit(p) == 0 and err_r2.strip() == "")
ck("round2 diag order: native->adapter->throw->getter-attempt->catch->stages12/13->LINK5->caller->cleanup",
   order_ok(lines_r2, ["HANDLE_ACQUIRED ", "LINK1_MANAGED_CALLER_ENTER ", "NATIVE_TRACE callId=1 stage=1 ",
    "NATIVE_TRACE callId=1 stage=10 ", "CALLBACK_ADAPTER_ENTER ", "DIAG_FIXTURE_ENTER ", "DIAG_FIXTURE_THROW ",
    "DIAG_MESSAGE_GETTER_ATTEMPT ", "CALLBACK_ADAPTER_CATCH ", "NATIVE_TRACE callId=1 stage=12 ",
    "NATIVE_TRACE callId=1 stage=13 ", "LINK5_MANAGED_CALLER_ERROR_RETURN ", "DIAG_CALLER_FAULT_OBSERVED ",
    "CALLBACK_CLEARED ", "HANDLE_RELEASED ", "RESULT=DIAG_COMPLETED "]))
ck("round2 diag: throwing Message getter contained by protected read (fallback marker, fault outcome=1, dummy payload 0)",
   len(hits(lines_r2, "DIAG_MESSAGE_GETTER_ATTEMPT ")) == 1
   and fld(one(lines_r2, "DIAG_FIXTURE_THROW "), "exceptionType") == "DiagProbe.BadMessageException"
   and fld(one(lines_r2, "DIAG_FIXTURE_THROW "), "arg") == "41"
   and fld(one(lines_r2, "CALLBACK_ADAPTER_CATCH "), "exceptionType") == "DiagProbe.BadMessageException"
   and fld(one(lines_r2, "CALLBACK_ADAPTER_CATCH "), "exceptionMessage") == "<message-getter-threw>"
   and fld(one(lines_r2, "CALLBACK_ADAPTER_CATCH "), "outcome") == "1"
   and fld(one(lines_r2, "CALLBACK_ADAPTER_CATCH "), "payload") == "0"
   and fld(one(lines_r2, "CALLBACK_ADAPTER_CATCH "), "invocation") == "1")
ck("round2 diag: native refusal by code, no success stages, would-be 124 not delivered as success",
   fld(one(lines_r2, "NATIVE_TRACE callId=1 stage=12 "), "value") == "0"
   and fld(one(lines_r2, "NATIVE_TRACE callId=1 stage=13 "), "value") == "0"
   and not hits(lines_r2, "NATIVE_TRACE callId=1 stage=11 ") and not hits(lines_r2, "NATIVE_TRACE callId=1 stage=2 ")
   and not hits(lines_r2, "NATIVE_TRACE callId=1 stage=3 ")
   and fld(one(lines_r2, "LINK5_MANAGED_CALLER_ERROR_RETURN "), "outcome") == "1"
   and fld(one(lines_r2, "LINK5_MANAGED_CALLER_ERROR_RETURN "), "nativeReturned") == "true")
ck("round2 diag: exactly one caller refusal after normal native return",
   len(hits(lines_r2, "DIAG_CALLER_FAULT_OBSERVED ")) == 1
   and fld(one(lines_r2, "DIAG_CALLER_FAULT_OBSERVED "), "exceptionType") == "UnifiedFaultGenerated.MixedFaultException"
   and fld(one(lines_r2, "DIAG_CALLER_FAULT_OBSERVED "), "outcome") == "1"
   and fld(one(lines_r2, "DIAG_CALLER_FAULT_OBSERVED "), "afterNativeReturn") == "true")
_rl2 = one(lines_r2, "RESULT=DIAG_COMPLETED ")
ck("round2 diag RESULT fields (outcome1, would-be124, observed=fault, handle 1/1, cleared 1)",
   _rl2.startswith("RESULT=DIAG_COMPLETED ") and fld(_rl2, "seed") == "41" and fld(_rl2, "outcome") == "1"
   and fld(_rl2, "payload") == "0" and fld(_rl2, "successResultWouldBe") == "124" and fld(_rl2, "observed") == "fault"
   and fld(_rl2, "adapterInvocations") == "1" and fld(_rl2, "diagFixtureInvocations") == "1"
   and fld(_rl2, "handleAcquired") == "1" and fld(_rl2, "handleReleased") == "1" and fld(_rl2, "callbackCleared") == "1")
ck("round2 diag: handle acquired before LINK1, cleared+released exactly once after LINK5 before RESULT; no Unhandled/CHECK_FAIL",
   len(hits(lines_r2, "HANDLE_ACQUIRED ")) == 1 and len(hits(lines_r2, "HANDLE_RELEASED ")) == 1
   and fld(one(lines_r2, "HANDLE_RELEASED "), "releaseCount") == "1"
   and fld(one(lines_r2, "HANDLE_RELEASED "), "beforeExit") == "true"
   and order_ok(lines_r2, ["HANDLE_ACQUIRED ", "LINK1_MANAGED_CALLER_ENTER ", "LINK5_MANAGED_CALLER_ERROR_RETURN ",
                            "CALLBACK_CLEARED ", "HANDLE_RELEASED ", "RESULT=DIAG_COMPLETED "])
   and "Unhandled exception" not in out_r2 and "CHECK_FAIL" not in out_r2)
_chain2 = ["DIAG_FIXTURE_THROW ", "DIAG_MESSAGE_GETTER_ATTEMPT ", "CALLBACK_ADAPTER_CATCH ",
           "NATIVE_TRACE callId=1 stage=12 ", "LINK5_MANAGED_CALLER_ERROR_RETURN ", "DIAG_CALLER_FAULT_OBSERVED "]
_pids2 = {fld(ln, "pid") for ln in lines_r2 if any(ln.startswith(x) for x in _chain2) and fld(ln, "pid")}
_tids2 = {fld(ln, "osTid") for ln in lines_r2 if any(ln.startswith(x) for x in _chain2) and fld(ln, "osTid")}
ck("round2 diag: single pid/osTid links throw->getter->catch->native->caller (same call)", len(_pids2) == 1 and len(_tids2) == 1, f"pids={_pids2} tids={_tids2}")
_sum2 = read(STEP + "/evidence-round2/logs/diag-summary.log")
ck("round2 diag bindings: candidate unchanged during diag run + generated-dll copy matches corrected candidate dll",
   "candidate_bindings_unchanged=True" in _sum2 and "diag_generated_dll_copy_matches_candidate=True" in _sum2
   and "candidate_generated_dll_sha256=" + sha(BUILD + "/generated-out/UnifiedFaultGenerated.dll") in _sum2
   and "candidate_libunifiedfault_sha256=" + sha(BUILD + "/libunifiedfault.so") in _sum2)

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

# first-pass honesty: runner succeeded on first run (failures=[]); no first-pass dir is claimed
fp = STEP + "/logs/first-pass"
ck("first-pass honesty (runner first run clean; first-pass absent or preserved-valid)",
   (not os.path.isdir(fp)) or os.path.isfile(fp + "/unifiedfault-summary.log"),
   "absent=honest-no-failure" if not os.path.isdir(fp) else "preserved")

# env + compat + git confinement (independent)
for name in ["env-git-toplevel", "env-opt-version", "env-dotnet-version", "env-gcc-version", "env-llc-version"]:
    ck(f"env {name} exit0", log_exit(LOGS + f"/{name}.log") == 0)
ck("compat vs HEAD PASS", "RESULT=PASS" in read(LOGS + "/compat-step58.log"))
ck("task-start compat PASS", "RESULT=PASS" in read(LOGS + "/task-start-compat-step58.log"))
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
with open(LOGS + "/verify-step58.log", "w", encoding="utf-8") as fh:
    fh.write("# verify step58 (independent, persisted artifacts only)\n")
    for label, ok, detail in checks:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n")
    fh.write(f"RESULT {'PASS' if passed == total else 'FAIL'} {passed}/{total}\n")
print(f"RESULT {'PASS' if passed == total else 'FAIL'} {passed}/{total}")
sys.exit(0 if passed == total else 1)
