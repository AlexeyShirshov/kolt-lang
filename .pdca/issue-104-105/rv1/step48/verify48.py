#!/usr/bin/env python3
"""Step 48 independent verifier: re-checks rule 105-S4 evidence from
persisted sources/IR/capability/logs/runs only (does not rerun the
candidate). Exit 0 iff all checks PASS. Writes logs/verify-step48.log."""
import hashlib, json, os, re, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = WT + "/.pdca/issue-104-105/rv1"
STEP = RV1 + "/step48"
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

# pins / identity
PINS = {
    "plan-step48-boundary.md": "1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step40/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
}
for rel, want in PINS.items():
    ck(f"pin {rel}", sha(os.path.join(RV1, rel)) == want)
ck("original sample byte-identical to step40",
   sha(STEP + "/samples/mixedsync.kolt") == PINS["step40/samples/mixedsync.kolt"])
ck("variant sample differs from original",
   sha(STEP + "/samples/variant.kolt") != sha(STEP + "/samples/mixedsync.kolt"))

# rule document + compiler static properties
rule = read(STEP + "/eligibility-rule-105-S4.md")
for s in ["105-S4", "R1", "R2", "R3", "R4", "ADAPTER_ROUTE",
          "no-applicable-adapter", "non-Int-type-not-native-eligible",
          "missing-or-unknown-region-marking",
          "managed-region-adapter-call-forbidden",
          "adapter-route-shape-not-whole-val",
          "InteropProbe.SyncProbe.Adjust(int): int", "00010808",
          "general automatic partitioner"]:
    ck(f"rule doc contains {s[:40]}", s in rule)
comp = read(STEP + "/compiler/kolt_eligibility_native.py")
for s, lab in [('RULE_ID = "105-S4"', "compiler RULE_ID"),
               ("def check_eligibility", "compiler eligibility pass"),
               ("ELIGIBILITY_REJECT", "compiler ELIGIBILITY_REJECT"),
               ("no-applicable-adapter", "compiler no-applicable-adapter"),
               ("SyncProbe.Adjust", "compiler bound adapter name")]:
    ck(lab, s in comp)
ck("compiler has no parser-time member rejection (variant reaches eligibility)",
   "unsupported member" not in comp)
ck("compiler does not reuse Step47 fault sentinel/containment",
   "-2147483647" not in comp and "MixedFaultException" not in comp)
ck("compiler orders eligibility before metadata binding",
   comp.index("check_eligibility(funcs") < comp.index("check_metadata(descriptor"))

# samples / fixture semantics
var = read(STEP + "/samples/variant.kolt")
for s in ["fun variantKernel", "fun scaleHelper", "SyncProbe.Adjust(seed + 2)",
          "x * 4 + 1", "scaleHelper(mid) - 7"]:
    ck(f"variant.kolt semantic element {s[:30]}", s in var)
rej = read(STEP + "/samples/rejected-triple.kolt")
ck("rejected variant is @native with Triple whole-val",
   "@native" in rej and "val mid = SyncProbe.Triple(seed)" in rej)
fix = read(STEP + "/fixture/SyncProbe.cs")
ck("fixture Adjust exists (*3+1)", "public static int Adjust(int value)" in fix and "value * 3 + 1" in fix)
ck("fixture Triple exists (*10+9)", "public static int Triple(int value)" in fix and "value * 10 + 9" in fix)
meta_fix = read(LOGS + "/metadata-inspector-fixture.log")
ck("fixture metadata Adjust blob", "Method=Adjust" in meta_fix and "SignatureBlobHex=00010808" in meta_fix)
ck("fixture metadata Triple declaration exists (same blob, unbound)",
   "Method=Triple" in meta_fix and "SignatureBlobHex=00010808" in meta_fix)
