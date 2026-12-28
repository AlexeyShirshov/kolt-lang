#!/usr/bin/env python3
"""Step 54 independent verifier over SAVED artifacts (no product reruns).
Checks: preserved pins (PLAN/originals/Steps 46+49+50+51+52+53), sample+guard
identity (guard byte-identical to Step 46/53), IR kernel-outcome channel
(i32* %kernel_outcome stored 0 at entry and 2/3 in read/write deny blocks
before the kernel-internal -11/-12 return, guard check before any buffer
access computation), generated ordinary callers' two-level outcome channels
(out outcome 0/1/2/3 + kernelOutcome 0/2/3, dummy payload 0 on every refusal,
no payload sentinel/comparison anywhere in generated code/IR, branches only
on acquire token (pre-kernel) and kernelOutcome (post-kernel)), IL/signature
evidence, executed metadata, nm symbols, probe/usage exits, and both run
trajectories (step53 shared/mutable -21 successes and acquire-denied controls
preserved; successful -11 via sharedCaller and -12 via mutableCaller delivered
as data outcome=0; read-guard refusal after successful shared acquire through
ordinary readGuardCaller delivered outcome=2 with no read performed; write-
guard refusal after successful shared acquire through ordinary writeGuardCaller
delivered outcome=3 with no write performed; exactly-once release of every
issued token; unissued tokens never released). Writes
logs/verify-step54.log; exit 0 iff all PASS."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S54 = WT / ".pdca/issue-104-105/rv1/step54"
S53 = WT / ".pdca/issue-104-105/rv1/step53"
S46 = WT / ".pdca/issue-104-105/rv1/step46"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOGS = S54 / "logs"
LOG = LOGS / "verify-step54.log"
lines, fails = [], []
def ck(cond, label):
    lines.append(f"{'PASS' if cond else 'FAIL'} {label}")
    if not cond:
        fails.append(label)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
    return Path(p).read_text(encoding="utf-8") if Path(p).is_file() else ""
def log_exit(text):
    m = re.search(r"^exit=(-?\d+)(?:\s|$)", text, re.M)
    return int(m.group(1)) if m else None

# ---- pins / preserved accepted artifacts ----
ck(sha(RV1 / "plan-step54-boundary.md") == "d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e", "frozen PLAN step54 hash")
for rel, want in [("check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
                  ("scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
                  ("scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54")]:
    ck(sha(RV1 / rel) == want, f"{rel} unchanged (immutable original)")
ck(sha(S46 / "observation-step46.md") == "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576", "step46 observation unchanged")
ck(sha(RV1 / "step49/observation-step49.md") == "8307b4672ef51a6374892494876f303a507cb81e9d9b79226f2b6504b93f40ed", "step49 observation unchanged")
ck(sha(RV1 / "step50/observation-step50.md") == "f7ef91c2d82820ee1b934e61f179c5031b1168b98ba956f93dc14795f56f61c5", "step50 observation unchanged")
ck(sha(RV1 / "step51/observation-step51.md") == "54f51ea5bf67bc0e13118fbde46c7ebb1db5a3b3569359d30b47e70bd4b768e4", "step51 observation unchanged")
ck(sha(RV1 / "step52/observation-step52.md") == "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044", "step52 observation unchanged")
ck(sha(S53 / "observation-step53.md") == "495d4356c5c3ce8567b7f9d581be2a64019865f647346d225267ca28e35da5b5", "step53 observation unchanged (predecessor)")
ck(sha(S46 / "samples/lendbuf.kolt") == "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef", "step46 sample pin")
ck(sha(S53 / "samples/lendoutcome.kolt") == "b75ebe16930037a4efc7abb2dc4cc5448896f38edd6fe5baeaf66df8ec1fee4c", "step53 sample pin unchanged (predecessor)")
ck(sha(S54 / "samples/lendguard.kolt") == "9781791b454c8d3ef9c64a3f75f1484770f37e16eb84a8386ee086a373a1e630", "step54 sample pin (successor: +sharedWriteAttempt/readWrongBuf kernels and write/readGuard ordinary callers)")
ck((S54 / "guard/lendguard.c").read_bytes() == (S46 / "guard/lendguard.c").read_bytes() == (S53 / "guard/lendguard.c").read_bytes(), "step54 guard lendguard.c byte-identical to accepted step46+step53 guard")
ck(sha(S46 / "compiler/kolt_lend.py") == "e1da337cc0b2814e187a1a6d59460a77de8c534109ebb1237c8900ff02171a77", "step46 compiler pin unchanged")
ck(sha(RV1 / "step51/compiler/kolt_reverse.py") == "897bb0c22d816bbb04cbbb22db6746dfd7c1215ecc8043cdb9959ff62cfdfea9", "step51 compiler pin unchanged")
ck(sha(S53 / "compiler/kolt_lend_outcome.py") == "35fbfaf444a3613b0967d5b038d86478ac3866ced43a6174ae4a2757fd93f5e2", "step53 compiler pin unchanged (predecessor)")

# ---- IR + capability ----
ir = rd(S54 / "build/lendbuf.ll")
cap = json.loads(rd(S54 / "build/lendbuf-capability.json")) if (S54 / "build/lendbuf-capability.json").is_file() else {}
ck('target triple = "x86_64-pc-linux-gnu"' in ir, "IR target x86_64-pc-linux-gnu")
ck("-21" not in ir and "ret i32 -21" not in ir, "no -21 payload sentinel anywhere in generated IR")
def body_of(fn):
    m = re.search(rf"define i32 @{fn}\(.*?\n(.*?)\n\}}", ir, re.S)
    return m.group(1) if m else ""
def sig_of(fn):
    m = re.search(rf"define i32 @{fn}\((.*?)\) \{{", ir)
    return m.group(1) if m else ""
for kern in ["sharedRead", "mutableAdd", "sharedWriteAttempt", "readWrongBuf"]:
    ck("i32* %kernel_outcome" in sig_of(kern), f"IR {kern} signature carries separate i32* %kernel_outcome channel ({sig_of(kern)})")
for kern, trace, check in [("sharedRead", "@lend_trace_kernel_shared(", "@lend_check_read("),
                           ("mutableAdd", "@lend_trace_kernel_mutable(", "@lend_check_"),
                           ("sharedWriteAttempt", "@lend_trace_kernel_shared_write(", "@lend_check_write("),
                           ("readWrongBuf", "@lend_trace_kernel_read_wrong(", "@lend_check_read(")]:
    b = body_of(kern)
    ck(trace in b and check in b and b.find(trace) < b.find(check), f"IR {kern}: KERNEL_ENTER trace precedes first guard check")
    ck("store i32 0, i32* %kernel_outcome" in b and b.find("store i32 0, i32* %kernel_outcome") < b.find(check), f"IR {kern}: kernelOutcome=0 stored at entry before guard checks (success default)")
ck(ir.count("call void @lend_trace_kernel_shared(") == 1 and ir.count("call void @lend_trace_kernel_mutable(") == 1
   and ir.count("call void @lend_trace_kernel_shared_write(") == 1 and ir.count("call void @lend_trace_kernel_read_wrong(") == 1
   and cap.get("kernel_trace_call_sites") == {"lend_trace_kernel_mutable": 1, "lend_trace_kernel_shared": 1, "lend_trace_kernel_shared_write": 1, "lend_trace_kernel_read_wrong": 1},
   "exactly one kernel-trace call site per kernel (IR+capability)")
# deny blocks: guard decision stored on the separate channel BEFORE the kernel-internal code return
ck("store i32 2, i32* %kernel_outcome" in body_of("sharedRead") and "ret i32 -11" in body_of("sharedRead"), "IR sharedRead deny block stores kernelOutcome=2 then returns kernel-internal -11")
ck("store i32 3, i32* %kernel_outcome" in body_of("mutableAdd") and "ret i32 -12" in body_of("mutableAdd") and "store i32 2, i32* %kernel_outcome" in body_of("mutableAdd") and "ret i32 -11" in body_of("mutableAdd"), "IR mutableAdd deny blocks store kernelOutcome=3/-12 (write) and 2/-11 (read)")
ck("store i32 3, i32* %kernel_outcome\n  ret i32 -12" in body_of("sharedWriteAttempt"), "IR sharedWriteAttempt deny block: store kernelOutcome=3 immediately before ret -12")
ck("store i32 2, i32* %kernel_outcome\n  ret i32 -11" in body_of("readWrongBuf"), "IR readWrongBuf deny block: store kernelOutcome=2 immediately before ret -11")
# guard check before any buffer-access address computation in the guard-attempt kernels
ck(body_of("readWrongBuf").find("@lend_check_read(") < body_of("readWrongBuf").find("inttoptr"), "IR readWrongBuf: lend_check_read precedes buffer pointer computation (no read on denial)")
ck(body_of("sharedWriteAttempt").find("@lend_check_write(") < body_of("sharedWriteAttempt").find("inttoptr"), "IR sharedWriteAttempt: lend_check_write precedes buffer pointer computation (no write on denial)")
expect_sites = {"lend_acquire_shared": 1, "lend_acquire_mutable": 1, "lend_release": 1, "lend_check_read": 5, "lend_check_write": 2}
got_sites = {s: ir.count("call i32 @" + s + "(") for s in expect_sites}
ck(got_sites == expect_sites and cap.get("guard_call_sites") == expect_sites, f"guard call sites IR={got_sites} capability={cap.get('guard_call_sites')} (read=5: sharedRead+mutable loop+mutable return+sharedWriteAttempt value+readWrongBuf; write=2: mutable+sharedWriteAttempt)")
ck(cap.get("deny_return_codes") == {"read": -11, "write": -12}, "capability kernel-internal deny codes read=-11 write=-12 only")
ck(cap.get("lend_outcome_codes") == {"success": 0, "acquire_denied": 1, "read_denied": 2, "write_denied": 3}, "capability lend outcome codes 0/1/2/3 on separate caller channel")
ck(cap.get("kernel_outcome_codes") == {"success": 0, "read_denied": 2, "write_denied": 3}, "capability kernel outcome codes 0/2/3 on separate kernel channel")
mgmt = {m["name"]: m for m in cap.get("managed", [])}
ck(mgmt.get("sharedCaller", {}).get("lend") == "shared" and mgmt.get("sharedCaller", {}).get("target") == "sharedRead", "capability sharedCaller @lend(shared)->sharedRead")
ck(mgmt.get("mutableCaller", {}).get("lend") == "mutable" and mgmt.get("mutableCaller", {}).get("target") == "mutableAdd", "capability mutableCaller @lend(mutable)->mutableAdd")
ck(mgmt.get("writeGuardCaller", {}).get("lend") == "shared" and mgmt.get("writeGuardCaller", {}).get("target") == "sharedWriteAttempt", "capability writeGuardCaller @lend(shared)->sharedWriteAttempt")
ck(mgmt.get("readGuardCaller", {}).get("lend") == "shared" and mgmt.get("readGuardCaller", {}).get("target") == "readWrongBuf", "capability readGuardCaller @lend(shared)->readWrongBuf")

# ---- generated source provenance / outcome branch ordering ----
gen = rd(S54 / "build/generated/LendGenerated.cs")
def method_of(name):
    a = gen.find(f"public static int {name}(")
    if a < 0:
        return ""
    b = gen.find("public static int ", a + 1)
    if b < 0:
        b = gen.find("\n    }\n}", a)
    return gen[a:b if b > 0 else len(gen)]
ck(gen.count("[DllImport(") == 7 and gen.count("typeof(CallConvCdecl)") == 7, "generated: 7 ordinary DllImport/Cdecl externs")
ck("SuppressGCTransition" not in gen and "SuppressGCTransition" not in rd(S54 / "host/Program.cs"), "no SuppressGCTransition in generated/host")
ck("-21" not in gen, "no -21 payload sentinel literal anywhere in generated C#")
ck("result ==" not in gen and "result !=" not in gen, "no payload comparison in generated callers (decision never depends on numeric Int, -11/-12 included)")
ck(all(s in gen for s in ["Native_sharedRead(long buf, int len, int token, out int kernelOutcome)",
                          "Native_mutableAdd(long buf, int len, int token, int delta, out int kernelOutcome)",
                          "Native_sharedWriteAttempt(long buf, int len, int token, int delta, out int kernelOutcome)",
                          "Native_readWrongBuf(long buf, long otherBuf, int len, int token, out int kernelOutcome)"]),
   "generated Native_* lend kernels carry separate out int kernelOutcome channel")
ck(gen.count("out int ignoredKernelOutcome") == 2, "probe forwarders pass and ignore kernelOutcome (probes are not ordinary lend callers)")
for sig in ["public static int sharedCaller(long buf, int len, out int outcome)",
            "public static int mutableCaller(long buf, int len, int delta, out int outcome)",
            "public static int writeGuardCaller(long buf, int len, int delta, out int outcome)",
            "public static int readGuardCaller(long buf, long otherBuf, int len, out int outcome)"]:
    ck(sig in gen, f"ordinary caller signature with separate out outcome channel: {sig}")
for nm, acq, kern in [("sharedCaller", "Native_acquireShared(", "Native_sharedRead("),
                      ("mutableCaller", "Native_acquireMutable(", "Native_mutableAdd("),
                      ("writeGuardCaller", "Native_acquireShared(", "Native_sharedWriteAttempt("),
                      ("readGuardCaller", "Native_acquireShared(", "Native_readWrongBuf(")]:
    meth = method_of(nm)
    keys = [f"LINK_ENTER caller={nm}", acq, "outcome = 1;", f"LINK_REFUSAL caller={nm}",
            f"LINK_KERNEL_ENTER caller={nm}", kern, f"LINK_KERNEL_RETURN caller={nm}",
            "if (kernelOutcome != 0)", "outcome = kernelOutcome;", f"LINK_GUARD_DENIED caller={nm}",
            "outcome = 0;", "return result;", "Native_releaseLend(token)"]
    pos, ok = -1, meth != ""
    for k in keys:
        nxt = meth.find(k, pos + 1)
        if nxt < 0:
            ok = False; break
        pos = nxt
    ck(ok, f"{nm} source order ENTER<acquire<outcome1<REFUSAL<KERNEL_ENTER<kernel<KERNEL_RETURN<kernelOutcome-branch<outcome=kernelOutcome<GUARD_DENIED<outcome0<return-result<release")
    first_ret0 = meth.find("return 0;")
    guard_ret0 = meth.find("return 0;", meth.find("LINK_GUARD_DENIED"))
    ck(meth.count("Native_releaseLend(token)") == 1 and 0 < first_ret0 < meth.find(f"LINK_KERNEL_ENTER caller={nm}") and guard_ret0 > first_ret0 and meth.find("finally") > meth.find("return result;"),
       f"{nm}: acquire-denied dummy return before kernel entry; guard-denied dummy return only on kernelOutcome branch; release only in finally")
    ck(meth.count("outcome = 1;") == 1 and meth.count("outcome = kernelOutcome;") == 1 and meth.count("outcome = 0;") == 1,
       f"{nm} assigns outcome exactly once per refusal kind (1 acquire / kernelOutcome guard / 0 success)")
host_src_full = rd(S54 / "host/Program.cs")
host_src = "\n".join(re.sub(r"//.*$", "", ln) for ln in host_src_full.splitlines())
ck(host_src.count("LendGenerated.sharedCaller(") == 5, "host calls ordinary sharedCaller exactly 5x (denied + 360 + -21 + -11 success + post-guard 360)")
ck(host_src.count("LendGenerated.mutableCaller(") == 4, "host calls ordinary mutableCaller exactly 4x (denied + -21 + 15 + -12 success)")
ck(host_src.count("LendGenerated.readGuardCaller(") == 1 and host_src.count("LendGenerated.writeGuardCaller(") == 1,
   "host calls each guard ordinary caller exactly once (read-denied and write-denied after successful acquire)")
ck(host_src.count("LendGenerated.probeAcquireMutable(Addr, Len)") == 1 and host_src.count("LendGenerated.probeAcquireShared(Addr, Len)") == 1
   and host_src.count("probeRelease(tokM)") == 1 and host_src.count("probeRelease(tokS)") == 1,
   "host holds each conflicting borrow via probe exactly once and releases each exactly once")

# ---- metadata / IL / nm ----
insp_gen, insp_host = rd(LOGS / "inspector-generated.log"), rd(LOGS / "inspector-host.log")
natives = re.findall(r"method=Native_(\w+) rva=0 .*pinvokeImplBit2000=True", insp_gen)
ck(sorted(natives) == ["acquireMutable", "acquireShared", "mutableAdd", "readWrongBuf", "releaseLend", "sharedRead", "sharedWriteAttempt"], f"inspector generated: 7 Native_* PInvokeImpl rva=0 ({sorted(natives)})")
ck("suppress-typeref-count=0" in insp_gen and "UnmanagedCallConvAttribute" in insp_gen and "DllImportAttribute" in insp_gen, "inspector generated: suppress=0, UnmanagedCallConv+DllImport metadata present")
ck("suppress-typeref-count=0" in insp_host and "method=Main" in insp_host and "Native_" not in insp_host, "inspector host: suppress=0, host has Main and no Native_* P/Invoke of its own")
il_gen = rd(LOGS / "il-inspect-generated.log")
ck(all(s in il_gen for s in ["Native_acquireShared", "Native_sharedRead", "Native_readWrongBuf", "Native_sharedWriteAttempt", "Native_releaseLend", "LINK_REFUSAL", "LINK_KERNEL_ENTER", "LINK_GUARD_DENIED"]), "IL generated mentions acquire/kernels/release + refusal/kernel/guard-denied traces")
ck(il_gen.count("Native_releaseLend") >= 4, "IL generated release present in all four lend callers")
ck("-21" not in il_gen.split("LendGenerated::sharedCaller")[1].split("end of method")[0] if "LendGenerated::sharedCaller" in il_gen else False, "IL sharedCaller segment has no -21 sentinel load")
def il_segment(name):
    a = il_gen.find(f" {name} (")
    if a < 0:
        a = il_gen.find(f"int32 {name} (")
    b = il_gen.find(f"end of method LendGenerated::{name}", a) if a >= 0 else -1
    return il_gen[a:b] if a >= 0 and b > a else ""
for nm in ["sharedCaller", "mutableCaller", "writeGuardCaller", "readGuardCaller"]:
    seg = il_segment(nm)
    ro = [seg.find(x) for x in [f"LINK_REFUSAL caller={nm}", f"LINK_KERNEL_ENTER caller={nm}", f"LINK_GUARD_DENIED caller={nm}"]]
    ck(seg != "" and all(x >= 0 for x in ro) and ro == sorted(ro) and "outcome" in seg, f"IL {nm}: refusal<kernel-enter<guard-denied traces present and out outcome parameter present (idx={ro})")
nm_u = rd(LOGS / "nm-kernel-undefined.log")
undef = sorted(re.findall(r"U (\w+)$", nm_u, re.M))
ck(undef == ["lend_acquire_mutable", "lend_acquire_shared", "lend_check_read", "lend_check_write", "lend_release", "lend_trace_kernel_mutable", "lend_trace_kernel_read_wrong", "lend_trace_kernel_shared", "lend_trace_kernel_shared_write"], f"kernel.o undefined = 5 guard + 4 traces ({undef})")
nm_d = rd(LOGS / "nm-liblendbuf-symbols.log")
ck(all(s in nm_d for s in ["sharedRead", "mutableAdd", "sharedWriteAttempt", "readWrongBuf", "lend_trace_kernel_read_wrong", "lend_trace_kernel_shared_write", "lend_acquire_shared"]), "liblendbuf exports all 4 kernels/guard/traces")

# ---- probes / usage / env / compat logs ----
for probe in ["u-await", "u-unannotated", "u-managed-local", "u-arg-mismatch"]:
    txt = rd(LOGS / f"probe-{probe}.log")
    od = S54 / "build" / f"probe-{probe}"
    ck(log_exit(txt) == 1 and "unsupported[" in txt and (not od.exists() or not any(od.iterdir())), f"probe {probe} exit1 unsupported no outputs")
ck(log_exit(rd(S54 / "runs/run-usage.log")) == 2, "usage negative exit 2")
for nm, sub in [("env-opt-version.log", "14.0.0"), ("env-llc-version.log", "14.0.0"), ("env-dotnet-version.log", "10."), ("env-gcc-version.log", "11.4.0")]:
    txt = rd(LOGS / nm)
    ck(log_exit(txt) == 0 and sub in txt, f"{nm} exit0 contains {sub!r}")
ck("RESULT=PASS" in rd(LOGS / "compat-step54.log") and "RESULT=PASS" in rd(LOGS / "task-start-compat-step54.log"), "compat per-step + task-start RESULT=PASS")
ck(log_exit(rd(LOGS / "build-compiler.log")) == 0 and log_exit(rd(LOGS / "build-opt-verify.log")) == 0 and log_exit(rd(LOGS / "build-llc.log")) == 0, "compiler/opt-verify/llc exit 0")

# ---- run trajectories ----
A = "[10,20,30,40,50,60,70,80]"
B = "[-21,0,0,0,0,0,0,0]"
Am31 = "[-21,-11,-1,9,19,29,39,49]"
Ap5 = "[15,25,35,45,55,65,75,85]"
C11 = "[-11,0,0,0,0,0,0,0]"
M12src = "[-17,0,0,0,0,0,0,0]"
M12 = "[-12,5,5,5,5,5,5,5]"
Other = "[99,98,97,96,95,94,93,92]"
def norm_addr(s):
    s = re.sub(r"0x[0-9A-Fa-f]+", "0xADDR", s)
    s = re.sub(r"otherBuf=\d+", "otherBuf=ADDR", s)
    return s

def check_run(idx):
    text = rd(S54 / f"runs/run{idx}.log")
    body = text.split("---\n", 1)[1] if "---\n" in text else text
    ls = body.splitlines()
    def find(sub, start=0):
        return next((i for i in range(start, len(ls)) if sub in ls[i]), -1)
    def find_all(sub):
        return [i for i, ln in enumerate(ls) if sub in ln]
    ck(log_exit(text) == 0 and "RUN_OK" in ls and not any(ln.startswith("FAIL ") for ln in ls), f"run{idx}: exit0 RUN_OK no FAIL")
    host_checks = [ln for ln in ls if ln.startswith("CHECK ")]
    ck(len(host_checks) == 43 and all(ln.endswith(" PASS") for ln in host_checks), f"run{idx}: host CHECK 43/43 PASS ({len(host_checks)})")
    m_main = re.search(r"OWNER_ALLOC addr=0x([0-9A-Fa-f]+)", text)
    m_other = re.search(r"OTHER_ALLOC addr=0x([0-9A-Fa-f]+)", text)
    main_addr = m_main.group(1).upper().lstrip("0") if m_main else ""
    other_addr = m_other.group(1).upper().lstrip("0") if m_other else ""
    addrs = set()
    for ln in ls:
        for m in re.finditer(r"(?:addr|buf)=0x([0-9A-Fa-f]+)", ln):
            addrs.add(m.group(1).upper().lstrip("0") or "0")
    ck(main_addr and other_addr and main_addr != other_addr and addrs == {main_addr, other_addr}, f"run{idx}: exactly two buffer addresses (main {main_addr} / other {other_addr}, distinct)")
    ck(all(ln.split("addr=0x")[1].split()[0].upper().lstrip("0") == main_addr for ln in ls if ln.startswith("SNAPSHOT ")), f"run{idx}: all main SNAPSHOT lines at main address")
    ck(all(ln.split("addr=0x")[1].split()[0].upper().lstrip("0") == other_addr for ln in ls if ln.startswith("OTHER_SNAPSHOT ")), f"run{idx}: all OTHER_SNAPSHOT lines at other address")
    snaps, osnaps = {}, {}
    for ln in ls:
        m = re.match(r"SNAPSHOT (\S+) addr=0x[0-9A-Fa-f]+ values=(\[.*?\]) sum=(-?\d+)", ln)
        if m:
            snaps[m.group(1)] = (m.group(2), int(m.group(3)))
        m2 = re.match(r"OTHER_SNAPSHOT (\S+) addr=0x[0-9A-Fa-f]+ values=(\[.*?\]) sum=(-?\d+)", ln)
        if m2:
            osnaps[m2.group(1)] = (m2.group(2), int(m2.group(3)))
    ck(snaps.get("init") == (A, 360) and snaps.get("mutable_held_before_denied") == (A, 360), f"run{idx}: init+held snapshots == A")
    ck(snaps.get("after_denied_attempt") == (A, 360) and snaps.get("after_mutable_write0_after_denied") == (A, 360)
       and snaps.get("shared_caller_after") == (A, 360), f"run{idx}: buffer unchanged through shared denial, liveness write0 and shared 360 read (shared never writes)")
    ck(snaps.get("refill_m21_before") == (B, -21) and snaps.get("shared_m21_after") == (B, -21), f"run{idx}: shared -21 pattern intact before/after successful shared read")
    ck(snaps.get("shared_held_before_denied") == (B, -21) and snaps.get("after_mutable_denied") == (B, -21)
       and snaps.get("after_shared_read_after_denied") == (B, -21), f"run{idx}: buffer unchanged through mutable denial and shared liveness read")
    ck(snaps.get("mutable_m21_after") == (Am31, 112), f"run{idx}: mutable -21 success updated original buffer in place (A-31 at same address)")
    ck(snaps.get("mutable_caller_after") == (Ap5, 400), f"run{idx}: ordinary mutable success updated buffer in place (A+5)")
    ck(snaps.get("refill_m11_before") == (C11, -11) and snaps.get("shared_m11_after") == (C11, -11), f"run{idx}: successful -11 pattern intact through shared read (success -11 is data)")
    ck(snaps.get("refill_m12_before") == (M12src, -17) and snaps.get("mutable_m12_after") == (M12, 23), f"run{idx}: mutable -12 success updated buffer in place (element 0 -12 is data)")
    ck(snaps.get("refill_guard_before") == (A, 360) and snaps.get("after_read_guard_denied") == (A, 360)
       and snaps.get("after_write_guard_denied") == (A, 360) and snaps.get("shared_after_guard_denials") == (A, 360),
       f"run{idx}: main buffer unchanged through both guard refusals and post-denial shared 360")
    ck(osnaps.get("init") == (Other, 764) and osnaps.get("after_read_guard_denied") == (Other, 764) and osnaps.get("final_before_free") == (Other, 764),
       f"run{idx}: other buffer unchanged throughout (denied read not performed, no other access writes it)")
    seq_subs = ["MUTABLE_SCOPE_HELD", "LINK_ENTER caller=sharedCaller", "LEND_DENY_ACQUIRE mode=shared",
                "LINK_REFUSAL caller=sharedCaller", "RESULT shared_caller_denied outcome=1 payload=0",
                "RESULT mutable_write0_after_denied=10", "MUTABLE_SCOPE_CLOSED",
                "RESULT shared_caller_after_close outcome=0 payload=360",
                "RESULT shared_success_m21 outcome=0 payload=-21",
                "SHARED_SCOPE_HELD", "LINK_ENTER caller=mutableCaller", "LEND_DENY_ACQUIRE mode=mutable",
                "LINK_REFUSAL caller=mutableCaller", "RESULT mutable_caller_denied outcome=1 payload=0",
                "RESULT shared_read_after_denied=-21", "SHARED_SCOPE_CLOSED",
                "RESULT mutable_success_m21 outcome=0 payload=-21",
                "RESULT mutable_caller_after_close outcome=0 payload=15",
                "RESULT shared_success_m11 outcome=0 payload=-11",
                "RESULT mutable_success_m12 outcome=0 payload=-12",
                "LINK_ENTER caller=readGuardCaller", "LEND_DENY_READ", "LINK_GUARD_DENIED caller=readGuardCaller",
                "RESULT read_guard_denied outcome=2 payload=0",
                "LINK_ENTER caller=writeGuardCaller", "LEND_DENY_WRITE", "LINK_GUARD_DENIED caller=writeGuardCaller",
                "RESULT write_guard_denied outcome=3 payload=0",
                "RESULT shared_caller_after_guard_denials outcome=0 payload=360",
                "OWNER_FREED", "OTHER_FREED", "RUN_OK"]
    idxs = [find(s) for s in seq_subs]
    ck(all(i >= 0 for i in idxs) and idxs == sorted(idxs), f"run{idx}: core order preserved-step53 + (-11/-12 successes) + (read-denied) + (write-denied) + post-denial 360 < frees (idx={idxs})")
    refS = ls[find("LINK_REFUSAL caller=sharedCaller")]
    refM = ls[find("LINK_REFUSAL caller=mutableCaller")]
    ck("outcome=1" in refS and "payload=0" in refS and "kernelLaunched=false" in refS, f"run{idx}: shared refusal event carries outcome=1 dummy payload, kernelLaunched=false ({refS.strip()})")
    ck("outcome=1" in refM and "payload=0" in refM and "kernelLaunched=false" in refM, f"run{idx}: mutable refusal event carries outcome=1 dummy payload, kernelLaunched=false ({refM.strip()})")
    heldM, closedM = find("MUTABLE_SCOPE_HELD"), find("MUTABLE_SCOPE_CLOSED")
    betweenM = ls[heldM:closedM]
    ck(not any("KERNEL_ENTER sharedRead" in ln for ln in betweenM), f"run{idx}: no KERNEL_ENTER sharedRead while mutable held (acquire-denied before kernel entry)")
    ck(not any("LINK_KERNEL_ENTER" in ln and "caller=sharedCaller" in ln for ln in betweenM), f"run{idx}: no LINK_KERNEL_ENTER sharedCaller while mutable held")
    ck(not any(ln.startswith("LEND_OPEN mode=shared") for ln in betweenM), f"run{idx}: no shared token issued while mutable held (acquire refusal issues no new borrow)")
    heldS, closedS = find("SHARED_SCOPE_HELD"), find("SHARED_SCOPE_CLOSED")
    betweenS = ls[heldS:closedS]
    ck(not any("KERNEL_ENTER mutableAdd" in ln for ln in betweenS), f"run{idx}: no KERNEL_ENTER mutableAdd while shared held (acquire-denied before kernel entry)")
    ck(not any("LINK_KERNEL_ENTER" in ln and "caller=mutableCaller" in ln for ln in betweenS), f"run{idx}: no LINK_KERNEL_ENTER mutableCaller while shared held")
    ck(not any(ln.startswith("LEND_OPEN mode=mutable") for ln in betweenS), f"run{idx}: no mutable token issued while shared held")
    # read-guard interval: successful acquire (token 9 on main), kernel entry, guard rejects read of other buffer
    r0, r1 = find("LINK_ENTER caller=readGuardCaller"), find("LINK_RELEASE caller=readGuardCaller")
    rbetween = ls[r0:r1 + 1] if r0 >= 0 and r1 > r0 else []
    rseq = ["LEND_OPEN mode=shared", "LINK_KERNEL_ENTER caller=readGuardCaller", "KERNEL_ENTER readWrongBuf",
            "LEND_DENY_READ", "LINK_KERNEL_RETURN caller=readGuardCaller", "LINK_GUARD_DENIED caller=readGuardCaller"]
    ridx = []
    pos = r0
    for s in rseq:
        pos = find(s, pos)
        ridx.append(pos)
    ck(r0 >= 0 and r1 > r0 and all(i >= 0 for i in ridx) and ridx == sorted(ridx) and ridx[-1] < r1,
       f"run{idx}: read-guard call order acquire-open9<kernel-enter<kernel<guard-read-deny<kernel-return<guard-denied-outcome<release-once (idx={ridx} rel={r1})")
    rdeny = [ln for ln in rbetween if "LEND_DENY_READ" in ln]
    ck(len(rdeny) == 1 and f"buf=0x{other_addr.lower()}" in rdeny[0].lower() and "reason=buf-mismatch" in rdeny[0] and "token=9" in rdeny[0],
       f"run{idx}: read-guard denial is buf-mismatch on OTHER buffer with acquired token 9 ({rdeny[0].strip() if rdeny else 'MISSING'})")
    rkret = [ln for ln in rbetween if "LINK_KERNEL_RETURN caller=readGuardCaller" in ln]
    rgd = [ln for ln in rbetween if "LINK_GUARD_DENIED caller=readGuardCaller" in ln]
    ck(len(rkret) == 1 and "result=-11 kernelOutcome=2" in rkret[0] and len(rgd) == 1 and "kernelOutcome=2 outcome=2 payload=0" in rgd[0] and "token=9" in rgd[0],
       f"run{idx}: read-guard caller receives kernelOutcome=2/result=-11 -> outcome=2 dummy ({rkret[0].strip() if rkret else 'MISSING'} | {rgd[0].strip() if rgd else 'MISSING'})")
    ck(not any("LEND_DENY_WRITE" in ln for ln in rbetween) and not any("LEND_DENY_ACQUIRE" in ln for ln in rbetween),
       f"run{idx}: read-guard interval has no write/acquire denial (refusal is the read guard itself, after successful acquire)")
    # write-guard interval: successful acquire (token 10 shared), kernel entry, guard rejects write
    w0, w1 = find("LINK_ENTER caller=writeGuardCaller"), find("LINK_RELEASE caller=writeGuardCaller")
    wbetween = ls[w0:w1 + 1] if w0 >= 0 and w1 > w0 else []
    wseq = ["LEND_OPEN mode=shared", "LINK_KERNEL_ENTER caller=writeGuardCaller", "KERNEL_ENTER sharedWriteAttempt",
            "LEND_DENY_WRITE", "LINK_KERNEL_RETURN caller=writeGuardCaller", "LINK_GUARD_DENIED caller=writeGuardCaller"]
    widx = []
    pos = w0
    for s in wseq:
        pos = find(s, pos)
        widx.append(pos)
    ck(w0 >= 0 and w1 > w0 and all(i >= 0 for i in widx) and widx == sorted(widx) and widx[-1] < w1,
       f"run{idx}: write-guard call order acquire-open10<kernel-enter<kernel<guard-write-deny<kernel-return<guard-denied-outcome<release-once (idx={widx} rel={w1})")
    wdeny = [ln for ln in wbetween if "LEND_DENY_WRITE" in ln]
    ck(len(wdeny) == 1 and f"buf=0x{main_addr.lower()}" in wdeny[0].lower() and "reason=shared-token" in wdeny[0] and "token=10" in wdeny[0],
       f"run{idx}: write-guard denial is shared-token on MAIN buffer with acquired token 10 ({wdeny[0].strip() if wdeny else 'MISSING'})")
    wkret = [ln for ln in wbetween if "LINK_KERNEL_RETURN caller=writeGuardCaller" in ln]
    wgd = [ln for ln in wbetween if "LINK_GUARD_DENIED caller=writeGuardCaller" in ln]
    ck(len(wkret) == 1 and "result=-12 kernelOutcome=3" in wkret[0] and len(wgd) == 1 and "kernelOutcome=3 outcome=3 payload=0" in wgd[0] and "token=10" in wgd[0],
       f"run{idx}: write-guard caller receives kernelOutcome=3/result=-12 -> outcome=3 dummy ({wkret[0].strip() if wkret else 'MISSING'} | {wgd[0].strip() if wgd else 'MISSING'})")
    ck(not any("LEND_DENY_READ" in ln for ln in wbetween) and not any("LEND_DENY_ACQUIRE" in ln for ln in wbetween),
       f"run{idx}: write-guard interval has no read/acquire denial (write checked before value evaluation, refusal is the write guard itself)")
    # numeric-coincidence pairs: same kernel-internal numbers as success data vs guard refusal, distinguished by channel
    kret = [ln for ln in ls if "LINK_KERNEL_RETURN" in ln]
    ck(sum("result=-11 kernelOutcome=0" in ln for ln in kret) == 1 and sum("result=-11 kernelOutcome=2" in ln for ln in kret) == 1
       and sum("caller=sharedCaller" in ln and "result=-11 kernelOutcome=0" in ln for ln in kret) == 1
       and sum("caller=readGuardCaller" in ln and "result=-11 kernelOutcome=2" in ln for ln in kret) == 1,
       f"run{idx}: -11 pair distinguished by channel only (shared success kernelOutcome=0/outcome=0 vs read-denied kernelOutcome=2/outcome=2)")
    ck(sum("result=-12 kernelOutcome=0" in ln for ln in kret) == 1 and sum("result=-12 kernelOutcome=3" in ln for ln in kret) == 1
       and sum("caller=mutableCaller" in ln and "result=-12 kernelOutcome=0" in ln for ln in kret) == 1
       and sum("caller=writeGuardCaller" in ln and "result=-12 kernelOutcome=3" in ln for ln in kret) == 1,
       f"run{idx}: -12 pair distinguished by channel only (mutable success kernelOutcome=0/outcome=0 vs write-denied kernelOutcome=3/outcome=3)")
    ck(sum("KERNEL_ENTER sharedRead" in ln for ln in ls) == 5 and sum("LINK_KERNEL_ENTER" in ln and "caller=sharedCaller" in ln for ln in ls) == 4,
       f"run{idx}: sharedRead entered 5x (360/-21/-11/post successes + liveness probeRead; ordinary sharedCaller kernel exactly 4 successes)")
    ck(sum("KERNEL_ENTER mutableAdd" in ln for ln in ls) == 4 and sum("LINK_KERNEL_ENTER" in ln and "caller=mutableCaller" in ln for ln in ls) == 3,
       f"run{idx}: mutableAdd entered 4x (liveness write0 + -21/15/-12 successes; ordinary mutableCaller kernel exactly 3 successes)")
    ck(sum("KERNEL_ENTER readWrongBuf" in ln for ln in ls) == 1 and sum("KERNEL_ENTER sharedWriteAttempt" in ln for ln in ls) == 1,
       f"run{idx}: each guard-attempt kernel entered exactly once (after its successful acquire)")
    opens = re.findall(r"LEND_OPEN mode=(\w+) buf=0x[0-9A-Fa-f]+ token=(\d+)", body)
    closes = re.findall(r"LEND_CLOSE mode=(\w+) buf=0x[0-9A-Fa-f]+ token=(\d+)", body)
    expect_tok = [("mutable", "1"), ("shared", "2"), ("shared", "3"), ("shared", "4"), ("mutable", "5"), ("mutable", "6"),
                  ("shared", "7"), ("mutable", "8"), ("shared", "9"), ("shared", "10"), ("shared", "11")]
    ck(opens == expect_tok, f"run{idx}: opens mutable1/shared2/shared3/shared4/mutable5/mutable6/shared7/mutable8/shared9/shared10/shared11 ({opens})")
    ck(closes == expect_tok, f"run{idx}: closes exactly once each in same order ({closes})")
    first_close = find("LEND_CLOSE")
    ck(first_close == find("LEND_CLOSE mode=mutable") and first_close > find("RESULT mutable_write0_after_denied=10"),
       f"run{idx}: no close before lawful releases (refusals release no other party's borrow)")
    ck(not any("LEND_DENY_RELEASE" in ln for ln in ls) and not any("LINK_RELEASE" in ln and "token=0" in ln for ln in ls)
       and sum("LINK_RELEASE caller=sharedCaller" in ln for ln in ls) == 4 and sum("LINK_RELEASE caller=mutableCaller" in ln for ln in ls) == 3
       and sum("LINK_RELEASE caller=readGuardCaller" in ln for ln in ls) == 1 and sum("LINK_RELEASE caller=writeGuardCaller" in ln for ln in ls) == 1,
       f"run{idx}: no release of unissued token0; every successful ordinary caller (incl. both guard-denied calls) releases its acquired token exactly once in finally")
    ck(len(find_all("LEND_DENY_ACQUIRE")) == 2 and len(find_all("LEND_DENY_READ")) == 1 and len(find_all("LEND_DENY_WRITE")) == 1
       and not any("LEND_DENY_RELEASE" in ln for ln in ls),
       f"run{idx}: exactly four guard denies (2 acquire + 1 read buf-mismatch + 1 write shared-token), no release denial")
    ck(body.count("LINK_REFUSAL caller=sharedCaller") == 1 and body.count("LINK_REFUSAL caller=mutableCaller") == 1
       and body.count("LINK_GUARD_DENIED caller=readGuardCaller") == 1 and body.count("LINK_GUARD_DENIED caller=writeGuardCaller") == 1
       and body.count("LINK_ENTER caller=sharedCaller") == 5 and body.count("LINK_ENTER caller=mutableCaller") == 4
       and body.count("LINK_ENTER caller=readGuardCaller") == 1 and body.count("LINK_ENTER caller=writeGuardCaller") == 1,
       f"run{idx}: ordinary callers entered 5/4/1/1 times; acquire-refusal branch once each on shared/mutable, guard-denied branch once each on read/write guard callers")
    return norm_addr(text)

n1 = check_run(1)
n2 = check_run(2)
def traj(t):
    out = []
    for ln in t.splitlines():
        if ln.startswith(("argv=", "utc_", "env_overrides", "RUN pid=", "exit=")):
            continue
        out.append(norm_addr(ln))
    return out
ck(traj(n1) == traj(n2), "run1/run2 normalized trajectories identical (hex and decimal addresses normalized)")

# ---- git compat (live) ----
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
LOGS.mkdir(parents=True, exist_ok=True)
LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
sys.exit(1 if fails else 0)
