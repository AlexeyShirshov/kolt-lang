#!/usr/bin/env python3
"""Step 51 independent verifier over SAVED artifacts (no product reruns).
Checks: preserved pins (PLAN/originals/Steps 46+49+50), sample+guard byte
identity to accepted Step 46, IR kernel traces (sharedRead+mutableAdd) +
guard sites, generated ordinary sharedCaller's refusal branch ordering and
IL order, executed metadata, nm symbols, probe/usage exits, and both run
trajectories (mutable held -> ordinary sharedCaller refused -21 with no
sharedRead launch / no buffer change / mutable borrow still mutable-active
via zero-delta probe write -> mutable closed -> same sharedCaller reads 360,
exactly-once release, unissued token never released). Writes
logs/verify-step51.log; exit 0 iff all PASS."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S51 = WT / ".pdca/issue-104-105/rv1/step51"
S46 = WT / ".pdca/issue-104-105/rv1/step46"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOGS = S51 / "logs"
LOG = LOGS / "verify-step51.log"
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
ck(sha(RV1 / "plan-step51-boundary.md") == "4624be470faecf72d90aa84cbec9a47617ccc373ed3a727fff7167535b20a19f", "frozen PLAN step51 hash")
for rel, want in [("check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
                  ("scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
                  ("scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54")]:
    ck(sha(RV1 / rel) == want, f"{rel} unchanged (immutable original)")
ck(sha(S46 / "observation-step46.md") == "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576", "step46 observation unchanged")
ck(sha(RV1 / "step49/observation-step49.md") == "8307b4672ef51a6374892494876f303a507cb81e9d9b79226f2b6504b93f40ed", "step49 observation unchanged")
ck(sha(RV1 / "step50/observation-step50.md") == "f7ef91c2d82820ee1b934e61f179c5031b1168b98ba956f93dc14795f56f61c5", "step50 observation unchanged")
ck(sha(S46 / "samples/lendbuf.kolt") == "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef", "step46 sample pin")
ck((S51 / "samples/lendbuf.kolt").read_bytes() == (S46 / "samples/lendbuf.kolt").read_bytes(), "step51 sample byte-identical to accepted step46 sample")
ck((S51 / "guard/lendguard.c").read_bytes() == (S46 / "guard/lendguard.c").read_bytes(), "step51 guard lendguard.c byte-identical to accepted step46 guard")
ck(sha(S46 / "compiler/kolt_lend.py") == "e1da337cc0b2814e187a1a6d59460a77de8c534109ebb1237c8900ff02171a77", "step46 compiler pin unchanged")
ck(sha(RV1 / "step50/compiler/kolt_denied.py") == "77e5f1c501433e578f773ddb14cda28b0f8c173bb06e01b211c746e0f42f96bc", "step50 compiler pin unchanged (predecessor)")

# ---- IR + capability ----
ir = rd(S51 / "build/lendbuf.ll")
cap = json.loads(rd(S51 / "build/lendbuf-capability.json")) if (S51 / "build/lendbuf-capability.json").is_file() else {}
ck('target triple = "x86_64-pc-linux-gnu"' in ir, "IR target x86_64-pc-linux-gnu")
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
expect_sites = {"lend_acquire_shared": 1, "lend_acquire_mutable": 1, "lend_release": 1, "lend_check_read": 2, "lend_check_write": 1}
got_sites = {s: ir.count("call i32 @" + s + "(") for s in expect_sites}
ck(got_sites == expect_sites and cap.get("guard_call_sites") == expect_sites, f"guard call sites IR={got_sites} capability={cap.get('guard_call_sites')}")
ck(cap.get("deny_return_codes") == {"read": -11, "write": -12, "acquire_denied_managed": -21}, "capability deny codes read=-11 write=-12 acquire=-21")
mgmt = {m["name"]: m for m in cap.get("managed", [])}
ck(mgmt.get("sharedCaller", {}).get("lend") == "shared" and mgmt.get("sharedCaller", {}).get("target") == "sharedRead", "capability sharedCaller @lend(shared)->sharedRead")
ck(mgmt.get("mutableCaller", {}).get("lend") == "mutable" and mgmt.get("mutableCaller", {}).get("target") == "mutableAdd", "capability mutableCaller @lend(mutable)->mutableAdd")

# ---- generated source provenance / refusal branch ordering ----
gen = rd(S51 / "build/generated/LendGenerated.cs")
def method_of(name):
    a = gen.find(f"public static int {name}(")
    if a < 0:
        return ""
    b = gen.find("public static int ", a + 1)
    if b < 0:
        b = gen.find("\n    }\n}", a)
    return gen[a:b if b > 0 else len(gen)]
shr = method_of("sharedCaller")
ck(gen.count("[DllImport(") == 5 and gen.count("typeof(CallConvCdecl)") == 5, "generated: 5 ordinary DllImport/Cdecl externs")
ck("SuppressGCTransition" not in gen and "SuppressGCTransition" not in rd(S51 / "host/Program.cs"), "no SuppressGCTransition in generated/host")
order = [shr.find(x) for x in ["LINK_ENTER caller=sharedCaller", "Native_acquireShared(", "LINK_REFUSAL caller=sharedCaller",
                               "return -21;", "LINK_KERNEL_ENTER caller=sharedCaller", "Native_sharedRead(", "Native_releaseLend(token)"]]
ck(all(o >= 0 for o in order) and order == sorted(order), f"sharedCaller source order ENTER<acquire<REFUSAL<return-21<KERNEL_ENTER<kernel<release (idx={order})")
ck(shr.count("Native_releaseLend(token)") == 1 and shr.find("return -21;") < shr.find("finally"), "sharedCaller releases only in finally (refusal branch returns before try)")
ck("LINK_KERNEL_ENTER" not in shr.split("return -21;")[0], "no kernel-enter before refusal return in sharedCaller")
host_src_full = rd(S51 / "host/Program.cs")
host_src = "\n".join(re.sub(r"//.*$", "", ln) for ln in host_src_full.splitlines())
ck("LendGenerated.probeAcquireShared(" not in host_src, "host never calls probeAcquireShared (refusal is via ordinary caller, not a direct guard probe; comments excluded)")
ck("LendGenerated.mutableCaller(" not in host_src, "host never calls mutableCaller (scenario is the reverse ordinary sharedCaller)")
ck(host_src.count("LendGenerated.sharedCaller(Addr, Len)") == 2, "host calls ordinary sharedCaller exactly twice (denied + after close)")
ck(host_src.count("LendGenerated.probeAcquireMutable(Addr, Len)") == 1 and host_src.count("probeRelease(tokM)") == 1
   and host_src.count("LendGenerated.probeWrite(Addr, Len, tokM, 0)") == 1,
   "host acquires/releases mutable token exactly once and liveness-probes it once with zero-delta write")

# ---- metadata / IL / nm ----
insp_gen, insp_host = rd(LOGS / "inspector-generated.log"), rd(LOGS / "inspector-host.log")
natives = re.findall(r"method=Native_(\w+) rva=0 .*pinvokeImplBit2000=True", insp_gen)
ck(sorted(natives) == ["acquireMutable", "acquireShared", "mutableAdd", "releaseLend", "sharedRead"], f"inspector generated: 5 Native_* PInvokeImpl rva=0 ({sorted(natives)})")
ck("suppress-typeref-count=0" in insp_gen and "UnmanagedCallConvAttribute" in insp_gen and "DllImportAttribute" in insp_gen, "inspector generated: suppress=0, UnmanagedCallConv+DllImport metadata present")
ck("suppress-typeref-count=0" in insp_host and "method=Main" in insp_host and "Native_" not in insp_host, "inspector host: suppress=0, host has Main and no Native_* P/Invoke of its own")
il_gen = rd(LOGS / "il-inspect-generated.log")
ck(all(s in il_gen for s in ["Native_acquireShared", "Native_sharedRead", "Native_releaseLend", "LINK_REFUSAL", "LINK_KERNEL_ENTER"]), "IL generated mentions acquireShared/sharedRead/release + refusal/kernel traces")
ck(il_gen.count("Native_releaseLend") >= 2, "IL generated release present in both lend callers")
seg_a = il_gen.find("int32 sharedCaller (")
seg_b = il_gen.find("// end of method LendGenerated::sharedCaller", seg_a)
seg = il_gen[seg_a:seg_b] if seg_a >= 0 and seg_b > seg_a else ""
il_order = [seg.find(x) for x in ["LINK_REFUSAL caller=sharedCaller", "ldc.i4.s -21", "LINK_KERNEL_ENTER caller=sharedCaller"]]
ck(seg != "" and all(x >= 0 for x in il_order) and il_order == sorted(il_order), f"IL sharedCaller: refusal trace < ldc.i4.s -21 < kernel-enter trace (idx={il_order})")
nm_u = rd(LOGS / "nm-kernel-undefined.log")
undef = sorted(re.findall(r"U (\w+)$", nm_u, re.M))
ck(undef == ["lend_acquire_mutable", "lend_acquire_shared", "lend_check_read", "lend_check_write", "lend_release", "lend_trace_kernel_mutable", "lend_trace_kernel_shared"], f"kernel.o undefined = 5 guard + 2 traces ({undef})")
nm_d = rd(LOGS / "nm-liblendbuf-symbols.log")
ck(all(s in nm_d for s in ["sharedRead", "mutableAdd", "lend_trace_kernel_shared", "lend_trace_kernel_mutable", "lend_acquire_shared"]), "liblendbuf exports sharedRead/mutableAdd/guard/traces")

# ---- probes / usage / env / compat logs ----
for probe in ["u-await", "u-unannotated", "u-managed-local", "u-arg-mismatch"]:
    txt = rd(LOGS / f"probe-{probe}.log")
    od = S51 / "build" / f"probe-{probe}"
    ck(log_exit(txt) == 1 and "unsupported[" in txt and (not od.exists() or not any(od.iterdir())), f"probe {probe} exit1 unsupported no outputs")
ck(log_exit(rd(S51 / "runs/run-usage.log")) == 2, "usage negative exit 2")
for nm, sub in [("env-opt-version.log", "14.0.0"), ("env-llc-version.log", "14.0.0"), ("env-dotnet-version.log", "10."), ("env-gcc-version.log", "11.4.0")]:
    txt = rd(LOGS / nm)
    ck(log_exit(txt) == 0 and sub in txt, f"{nm} exit0 contains {sub!r}")
ck("RESULT=PASS" in rd(LOGS / "compat-step51.log") and "RESULT=PASS" in rd(LOGS / "task-start-compat-step51.log"), "compat per-step + task-start RESULT=PASS")
ck(log_exit(rd(LOGS / "build-compiler.log")) == 0 and log_exit(rd(LOGS / "build-opt-verify.log")) == 0 and log_exit(rd(LOGS / "build-llc.log")) == 0, "compiler/opt-verify/llc exit 0")

# ---- run trajectories ----
INIT = "[10,20,30,40,50,60,70,80]"
def norm_addr(s):
    return re.sub(r"0x[0-9A-Fa-f]+", "0xADDR", s)

def check_run(idx):
    text = rd(S51 / f"runs/run{idx}.log")
    body = text.split("---\n", 1)[1] if "---\n" in text else text
    ls = body.splitlines()
    def find(sub, start=0):
        return next((i for i in range(start, len(ls)) if sub in ls[i]), -1)
    def find_all(sub):
        return [i for i, ln in enumerate(ls) if sub in ln]
    ck(log_exit(text) == 0 and "RUN_OK" in ls and not any(ln.startswith("FAIL ") for ln in ls), f"run{idx}: exit0 RUN_OK no FAIL")
    host_checks = [ln for ln in ls if ln.startswith("CHECK ")]
    ck(len(host_checks) == 11 and all(ln.endswith(" PASS") for ln in host_checks), f"run{idx}: host CHECK 11/11 PASS ({len(host_checks)})")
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
    ck(snaps.get("init") == (INIT, 360) and snaps.get("mutable_held_before_denied") == (INIT, 360), f"run{idx}: init+held snapshots == init")
    ck(snaps.get("after_denied_attempt") == (INIT, 360), f"run{idx}: buffer unchanged after denied attempt")
    ck(snaps.get("after_mutable_write0_after_denied") == (INIT, 360), f"run{idx}: buffer unchanged after zero-delta mutable probe")
    ck(snaps.get("shared_caller_after") == (INIT, 360), f"run{idx}: buffer still init after successful shared read")
    seq_subs = ["MUTABLE_SCOPE_HELD", "LINK_ENTER caller=sharedCaller", "LEND_DENY_ACQUIRE mode=shared",
                "LINK_ACQUIRE caller=sharedCaller", "LINK_REFUSAL caller=sharedCaller",
                "RESULT shared_caller_denied=-21", "RESULT mutable_write0_after_denied=8",
                "LEND_CLOSE mode=mutable", "MUTABLE_SCOPE_CLOSED", "RESULT shared_caller_after_close=360",
                "SNAPSHOT shared_caller_after", "OWNER_FREED", "RUN_OK"]
    idxs = [find(s) for s in seq_subs]
    ck(all(i >= 0 for i in idxs) and idxs == sorted(idxs), f"run{idx}: core order held<enter<deny<acquire<refusal<-21<mutableAlive<close<shared360<free (idx={idxs})")
    acq0 = find("LINK_ACQUIRE caller=sharedCaller", find("LINK_ENTER caller=sharedCaller"))
    ck(acq0 > 0 and "token=0" in ls[acq0], f"run{idx}: denied LINK_ACQUIRE token=0")
    deny = ls[find("LEND_DENY_ACQUIRE mode=shared")]
    ck("reason=mutable-active" in deny and "len=8" in deny, f"run{idx}: guard deny shared mutable-active len=8 ({deny.strip()})")
    held, closed = find("MUTABLE_SCOPE_HELD"), find("MUTABLE_SCOPE_CLOSED")
    between = ls[held:closed]
    ck(not any("KERNEL_ENTER sharedRead" in ln for ln in between), f"run{idx}: no KERNEL_ENTER sharedRead while mutable held")
    ck(not any("LINK_KERNEL_ENTER" in ln and "caller=sharedCaller" in ln for ln in between), f"run{idx}: no LINK_KERNEL_ENTER sharedCaller while mutable held")
    ck(not any(ln.startswith("LEND_OPEN mode=shared") for ln in between), f"run{idx}: no shared token opened while mutable held")
    ck(sum("KERNEL_ENTER sharedRead" in ln for ln in ls) == 1 and sum("LINK_KERNEL_ENTER" in ln and "caller=sharedCaller" in ln for ln in ls) == 1
       and sum("LINK_KERNEL_RETURN" in ln and "caller=sharedCaller" in ln and "result=360" in ln for ln in ls) == 1,
       f"run{idx}: exactly one sharedRead launch total (after mutable close)")
    kidx = find("KERNEL_ENTER sharedRead")
    ck(kidx > closed and "token=2" in ls[kidx], f"run{idx}: sole KERNEL_ENTER sharedRead after mutable close token=2")
    den_idx, close_idx = find("RESULT shared_caller_denied=-21"), find("LEND_CLOSE mode=mutable")
    m_mut = find("KERNEL_ENTER mutableAdd")
    ck(den_idx < m_mut < close_idx and "token=1" in ls[m_mut] and "delta=0" in ls[m_mut]
       and sum("KERNEL_ENTER mutableAdd" in ln for ln in ls) == 1,
       f"run{idx}: sole KERNEL_ENTER mutableAdd is the zero-delta liveness probe on held token1 between refusal and close")
    opens = re.findall(r"LEND_OPEN mode=(\w+) buf=0x[0-9A-Fa-f]+ token=(\d+)", body)
    closes = re.findall(r"LEND_CLOSE mode=(\w+) buf=0x[0-9A-Fa-f]+ token=(\d+)", body)
    ck(opens == [("mutable", "1"), ("shared", "2")], f"run{idx}: opens mutable1/shared2 ({opens})")
    ck(closes == [("mutable", "1"), ("shared", "2")], f"run{idx}: closes mutable1/shared2 exactly once ({closes})")
    first_close = find("LEND_CLOSE")
    ck(first_close == close_idx and close_idx > find("RESULT mutable_write0_after_denied=8"),
       f"run{idx}: no close before the lawful mutable release (first LEND_CLOSE is token1 after liveness probe)")
    ck(not any("LEND_DENY_RELEASE" in ln for ln in ls) and not any("LINK_RELEASE" in ln and "token=0" in ln for ln in ls)
       and sum("LINK_RELEASE caller=sharedCaller" in ln for ln in ls) == 1 and "token=2 released=1" in body,
       f"run{idx}: no release of unissued token0; sharedCaller release token2 exactly once")
    ck(len(find_all("LEND_DENY_ACQUIRE")) == 1 and not any("LEND_DENY_READ" in ln or "LEND_DENY_WRITE" in ln for ln in ls),
       f"run{idx}: exactly one guard deny (the acquire) and no read/write/release denies")
    ck(body.count("LINK_REFUSAL caller=sharedCaller") == 1 and body.count("LINK_ENTER caller=sharedCaller") == 2,
       f"run{idx}: sharedCaller entered twice, refusal branch executed once")
    return norm_addr(text)

n1 = check_run(1)
n2 = check_run(2)
def traj(t):
    out = []
    for ln in t.splitlines():
        if ln.startswith(("argv=", "utc_", "env_overrides", "RUN pid=")):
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