desc = json.load(open(BUILD + "/metadata-descriptor.json")) if os.path.isfile(BUILD + "/metadata-descriptor.json") else {}
ck("descriptor exact Adjust binding",
   desc.get("signatureBlobHex") == "00010808" and desc.get("parameterCount") == 1
   and desc.get("type") == "InteropProbe.SyncProbe" and desc.get("method") == "Adjust")

# capability reports + IR per mode
MODES = [("original", "kernel", [7, 0]), ("variant", "variantKernel", [5, 10])]
for mode, kernel_name, _seeds in MODES:
    cap_p = BUILD + f"/{mode}-snapshot/eligibility-capability.json"
    cap = json.load(open(cap_p)) if os.path.isfile(cap_p) else {}
    fns = cap.get("functions", {})
    ck(f"{mode} capability ruleId", cap.get("ruleId") == "105-S4")
    ck(f"{mode} capability bound declaration",
       cap.get("boundAdapterDeclaration") == "InteropProbe.SyncProbe.Adjust(int):int")
    k = fns.get(kernel_name, {})
    ck(f"{mode} kernel decision native-eligible", k.get("decision") == "native-eligible")
    routes = k.get("adapterRoutes") or []
    ck(f"{mode} kernel one ADAPTER_ROUTE to stub",
       len(routes) == 1 and routes[0].get("route") == "ADAPTER_ROUTE"
       and routes[0].get("stub") == "@kolt_mixed_adjust_transition"
       and routes[0].get("boundDeclaration") == "InteropProbe.SyncProbe.Adjust(int):int")
    ck(f"{mode} managedCaller not native decision",
       fns.get("managedCaller", {}).get("decision") == "managed-caller-entry-not-native")
    ir = read(BUILD + f"/{mode}-snapshot/eligibility.ll")
    ck(f"{mode} IR decision comment", f"kolt.step48.function {kernel_name}" in ir and "decision=native-eligible" in ir)
    ck(f"{mode} IR ADAPTER_ROUTE labelled not native",
       "ADAPTER_ROUTE InteropProbe.SyncProbe.Adjust(int):int" in ir and "not native-eligible" in ir)
    ck(f"{mode} IR defines kernel+transition+setter",
       f"define i32 @{kernel_name}(" in ir and "define i32 @kolt_mixed_adjust_transition" in ir
       and "define void @kolt_mixed_set_adjust_callback" in ir)
    ck(f"{mode} IR no Step47 fault stages", "stage=12" not in ir and "kernel.fault" not in ir and "-2147483647" not in ir)
    ck(f"{mode} opt verify exit0", log_exit(LOGS + f"/opt-verify-{mode}.log") == 0)
    ck(f"{mode} llc exit0", log_exit(LOGS + f"/llc-{mode}.log") == 0)
    nm = read(LOGS + f"/nm-{mode}.log")
    ck(f"{mode} nm kernel T", f" T {kernel_name}" in nm)
    ck(f"{mode} nm transition+setter T",
       " T kolt_mixed_adjust_transition" in nm and " T kolt_mixed_set_adjust_callback" in nm)
    undef = sorted(set(re.findall(r"\bU (\S+)", nm)))
    ck(f"{mode} nm undefined only bridge trace", undef == ["kolt_mixed_trace"], f"undef={undef}")
    gen = read(BUILD + f"/{mode}-snapshot/ManagedCaller.cs")
    ck(f"{mode} generated PInvoke EntryPoint kernel",
       f'EntryPoint = "{kernel_name}"' in gen and "libeligibility.so" in gen)
    ck(f"{mode} generated adapter AdjustRoute calls Body",
       "AdjustRoute" in gen and "Body(value)" in gen and "return result;" in gen)
    ck(f"{mode} generated has no fault exception/catch",
       "MixedFaultException" not in gen and "catch" not in gen)
    gil = read(LOGS + f"/il-inspector-generated-{mode}.log")
    ck(f"{mode} generated IL EntryPoint+Native+CallConvCdecl",
       f"EntryPoint={kernel_name}" in gil and f"Native_{kernel_name}" in gil and "CallConvCdecl" in gil)
    ck(f"{mode} generated IL no suppress-GC callconv", "CallConvSuppressGCTransition" not in gil)
    hil = read(LOGS + f"/il-inspector-host-{mode}.log")
    ck(f"{mode} host IL calls generated managedCaller",
       "EligibilityGenerated.ManagedCaller.managedCaller" in hil)
    ck(f"{mode} host IL rooting calls",
       "GetFunctionPointerForDelegate" in hil and "GCHandle.Alloc" in hil and "GCHandle.Free" in hil)
    ck(f"{mode} host IL has no kernel PInvoke",
       f"Native_{kernel_name}" not in hil and f"EntryPoint={kernel_name}" not in hil)

