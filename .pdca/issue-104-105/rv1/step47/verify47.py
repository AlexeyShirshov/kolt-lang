#!/usr/bin/env python3
"""Step 47 independent verifier over SAVED artifacts (no product reruns).
Recomputes fault/success trace linkage, invocation identity and handle
lifecycle from run logs; checks IR stub/kernel fault branches, generated
source provenance, executed metadata/IL facts, nm symbols, probe/usage
exits, first-failed preservation, pins and git compatibility. Writes
logs/verify-step47.log; exit 0 iff all PASS."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S47 = WT / ".pdca/issue-104-105/rv1/step47"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOGS = S47 / "logs"
RUNS = S47 / "runs"
LOG = LOGS / "verify-step47.log"
ABI = -2147483647
lines, fails = [], []
def ck(cond, label):
    lines.append(f"{'PASS' if cond else 'FAIL'} {label}")
    if not cond:
        fails.append(label)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None

# ---- pins ----
PINS = {
    "plan-step47-boundary.md": "8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step40/observation-step40.md": "18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1",
    "step40/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
    "step40/compiler/kolt_mixed_native2.py": "96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69",
    "step46/observation-step46.md": "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576",
    "step46/samples/lendbuf.kolt": "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef",
}
for rel, want in PINS.items():
    ck(sha(RV1 / rel) == want, f"pin {rel} unchanged")

# ---- IR: stub + kernel fault branches ----
ir = (S47 / "build/faultsync.ll").read_text()
def body_of(fn):
    m = re.search(rf"define i32 @{fn}\(.*?\n(.*?)\n\}}", ir, re.S)
    return m.group(1) if m else ""
stub = body_of("kolt_mixed_adjust_transition")
kern = body_of("kernel")
ck("define i32 @kernel(" in ir and "define i32 @kolt_mixed_adjust_transition(i32 %arg)" in ir
   and "define void @kolt_mixed_set_adjust_callback(i32 (i32)* %cb)" in ir,
   "IR defines kernel + generated stub + setter")
ck(f"icmp eq i32 %r, {ABI}" in stub and "ret i32 -2147483648" in stub,
   "stub: fault-sentinel compare + distinct missing-callback return")
si_call = stub.find("%r = call i32 %cb(i32 %arg)")
si_cmp = stub.find(f"icmp eq i32 %r, {ABI}")
si_ok = stub.find("ok.cb:")
si_trace11 = stub.find("kolt_mixed_trace(i32 11")
si_fault = stub.find("fault.cb:")
si_trace12 = stub.find("kolt_mixed_trace(i32 12")
si_stret = stub.find(f"ret i32 {ABI}")
ck(0 < si_call < si_cmp < si_ok < si_trace11 < si_fault < si_trace12 < si_stret,
   "stub order: callback call -> sentinel cmp -> ok(trace11) / fault(trace12, ret sentinel)")
fault_seg = stub[si_fault:si_stret] if si_fault >= 0 else ""
ck("kolt_mixed_trace(i32 11" not in fault_seg and "kolt_mixed_trace(i32 12" in fault_seg,
   "stub fault block: trace12 only, no trace11")
ki_call = kern.find("call i32 @kolt_mixed_adjust_transition")
ki_cmp = kern.find(f"icmp eq i32")
ki_fault = kern.find("kernel.fault1:")
ki_trace13 = kern.find("kolt_mixed_trace(i32 13")
ki_fret = kern.find("ret i32", ki_fault if ki_fault >= 0 else 0)
ki_ok = kern.find("kernel.ok1:")
ki_trace2 = kern.find("kolt_mixed_trace(i32 2")
ki_mul = kern.find("mul i32")
ki_trace3 = kern.find("kolt_mixed_trace(i32 3")
ck(0 < ki_call < ki_cmp and f"{ABI}" in kern[ki_cmp:ki_cmp+80] and "label %kernel.fault1" in kern and "label %kernel.ok1" in kern,
   "kernel: transition call -> sentinel cmp -> branch fault1/ok1")
ck(0 < ki_fault < ki_trace13 < ki_fret < ki_ok < ki_trace2 < ki_mul < ki_trace3,
   "kernel order: fault(trace13,ret sentinel) BEFORE ok(trace2) BEFORE consuming mul BEFORE trace3")
ck("kolt_mixed_trace(i32 1" in kern, "kernel trace1 (enter) present")

# ---- capability + descriptor ----
cap = json.loads((S47 / "build/faultsync-capability.json").read_text())
ck(cap["kernel"]["adapterCalls"] == 1 and str(ABI) in cap["kernel"]["adapter"]
   and "-2147483648" in cap["kernel"]["adapter"],
   "capability: kernel adapterCalls=1 with both ABI sentinels named")
ck(cap["managedCaller"]["callsNative"] == ["kernel"]
   and cap["managedCaller"]["generatedManaged"] == "FaultGenerated.ManagedCaller.managedCaller",
   "capability: managedCaller -> kernel via FaultGenerated")
desc = json.loads((S47 / "build/metadata-descriptor.json").read_text())
ck(desc["signatureBlobHex"] == "00010808" and desc["parameterCount"] == 1
   and desc["type"] == "InteropProbe.SyncProbe" and desc["method"] == "Adjust",
   f"metadata descriptor binds exact Adjust(int):int {desc.get('signatureBlobHex')}")

# ---- generated/fixture/host source provenance ----
gen = (S47 / "build/generated/ManagedCaller.cs").read_text()
sample = (S47 / "samples/faultsync.kolt").read_text()
host = (S47 / "host/Program.cs").read_text()
fixture = (S47 / "fixture/SyncProbe.cs").read_text()
bridge = (S47 / "bridge/bridge.c").read_text()
ck(gen.count('EntryPoint = "kernel"') == 1 and gen.count("libfaultsync.so") == 2
   and gen.count("typeof(CallConvCdecl)") == 2,
   f"generated: kernel DllImport x1, libfaultsync refs x2, CallConvCdecl x2 (kernel+bridge)")
ck("public const int AbiCallbackFault = -2147483647;" in gen
   and "catch (InvalidOperationException ex)" in gen and "return AbiCallbackFault;" in gen
   and "CALLBACK_ADAPTER_CATCH" in gen,
   "generated adapter: narrow catch(InvalidOperationException) -> ABI sentinel return")
ck("LINK5_MANAGED_CALLER_ERROR_RETURN" in gen and "throw new MixedFaultException(result);" in gen
   and "result == CallbackAdapter.AbiCallbackFault" in gen and "nativeReturned=true" in gen,
   "generated caller: sentinel check after P/Invoke -> LINK5 error -> throw MixedFaultException(code)")
ck("class MixedFaultException" in gen and "public int Code { get; }" in gen,
   "generated MixedFaultException carries ABI Code")
ck("@native" in sample and "@managed" in sample and "SyncProbe.Adjust(seed)" in sample
   and "mid * 2 + 5" in sample, "Kolt sample: native kernel via Adjust -> mid*2+5, managed caller forwards")
ck("throw new InvalidOperationException(FaultMessage);" in fixture
   and "public const int FaultSeed = 13;" in fixture
   and 'public const string FaultMessage = "controlled-fault-step47";' in fixture,
   "fixture body: controlled throw for seed 13")
ck(host.count("GCHandle.Alloc(callback)") == 1 and host.count("rooted.Free()") == 1
   and host.count("SetAdjustCallback(IntPtr.Zero)") == 1
   and host.count("Marshal.GetFunctionPointerForDelegate(callback)") == 1,
   "host: GCHandle.Alloc/Free x1 each, callback clear x1, GetFunctionPointerForDelegate x1")
ck("catch (InvalidOperationException" not in host and "Native_kernel" not in host
   and "EntryPoint = \"kernel\"" not in host and "catch (MixedFaultException ex)" in host,
   "host: no fixture-exception catch clause (type name in comments only), no kernel P/Invoke; catches only generated MixedFaultException")
for label, text in [("generated C#", gen), ("sample", sample), ("host", host),
                    ("fixture", fixture), ("bridge", bridge)]:
    ck("SuppressGCTransition" not in text, f"no SuppressGCTransition in {label}")
ck("transition-fault-detected" in bridge and "kernel-fault-return" in bridge
   and "transition-return-ok" in bridge, "bridge stage names 11/12/13")

# ---- executed metadata / IL ----
gm = (LOGS / "metadata-inspector-generated.log").read_text()
ck("Method=Native_kernel" in gm and "PinvokeImpl" in gm and "RVA=0" in gm
   and "SignatureBlobHex=00010808" in gm,
   "metadata generated: Native_kernel PInvokeImpl RVA0 int->int")
ck("Method=managedCaller" in gm and "ImplAttributes=IL" in gm.split("Method=managedCaller")[1][:400]
   and "Method=ContainedAdjust" in gm and "Type=FVM" not in gm
   and "Type=FaultGenerated.MixedFaultException" in gm
   and "Type=FaultGenerated.CallbackAdapter" in gm and "Type=FaultGenerated.AdjustCallback" in gm,
   "metadata generated: managedCaller/ContainedAdjust managed IL; fault types present")
gil = (LOGS / "il-inspector-generated.log").read_text()
ck("EntryPoint=kernel" in gil and "CallConvCdecl" in gil and "CallConvSuppressGCTransition" not in gil,
   "IL generated: kernel EntryPoint + CallConvCdecl, no suppress callconv")
ck("from=FaultGenerated.ManagedCaller.managedCaller" in gil and "target=FaultGenerated.ManagedCaller.Native_kernel" in gil,
   "IL generated: managedCaller calls Native_kernel P/Invoke")
ck("from=FaultGenerated.CallbackAdapter.ContainedAdjust" in gil and "].Invoke" in gil,
   "IL generated: ContainedAdjust invokes Body delegate (Func<int,int>.Invoke)")
ck("IlMethod=FaultGenerated.ManagedCaller.managedCaller" in gil
   and "IlMethod=FaultGenerated.CallbackAdapter.ContainedAdjust" in gil,
   "IL generated: both generated methods dumped (throw newobj is source+execution proven; inspector scans call/callvirt only)")
hm = (LOGS / "metadata-inspector-host.log").read_text()
hil = (LOGS / "il-inspector-host.log").read_text()
ck("Method=Main" in hm, "metadata host: Main present")
ck("target=System.Runtime.InteropServices.Marshal.GetFunctionPointerForDelegate" in hil
   and "target=System.Runtime.InteropServices.GCHandle.Alloc" in hil
   and "target=System.Runtime.InteropServices.GCHandle.Free" in hil
   and "target=FaultGenerated.ManagedCaller.managedCaller" in hil,
   "IL host: GetFunctionPointerForDelegate + GCHandle.Alloc/Free + generated managedCaller")
ck("Native_kernel" not in hil and "EntryPoint=kernel" not in hil,
   "IL host: no kernel P/Invoke (generated caller owns it)")

# ---- nm symbols ----
def log_text(p):
    return Path(p).read_text()
nm_obj = log_text(LOGS / "nm-faultsync.log")
undef = set(re.findall(r"\bU (\S+)$", nm_obj, re.M))
ck(undef == {"kolt_mixed_trace"}, f"kernel.o undefined == bridge trace only: {sorted(undef)}")
nm_lib = log_text(LOGS / "nm-lib-faultsync.log")
for sym in ["kernel", "kolt_mixed_adjust_transition", "kolt_mixed_set_adjust_callback", "kolt_mixed_trace"]:
    ck(re.search(rf"\bT {sym}\b", nm_lib) is not None, f"libfaultsync.so exports {sym}")

# ---- probes + usage + env + first-failed ----
for probe in ["u-await", "u-unannotated", "u-managed-adjust", "u-adjust-in-return", "u-managed-local", "tampered-descriptor", "no-descriptor"]:
    text = (LOGS / f"compile-probe-{probe}.log").read_text()
    ll = S47 / "build" / f"probe-{probe}.ll"
    gen_cs = S47 / "build" / f"probe-managed-{probe}" / "ManagedCaller.cs"
    ck("unsupported" in text and "exit=1" in text and not ll.exists() and not gen_cs.exists(),
       f"probe {probe}: exit1 unsupported, no IR/generated outputs")
summ = (LOGS / "unsupported-summary.log").read_text()
ck(summ.count("ok=True") == 7, f"unsupported-summary: 7/7 probes ok (ok=True count={summ.count('ok=True')})")
for name in ["run-usage-noargs.log", "run-usage-badseed.log"]:
    text = (RUNS / name).read_text()
    ck("exit=2" in text and "usage:" in text, f"{name}: expected-negative exit2")
env_ok = True
for name in ["env-git-toplevel.log", "env-git-branch.log", "env-git-head.log", "env-git-status.log",
             "env-python-version.log", "env-dotnet-version.log", "env-dotnet-info.log",
             "env-opt-version.log", "env-llc-version.log", "env-llvm-config-version.log",
             "env-gcc-version.log", "env-cpu.log"]:
    if "exit=0" not in (LOGS / name).read_text():
        env_ok = False
ck(env_ok, "all 12 env logs exit=0")
ck("FileNotFoundError" in (LOGS / "first-failed/runner1/runner-traceback.log").read_text()
   and (LOGS / "first-failed/runner1/compile-faultsync.log").exists(),
   "first-failed runner1 preserved (traceback + logs)")

# ---- run-log recomputation ----
def seq_check(lines_, seq, label):
    idxs, ok = [], True
    for prefix in seq:
        hits = [i for i, ln in enumerate(lines_) if ln.startswith(prefix)]
        if len(hits) != 1:
            ok = False
        idxs.append(hits[0] if hits else -1)
    return ok and idxs == sorted(idxs) and all(i >= 0 for i in idxs), idxs

def handle_ok(lines_, label):
    seq = ["HANDLE_ACQUIRED ", "CALLBACK_REGISTERED ", "CALLBACK_CLEARED ", "HANDLE_RELEASED "]
    ok, idxs = seq_check(lines_, seq, label)
    link1 = [i for i, ln in enumerate(lines_) if ln.startswith("LINK1_MANAGED_CALLER_ENTER ")]
    link5 = [i for i, ln in enumerate(lines_) if ln.startswith("LINK5_MANAGED_CALLER")]
    res = [i for i, ln in enumerate(lines_) if ln.startswith("RESULT=")]
    if len(link1) == 1 and len(link5) >= 1 and len(res) == 1 and all(i >= 0 for i in idxs):
        acq, reg, clr, rel = idxs
        ok = ok and acq < link1[0] and reg < link1[0] and clr > link5[0] and rel > link5[0] and rel < res[0]
    else:
        ok = False
    rel_line = next((ln for ln in lines_ if ln.startswith("HANDLE_RELEASED ")), "")
    ok = ok and fld(rel_line, "releaseCount") == "1" and fld(rel_line, "beforeExit") == "true"
    return ok

def run_tail(text):
    return text.split("--- stdout ---\n", 1)[1].split("--- stderr ---")[0] if "--- stdout ---" in text else ""

for seed, fname in [(7, "run-success-seed7.log"), (1000, "run-success-seed1000.log")]:
    text = (RUNS / fname).read_text()
    out = run_tail(text)
    ls = out.splitlines()
    mid, expected = seed * 3 + 1, (seed * 3 + 1) * 2 + 5
    seq = ["HANDLE_ACQUIRED ", "CALLBACK_REGISTERED ", "BRIDGE_BEGIN_CALL ", "LOADER_ENTER ",
           "LINK1_MANAGED_CALLER_ENTER ", "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
           "CALLBACK_ADAPTER_ENTER ", "FIXTURE_ADJUST_ENTER ", "FIXTURE_ADJUST_RETURN ",
           "CALLBACK_ADAPTER_RETURN ", "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ",
           "NATIVE_TRACE callId=1 stage=3 ", "LINK5_MANAGED_CALLER_RETURN ", "LOADER_RETURN ",
           "CALLBACK_CLEARED ", "HANDLE_RELEASED ", "BRIDGE_END_CALL ", "RESULT="]
    ok_seq, _ = seq_check(ls, seq, fname)
    absent = not any(ln.startswith(p) for p in ["FIXTURE_ADJUST_THROW ", "CALLBACK_ADAPTER_CATCH ",
                "NATIVE_TRACE callId=1 stage=12 ", "NATIVE_TRACE callId=1 stage=13 ",
                "LINK5_MANAGED_CALLER_ERROR_RETURN ", "CALLER_FAILURE_OBSERVED "] for ln in ls)
    def v(prefix, key):
        h = [ln for ln in ls if ln.startswith(prefix)]
        return fld(h[0], key) if h else None
    vals = (v("FIXTURE_ADJUST_RETURN ", "result") == str(mid)
            and v("NATIVE_TRACE callId=1 stage=3 ", "value") == str(expected)
            and v("LINK5_MANAGED_CALLER_RETURN ", "result") == str(expected)
            and v("LOADER_RETURN ", "result") == str(expected))
    rl = next((ln for ln in ls if ln.startswith("RESULT=")), "")
    res = (rl.startswith("RESULT=OK ") and fld(rl, "result") == str(expected)
           and fld(rl, "traceCalls") == "5" and fld(rl, "callerFailureObservations") == "0"
           and fld(rl, "adapterInvocations") == "1" and fld(rl, "fixtureInvocations") == "1")
    pidtid = len({fld(ln, "pid") for ln in ls if fld(ln, "pid")}) == 1 and \
             len({fld(ln, "osTid") for ln in ls if fld(ln, "osTid")}) == 1
    stderr_empty = text.rsplit("--- stderr ---\n", 1)[-1].strip() == ""
    ck("exit=0" in text and ok_seq and absent and vals and res and pidtid and stderr_empty and handle_ok(ls, fname),
       f"{fname}: Step40 success path preserved (seed={seed} mid={mid} result={expected}, no fault events, handle exactly-once)")

# fault run
text = (RUNS / "run-fault-seed13.log").read_text()
out = run_tail(text)
ls = out.splitlines()
seq = ["HANDLE_ACQUIRED ", "CALLBACK_REGISTERED ", "BRIDGE_BEGIN_CALL ", "LOADER_ENTER ",
       "LINK1_MANAGED_CALLER_ENTER ", "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
       "CALLBACK_ADAPTER_ENTER ", "FIXTURE_ADJUST_ENTER ", "FIXTURE_ADJUST_THROW ",
       "CALLBACK_ADAPTER_CATCH ", "NATIVE_TRACE callId=1 stage=12 ", "NATIVE_TRACE callId=1 stage=13 ",
       "LINK5_MANAGED_CALLER_ERROR_RETURN ", "CALLER_FAILURE_OBSERVED ", "LOADER_FAULT_RETURN ",
       "CALLBACK_CLEARED ", "HANDLE_RELEASED ", "BRIDGE_END_CALL ", "RESULT="]
ok_seq, idxs = seq_check(ls, seq, "fault")
absent = not any(ln.startswith(p) for p in ["FIXTURE_ADJUST_RETURN ", "CALLBACK_ADAPTER_RETURN ",
            "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ",
            "NATIVE_TRACE callId=1 stage=3 ", "LINK5_MANAGED_CALLER_RETURN ", "LOADER_RETURN "] for ln in ls)
def vf(prefix, key):
    h = [ln for ln in ls if ln.startswith(prefix)]
    return fld(h[0], key) if h else None
vals = (vf("FIXTURE_ADJUST_THROW ", "invocation") == "1" and vf("CALLBACK_ADAPTER_CATCH ", "invocation") == "1"
        and vf("FIXTURE_ADJUST_THROW ", "arg") == "13" and vf("CALLBACK_ADAPTER_CATCH ", "arg") == "13"
        and vf("FIXTURE_ADJUST_THROW ", "exceptionType") == "System.InvalidOperationException"
        and vf("FIXTURE_ADJUST_THROW ", "exceptionMessage") == "controlled-fault-step47"
        and vf("CALLBACK_ADAPTER_CATCH ", "exceptionType") == "System.InvalidOperationException"
        and vf("CALLBACK_ADAPTER_CATCH ", "exceptionMessage") == "controlled-fault-step47"
        and vf("CALLBACK_ADAPTER_CATCH ", "abiError") == str(ABI)
        and vf("NATIVE_TRACE callId=1 stage=12 ", "value") == str(ABI)
        and vf("NATIVE_TRACE callId=1 stage=13 ", "value") == str(ABI)
        and vf("LINK5_MANAGED_CALLER_ERROR_RETURN ", "abiCode") == str(ABI)
        and vf("LINK5_MANAGED_CALLER_ERROR_RETURN ", "nativeReturned") == "true")
counts = (sum(ln.startswith("FIXTURE_ADJUST_THROW ") for ln in ls) == 1
          and sum(ln.startswith("CALLBACK_ADAPTER_CATCH ") for ln in ls) == 1
          and sum(ln.startswith("CALLER_FAILURE_OBSERVED ") for ln in ls) == 1
          and vf("CALLER_FAILURE_OBSERVED ", "count") == "1"
          and vf("CALLER_FAILURE_OBSERVED ", "exceptionType") == "FaultGenerated.MixedFaultException"
          and vf("CALLER_FAILURE_OBSERVED ", "code") == str(ABI))
rl = next((ln for ln in ls if ln.startswith("RESULT=")), "")
res = (rl.startswith("RESULT=FAULT_CONTAINED ") and fld(rl, "result") == str(ABI)
       and fld(rl, "traceCalls") == "4" and fld(rl, "adapterInvocations") == "1"
       and fld(rl, "fixtureInvocations") == "1" and fld(rl, "callerFailureObservations") == "1"
       and fld(rl, "handleAcquired") == "1" and fld(rl, "handleReleased") == "1"
       and fld(rl, "callbackCleared") == "1" and fld(rl, "failures") == "0")
pidtid = len({fld(ln, "pid") for ln in ls if fld(ln, "pid")}) == 1 and \
         len({fld(ln, "osTid") for ln in ls if fld(ln, "osTid")}) == 1
stderr_empty = text.rsplit("--- stderr ---\n", 1)[-1].strip() == ""
ck("exit=0" in text and ok_seq,
   "fault13: single linked sequence handle->native->adapter->fixture-throw->catch->stage12->stage13->LINK5error->caller-failure->release->RESULT")
ck(absent, "fault13: no success-branch events (no fixture/adapter return, no stages 11/2/3, no LINK5/LOADER success return)")
ck(vals, "fault13: throw/catch same invocation+arg+type+message; ABI sentinel through stages 12/13 and LINK5")
ck(counts, "fault13: exactly one throw, one catch, one caller failure observation (MixedFaultException code=sentinel)")
ck(res and pidtid and stderr_empty and handle_ok(ls, "fault"),
   "fault13: RESULT=FAULT_CONTAINED counts, single pid/tid, stderr empty, handle read valid through last use + released once before exit")

# ---- git compat ----
def git(*args):
    p = subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout
rc1, out1 = git("diff", "--name-only", "HEAD")
paths1 = [ln for ln in out1.splitlines() if ln.strip()]
rc2, out2 = git("status", "--porcelain")
untracked_bad = [ln for ln in out2.splitlines() if ln.startswith("??") and ".pdca/" not in ln]
ck(rc1 == 0 and all(p.startswith(".pdca/") for p in paths1) and not untracked_bad,
   f"compat vs HEAD: tracked={len(paths1)} all .pdca/, untracked_outside={untracked_bad}")
rc3, out3 = git("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4", "HEAD")
non_pdca = [p for p in out3.splitlines() if p.strip() and not p.startswith(".pdca/")]
ck(rc3 == 0 and not non_pdca, "compat cumulative vs task-start a35bd10c: delta confined to .pdca/")

lines.append(f"RESULT={'PASS' if not fails else 'FAIL'} checks={len(lines)-1} fails={len(fails)}")
LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
sys.exit(1 if fails else 0)
