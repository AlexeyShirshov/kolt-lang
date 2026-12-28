#!/usr/bin/env python3
"""Step 49 independent verifier: re-checks missing-callback evidence from
persisted sources/IR/capability/logs/runs only (does not rerun the
candidate). Exit 0 iff all checks PASS. Writes logs/verify-step49.log."""
import hashlib, json, os, re, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = WT + "/.pdca/issue-104-105/rv1"
STEP = RV1 + "/step49"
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

def block(ir, label, next_label):
    i = ir.find(label)
    if i < 0:
        return ""
    j = ir.find(next_label, i + len(label)) if next_label else -1
    return ir[i:j if j >= 0 else i + 2000]

# pins / identity
PINS = {
    "plan-step49-boundary.md": "add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step40/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
    "step40/compiler/kolt_mixed_native2.py": "96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
    "step47/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
    "step48/observation-step48.md": "993d80d4c3937b7b280854fd0431f40abde162c215552756404d070f0b7b0108",
    "step48/compiler/kolt_eligibility_native.py": "a9b6121732c28c79f575b5f699a97f959f4a93d185a53d312dc68d7f60f6bed6",
    "step48/eligibility-rule-105-S4.md": "8471af60b1ea59db6e444afebafe71497a475717460e227d1be6f06277906c53",
}
for rel, want in PINS.items():
    ck(f"pin {rel}", sha(os.path.join(RV1, rel)) == want)
ck("step49 sample byte-identical to step40",
   sha(STEP + "/samples/mixedsync.kolt") == PINS["step40/samples/mixedsync.kolt"])

# rule document + compiler static properties
rule = read(STEP + "/eligibility-rule-105-S4.md")
for s in ["105-S4", "R1", "R2", "R3", "R4", "ADAPTER_ROUTE",
          "no-applicable-adapter", "non-Int-type-not-native-eligible",
          "missing-or-unknown-region-marking", "MissingGenerated.CallbackAdapter",
          "InteropProbe.SyncProbe.Adjust(int): int", "00010808"]:
    ck(f"rule doc contains {s[:40]}", s in rule)
comp = read(STEP + "/compiler/kolt_missing_native.py")
for s, lab in [('RULE_ID = "105-S4"', "compiler RULE_ID"),
               ("def check_eligibility", "compiler eligibility pass"),
               ("ELIGIBILITY_REJECT", "compiler ELIGIBILITY_REJECT"),
               ("ABI_MISSING_CALLBACK = -2147483648", "compiler missing sentinel const"),
               ("ABI_CALLBACK_FAULT = -2147483647", "compiler fault sentinel const"),
               ("MixedMissingCallbackException", "compiler generated missing exception"),
               ("MixedFaultException", "compiler generated fault exception"),
               ("kolt_missing_native.py", "compiler self-name")]:
    ck(lab, s in comp)
ck("compiler orders eligibility before metadata binding",
   comp.index("check_eligibility(funcs") < comp.index("check_metadata(descriptor"))
ck("compiler has no parser-time member rejection (variant reaches eligibility)",
   "unsupported member" not in comp)

# fixture semantics
fix = read(STEP + "/fixture/SyncProbe.cs")
ck("fixture Adjust exists (*3+1, fault seed 13)", "public static int Adjust(int value)" in fix and "value * 3 + 1" in fix and "FaultSeed = 13" in fix)
ck("fixture Adjust really throws controlled fault", 'throw new InvalidOperationException(FaultMessage)' in fix and "controlled-fault-step49" in fix)
ck("fixture Triple exists (*10+9, unbound)", "public static int Triple(int value)" in fix and "value * 10 + 9" in fix)
meta_fix = read(LOGS + "/metadata-inspector-fixture.log")
ck("fixture metadata Adjust blob", "Method=Adjust" in meta_fix and "SignatureBlobHex=00010808" in meta_fix)
ck("fixture metadata Triple declaration exists (same blob, unbound)", "Method=Triple" in meta_fix and "SignatureBlobHex=00010808" in meta_fix)
desc = json.load(open(BUILD + "/metadata-descriptor.json")) if os.path.isfile(BUILD + "/metadata-descriptor.json") else {}
ck("descriptor exact Adjust binding",
   desc.get("signatureBlobHex") == "00010808" and desc.get("parameterCount") == 1
   and desc.get("type") == "InteropProbe.SyncProbe" and desc.get("method") == "Adjust")

