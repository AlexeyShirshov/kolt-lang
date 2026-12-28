#!/usr/bin/env python3
"""Step 50 independent verifier over SAVED artifacts (no product reruns).
Checks: preserved pins (PLAN/originals/Steps 46+49), sample+guard byte identity
to accepted Step 46, IR kernel trace + guard sites, generated ordinary-callers'
refusal branch ordering, executed metadata/IL, nm symbols, probe/usage exits,
and both run trajectories (shared held -> ordinary mutableCaller refused -21
with no kernel launch / no buffer change / shared still readable -> shared
closed -> same mutableCaller succeeds in place, exactly-once release, unissued
token never released). Writes logs/verify-step50.log; exit 0 iff all PASS."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S50 = WT / ".pdca/issue-104-105/rv1/step50"
S46 = WT / ".pdca/issue-104-105/rv1/step46"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOGS = S50 / "logs"
LOG = LOGS / "verify-step50.log"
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
ck(sha(RV1 / "plan-step50-boundary.md") == "0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86", "frozen PLAN step50 hash")
for rel, want in [("check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
                  ("scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
                  ("scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54")]:
    ck(sha(RV1 / rel) == want, f"{rel} unchanged (immutable original)")
ck(sha(S46 / "observation-step46.md") == "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576", "step46 observation unchanged")
ck(sha(RV1 / "step49/observation-step49.md") == "8307b4672ef51a6374892494876f303a507cb81e9d9b79226f2b6504b93f40ed", "step49 observation unchanged")
ck(sha(S46 / "samples/lendbuf.kolt") == "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef", "step46 sample pin")
ck((S50 / "samples/lendbuf.kolt").read_bytes() == (S46 / "samples/lendbuf.kolt").read_bytes(), "step50 sample byte-identical to accepted step46 sample")
ck((S50 / "guard/lendguard.c").read_bytes() == (S46 / "guard/lendguard.c").read_bytes(), "step50 guard lendguard.c byte-identical to accepted step46 guard")
ck(sha(S46 / "compiler/kolt_lend.py") == "e1da337cc0b2814e187a1a6d59460a77de8c534109ebb1237c8900ff02171a77", "step46 compiler pin unchanged")

# ---- IR + capability ----
ir = rd(S50 / "build/lendbuf.ll")
cap = json.loads(rd(S50 / "build/lendbuf-capability.json")) if (S50 / "build/lendbuf-capability.json").is_file() else {}
ck('target triple = "x86_64-pc-linux-gnu"' in ir, "IR target x86_64-pc-linux-gnu")
def body_of(fn):
    m = re.search(rf"define i32 @{fn}\(.*?\n(.*?)\n\}}", ir, re.S)
    return m.group(1) if m else ""
ma = body_of("mutableAdd")
ck("call void @lend_trace_kernel_mutable(i64 %buf, i32 %token, i32 %delta)" in ma, "mutableAdd IR emits KERNEL_ENTER trace at entry")
ck(ma.find("@lend_trace_kernel_mutable") < ma.find("@lend_check_write") and 0 < ma.find("@lend_check_write"), "kernel trace precedes guard write-check in mutableAdd")
ck(ir.count("call void @lend_trace_kernel_mutable(") == 1 and cap.get("kernel_trace_call_sites") == {"lend_trace_kernel_mutable": 1}, "exactly one kernel-trace call site (IR+capability)")
expect_sites = {"lend_acquire_shared": 1, "lend_acquire_mutable": 1, "lend_release": 1, "lend_check_read": 2, "lend_check_write": 1}
got_sites = {s: ir.count("call i32 @" + s + "(") for s in expect_sites}
ck(got_sites == expect_sites and cap.get("guard_call_sites") == expect_sites, f"guard call sites IR={got_sites} capability={cap.get('guard_call_sites')}")
ck(cap.get("deny_return_codes") == {"read": -11, "write": -12, "acquire_denied_managed": -21}, "capability deny codes read=-11 write=-12 acquire=-21")
mgmt = {m["name"]: m for m in cap.get("managed", [])}
ck(mgmt.get("mutableCaller", {}).get("lend") == "mutable" and mgmt.get("mutableCaller", {}).get("target") == "mutableAdd", "capability mutableCaller @lend(mutable)->mutableAdd")
ck(mgmt.get("sharedCaller", {}).get("lend") == "shared" and mgmt.get("sharedCaller", {}).get("target") == "sharedRead", "capability sharedCaller @lend(shared)->sharedRead")

# ---- generated source provenance / refusal branch ordering ----
gen = rd(S50 / "build/generated/LendGenerated.cs")
def method_of(name):
    a = gen.find(f"public static int {name}(")
    if a < 0:
        return ""
    b = gen.find("public static int ", a + 1)
    if b < 0:
        b = gen.find("\n    }\n}", a)
    return gen[a:b if b > 0 else len(gen)]
mut = method_of("mutableCaller")
ck(gen.count("[DllImport(") == 5 and gen.count("typeof(CallConvCdecl)") == 5, "generated: 5 ordinary DllImport/Cdecl externs")
ck("SuppressGCTransition" not in gen and "SuppressGCTransition" not in rd(S50 / "host/Program.cs"), "no SuppressGCTransition in generated/host")
order = [mut.find(x) for x in ["LINK_ENTER caller=mutableCaller", "Native_acquireMutable(", "LINK_REFUSAL caller=mutableCaller",
                               "return -21;", "LINK_KERNEL_ENTER caller=mutableCaller", "Native_mutableAdd(", "Native_releaseLend(token)"]]
ck(all(o >= 0 for o in order) and order == sorted(order), f"mutableCaller source order ENTER<acquire<REFUSAL<return-21<KERNEL_ENTER<kernel<release (idx={order})")
ck(mut.count("Native_releaseLend(token)") == 1 and mut.find("return -21;") < mut.find("finally"), "mutableCaller releases only in finally (refusal branch returns before try)")
ck("LINK_KERNEL_ENTER" not in mut.split("return -21;")[0], "no kernel-enter before refusal return in mutableCaller")
host_src = rd(S50 / "host/Program.cs")
ck("LendGenerated.probeAcquireMutable(" not in host_src and "probeAcquireMutable(Addr" not in host_src, "host never calls probeAcquireMutable (refusal is via ordinary caller, not a direct guard probe; comment mention excluded)")
ck(host_src.count("LendGenerated.mutableCaller(Addr, Len, 100)") == 2, "host calls ordinary mutableCaller exactly twice (denied + after close)")
ck(host_src.count("probeAcquireShared(Addr, Len)") == 1 and host_src.count("probeRelease(tokS)") == 1, "host holds/releases shared token exactly once")

# ---- metadata / IL / nm ----
insp_gen, insp_host = rd(LOGS / "inspector-generated.log"), rd(LOGS / "inspector-host.log")
natives = re.findall(r"method=Native_(\w+) rva=0 .*pinvokeImplBit2000=True", insp_gen)
ck(sorted(natives) == ["acquireMutable", "acquireShared", "mutableAdd", "releaseLend", "sharedRead"], f"inspector generated: 5 Native_* PInvokeImpl rva=0 ({sorted(natives)})")
ck("suppress-typeref-count=0" in insp_gen and "UnmanagedCallConvAttribute" in insp_gen and "DllImportAttribute" in insp_gen, "inspector generated: suppress=0, UnmanagedCallConv+DllImport metadata present")
ck("suppress-typeref-count=0" in insp_host and "method=Main" in insp_host and "Native_" not in insp_host, "inspector host: suppress=0, host has Main and no Native_* P/Invoke of its own")
il_gen = rd(LOGS / "il-inspect-generated.log")
ck(all(s in il_gen for s in ["Native_acquireMutable", "Native_mutableAdd", "Native_releaseLend", "LINK_REFUSAL", "LINK_KERNEL_ENTER"]), "IL generated mentions acquire/mutableAdd/release + refusal/kernel traces")
ck(il_gen.count("Native_releaseLend") >= 2, "IL generated release present in both lend callers")
nm_u = rd(LOGS / "nm-kernel-undefined.log")
undef = sorted(re.findall(r"U (\w+)$", nm_u, re.M))
ck(undef == ["lend_acquire_mutable", "lend_acquire_shared", "lend_check_read", "lend_check_write", "lend_release", "lend_trace_kernel_mutable"], f"kernel.o undefined = 5 guard + trace ({undef})")
nm_d = rd(LOGS / "nm-liblendbuf-symbols.log")
ck(all(s in nm_d for s in ["mutableAdd", "acquireMutable", "lend_trace_kernel_mutable", "lend_acquire_mutable"]), "liblendbuf exports mutableAdd/acquireMutable/guard/trace")

# ---- probes / usage / env / compat logs ----
for probe in ["u-await", "u-unannotated", "u-managed-local", "u-arg-mismatch"]:
    txt = rd(LOGS / f"probe-{probe}.log")
    od = S50 / "build" / f"probe-{probe}"
    ck(log_exit(txt) == 1 and "unsupported[" in txt and (not od.exists() or not any(od.iterdir())), f"probe {probe} exit1 unsupported no outputs")
ck(log_exit(rd(S50 / "runs/run-usage.log")) == 2, "usage negative exit 2")
for nm, sub in [("env-opt-version.log", "14.0.0"), ("env-llc-version.log", "14.0.0"), ("env-dotnet-version.log", "10."), ("env-gcc-version.log", "11.4.0")]:
    txt = rd(LOGS / nm)
    ck(log_exit(txt) == 0 and sub in txt, f"{nm} exit0 contains {sub!r}")
ck("RESULT=PASS" in rd(LOGS / "compat-step50.log") and "RESULT=PASS" in rd(LOGS / "task-start-compat-step50.log"), "compat per-step + task-start RESULT=PASS")
ck(log_exit(rd(LOGS / "build-compiler.log")) == 0 and log_exit(rd(LOGS / "build-opt-verify.log")) == 0 and log_exit(rd(LOGS / "build-llc.log")) == 0, "compiler/opt-verify/llc exit 0")

# ---- run trajectories ----
INIT = "[10,20,30,40,50,60,70,80]"
PLUS100 = "[110,120,130,140,150,160,170,180]"
def norm_addr(s):
    return re.sub(r"0x[0-9A-Fa-f]+", "0xADDR", s)

def check_run(idx):
    text = rd(S50 / f"runs/run{idx}.log")
    body = text.split("---\n", 1)[1] if "---\n" in text else text
    ls = body.splitlines()
    def find(sub, start=0):
        return next((i for i in range(start, len(ls)) if sub in ls[i]), -1)
    def find_all(sub):
        return [i for i, ln in enumerate(ls) if sub in ln]
    ck(log_exit(text) == 0 and "RUN_OK" in ls and not any(ln.startswith("FAIL ") for ln in ls), f"run{idx}: exit0 RUN_OK no FAIL")
    host_checks = [ln for ln in ls if ln.startswith("CHECK ")]
    ck(len(host_checks) == 12 and all(ln.endswith(" PASS") for ln in host_checks), f"run{idx}: host CHECK 12/12 PASS ({len(host_checks)})")
    # buffer identity: every addr/buf mention normalizes to one address
    addrs = set()
    for ln in ls:
        for m in re.finditer(r"(?:addr|buf)=0x([0-9A-Fa-f]+)", ln):
            addrs.add(m.group(1).upper().lstrip("0") or "0")
    ck(len(addrs) == 1, f"run{idx}: single buffer address across host+guard events ({sorted(addrs)})")
    # snapshots
    snaps = {}
    for ln in ls:
        m = re.match(r"SNAPSHOT (\S+) addr=0x[0-9A-Fa-f]+ values=(\[.*?\]) sum=(-?\d+)", ln)
        if m:
            snaps[m.group(1)] = (m.group(2), int(m.group(3)))
    ck(snaps.get("init") == (INIT, 360) and snaps.get("shared_held_before_denied") == (INIT, 360), f"run{idx}: init+held snapshots == init")
    ck(snaps.get("after_denied_attempt") == (INIT, 360), f"run{idx}: buffer unchanged after denied attempt")
    ck(snaps.get("after_shared_read_after_denied") == (INIT, 360), f"run{idx}: buffer unchanged after shared reread")
    ck(snaps.get("mutable_caller_after") == (PLUS100, 1160), f"run{idx}: in-place +100 after shared close")
    # core event order: shared held -> ordinary caller enter -> guard deny -> acquire0 -> refusal -> -21 -> shared reread -> shared close -> same caller success
    seq_subs = ["SHARED_SCOPE_HELD", "LINK_ENTER caller=mutableCaller", "LEND_DENY_ACQUIRE mode=mutable",
                "LINK_ACQUIRE caller=mutableCaller", "LINK_REFUSAL caller=mutableCaller",
                "RESULT mutable_caller_denied=-21", "RESULT shared_read_after_denied=360",
                "LEND_CLOSE mode=shared", "SHARED_SCOPE_CLOSED", "RESULT mutable_caller_after_close=8",
                "SNAPSHOT mutable_caller_after", "RESULT shared_sum_after_mutable=1160", "OWNER_FREED", "RUN_OK"]
    idxs = [find(s) for s in seq_subs]
    ck(all(i >= 0 for i in idxs) and idxs == sorted(idxs), f"run{idx}: core order held<enter<deny<acquire<refusal<-21<shared360<close<success1160<free (idx={idxs})")
    # token 0 acquire + refusal on the denied call; same buf
    acq0 = [find("LINK_ACQUIRE caller=mutableCaller", find("LINK_ENTER caller=mutableCaller")) ]
    ck(acq0[0] > 0 and "token=0" in ls[acq0[0]], f"run{idx}: denied LINK_ACQUIRE token=0")
    deny = ls[find("LEND_DENY_ACQUIRE mode=mutable")]
    ck("reason=borrow-active" in deny and "len=8" in deny, f"run{idx}: guard deny mutable borrow-active len=8 ({deny.strip()})")
    # kernel launches: none while shared held; exactly one mutableAdd after close
    held, closed = find("SHARED_SCOPE_HELD"), find("SHARED_SCOPE_CLOSED")
    between = ls[held:closed]
    ck(not any("KERNEL_ENTER mutableAdd" in ln for ln in between), f"run{idx}: no KERNEL_ENTER mutableAdd while shared held")
    ck(not any("LINK_KERNEL_ENTER" in ln and "target=mutableAdd" in ln for ln in between), f"run{idx}: no LINK_KERNEL_ENTER mutableAdd while shared held")
    ck(not any(ln.startswith("LEND_OPEN mode=mutable") for ln in between), f"run{idx}: no mutable token opened while shared held")
    ck(sum("KERNEL_ENTER mutableAdd" in ln for ln in ls) == 1 and sum("LINK_KERNEL_ENTER" in ln and "target=mutableAdd" in ln for ln in ls) == 1,
       f"run{idx}: exactly one mutableAdd kernel launch total (after close)")
    kidx = find("KERNEL_ENTER mutableAdd")
    ck(kidx > closed and "token=2" in ls[kidx] and "delta=100" in ls[kidx], f"run{idx}: sole KERNEL_ENTER after shared close token=2 delta=100")
    # exactly-once lifecycle; unissued token never released
    opens = re.findall(r"LEND_OPEN mode=(\w+) buf=0x[0-9A-Fa-f]+ token=(\d+)", body)
    closes = re.findall(r"LEND_CLOSE mode=(\w+) buf=0x[0-9A-Fa-f]+ token=(\d+)", body)
    ck(opens == [("shared", "1"), ("mutable", "2"), ("shared", "3")], f"run{idx}: opens shared1/mutable2/shared3 ({opens})")
    ck(closes == [("shared", "1"), ("mutable", "2"), ("shared", "3")], f"run{idx}: closes shared1/mutable2/shared3 exactly once ({closes})")
    ck(not any("LEND_DENY_RELEASE" in ln for ln in ls) and not any("LINK_RELEASE" in ln and "token=0" in ln for ln in ls)
       and sum("LINK_RELEASE caller=mutableCaller" in ln for ln in ls) == 1 and "token=2 released=1" in body,
       f"run{idx}: no release of unissued token0; mutableCaller release token2 exactly once")
    ck(len(find_all("LEND_DENY_ACQUIRE")) == 1 and not any("LEND_DENY_READ" in ln or "LEND_DENY_WRITE" in ln for ln in ls),
       f"run{idx}: exactly one guard deny (the acquire) and no read/write/release denies")
    ck(body.count("LINK_REFUSAL caller=mutableCaller") == 1 and body.count("LINK_ENTER caller=mutableCaller") == 2,
       f"run{idx}: mutableCaller entered twice, refusal branch executed once")
    return norm_addr(text)

n1 = check_run(1)
n2 = check_run(2)
# trajectory equivalence modulo address/pid: strip argv/header/run-pid lines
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