vir = read(BUILD + "/variant-snapshot/eligibility.ll")
oir = read(BUILD + "/original-snapshot/eligibility.ll")
ck("variant IR adapter arg is seed+2 expression (add 2 before transition)",
   "add i32 %p0, 2" in vir and "@kolt_mixed_adjust_transition(i32 %v1)" in vir)
ck("variant IR helper arithmetic mul4/add1, kernel sub7",
   "mul i32 %p0, 4" in vir and "add i32 %v1, 1" in vir and "sub i32 %v3, 7" in vir)
ck("original IR arithmetic mul2/add5, no helper",
   "mul i32 %v1, 2" in oir and "add i32 %v2, 5" in oir and "@scaleHelper" not in oir)
host_src = read(STEP + "/host/Program.cs")
ck("host registers Adjust only (never Triple as Body)",
   "CallbackAdapter.Body = SyncProbe.Adjust;" in host_src and "Body = SyncProbe.Triple" not in host_src)
ck("host source has no kernel PInvoke entrypoints",
   'EntryPoint = "kernel"' not in host_src and 'EntryPoint = "variantKernel"' not in host_src)

# run traces
def expected_for(mode, seed):
    a = seed + 2 if mode == "variant" else seed
    mid = a * 3 + 1
    r = (mid * 4 + 1) - 7 if mode == "variant" else mid * 2 + 5
    return a, mid, r