# capability + IR
cap = json.load(open(BUILD + "/missing-capability.json")) if os.path.isfile(BUILD + "/missing-capability.json") else {}
fns = cap.get("functions", {})
ck("capability ruleId 105-S4", cap.get("ruleId") == "105-S4")
ck("capability bound declaration", cap.get("boundAdapterDeclaration") == "InteropProbe.SyncProbe.Adjust(int):int")
k = fns.get("kernel", {})
ck("kernel decision native-eligible", k.get("decision") == "native-eligible")
routes = k.get("adapterRoutes") or []
ck("kernel one ADAPTER_ROUTE to stub",
   len(routes) == 1 and routes[0].get("route") == "ADAPTER_ROUTE"
   and routes[0].get("stub") == "@kolt_mixed_adjust_transition"
   and routes[0].get("boundDeclaration") == "InteropProbe.SyncProbe.Adjust(int):int")
ck("managedCaller not native decision", fns.get("managedCaller", {}).get("decision") == "managed-caller-entry-not-native")
ck("managedCaller generated name MissingGenerated", "MissingGenerated.ManagedCaller.managedCaller" in str(fns.get("managedCaller", {}).get("generatedManaged")))

ir = read(BUILD + "/missing.ll")
ck("IR step49 kernel decision comment", "kolt.step49.function kernel" in ir and "decision=native-eligible" in ir)
ck("IR ADAPTER_ROUTE labelled not native", "ADAPTER_ROUTE InteropProbe.SyncProbe.Adjust(int):int" in ir and "not native-eligible" in ir)
ck("IR defines kernel+transition+setter",
   "define i32 @kernel(" in ir and "define i32 @kolt_mixed_adjust_transition" in ir
   and "define void @kolt_mixed_set_adjust_callback" in ir)
ck("IR stub loads callback pointer and null-checks before call",
   "%cb = load i32 (i32)*" in ir and "icmp ne i32 (i32)* %cb, null" in ir
   and ir.index("icmp ne i32 (i32)* %cb, null") < ir.index("%r = call i32 %cb(i32 %arg)"))
miss_blk = block(ir, "missing.cb:", "call.cb:")
ck("IR missing.cb traces stage14 and returns missing sentinel",
   "kolt_mixed_trace(i32 14" in miss_blk and "ret i32 -2147483648" in miss_blk)
ck("IR missing.cb does NOT call the callback pointer", "call i32 %cb" not in miss_blk)
call_blk = block(ir, "call.cb:", "}")
ck("IR call.cb calls callback pointer", "%r = call i32 %cb(i32 %arg)" in call_blk)
ck("IR call.cb compares fault sentinel", "-2147483647" in call_blk and "%is.fault" in call_blk)
ck("IR kernel checks missing sentinel before fault/continuation",
   ir.index("icmp eq i32") < ir.index("kernel.missing1:")
   and "-2147483648" in ir and "kernel.missing1:" in ir and "kernel.fault1:" in ir and "kernel.ok1:" in ir)
kmiss = block(ir, "kernel.missing1:", "kernel.checkfault1:")
ck("IR kernel.missing traces stage15 and returns sentinel (no arithmetic)",
   "kolt_mixed_trace(i32 15" in kmiss and "ret i32" in kmiss and "mul i32" not in kmiss)
kfault = block(ir, "kernel.fault1:", "kernel.ok1:")
ck("IR kernel.fault traces stage13 and returns sentinel", "kolt_mixed_trace(i32 13" in kfault and "ret i32" in kfault)
kok = block(ir, "kernel.ok1:", "}")
ck("IR kernel.ok traces stage2 continuation", "kolt_mixed_trace(i32 2" in kok)
ck("IR miss/fault blocks precede ok block in kernel",
   ir.index("kernel.missing1:") < ir.index("kernel.fault1:") < ir.index("kernel.ok1:"))
