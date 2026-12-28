#!/usr/bin/env python3
"""Evidence-only round 1 (action step59-root-release-baseline-predicate):
apply the SAME frozen gc-own-resume predicate (own_predicate59.py, sha256
pinned in bindings) to both preserved n=1 gc-own-resume traces in
n1-snapshots/. No rebuild, no application rerun, no candidate edits.
Expected: predicate exit 1 (rejection) on both n=1 traces; candidate
bindings before/after identical. Positive n=2 receipts are reused as-is
(not rerun here). Full argv/exits/diagnostics preserved in logs/."""
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S59=WT+"/.pdca/issue-104-105/rv1/step59"
ER=S59+"/evidence-round1"
LOGS=ER+"/logs"
PRED=S59+"/own_predicate59.py"
os.makedirs(LOGS,exist_ok=True)
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BIND=[
 ("host", S59+"/host/Program.cs"),
 ("compiler", S59+"/compiler/kolt_own_native.py"),
 ("bridge", S59+"/bridge/bridge.c"),
 ("predicate", PRED),
 ("libownawait", S59+"/build/libownawait.so"),
 ("n2_trace_seed7", S59+"/logs/run-gc-own-resume-seed7.log"),
 ("n2_trace_seed0", S59+"/logs/run-gc-own-resume-seed0.log"),
 ("n1_trace_seed7", S59+"/n1-snapshots/logs/run-gc-own-resume-seed7.log"),
 ("n1_trace_seed0", S59+"/n1-snapshots/logs/run-gc-own-resume-seed0.log"),
]
def bindings(name):
    lines=[f"# {name} recorded_utc={now()}"]
    vals={}
    for label,p in BIND:
        vals[label]=sha(p)
        lines.append(f"{label} sha256={vals[label]} size={os.path.getsize(p)} path={p}")
    open(os.path.join(LOGS,name),"w",encoding="utf-8").write("\n".join(lines)+"\n")
    return vals
before=bindings("bindings-before.log")
results=[]
for seed in ("7","0"):
    trace=S59+f"/n1-snapshots/logs/run-gc-own-resume-seed{seed}.log"
    argv=["python3", PRED, "gc-own-resume", trace]
    start=now()
    p=subprocess.run(argv, cwd=WT, capture_output=True, text=True, timeout=120)
    end=now()
    logname=f"predicate-n1-seed{seed}.log"
    with open(os.path.join(LOGS,logname),"w",encoding="utf-8") as fh:
        fh.write(f"# run {logname} (evidence-only round 1, frozen predicate on preserved n=1 trace)\n")
        fh.write(f"recorded_utc_start={start}\nrecorded_utc_end={end}\n")
        fh.write(f"cwd={WT}\nargv={argv!r}\n")
        fh.write(f"predicate_sha256={sha(PRED)}\ntrace_sha256={sha(trace)}\n")
        fh.write(f"exit={p.returncode}\n--- stdout ---\n{p.stdout}")
        if not p.stdout.endswith("\n"): fh.write("\n")
        fh.write(f"--- stderr ---\n{p.stderr}")
    results.append((seed,p.returncode,p.stdout.strip()))
    print(f"{logname}: exit={p.returncode} stdout_first_line={(p.stdout.strip().splitlines() or [''])[0][:200]}")
after=bindings("bindings-after.log")
unchanged = before==after
expect_ok = all(rc==1 for _,rc,_ in results) and unchanged
with open(os.path.join(LOGS,"evidence-summary.log"),"w",encoding="utf-8") as fh:
    fh.write(f"# evidence round1 summary recorded_utc={now()}\n")
    fh.write(f"predicate={PRED} sha256={sha(PRED)}\npython={sys.version.split()[0]} executable={sys.executable}\n")
    fh.write(f"bindings_before_after_equal={unchanged}\n")
    for seed,rc,first in results:
        fh.write(f"case=n1-seed{seed} mode=gc-own-resume predicate_exit={rc} expected_reject_exit=1 reject_as_expected={rc==1} stdout_first_line={(first.splitlines() or [''])[0]}\n")
    fh.write(f"RESULT={'PASS' if expect_ok else 'FAIL'} (both preserved n=1 traces rejected by the frozen predicate; candidate bindings unchanged; positive n=2 receipts reused without application rerun)\n")
print(f"bindings_unchanged={unchanged} expect_ok={expect_ok}")
sys.exit(0 if expect_ok else 1)