for mode, _k, seeds in MODES:
    for seed in seeds:
        p = STEP + f"/runs/run-{mode}-seed{seed}.log"
        out, err = log_stdout_stderr(p)
        lines = out.splitlines()
        a, mid, exp = expected_for(mode, seed)
        lab = f"run {mode} seed{seed}"
        ck(f"{lab} exit0", log_exit(p) == 0)
        ck(f"{lab} stderr empty", err.strip() == "")
        def hits(prefix):
            return [ln for ln in lines if ln.startswith(prefix)]
        def order_ok(prefixes):
            idx = []
            for pre in prefixes:
                h = [i for i, ln in enumerate(lines) if ln.startswith(pre)]
                if len(h) != 1:
                    return False
                idx.append(h[0])
            return idx == sorted(idx)
        core = ["LINK1_MANAGED_CALLER_ENTER ", "NATIVE_TRACE callId=1 stage=10 ",
                "CALLBACK_ADAPTER_ENTER ", "FIXTURE_ADJUST_ENTER ",
                "FIXTURE_ADJUST_RETURN ", "CALLBACK_ADAPTER_RETURN ",
                "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 "]
        ck(f"{lab} core adapter order LINK1->stub->adapter->fixture->continuation", order_ok(core))
        ck(f"{lab} adapter arg is generated arg expr value",
           hits("CALLBACK_ADAPTER_ENTER ") and fld(hits("CALLBACK_ADAPTER_ENTER ")[0], "arg") == str(a)
           and fld(hits("FIXTURE_ADJUST_ENTER ")[0], "arg") == str(a))
        ck(f"{lab} fixture result=mid into native continuation",
           fld(hits("FIXTURE_ADJUST_RETURN ")[0], "result") == str(mid)
           and fld(hits("NATIVE_TRACE callId=1 stage=2 ")[0], "value") == str(mid))
        s3 = hits("NATIVE_TRACE callId=1 stage=3 ")
        if mode == "variant":
            ck(f"{lab} stage1 kernel+helper values",
               [fld(x, "value") for x in hits("NATIVE_TRACE callId=1 stage=1 ")] == [str(seed), str(mid)])
            ck(f"{lab} stage3 helper+kernel values",
               [fld(x, "value") for x in s3] == [str(mid * 4 + 1), str(exp)])
            ck(f"{lab} traceCalls=7", fld(hits("RESULT=")[0], "traceCalls") == "7")
        else:
            ck(f"{lab} stage1/3 single kernel values",
               [fld(x, "value") for x in hits("NATIVE_TRACE callId=1 stage=1 ")] == [str(seed)]
               and [fld(x, "value") for x in s3] == [str(exp)])
            ck(f"{lab} traceCalls=5", fld(hits("RESULT=")[0], "traceCalls") == "5")
        ck(f"{lab} LINK5/loader result", fld(hits("LINK5_MANAGED_CALLER_RETURN ")[0], "result") == str(exp)
           and fld(hits("LOADER_RETURN ")[0], "result") == str(exp))
        rl = hits("RESULT=")[0] if hits("RESULT=") else ""
        ck(f"{lab} RESULT fields",
           rl.startswith("RESULT=OK ") and fld(rl, "result") == str(exp)
           and fld(rl, "adapterInvocations") == "1" and fld(rl, "fixtureAdjustInvocations") == "1"
           and fld(rl, "fixtureTripleInvocations") == "0" and fld(rl, "handleReleased") == "1")
        ck(f"{lab} Triple never executed", not hits("FIXTURE_TRIPLE_ENTER ") and not hits("FIXTURE_TRIPLE_RETURN "))
        ck(f"{lab} handle lifecycle once before exit",
           len(hits("HANDLE_ACQUIRED ")) == 1 and len(hits("CALLBACK_CLEARED ")) == 1
           and len(hits("HANDLE_RELEASED ")) == 1
           and fld(hits("HANDLE_RELEASED ")[0], "releaseCount") == "1"
           and fld(hits("HANDLE_RELEASED ")[0], "beforeExit") == "true")
        ck(f"{lab} no CHECK_FAIL/stderr failures", "CHECK_FAIL" not in out and "Unhandled exception" not in out)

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
ck("rejected-triple mentions @native boundDeclaration context",
   "boundDeclaration=InteropProbe.SyncProbe.Adjust(int):int" in rej_err)
for tag in ["run-usage-noargs", "run-usage-noseed", "run-usage-badmode", "run-usage-badseed"]:
    ck(f"usage {tag} exit2", log_exit(STEP + f"/runs/{tag}.log") == 2)
ff = read(LOGS + "/first-failed/runner1/run-variant-seed5.log")
ck("first-failed runner1 preserved (variant traceCalls/helper expectation)",
   "RESULT=FAIL" in ff or "CHECK_FAIL" in ff)

# env + compat + git confinement (independent)
for name in ["env-git-toplevel", "env-opt-version", "env-dotnet-version", "env-gcc-version"]:
    ck(f"env {name} exit0", log_exit(LOGS + f"/{name}.log") == 0)
ck("compat vs HEAD PASS", "RESULT=PASS" in read(LOGS + "/compat-step48.log"))
ck("task-start compat PASS", "RESULT=PASS" in read(LOGS + "/task-start-compat-step48.log"))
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
with open(LOGS + "/verify-step48.log", "w", encoding="utf-8") as fh:
    fh.write("# verify step48 (independent, persisted artifacts only)\n")
    for label, ok, detail in checks:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n")
    fh.write(f"RESULT {'PASS' if passed == total else 'FAIL'} {passed}/{total}\n")
print(f"RESULT {'PASS' if passed == total else 'FAIL'} {passed}/{total}")
sys.exit(0 if passed == total else 1)