ck("opt verify exit0", log_exit(LOGS + "/opt-verify-missing.log") == 0)
ck("llc exit0", log_exit(LOGS + "/llc-missing.log") == 0)
nm = read(LOGS + "/nm-missing.log")
ck("nm kernel T", " T kernel" in nm)
ck("nm transition+setter T", " T kolt_mixed_adjust_transition" in nm and " T kolt_mixed_set_adjust_callback" in nm)
undef = sorted(set(re.findall(r"\bU (\S+)", nm)))
ck("nm undefined only bridge trace", undef == ["kolt_mixed_trace"], f"undef={undef}")

# generated managed source + IL
gen = read(BUILD + "/generated/ManagedCaller.cs")
ck("generated PInvoke EntryPoint kernel libmissing", 'EntryPoint = "kernel"' in gen and "libmissing.so" in gen)
ck("generated missing exception type + sentinel", "class MixedMissingCallbackException" in gen and "AbiMissingCallback = -2147483648" in gen and "mixed-native-missing-callback" in gen)
ck("generated fault exception type + sentinel", "class MixedFaultException" in gen and "AbiCallbackFault = -2147483647" in gen)
ck("generated adapter ContainedAdjust catches InvalidOperationException",
   "ContainedAdjust" in gen and "catch (InvalidOperationException" in gen and "Body(value)" in gen)
ck("generated adapter never returns missing sentinel as its result",
   "return AbiMissingCallback" not in gen)
ck("generated caller missing branch throws missing exception",
   "LINK5_MANAGED_CALLER_MISSING_RETURN" in gen and "throw new MixedMissingCallbackException(result)" in gen)
ck("generated caller fault branch throws fault exception",
   "LINK5_MANAGED_CALLER_ERROR_RETURN" in gen and "throw new MixedFaultException(result)" in gen)
ck("generated caller checks missing before fault",
   gen.index("AbiMissingCallback") < gen.index("throw new MixedMissingCallbackException")
   and gen.index("throw new MixedMissingCallbackException") < gen.index("throw new MixedFaultException"))
gmeta = read(LOGS + "/metadata-inspector-generated.log")
ck("generated metadata types/methods", "Method=managedCaller" in gmeta and "Method=ContainedAdjust" in gmeta
   and "MixedFaultException" in gmeta and "MixedMissingCallbackException" in gmeta and "PinvokeImpl" in gmeta)
gil = read(LOGS + "/il-inspector-generated.log")
ck("generated IL EntryPoint+Native+CallConvCdecl", "EntryPoint=kernel" in gil and "Native_kernel" in gil and "CallConvCdecl" in gil)
ck("generated IL no suppress-GC callconv", "CallConvSuppressGCTransition" not in gil)
ck("generated IL ContainedAdjust present", "ContainedAdjust" in gil)

host_src = read(STEP + "/host/Program.cs")
ck("host registers Adjust only (never Triple as Body)",
   "CallbackAdapter.Body = SyncProbe.Adjust;" in host_src and "Body = SyncProbe.Try" not in host_src and "Body = SyncProbe.Triple" not in host_src)
ck("host source has no kernel PInvoke entrypoints", 'EntryPoint = "kernel"' not in host_src)
ck("host missing mode logs CALLBACK_NOT_REGISTERED", "CALLBACK_NOT_REGISTERED" in host_src and "setterCalled=false" in host_src)
ck("host catches generated missing+fault exceptions (loader only)",
   "catch (MixedMissingCallbackException" in host_src and "catch (MixedFaultException" in host_src)
