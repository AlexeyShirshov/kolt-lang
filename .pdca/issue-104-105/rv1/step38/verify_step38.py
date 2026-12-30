#!/usr/bin/env python3
"""Step 38 verifier: pins, generated-path identity, canonical traces,
per-process cost series (200/mode) recomputation, native size evidence,
ABI/handle/token counts, added-cost decomposition, compat and probes.
Writes logs/verify-step38.log; exit 0 iff all checks pass."""
import collections
import hashlib
import json
import os
import re
import statistics
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step38"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
OBS = STEP + "/observation-step38.md"

checks = []


def check(label, cond, detail=""):
    checks.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'} {label} {detail}")
    return bool(cond)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def read(p):
    return open(p, encoding="utf-8", errors="replace").read()


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


# --- 1. pins: accepted step37 artifacts unchanged; step38 copies identical ---
STEP37 = WT + "/.pdca/issue-104-105/rv1/step37"
pins37 = {
    "compiler/kolt_multi_native.py": "7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
    "observation-step37.md": "eee86eea580b9b5dd3b9982bede0d541026dacc489d59636492f4c38ee1a7b40",
    "bridge/bridge.c": "b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
    "host/Program.cs": "00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
for rel, want in pins37.items():
    check(f"pin37-{rel}", sha(os.path.join(STEP37, rel)) == want)
ident = [
    ("compiler/kolt_cost_native.py", "compiler/kolt_multi_native.py"),
    ("bridge/bridge.c", "bridge/bridge.c"),
    ("host/Program.cs", "host/Program.cs"),
    ("fixture-completed/Reader.cs", "fixture-completed/Reader.cs"),
    ("fixture-pending/Reader.cs", "fixture-pending/Reader.cs"),
    ("fixture-cancel/Reader.cs", "fixture-cancel/Reader.cs"),
    ("samples/migrationawait.kolt", "samples/migrationawait.kolt"),
]
for a, b in ident:
    check(f"identical-{a}", sha(os.path.join(STEP, a)) == sha(os.path.join(STEP37, b)))

plan_sha = sha(WT + "/.pdca/issue-104-105/rv1/plan-step38-boundary.md")
check("plan-sha", plan_sha == "f51a308e373e05c5d76349c88692f614ee458ffb561a72aa56c13ed6d685c66f", plan_sha)
for rel in ["check-receipt-step1-ready.md", "scout-issue-104.md", "scout-issue-105.md"]:
    check(f"original-{rel}", os.path.isfile(os.path.join(WT, ".pdca/issue-104-105/rv1", rel)))

# --- 2. metadata identity + capability ---
mbc = read(os.path.join(LOGS, "metadata-blob-compare.log"))
check("metadata-all-equal", "all_resolved_equal=True" in mbc)
check("metadata-identity", "resolved_step24=(1, 'Task`1', 'System.Threading.Tasks', '08')" in mbc)
desc = json.load(open(os.path.join(BUILD, "metadata-descriptor.json")))
check("descriptor-identity", desc["signatureBlobHex"] == "00001512390108" and desc["returnTypeRefName"] == "Task`1")
cap = json.load(open(os.path.join(BUILD, "costawait-capability.json"))) if os.path.isfile(os.path.join(BUILD, "costawait-capability.json")) else {}
cap_txt = json.dumps(cap)
check("capability-await", "readValue" in cap_txt and "true" in cap_txt, cap_txt[:160])

# --- 3. IR / native sizes ---
pre = read(os.path.join(BUILD, "migrationawait.ll"))
low = read(os.path.join(BUILD, "migrationawait-lowered.ll"))
check("ir-target", "x86_64-pc-linux-gnu" in pre and "x86_64-pc-linux-gnu" in low)
check("ir-coro-intrinsics", "llvm.coro.begin" in pre and "llvm.coro.suspend" in pre)
cmpxchg_instr = sum(1 for ln in pre.splitlines() if "cmpxchg" in ln and not ln.strip().startswith(";"))
check("ir-single-cmpxchg", cmpxchg_instr == 1, f"instruction_count={cmpxchg_instr}")
check("ir-frame-types", "%readValue.coro.Frame = type" in low and "%caller.coro.Frame = type" in low)
check("ir-outlined", "@readValue.coro.resume" in low and "@caller.coro.resume" in low)
obj = read(os.path.join(LOGS, "objdump-migrationawait.log"))
i_read = obj.find("<readValue.coro>:")
i_caller = obj.find("<caller.coro>:")
seg_read = obj[i_read:i_caller] if 0 <= i_read < i_caller else ""
seg_caller = obj[i_caller:i_caller + 3000] if i_caller >= 0 else ""
check("frame40-readValue", "$40, %eax" in seg_read)
check("frame32-caller", "$32, %eax" in seg_caller)
libobj = read(os.path.join(LOGS, "objdump-lib-migrationawait.log"))
i_tok = libobj.find("<kolt_clr_token_create>:")
seg_tok = libobj[i_tok:i_tok + 1500] if i_tok >= 0 else ""
check("token-calloc-88", "$88, %esi" in seg_tok and "calloc@plt" in seg_tok)
bridge_src = read(STEP + "/bridge/bridge.c")
check("token-struct-88-doc", "zeroed opaque token (88 bytes)" in bridge_src)
check("registry-cap-128", "#define KOLT_TOKEN_REGISTRY_MAX 128" in bridge_src)
check("released-token-guard", "token == g_released_token" in bridge_src)
linklog = read(os.path.join(LOGS, "link-migrationawait.log"))
check("dt-textrel-note", "DT_TEXTREL" in linklog or "textrel" in linklog.lower(), "link log inspected (non-blocking as accepted steps)")

# --- 4. canonical traces ---
def log_exit(path):
    m = re.search(r"^exit=(\d+)$", read(path), re.M)
    return m.group(1) if m else None


def result_line(path):
    for ln in read(path).splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


fc = read(os.path.join(LOGS, "run-fastcompleted-001.log"))
check("canon-fastcompleted-exit", log_exit(os.path.join(LOGS, "run-fastcompleted-001.log")) == "0")
check("canon-fastcompleted-result", "RESULT=OK mode=fastcompleted result=42" in fc and "bridgeRegister=0" in fc and "claim=0" in fc)
check("canon-fastcompleted-completed", "completed=True status=RanToCompletion" in fc and "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35" in fc)
check("canon-fastcompleted-no-register", "CONTINUATION_REGISTERED" not in fc and "CLR_CONTINUATION_ENTER" not in fc)

af = read(os.path.join(LOGS, "run-after-seed7.log"))
arl = result_line(os.path.join(LOGS, "run-after-seed7.log"))
check("canon-after-exit", log_exit(os.path.join(LOGS, "run-after-seed7.log")) == "0")
check("canon-after-result", "RESULT=OK mode=after result=42" in af and "claim=1" in arl and "resume_count=1" in arl)
check("canon-after-pending", "completed=False status=WaitingForActivation" in af and "CONTINUATION_REGISTERED" in af)
check("canon-after-ack-before-gate", 0 <= af.find("HOST_ACK_RETURN") < af.find("HOST_COMPLETING_GATE") < af.find("CLR_CONTINUATION_ENTER"))
check("canon-after-extract", "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35" in af)
check("canon-after-bridges", "bridgeRead=1" in arl and "bridgeIsCompleted=1" in arl and "bridgeResult=1" in arl and "bridgeRelease=1" in arl and "bridgeRegister=1" in arl and "bridgeIsFaulted=1" in arl and "bridgeIsCanceled=1" in arl)

ob = read(os.path.join(LOGS, "run-obtain-001.log"))
check("canon-obtain", log_exit(os.path.join(LOGS, "run-obtain-001.log")) == "0" and "RESULT=OK mode=obtain handle=1 invocations=1 bridgeRead=1 allocRoots=1 releaseCount=1" in ob)

# --- 5. cost host source shape (quiet measurement adapter) ---
cost_src = read(STEP + "/costhost/Program.cs")
cb_start = cost_src.find("OnReadAsyncCallback")
cb_end = cost_src.find("DoCompletedAwait")
check("costhost-callbacks-quiet", "Console." not in cost_src[cb_start:cb_end])
check("costhost-precise-total", "GC.GetTotalAllocatedBytes(true)" in cost_src)
check("costhost-no-sleep-waitresult", "Thread.Sleep" not in cost_src and ".GetResult(" not in cost_src and "Task.Delay" not in cost_src)
check("costhost-single-op", "RunSingle" in cost_src and "warmupObtains = 30" in cost_src)

# --- 6. cost series recomputation (200 processes per mode) ---
EXPECTED = {
    "await-completed": dict(read=1, isc=1, result=1, release=1, register=0, isfaulted=0, iscanceled=0,
                            tokencreate=1, tokenrelease=1, allocroots=1, releasecount=1, registers=0, cont=0,
                            genmn=1, protomn=7, cbloop=4, cbpool=0, conttid=0),
    "await-pending": dict(read=1, isc=1, result=1, release=1, register=1, isfaulted=1, iscanceled=1,
                          tokencreate=1, tokenrelease=1, allocroots=1, releasecount=1, registers=1, cont=1,
                          genmn=2, protomn=9, cbloop=3, cbpool=4, conttid=1),
    "obtain-completed": dict(read=1, isc=0, result=0, release=0, register=0, isfaulted=0, iscanceled=0,
                             tokencreate=0, tokenrelease=0, allocroots=1, releasecount=1, registers=0, cont=0,
                             genmn=1, protomn=0, cbloop=1, cbpool=0, conttid=0),
    "obtain-pending": dict(read=1, isc=0, result=0, release=0, register=0, isfaulted=0, iscanceled=0,
                           tokencreate=0, tokenrelease=0, allocroots=1, releasecount=1, registers=0, cont=0,
                           genmn=1, protomn=0, cbloop=1, cbpool=0, conttid=0),
}
stats = {}
for mode, exp in EXPECTED.items():
    vals = []
    allok = True
    nfiles = 0
    for i in range(200):
        p = os.path.join(LOGS, "cost-runs", f"cost-{mode}-{i:03d}.log")
        if not os.path.isfile(p):
            allok = False
            continue
        nfiles += 1
        txt = read(p)
        sl = next((ln for ln in txt.splitlines() if ln.startswith("SERIES ")), "")
        bl = next((ln for ln in txt.splitlines() if ln.startswith("BATCH ")), "")
        rl = next((ln for ln in txt.splitlines() if ln.startswith("RESULT=")), "")
        def F(line, k):
            v = fld(line, k)
            return v
        cond = (
            log_exit(p) == "0" and rl.startswith("RESULT=OK ")
            and F(sl, "confirmed") == "1" and F(sl, "warmupConfirmed") == "30"
            and F(sl, "peakLiveRoots") == "1" and F(sl, "liveRootsEnd") == "0"
            and F(sl, "idleSnapshotDeltaBytes") is not None
            and F(sl, "cbOnLoopThreadDelta") == str(exp["cbloop"])
            and F(sl, "cbOnPoolThreadDelta") == str(exp["cbpool"])
            and F(sl, "continuationDistinctTids") == str(exp["conttid"])
            and F(bl, "bridgeReadDelta") == str(exp["read"])
            and F(bl, "bridgeIsCompletedDelta") == str(exp["isc"])
            and F(bl, "bridgeResultDelta") == str(exp["result"])
            and F(bl, "bridgeReleaseDelta") == str(exp["release"])
            and F(bl, "bridgeRegisterDelta") == str(exp["register"])
            and F(bl, "bridgeIsFaultedDelta") == str(exp["isfaulted"])
            and F(bl, "bridgeIsCanceledDelta") == str(exp["iscanceled"])
            and F(bl, "bridgeTokenCreateDelta") == str(exp["tokencreate"])
            and F(bl, "bridgeTokenReleaseDelta") == str(exp["tokenrelease"])
            and F(bl, "allocRootsDelta") == str(exp["allocroots"])
            and F(bl, "releaseCountDelta") == str(exp["releasecount"])
            and F(bl, "registersDelta") == str(exp["registers"])
            and F(sl, "continuationEnterDelta") == str(exp["cont"])
            and F(bl, "genManagedToNativeDelta") == str(exp["genmn"])
            and F(bl, "protoManagedToNativeDelta") == str(exp["prot" + "omn"])
        )
        if not cond:
            allok = False
        gv = F(sl, "gcDeltaBytes")
        if gv is not None:
            vals.append(int(gv))
    check(f"cost-{mode}-200-files", nfiles == 200, f"n={nfiles}")
    check(f"cost-{mode}-all-fields", allok and len(vals) == 200)
    if vals:
        sv = sorted(vals)
        st = dict(n=len(vals), min=sv[0], median=sv[len(sv) // 2], p50=statistics.median(vals),
                  max=sv[-1], mean=sum(vals) / len(vals), distinct=len(set(vals)),
                  counter=dict(collections.Counter(vals)))
        stats[mode] = st
        print(f"STATS {mode} n={st['n']} min={st['min']} median={st['median']} max={st['max']} mean={st['mean']:.3f} distinct={st['distinct']} counter={st['counter']}")

exp_exact = {
    "await-completed": dict(min=120, median=120, max=120, mean=120.0),
    "obtain-completed": dict(min=120, median=120),
    "await-pending": dict(min=368, median=392),
    "obtain-pending": dict(min=144, median=144),
}
for mode, e in exp_exact.items():
    st = stats.get(mode, {})
    cond = all(st.get(k) == v for k, v in e.items())
    check(f"cost-{mode}-distribution", cond, f"got min={st.get('min')} median={st.get('median')} max={st.get('max')} mean={st.get('mean')}")

# idle snapshot background: mostly 0, occasional runtime background allocations
idle_vals = []
for mode in EXPECTED:
    for i in range(200):
        p = os.path.join(LOGS, "cost-runs", f"cost-{mode}-{i:03d}.log")
        m = re.search(r"idleSnapshotDeltaBytes=(\d+)", read(p)) if os.path.isfile(p) else None
        idle_vals.append(int(m.group(1)) if m else -1)
idle_zero = sum(1 for v in idle_vals if v == 0)
idle_max = max(idle_vals) if idle_vals else -1
print(f"IDLE n={len(idle_vals)} zero={idle_zero} max={idle_max}")
check("idle-background-bounded", len(idle_vals) == 800 and idle_zero >= 750 and 0 <= idle_max <= 4200)

# added managed bytes: await - obtain, per fixture pair (median primary, mean secondary)
if len(stats) == 4:
    ac_med = stats["await-completed"]["median"] - stats["obtain-completed"]["median"]
    ap_med = stats["await-pending"]["median"] - stats["obtain-pending"]["median"]
    ac_mean = stats["await-completed"]["mean"] - stats["obtain-completed"]["mean"]
    ap_mean = stats["await-pending"]["mean"] - stats["obtain-pending"]["mean"]
    print(f"ADDED completed median={ac_med} mean={ac_mean:.3f}")
    print(f"ADDED pending median={ap_med} mean={ap_mean:.3f}")
    check("added-completed-median-0", ac_med == 0)
    check("added-pending-median-248", ap_med == 248)
    obs = read(OBS) if os.path.isfile(OBS) else ""
    check("observation-added-numbers", "248" in obs and f"{ap_mean:.3f}" in obs and f"{ac_mean:.3f}" in obs)
    check("observation-native-160", "160" in obs and "88" in obs and "40" in obs and "32" in obs)

# --- 6b. mandatory 105-E3 feasibility conclusion (corrective n=2) ---
obs_txt = read(OBS) if os.path.isfile(OBS) else ""
obs_norm = " ".join(obs_txt.split())
check("e3-section-present", "## 9. Вывод об осуществимости" in obs_txt)
check("e3-feasibility-conclusion", "Оба пути осуществимы на принятом" in obs_norm and "160" in obs_txt)
check("e3-248-not-isolated", "разница процессных медиан, а не" in obs_txt and "отдельный замер continuation" in obs_txt)
check("e3-zero-not-proven", "не доказывает нулевые аллокации" in obs_txt and "отдельных callback" in obs_txt)
check("e3-remaining-work", all(k in obs_txt for k in ["g_released_token", "Completed-специализация", "Дешёвая регистрация продолжения", "Сокращение resume-запросов", "Протокольные пересечения хоста"]))
do_txt = read(STEP + "/do-report-step38.md") if os.path.isfile(STEP + "/do-report-step38.md") else ""
check("e3-do-report-section", "Corrective n=2: вывод 105-E3" in do_txt and "step38-e3-feasibility-and-remaining-work" in do_txt)
check("chk-report-pinned", os.path.isfile(STEP + "/check-report-step38-r1.md") and "step38-e3-feasibility-and-remaining-work" in read(STEP + "/check-report-step38-r1.md"))
# corrective n=3: pending resume callbacks must NOT be attributed zero from the completed series
check("e3-no-zero-attribution", "аллокационно бесплатны" not in obs_norm and "косвенно resume-callback" not in obs_norm)
check("e3-pending-group-distinct", "is_canceled`, `is_faulted`, `result`, `release`" in obs_norm)
check("e3-counter-not-isolating", "Процессный точный счётчик аллокации этой группы не выделяет" in obs_norm)
check("e3-completed-zero-not-proof", "completed-медиана 0 поверх obtain не доказывает нулевые аллокации pending resume-callback" in obs_norm)
check("chk2-report-pinned", os.path.isfile(STEP + "/check-report-step38-r2.md") and "step38-await-cost-2/pending-callback-zero-attribution" in read(STEP + "/check-report-step38-r2.md"))

# --- 7. first-loop failure preservation + probes + compat ---
check("first-loop-preserved", os.path.isfile(os.path.join(LOGS, "first-failed-loop/cost-await-pending.log"))
      and "OWNERSHIP_RESUME_UNKNOWN" in read(os.path.join(LOGS, "first-failed-loop/cost-await-pending.log")))
check("first-loop-completed-pattern", "bridgeTokenReleaseDelta=500" in read(os.path.join(LOGS, "first-failed-loop/cost-await-completed.log")))
probes = read(os.path.join(LOGS, "unsupported-summary.log"))
check("probes-exit1-no-output", probes.count("exit=1") == 2 and "output_exists_after=False" in probes)
for name in ["compat-step38.log", "task-start-compat-step38.log"]:
    p = os.path.join(LOGS, name)
    check(f"compat-{name}", os.path.isfile(p) and "RESULT=PASS" in read(p))

passed = sum(1 for c in checks if c)
total = len(checks)
out = os.path.join(LOGS, "verify-step38.log")
with open(out, "w", encoding="utf-8") as fh:
    fh.write(f"# verify step38 recorded_utc=log timestamps in individual logs\n")
    fh.write(f"RESULT={'PASS' if passed == total else 'FAIL'} {passed}/{total}\n")
    fh.write("note: per-check PASS/FAIL lines are in the verifier stdout captured by the driver log; this file carries the summary (see also runner logs)\n")
print(f"verify written {out} sha256={sha(out)}")
sys.exit(0 if passed == total else 1)
