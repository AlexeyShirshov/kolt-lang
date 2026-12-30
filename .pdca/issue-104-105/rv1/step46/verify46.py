#!/usr/bin/env python3
"""Step 46 independent verifier over SAVED artifacts (no product reruns).
Recomputes snapshot trajectories, token lifecycles, guard event order and
buffer-address identity from run logs; checks IR guard sites/deny returns,
generated source provenance, executed metadata/IL facts, nm symbols,
probe/usage exits, pins and git compatibility. Writes
logs/verify-step46.log; exit 0 iff all PASS."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S46 = WT / ".pdca/issue-104-105/rv1/step46"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOGS = S46 / "logs"
LOG = LOGS / "verify-step46.log"
lines, fails = [], []
def ck(cond, label):
    lines.append(f"{'PASS' if cond else 'FAIL'} {label}")
    if not cond:
        fails.append(label)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

# ---- pins ----
ck(sha(RV1 / "plan-step46-boundary.md") == "a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf", "frozen PLAN step46 hash")
for rel, want in [("scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
                  ("scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54")]:
    ck(sha(RV1 / rel) == want, f"{rel} unchanged")

# ---- IR + capability ----
ir = (S46 / "build/lendbuf.ll").read_text()
cap = json.loads((S46 / "build/lendbuf-capability.json").read_text())
names = [f["name"] for f in cap["functions"]]
ck(names == ["acquireShared", "acquireMutable", "releaseLend", "sharedRead", "mutableAdd",
             "sharedCaller", "mutableCaller", "probeRead", "probeWrite",
             "probeAcquireShared", "probeAcquireMutable", "probeRelease"],
   f"capability function list {names}")
for fn in ["acquireShared", "acquireMutable", "releaseLend", "sharedRead", "mutableAdd"]:
    ck(f"define i32 @{fn}(" in ir, f"IR defines @{fn}")
def body_of(fn):
    m = re.search(rf"define i32 @{fn}\(.*?\n(.*?)\n\}}", ir, re.S)
    return m.group(1) if m else ""
sr, ma = body_of("sharedRead"), body_of("mutableAdd")
ck("@lend_acquire_shared(" in body_of("acquireShared") and "@lend_acquire_mutable(" in body_of("acquireMutable")
   and "@lend_release(" in body_of("releaseLend"), "IR acquire/release kernels call guard")
ck("@lend_check_read(" in sr and "ret i32 -11" in sr and "load i32" in sr,
   "sharedRead IR: check_read + deny -11 + load present")
ck("@lend_check_write(" in ma and "@lend_check_read(" in ma and "ret i32 -12" in ma and "store i32" in ma,
   "mutableAdd IR: check_read+check_write + deny -12 + store present")
ck("call" in sr and "call" in ma, "kernels contain guard calls (not straight-line unchecked access)")
expect_sites = {"lend_acquire_shared": 1, "lend_acquire_mutable": 1, "lend_release": 1,
                "lend_check_read": 2, "lend_check_write": 1}
got_sites = {s: ir.count("call i32 @" + s + "(") for s in expect_sites}
ck(got_sites == expect_sites and cap["guard_call_sites"] == expect_sites,
   f"guard call sites IR={got_sites} capability={cap.get('guard_call_sites')}")

# ---- generated source provenance ----
gen = (S46 / "build/generated/LendGenerated.cs").read_text()
sample = (S46 / "samples/lendbuf.kolt").read_text()
ck(gen.count("[DllImport(") == 5 and gen.count("typeof(CallConvCdecl)") == 5,
   f"generated externs DllImport={gen.count('[DllImport(')} CallConvCdecl={gen.count('typeof(CallConvCdecl)')}")
ck(sorted(re.findall(r'EntryPoint = "(\w+)"', gen)) == ["acquireMutable", "acquireShared", "mutableAdd", "releaseLend", "sharedRead"],
   "generated EntryPoints == @native functions")
ck("try" in gen and "finally" in gen and "Native_releaseLend(token)" in gen and "if (token == 0) return -21;" in gen,
   "generated lend scope: acquire + try/finally release + acquire-deny return")
ck("@lend(shared)" in sample and "@lend(mutable)" in sample and "readU32(buf, i, token)" in sample
   and "writeU32(buf, i, token, readU32(buf, i, token) + delta)" in sample,
   "Kolt sample: lend annotations + guarded read/write intrinsics")
for label, text in [("generated C#", gen), ("sample", sample), ("host", (S46 / "host/Program.cs").read_text())]:
    ck("SuppressGCTransition" not in text, f"no SuppressGCTransition in {label}")

# ---- executed metadata / IL ----
def insp_lines(name):
    return (LOGS / name).read_text().splitlines()
for logname in ["inspector-generated.log", "inspector-host.log"]:
    ls = insp_lines(logname)
    ck(any(ln == "suppress-typeref-count=0" for ln in ls), f"{logname}: suppress-typeref-count=0")
g = insp_lines("inspector-generated.log")
for m in ["Native_acquireShared", "Native_acquireMutable", "Native_releaseLend", "Native_sharedRead", "Native_mutableAdd"]:
    hit = next((ln for ln in g if f"method={m} " in ln and ln.startswith("type=")), "")
    refl = next((ln for ln in g if f"method={m} " in ln and ln.startswith("refl ")), "")
    ck("pinvokeImplBit2000=True" in hit and "rva=0" in hit and "UnmanagedCallConvAttribute" in hit
       and "pinvokeImplBit2000=True" in refl and "DllImportAttribute" in refl,
       f"inspector-generated: {m} ordinary PInvokeImpl rva=0 (metadata UnmanagedCallConv + reflected DllImport)")
for m in ["sharedCaller", "mutableCaller", "probeRead", "probeWrite", "probeAcquireShared", "probeAcquireMutable", "probeRelease"]:
    hit = next((ln for ln in g if f"method={m} " in ln), "")
    ck(hit and "pinvokeImplBit2000=False" in hit, f"inspector-generated: {m} managed wrapper not PInvoke")
il = (LOGS / "il-inspect-generated.log").read_text()
for sym in ["Native_acquireShared", "Native_acquireMutable", "Native_releaseLend", "Native_sharedRead", "Native_mutableAdd"]:
    ck(il.count(sym) >= 1, f"IL generated mentions {sym} x{il.count(sym)}")

# ---- nm symbols ----
def log_body(path):
    text = Path(path).read_text()
    return text.split("---\n", 1)[1].rsplit("---\n", 1)[0] if "---\n" in text else text
undef = set()
for ln in log_body(LOGS / "nm-kernel-undefined.log").splitlines():
    parts = ln.split()
    if parts:
        undef.add(parts[-1])
ck(undef == {"lend_acquire_shared", "lend_acquire_mutable", "lend_release", "lend_check_read", "lend_check_write"},
   f"kernel.o undefined symbols == guard only: {sorted(undef)}")
libsyms = log_body(LOGS / "nm-liblendbuf-symbols.log")
for sym in ["acquireShared", "sharedRead", "mutableAdd", "lend_check_write"]:
    ck(re.search(rf"\bT {sym}\b", libsyms) is not None, f"liblendbuf.so exports {sym}")

# ---- probes + usage ----
for probe in ["u-await", "u-unannotated", "u-managed-local", "u-arg-mismatch"]:
    text = (LOGS / f"probe-{probe}.log").read_text()
    outdir = S46 / "build" / f"probe-{probe}"
    leftovers = list(outdir.iterdir()) if outdir.exists() else []
    ck("unsupported[" in text and "exit=1" in text and not leftovers,
       f"probe {probe}: exit1 unsupported, no outputs (leftovers={leftovers})")
ck("exit=2" in (S46 / "runs/run-usage.log").read_text() and "usage:" in (S46 / "runs/run-usage.log").read_text(),
   "usage negative exit=2")

# ---- run logs (recompute scenarios) ----
INIT = [10, 20, 30, 40, 50, 60, 70, 80]
def plus(a, d):
    return [x + d for x in a]
EXPECT_SNAPS = [("init", INIT), ("shared_after", INIT), ("write_deny_shared", INIT),
                ("stale_shared_after", INIT), ("mutable_held_after", plus(INIT, 7)),
                ("stale_mutable_after", plus(INIT, 7)), ("mutable_caller_after", plus(INIT, 107)),
                ("owner_final_before_free", [((0xDEADBEEF + 2**31) % 2**32) - 2**31] + plus(INIT, 107)[1:])]
EXPECT_RESULTS = [("shared_sum", "360"), ("probe_write_shared_token", "-12"),
                  ("probe_read_shared_token", "360"), ("acquire_mutable_during_shared", "0"), ("release_shared", "1"),
                  ("probe_write_stale_shared", "-12"), ("probe_read_stale_shared", "-11"),
                  ("acquire_shared_during_mutable", "0"), ("acquire_mutable_during_mutable", "0"),
                  ("probe_write_mutable_token", "8"), ("release_mutable", "1"),
                  ("probe_write_stale_mutable", "-12"), ("mutable_caller", "8"),
                  ("shared_sum_after_mutable", "1216")]
for runidx in (1, 2):
    text = (S46 / "runs" / f"run{runidx}.log").read_text()
    ok = "exit=0" in text and "RUN_OK" in text
    addrs = set()
    m = re.search(r"OWNER_ALLOC addr=0x([0-9A-Fa-f]+)", text)
    if m:
        addrs.add(int(m.group(1), 16))
    # snapshots in order
    snaps = re.findall(r"SNAPSHOT (\w+) addr=0x([0-9A-Fa-f]+) values=\[([^\]]+)\] sum=(-?\d+)", text)
    snap_ok = [(label, [int(x) for x in vals.split(",")]) for label, _, vals, _ in snaps] == EXPECT_SNAPS
    for _, a, vals, s in snaps:
        addrs.add(int(a, 16))
        if sum(int(x) for x in vals.split(",")) != int(s):
            snap_ok = False
    # results
    results = re.findall(r"RESULT (\w+)=(-?\d+)", text)
    res_ok = True
    want_iter = iter(EXPECT_RESULTS)
    # token results are positional among opens checks below; compare non-token subsequence
    got_filtered = [(k, v) for k, v in results if not k.startswith("token_")]
    res_ok = got_filtered == EXPECT_RESULTS
    toks = [int(v) for k, v in results if k.startswith("token_")]
    res_ok = res_ok and toks == [2, 3]  # sharedCaller took token1 before probeAcquireShared=2, mutable probe=3
    # passes
    passes = len(re.findall(r"^CHECK .* PASS$", text, re.M))
    fails_in_run = len(re.findall(r"^FAIL ", text, re.M))
    res_ok = res_ok and passes == 24 and fails_in_run == 0
    # guard events
    opens = re.findall(r"LEND_OPEN mode=(\w+) buf=0x([0-9A-Fa-f]+) token=(\d+) len=(\d+)", text)
    closes = re.findall(r"LEND_CLOSE mode=(\w+) buf=0x([0-9A-Fa-f]+) token=(\d+)", text)
    ev_ok = [(m_, int(t)) for m_, _, t, _ in opens] == [("shared", 1), ("shared", 2), ("mutable", 3), ("mutable", 4), ("shared", 5)] \
        and [(m_, int(t)) for m_, _, t in closes] == [("shared", 1), ("shared", 2), ("mutable", 3), ("mutable", 4), ("shared", 5)] \
        and all(int(ln) == 8 for _, ln in [(a, b) for a, b in [(o[3], o[3]) for o in opens]])
    for _, a, _, *_ in opens:
        addrs.add(int(a, 16))
    for _, a, _ in closes:
        addrs.add(int(a, 16))
    deny_w = re.findall(r"LEND_DENY_WRITE buf=0x([0-9A-Fa-f]+) token=(\d+) reason=([\w-]+)", text)
    deny_r = re.findall(r"LEND_DENY_READ buf=0x([0-9A-Fa-f]+) token=(\d+) reason=([\w-]+)", text)
    deny_a = re.findall(r"LEND_DENY_ACQUIRE mode=(\w+) buf=0x([0-9A-Fa-f]+) len=(\d+) reason=([\w-]+)", text)
    for buf_h, _, _ in deny_w + deny_r:
        addrs.add(int(buf_h, 16))
    for _, a, _, _ in deny_a:
        addrs.add(int(a, 16))
    ev_ok = ev_ok and [(int(t), r) for _, t, r in deny_w] == [(2, "shared-token"), (2, "not-active-token"), (3, "not-active-token")] \
        and [(int(t), r) for _, t, r in deny_r] == [(2, "not-active-token")] \
        and [(m_, r) for m_, _, _, r in deny_a] == [("mutable", "borrow-active"), ("shared", "mutable-active"), ("mutable", "borrow-active")]
    # lifecycle order: deny_write shared-token(2) before CLOSE token2; stale denies after CLOSE
    lines_all = text.splitlines()
    def first_idx(sub):
        return next((i for i, ln in enumerate(lines_all) if sub in ln), -1)
    close_tok2 = next((i for i, ln in enumerate(lines_all)
                       if ln.startswith("LEND_CLOSE") and ln.rstrip().endswith("token=2")), -1)
    close_tok3 = next((i for i, ln in enumerate(lines_all)
                       if ln.startswith("LEND_CLOSE") and ln.rstrip().endswith("token=3")), -1)
    order_ok = 0 < first_idx("reason=shared-token") < close_tok2 \
        and close_tok2 < first_idx("RESULT probe_write_stale_shared") \
        and close_tok3 < first_idx("RESULT probe_write_stale_mutable")
    # ownership: reuse before freed, both same addr, RUN_OK last-ish
    order_ok = order_ok and 0 < first_idx("OWNER_REUSE") < first_idx("OWNER_FREED") < text.splitlines().index("RUN_OK") \
        and len(addrs) == 1
    ck(ok and snap_ok, f"run{runidx}: exit0 RUN_OK + snapshot trajectory (addrs={sorted(hex(a) for a in addrs)})")
    ck(res_ok, f"run{runidx}: RESULT sequence + tokens [2,3] + 24 host CHECK PASS (results={results})")
    ck(ev_ok, f"run{runidx}: guard OPEN/CLOSE tokens 1..5 shared,shared,mutable,mutable,shared + deny sets")
    ck(order_ok, f"run{runidx}: lifecycle order (shared-deny inside scope, stale after close, reuse before free)")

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