ck("host has no catch around fixture body type", "catch (InvalidOperationException" not in host_src)
hil = read(LOGS + "/il-inspector-host.log")
ck("host IL calls generated managedCaller", "MissingGenerated.ManagedCaller.managedCaller" in hil)
ck("host IL rooting calls", "GetFunctionPointerForDelegate" in hil and "GCHandle.Alloc" in hil and "GCHandle.Free" in hil)
ck("host IL has no kernel PInvoke", "Native_kernel" not in hil and "EntryPoint=kernel;" not in hil)
ck("host IL observes both generated exception types", "MixedMissingCallbackException" in hil and "MixedFaultException" in hil)

# bridge stages
bridge = read(STEP + "/bridge/bridge.c")
ck("bridge stage14/15 names", "transition-missing-callback-detected" in bridge and "kernel-missing-callback-return" in bridge)

# --- registered success run ---
p = STEP + "/runs/run-registered-seed7.log"
out, err = log_stdout_stderr(p); lines = out.splitlines()
ck("success exit0 + stderr empty", log_exit(p) == 0 and err.strip() == "")
ck("success core order", order_ok(lines, ["LINK1_MANAGED_CALLER_ENTER ", "NATIVE_TRACE callId=1 stage=10 ",
   "CALLBACK_ADAPTER_ENTER ", "FIXTURE_ADJUST_ENTER ", "FIXTURE_ADJUST_RETURN ", "CALLBACK_ADAPTER_RETURN ",
   "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ", "LINK5_MANAGED_CALLER_RETURN "]))
ck("success result 49 everywhere", hits(lines, "LINK5_MANAGED_CALLER_RETURN ") and fld(hits(lines, "LINK5_MANAGED_CALLER_RETURN ")[0], "result") == "49")
ck("success no refusal events", not hits(lines, "NATIVE_TRACE callId=1 stage=14 ") and not hits(lines, "MISSING_CALLBACK_OBSERVED ")
   and not hits(lines, "CALLBACK_NOT_REGISTERED ") and not hits(lines, "FIXTURE_ADJUST_THROW "))
rl = hits(lines, "RESULT=")[0] if hits(lines, "RESULT=") else ""
ck("success RESULT fields", rl.startswith("RESULT=OK ") and fld(rl, "result") == "49"
   and fld(rl, "adapterInvocations") == "1" and fld(rl, "fixtureAdjustInvocations") == "1"
   and fld(rl, "missingObservations") == "0" and fld(rl, "faultObservations") == "0" and fld(rl, "traceCalls") == "5")
ck("success handle once", len(hits(lines, "HANDLE_ACQUIRED ")) == 1 and len(hits(lines, "HANDLE_RELEASED ")) == 1
   and fld(hits(lines, "HANDLE_RELEASED ")[0], "releaseCount") == "1")

# --- registered fault run (distinguishing control) ---
p = STEP + "/runs/run-registered-seed13-fault.log"
out, err = log_stdout_stderr(p); lines = out.splitlines()
ck("fault exit0 + stderr empty", log_exit(p) == 0 and err.strip() == "")
ck("fault order throw->catch->12->13->LINK5error->observed", order_ok(lines, ["FIXTURE_ADJUST_THROW ",
   "CALLBACK_ADAPTER_CATCH ", "NATIVE_TRACE callId=1 stage=12 ", "NATIVE_TRACE callId=1 stage=13 ",
   "LINK5_MANAGED_CALLER_ERROR_RETURN ", "CALLER_FAILURE_OBSERVED "]))
ck("fault code -2147483647 distinct", hits(lines, "CALLER_FAILURE_OBSERVED ")
   and fld(hits(lines, "CALLER_FAILURE_OBSERVED ")[0], "code") == "-2147483647"
   and fld(hits(lines, "CALLBACK_ADAPTER_CATCH ")[0], "abiError") == "-2147483647")
ck("fault no missing/success events", not hits(lines, "NATIVE_TRACE callId=1 stage=14 ")
   and not hits(lines, "NATIVE_TRACE callId=1 stage=2 ") and not hits(lines, "MISSING_CALLBACK_OBSERVED ")
   and not hits(lines, "LOADER_RETURN "))
