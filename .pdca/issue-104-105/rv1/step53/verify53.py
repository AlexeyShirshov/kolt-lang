#!/usr/bin/env python3
"""Step 53 independent verifier over SAVED artifacts (no product reruns).
Checks: preserved pins (PLAN/originals/Steps 46+49+50+51+52), sample+guard
identity, IR kernel traces + guard sites, generated ordinary callers'
separate outcome channel (out outcome 0/1, dummy payload 0 on refusal, no
payload sentinel/comparison anywhere in generated code/IR, branch on token
only), IL/signature evidence, executed metadata, nm symbols, probe/usage
exits, and both run trajectories (shared -21 delivered as success with a
valid shared borrow; mutable -21 delivered as success with a valid mutable
borrow and in-place update; both ordinary callers refused with outcome=1
before kernel entry under incompatible borrows; held borrows survive;
exactly-once release; unissued tokens never released). Writes
logs/verify-step53.log; exit 0 iff all PASS."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S53 = WT / ".pdca/issue-104-105/rv1/step53"
S46 = WT / ".pdca/issue-104-105/rv1/step46"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOGS = S53 / "logs"
LOG = LOGS / "verify-step53.log"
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
ck(sha(RV1 / "plan-step53-boundary.md") == "237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698", "frozen PLAN step53 hash")
for rel, want in [("check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
                  ("scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
                  ("scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54")]:
    ck(sha(RV1 / rel) == want, f"{rel} unchanged (immutable original)")
ck(sha(S46 / "observation-step46.md") == "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576", "step46 observation unchanged")
ck(sha(RV1 / "step49/observation-step49.md") == "8307b4672ef51a6374892494876f303a507cb81e9d9b79226f2b6504b93f40ed", "step49 observation unchanged")
ck(sha(RV1 / "step50/observation-step50.md") == "f7ef91c2d82820ee1b934e61f179c5031b1168b98ba956f93dc14795f56f61c5", "step50 observation unchanged")
ck(sha(RV1 / "step51/observation-step51.md") == "54f51ea5bf67bc0e13118fbde46c7ebb1db5a3b3569359d30b47e70bd4b768e4", "step51 observation unchanged (predecessor)")
ck(sha(RV1 / "step52/observation-step52.md") == "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044", "step52 observation unchanged (accepted basis)")
ck(sha(S46 / "samples/lendbuf.kolt") == "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef", "step46 sample pin")
ck(sha(S53 / "samples/lendoutcome.kolt") == "b75ebe16930037a4efc7abb2dc4cc5448896f38edd6fe5baeaf66df8ec1fee4c", "step53 sample pin (successor: mutableAdd returns element 0 after update)")
ck((S53 / "guard/lendguard.c").read_bytes() == (S46 / "guard/lendguard.c").read_bytes(), "step53 guard lendguard.c byte-identical to accepted step46 guard")
ck(sha(S46 / "compiler/kolt_lend.py") == "e1da337cc0b2814e187a1a6d59460a77de8c534109ebb1237c8900ff02171a77", "step46 compiler pin unchanged")
ck(sha(RV1 / "step51/compiler/kolt_reverse.py") == "897bb0c22d816bbb04cbbb22db6746dfd7c1215ecc8043cdb9959ff62cfdfea9", "step51 compiler pin unchanged (predecessor)")

# ---- IR + capability ----
ir = rd(S53 / "build/lendbuf.ll")
cap = json.loads(rd(S53 / "build/lendbuf-capability.json")) if (S53 / "build/lendbuf-capability.json").is_file() else {}
ck('target triple = "x86_64-pc-linux-gnu"' in ir, "IR target x86_64-pc-linux-gnu")
ck("-21" not in ir, "no -21 payload sentinel literal anywhere in generated IR")
def body_of(fn):
    m = re.search(rf"define i32 @{fn}\(.*?\n(.*?)\n\}}", ir, re.S)
    return m.group(1) if m else ""
sr = body_of("sharedRead")
ck("call void @lend_trace_kernel_shared(i64 %buf, i32 %token)" in sr, "sharedRead IR emits KERNEL_ENTER trace at entry")
ck(sr.find("@lend_trace_kernel_shared") < sr.find("@lend_check_read") and 0 < sr.find("@lend_check_read"), "shared kernel trace precedes guard read-check in sharedRead")
ma = body_of("mutableAdd")
ck("call void @lend_trace_kernel_mutable(i64 %buf, i32 %token, i32 %delta)" in ma, "mutableAdd IR emits KERNEL_ENTER trace at entry")
ck(ir.count("call void @lend_trace_kernel_shared(") == 1 and ir.count("call void @lend_trace_kernel_mutable(") == 1
   and cap.get("kernel_trace_call_sites") == {"lend_trace_kernel_mutable": 1, "lend_trace_kernel_shared": 1},
   "exactly one kernel-trace call site per kernel (IR+capability)")
expect_sites = {"lend_acquire_shared": 1, "lend_acquire_mutable": 1, "lend_release": 1, "lend_check_read": 3, "lend_check_write": 1}
got_sites = {s: ir.count("call i32 @" + s + "(") for s in expect_sites}
ck(got_sites == expect_sites and cap.get("guard_call_sites") == expect_sites, f"guard call sites IR={got_sites} capability={cap.get('guard_call_sites')} (read=3: sharedRead loop + mutable loop + mutable return element0)")
ck(cap.get("deny_return_codes") == {"read": -11, "write": -12}, "capability kernel deny codes read=-11 write=-12 only (no managed payload sentinel)")
ck(cap.get("lend_outcome_codes") == {"success": 0, "acquire_denied": 1}, "capability lend outcome codes success=0 acquire-denied=1 on separate channel")
mgmt = {m["name"]: m for m in cap.get("managed", [])}
ck(mgmt.get("sharedCaller", {}).get("lend") == "shared" and mgmt.get("sharedCaller", {}).get("target") == "sharedRead", "capability sharedCaller @lend(shared)->sharedRead")
ck(mgmt.get("mutableCaller", {}).get("lend") == "mutable" and mgmt.get("mutableCaller", {}).get("target") == "mutableAdd", "capability mutableCaller @lend(mutable)->mutableAdd")

# ---- generated source provenance / outcome branch ordering ----
gen = rd(S53 / "build/generated/LendGenerated.cs")
def method_of(name):
    a = gen.find(f"public static int {name}(")
    if a < 0:
        return ""
    b = gen.find("public static int ", a + 1)
    if b < 0:
        b = gen.find("\n    }\n}", a)
    return gen[a:b if b > 0 else len(gen)]
shr, mut = method_of("sharedCaller"), method_of("mutableCaller")
ck(gen.count("[DllImport(") == 5 and gen.count("typeof(CallConvCdecl)") == 5, "generated: 5 ordinary DllImport/Cdecl externs")
ck("SuppressGCTransition" not in gen and "SuppressGCTransition" not in rd(S53 / "host/Program.cs"), "no SuppressGCTransition in generated/host")
ck("-21" not in gen, "no -21 payload sentinel literal anywhere in generated C#")
ck("result ==" not in gen and "result !=" not in gen, "no payload comparison in generated callers (decision never depends on numeric Int)")
ck("public static int sharedCaller(long buf, int len, out int outcome)" in gen and "public static int mutableCaller(long buf, int len, int delta, out int outcome)" in gen,
   "ordinary callers carry separate out outcome channel (0 success / 1 acquire-denied)")
for nm, meth, acq, kern in [("sharedCaller", shr, "Native_acquireShared(", "Native_sharedRead("),
                            ("mutableCaller", mut, "Native_acquireMutable(", "Native_mutableAdd(")]:
    order = [meth.find(x) for x in [f"LINK_ENTER caller={nm}", acq, "outcome = 1;", f"LINK_REFUSAL caller={nm}",
                                    "return 0;", f"LINK_KERNEL_ENTER caller={nm}", kern,
                                    "outcome = 0;", "return result;", "Native_releaseLend(token)"]]
    ck(meth != "" and all(o >= 0 for o in order) and order == sorted(order), f"{nm} source order ENTER<acquire<outcome1<REFUSAL<dummy-return<KERNEL_ENTER<kernel<outcome0<return-result<release (idx={order})")
    ck(meth.count("Native_releaseLend(token)") == 1 and meth.find("return 0;") < meth.find("finally"), f"{nm} releases only in finally (refusal returns before try)")
    ck(f"LINK_KERNEL_ENTER" not in meth.split("return 0;")[0], f"no kernel-enter before refusal return in {nm}")
    ck(meth.count("outcome = 1;") == 1 and meth.count("outcome = 0;") == 1, f"{nm} assigns outcome exactly once per path (1 denied / 0 success)")
host_src_full = rd(S53 / "host/Program.cs")
host_src = "\n".join(re.sub(r"//.*$", "", ln) for ln in host_src_full.splitlines())
ck(host_src.count("LendGenerated.sharedCaller(") == 3, "host calls ordinary sharedCaller exactly 3x (denied + ordinary 360 + success -21)")
ck(host_src.count("LendGenerated.mutableCaller(") == 3, "host calls ordinary mutableCaller exactly 3x (denied + success -21 + ordinary 15)")
ck(host_src.count("LendGenerated.probeAcquireMutable(Addr, Len)") == 1 and host_src.count("LendGenerated.probeAcquireShared(Addr, Len)") == 1
   and host_src.count("probeRelease(tokM)") == 1 and host_src.count("probeRelease(tokS)") == 1,
   "host holds each conflicting borrow via probe exactly once and releases each exactly once (conflict itself is inside ordinary callers)")

# ---- metadata / IL / nm ----
insp_gen, insp_host = rd(LOGS / "inspector-generated.log"), rd(LOGS / "inspector-host.log")
natives = re.findall(r"method=Native_(\w+) rva=0 .*pinvokeImplBit2000=True", insp_gen)
ck(sorted(natives) == ["acquireMutable", "acquireShared", "mutableAdd", "releaseLend", "sharedRead"], f"inspector generated: 5 Native_* PInvokeImpl rva=0 ({sorted(natives)})")
ck("suppress-typeref-count=0" in insp_gen and "UnmanagedCallConvAttribute" in insp_gen and "DllImportAttribute" in insp_gen, "inspector generated: suppress=0, UnmanagedCallConv+DllImport metadata present")
ck("suppress-typeref-count=0" in insp_host and "method=Main" in insp_host and "Native_" not in insp_host, "inspector host: suppress=0, host has Main and no Native_* P/Invoke of its own")
il_gen = rd(LOGS / "il-inspect-generated.log")
ck(all(s in il_gen for s in ["Native_acquireShared", "Native_sharedRead", "Native_releaseLend", "LINK_REFUSAL", "LINK_KERNEL_ENTER"]), "IL generated mentions acquireShared/sharedRead/release + refusal/kernel traces")
ck(il_gen.count("Native_releaseLend") >= 2, "IL generated release present in both lend callers")
ck("-21" not in il_gen.split("LendGenerated::sharedCaller")[1].split("end of method")[0] if "LendGenerated::sharedCaller" in il_gen else False, "IL sharedCaller segment has no -21 sentinel load")
def il_segment(name):
    a = il_gen.find(f" {name} (")
    if a < 0:
        a = il_gen.find(f"int32 {name} (")
    b = il_gen.find(f"end of method LendGenerated::{name}", a) if a >= 0 else -1
    return il_gen[a:b] if a >= 0 and b > a else ""
for nm in ["sharedCaller", "mutableCaller"]:
    seg = il_segment(nm)
    ro = [seg.find(x) for x in [f"LINK_REFUSAL caller={nm}", f"LINK_KERNEL_ENTER caller={nm}"]]
    ck(seg != "" and all(x >= 0 for x in ro) and ro == sorted(ro) and "outcome" in seg, f"IL {nm}: refusal trace precedes kernel-enter trace and out outcome parameter present (idx={ro})")
nm_u = rd(LOGS / "nm-kernel-undefined.log")
undef = sorted(re.findall(r"U (\w+)$", nm_u, re.M))
ck(undef == ["lend_acquire_mutable", "lend_acquire_shared", "lend_check_read", "lend_check_write", "lend_release", "lend_trace_kernel_mutable", "lend_trace_kernel_shared"], f"kernel.o undefined = 5 guard + 2 traces ({undef})")
nm_d = rd(LOGS / "nm-liblendbuf-symbols.log")
ck(all(s in nm_d for s in ["sharedRead", "mutableAdd", "lend_trace_kernel_shared", "lend_trace_kernel_mutable", "lend_acquire_shared"]), "liblendbuf exports sharedRead/mutableAdd/guard/traces")

# ---- probes / usage / env / compat logs ----
for probe in ["u-await", "u-unannotated", "u-managed-local", "u-arg-mismatch"]:
    txt = rd(LOGS / f"probe-{probe}.log")
    od = S53 / "build" / f"probe-{probe}"
    ck(log_exit(txt) == 1 and "unsupported[" in txt and (not od.exists() or not any(od.iterdir())), f"probe {probe} exit1 unsupported no outputs")
ck(log_exit(rd(S53 / "runs/run-usage.log")) == 2, "usage negative exit 2")
for nm, sub in [("env-opt-version.log", "14.0.0"), ("env-llc-version.log", "14.0.0"), ("env-dotnet-version.log", "10."), ("env-gcc-version.log", "11.4.0")]:
    txt = rd(LOGS / nm)
    ck(log_exit(txt) == 0 and sub in txt, f"{nm} exit0 contains {sub!r}")
ck("RESULT=PASS" in rd(LOGS / "compat-step53.log") and "RESULT=PASS" in rd(LOGS / "task-start-compat-step53.log"), "compat per-step + task-start RESULT=PASS")
ck(log_exit(rd(LOGS / "build-compiler.log")) == 0 and log_exit(rd(LOGS / "build-opt-verify.log")) == 0 and log_exit(rd(LOGS / "build-llc.log")) == 0, "compiler/opt-verify/llc exit 0")

# ---- run trajectories ----
A = "[10,20,30,40,50,60,70,80]"
B = "[-21,0,0,0,0,0,0,0]"
Am31 = "[-21,-11,-1,9,19,29,39,49]"
Ap5 = "[15,25,35,45,55,65,75,85]"
def norm_addr(s):
    return re.sub(r"0x[0-9A-Fa-f]+", "0xADDR", s)

def check_run(idx):
    text = rd(S53 / f"runs/run{idx}.log")
    body = text.split("---\n", 1)[1] if "---\n" in text else text
    ls = body.splitlines()
    def find(sub, start=0):
        return next((i for i in range(start, len(ls)) if sub in ls[i]), -1)
    def find_all(sub):
        return [i for i, ln in enumerate(ls) if sub in ln]
    ck(log_exit(text) == 0 and "RUN_OK" in ls and not any(ln.startswith("FAIL ") for ln in ls), f"run{idx}: exit0 RUN_OK no FAIL")
    host_checks = [ln for ln in ls if ln.startswith("CHECK ")]
    ck(len(host_checks) == 27 and all(ln.endswith(" PASS") for ln in host_checks), f"run{idx}: host CHECK 27/27 PASS ({len(host_checks)})")
    addrs = set()
    for ln in ls:
        for m in re.finditer(r"(?:addr|buf)=0x([0-9A-Fa-f]+)", ln):
            addrs.add(m.group(1).upper().lstrip("0") or "0")
    ck(len(addrs) == 1, f"run{idx}: single buffer address across host+guard events ({sorted(addrs)})")
    snaps = {}
    for ln in ls:
        m = re.match(r"SNAPSHOT (\S+) addr=0x[0-9A-Fa-f]+ values=(\[.*?\]) sum=(-?\d+)", ln)
        if m:
            snaps[m.group(1)] = (m.group(2), int(m.group(3)))
    ck(snaps.get("init") == (A, 360) and snaps.get("mutable_held_before_denied") == (A, 360), f"run{idx}: init+held snapshots == A")
    ck(snaps.get("after_denied_attempt") == (A, 360) and snaps.get("after_mutable_write0_after_denied") == (A, 360)
       and snaps.get("shared_caller_after") == (A, 360), f"run{idx}: buffer unchanged through shared denial, liveness write0 and shared 360 read (shared never writes)")
    ck(snaps.get("refill_m21_before") == (B, -21) and snaps.get("shared_m21_after") == (B, -21), f"run{idx}: shared -21 pattern intact before/after successful shared read")
    ck(snaps.get("shared_held_before_denied") == (B, -21) and snaps.get("after_mutable_denied") == (B, -21)
       and snaps.get("after_shared_read_after_denied") == (B, -21), f"run{idx}: buffer unchanged through mutable denial and shared liveness read")
    ck(snaps.get("mutable_m21_after") == (Am31, 112), f"run{idx}: mutable -21 success updated original buffer in place (A-31 at same address)")
    ck(snaps.get("mutable_caller_after") == (Ap5, 400), f"run{idx}: ordinary mutable success updated buffer in place (A+5)")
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
                "OWNER_FREED", "RUN_OK"]
    idxs = [find(s) for s in seq_subs]
    ck(all(i >= 0 for i in idxs) and idxs == sorted(idxs), f"run{idx}: core order held<deny<refusal-outcome1<alive<close<360<-21success<held2<deny2<refusal2<alive2<close2<-21mut<15<free (idx={idxs})")
    refS = ls[find("LINK_REFUSAL caller=sharedCaller")]
    refM = ls[find("LINK_REFUSAL caller=mutableCaller")]
    ck("outcome=1" in refS and "payload=0" in refS and "kernelLaunched=false" in refS, f"run{idx}: shared refusal event carries outcome=1 dummy payload, kernelLaunched=false ({refS.strip()})")
    ck("outcome=1" in refM and "payload=0" in refM and "kernelLaunched=false" in refM, f"run{idx}: mutable refusal event carries outcome=1 dummy payload, kernelLaunched=false ({refM.strip()})")
    heldM, closedM = find("MUTABLE_SCOPE_HELD"), find("MUTABLE_SCOPE_CLOSED")
    betweenM = ls[heldM:closedM]
    ck(not any("KERNEL_ENTER sharedRead" in ln for ln in betweenM), f"run{idx}: no KERNEL_ENTER sharedRead while mutable held (denied before kernel entry)")
    ck(not any("LINK_KERNEL_ENTER" in ln and "caller=sharedCaller" in ln for ln in betweenM), f"run{idx}: no LINK_KERNEL_ENTER sharedCaller while mutable held")
    ck(not any(ln.startswith("LEND_OPEN mode=shared") for ln in betweenM), f"run{idx}: no shared token issued while mutable held (refusal issues no new borrow)")
    heldS, closedS = find("SHARED_SCOPE_HELD"), find("SHARED_SCOPE_CLOSED")
    betweenS = ls[heldS:closedS]
    ck(not any("KERNEL_ENTER mutableAdd" in ln for ln in betweenS), f"run{idx}: no KERNEL_ENTER mutableAdd while shared held (denied before kernel entry)")
    ck(not any("LINK_KERNEL_ENTER" in ln and "caller=mutableCaller" in ln for ln in betweenS), f"run{idx}: no LINK_KERNEL_ENTER mutableCaller while shared held")
    ck(not any(ln.startswith("LEND_OPEN mode=mutable") for ln in betweenS), f"run{idx}: no mutable token issued while shared held")
    ck(sum("KERNEL_ENTER sharedRead" in ln for ln in ls) == 3 and sum("LINK_KERNEL_ENTER" in ln and "caller=sharedCaller" in ln for ln in ls) == 2
       and sum("LINK_KERNEL_RETURN" in ln and "caller=sharedCaller" in ln and "result=360 outcome=0" in ln for ln in ls) == 1
       and sum("LINK_KERNEL_RETURN" in ln and "caller=sharedCaller" in ln and "result=-21 outcome=0" in ln for ln in ls) == 1,
       f"run{idx}: sharedRead entered 3x total (360 + -21 successes + liveness probeRead); ordinary sharedCaller kernel entered exactly for the two successes")
    ck(sum("KERNEL_ENTER mutableAdd" in ln for ln in ls) == 3 and sum("LINK_KERNEL_ENTER" in ln and "caller=mutableCaller" in ln for ln in ls) == 2
       and sum("LINK_KERNEL_RETURN" in ln and "caller=mutableCaller" in ln and "result=-21 outcome=0" in ln for ln in ls) == 1
       and sum("LINK_KERNEL_RETURN" in ln and "caller=mutableCaller" in ln and "result=15 outcome=0" in ln for ln in ls) == 1,
       f"run{idx}: mutableAdd entered 3x total (liveness write0 + -21 + ordinary 15); ordinary mutableCaller kernel entered exactly for the two successes")
    opens = re.findall(r"LEND_OPEN mode=(\w+) buf=0x[0-9A-Fa-f]+ token=(\d+)", body)
    closes = re.findall(r"LEND_CLOSE mode=(\w+) buf=0x[0-9A-Fa-f]+ token=(\d+)", body)
    expect_tok = [("mutable", "1"), ("shared", "2"), ("shared", "3"), ("shared", "4"), ("mutable", "5"), ("mutable", "6")]
    ck(opens == expect_tok, f"run{idx}: opens mutable1/shared2/shared3/shared4/mutable5/mutable6 ({opens})")
    ck(closes == expect_tok, f"run{idx}: closes exactly once each in same order ({closes})")
    first_close = find("LEND_CLOSE")
    ck(first_close == find("LEND_CLOSE mode=mutable") and first_close > find("RESULT mutable_write0_after_denied=10"),
       f"run{idx}: no close before lawful releases (refusals release no other party's borrow)")
    ck(not any("LEND_DENY_RELEASE" in ln for ln in ls) and not any("LINK_RELEASE" in ln and "token=0" in ln for ln in ls)
       and sum("LINK_RELEASE caller=sharedCaller" in ln for ln in ls) == 2 and sum("LINK_RELEASE caller=mutableCaller" in ln for ln in ls) == 2,
       f"run{idx}: no release of unissued token0; each successful ordinary caller releases its acquired token exactly once")
    ck(len(find_all("LEND_DENY_ACQUIRE")) == 2 and not any("LEND_DENY_READ" in ln or "LEND_DENY_WRITE" in ln for ln in ls),
       f"run{idx}: exactly two guard denies (the two acquires) and no read/write/release denies")
    ck(body.count("LINK_REFUSAL caller=sharedCaller") == 1 and body.count("LINK_REFUSAL caller=mutableCaller") == 1
       and body.count("LINK_ENTER caller=sharedCaller") == 3 and body.count("LINK_ENTER caller=mutableCaller") == 3,
       f"run{idx}: each ordinary caller entered 3x, refusal branch executed once each")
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
ck(traj(n1) == traj(n2), "run1/run2 normalized trajectories identical")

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
LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
sys.exit(1 if fails else 0)