rl = hits(lines, "RESULT=")[0] if hits(lines, "RESULT=") else ""
ck("fault RESULT fields", rl.startswith("RESULT=FAULT_CONTAINED ") and fld(rl, "result") == "-2147483647"
   and fld(rl, "faultObservations") == "1" and fld(rl, "missingObservations") == "0"
   and fld(rl, "fixtureAdjustInvocations") == "1" and fld(rl, "traceCalls") == "4" and fld(rl, "handleReleased") == "1")

# --- missing runs ---
for seed, wouldbe in [(7, 49), (0, 7)]:
    p = STEP + f"/runs/run-missing-seed{seed}.log"
    out, err = log_stdout_stderr(p); lines = out.splitlines()
    lab = f"missing seed{seed}"
    ck(f"{lab} exit0 + stderr empty", log_exit(p) == 0 and err.strip() == "")
    ck(f"{lab} executed-refusal order (not host guard: LINK1/stage1/stage10 precede stage14)",
       order_ok(lines, ["CALLBACK_NOT_REGISTERED ", "LOADER_ENTER ", "LINK1_MANAGED_CALLER_ENTER ",
          "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
          "NATIVE_TRACE callId=1 stage=14 ", "NATIVE_TRACE callId=1 stage=15 ",
          "LINK5_MANAGED_CALLER_MISSING_RETURN ", "MISSING_CALLBACK_OBSERVED ", "LOADER_MISSING_RETURN "]))
    ck(f"{lab} stage10->14 adjacency proves detection before any adapter/fixture event",
       not hits(lines, "CALLBACK_ADAPTER_ENTER ") and not hits(lines, "FIXTURE_ADJUST_ENTER ")
       and not hits(lines, "FIXTURE_ADJUST_THROW ") and not hits(lines, "CALLBACK_ADAPTER_CATCH "))
    ck(f"{lab} stage values seed/seed/missing",
       fld(hits(lines, "NATIVE_TRACE callId=1 stage=10 ")[0], "value") == str(seed)
       and fld(hits(lines, "NATIVE_TRACE callId=1 stage=14 ")[0], "value") == str(seed)
       and fld(hits(lines, "NATIVE_TRACE callId=1 stage=15 ")[0], "value") == "-2147483648")
    ck(f"{lab} no success/fault continuation stages 11/12/13/2/3",
       not hits(lines, "NATIVE_TRACE callId=1 stage=11 ") and not hits(lines, "NATIVE_TRACE callId=1 stage=12 ")
       and not hits(lines, "NATIVE_TRACE callId=1 stage=13 ") and not hits(lines, "NATIVE_TRACE callId=1 stage=2 ")
       and not hits(lines, "NATIVE_TRACE callId=1 stage=3 "))
    mo = hits(lines, "MISSING_CALLBACK_OBSERVED ")
    ck(f"{lab} exactly one missing observation, distinct type/code, after native return",
       len(mo) == 1 and fld(mo[0], "exceptionType") == "MissingGenerated.MixedMissingCallbackException"
       and fld(mo[0], "code") == "-2147483648" and fld(mo[0], "afterNativeReturn") == "true"
       and fld(mo[0], "count") == "1")
    ck(f"{lab} LINK5 missing nativeReturned + would-be {wouldbe} not delivered",
       fld(hits(lines, "LINK5_MANAGED_CALLER_MISSING_RETURN ")[0], "nativeReturned") == "true"
       and fld(hits(lines, "LOADER_MISSING_RETURN ")[0], "successResultWouldBe") == str(wouldbe)
       and fld(hits(lines, "LOADER_MISSING_RETURN ")[0], "notDelivered") == "true")
    ck(f"{lab} no handle acquired/released/cleared; HANDLE_NOT_ACQUIRED once before exit",
       not hits(lines, "HANDLE_ACQUIRED ") and not hits(lines, "HANDLE_RELEASED ") and not hits(lines, "CALLBACK_CLEARED ")
       and len(hits(lines, "HANDLE_NOT_ACQUIRED ")) == 1
       and fld(hits(lines, "HANDLE_NOT_ACQUIRED ")[0], "handleAcquired") == "0"
       and fld(hits(lines, "HANDLE_NOT_ACQUIRED ")[0], "beforeExit") == "true")
    ck(f"{lab} NOT_REGISTERED same call (callId/seed/handleAcquired=0/setterCalled=false)",
       fld(hits(lines, "CALLBACK_NOT_REGISTERED ")[0], "callId") == "1"
       and fld(hits(lines, "CALLBACK_NOT_REGISTERED ")[0], "seed") == str(seed)
       and fld(hits(lines, "CALLBACK_NOT_REGISTERED ")[0], "setterCalled") == "false")
    pidset = {fld(ln, "pid") for ln in lines if ln.startswith(("LINK1_", "NATIVE_TRACE", "LINK5_", "MISSING_", "LOADER_", "CALLBACK_NOT_")) and fld(ln, "pid")}
    tidset = {fld(ln, "osTid") for ln in lines if ln.startswith(("LINK1_", "NATIVE_TRACE", "LINK5_", "MISSING_", "LOADER_", "CALLBACK_NOT_")) and fld(ln, "osTid")}
    ck(f"{lab} single pid/osTid across registration-check/native/refusal events", len(pidset) == 1 and len(tidset) == 1, f"pids={pidset} tids={tidset}")
    rl = hits(lines, "RESULT=")[0] if hits(lines, "RESULT=") else ""
    ck(f"{lab} RESULT refused fields (adapter/fixture 0, traceCalls 4, handle 0/0)",
       rl.startswith("RESULT=MISSING_CALLBACK_REFUSED ") and fld(rl, "result") == "-2147483648"
       and fld(rl, "adapterInvocations") == "0" and fld(rl, "fixtureAdjustInvocations") == "0"
       and fld(rl, "fixtureTripleInvocations") == "0" and fld(rl, "missingObservations") == "1"
       and fld(rl, "faultObservations") == "0" and fld(rl, "traceCalls") == "4"
       and fld(rl, "handleAcquired") == "0" and fld(rl, "handleReleased") == "0" and fld(rl, "failures") == "0")
    ck(f"{lab} no CHECK_FAIL/Unhandled", "CHECK_FAIL" not in out and "Unhandled exception" not in out)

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
rej_err = log_stdout_stderr(LOGS + "/compile-probe-rejected-triple.log")[1]
ck("rejected-triple reached eligibility (not parser syntax failure)",
   "ELIGIBILITY_REJECT" in rej_err and "unsupported syntax" not in rej_err)
ck("rejected-triple mentions boundDeclaration context",
   "boundDeclaration=InteropProbe.SyncProbe.Adjust(int):int" in rej_err)
for tag in ["run-usage-noargs", "run-usage-noseed", "run-usage-badmode", "run-usage-badseed"]:
    ck(f"usage {tag} exit2", log_exit(STEP + f"/runs/{tag}.log") == 2)

# env + compat + git confinement (independent)
for name in ["env-git-toplevel", "env-opt-version", "env-dotnet-version", "env-gcc-version", "env-llc-version"]:
    ck(f"env {name} exit0", log_exit(LOGS + f"/{name}.log") == 0)
ck("compat vs HEAD PASS", "RESULT=PASS" in read(LOGS + "/compat-step49.log"))
ck("task-start compat PASS", "RESULT=PASS" in read(LOGS + "/task-start-compat-step49.log"))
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
with open(LOGS + "/verify-step49.log", "w", encoding="utf-8") as fh:
    fh.write("# verify step49 (independent, persisted artifacts only)\n")
    for label, ok, detail in checks:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n")
    fh.write(f"RESULT {'PASS' if passed == total else 'FAIL'} {passed}/{total}\n")
print(f"RESULT {'PASS' if passed == total else 'FAIL'} {passed}/{total}")
sys.exit(0 if passed == total else 1)
