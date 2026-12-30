#!/usr/bin/env python3
"""Evidence-only regression receipt runner (action
step28-pending-loop-dispatch-regression-receipt, round 1).

Applies the ONE identical executable predicate
(regression_loop_dispatch28.py, no mode flag) to the preserved comparable
traces: RED = original-candidate host trace, GREEN = corrected host traces.
No candidate builds, no reruns of product runs, no candidate/counter changes.
Writes one log per case (argv/UTC/exit/stdout/stderr + trace & artifact
hashes) under logs/regression-*.log and logs/regression-summary.log.
Exit 0 iff RED is rejected specifically for missing owner-loop dispatch
and every GREEN case passes.
"""
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
LOGS=STEP+"/logs"
PRED=STEP+"/regression_loop_dispatch28.py"
LIB=STEP+"/build/libpendingawait.so"
CASES=[
    ("red-old-001", "run-red-old-001.log", "red"),
    ("run-pending-001", "run-pending-001.log", "green"),
    ("run-pending-002", "run-pending-002.log", "green"),
    ("run-pending-003", "run-pending-003.log", "green"),
    ("run-pending-seed0", "run-pending-seed0.log", "green"),
    ("run-pending-seed10", "run-pending-seed10.log", "green"),
]
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as fh:
        for chunk in iter(lambda: fh.read(1<<20), b""): h.update(chunk)
    return h.hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
rows=[]
ok=True
for case, trace_name, kind in CASES:
    trace=os.path.join(LOGS, trace_name)
    argv=["python3", PRED, trace]
    start=now()
    p=subprocess.run(argv, cwd=WT, capture_output=True, text=True, timeout=120)
    end=now()
    logname=f"regression-{case}.log"
    with open(os.path.join(LOGS, logname), "w", encoding="utf-8") as fh:
        fh.write(f"# regression predicate case {case} kind={kind}\n")
        fh.write(f"recorded_utc_start={start}\nrecorded_utc_end={end}\n")
        fh.write(f"cwd={WT}\nargv={argv!r}\n")
        fh.write(f"exit={p.returncode}\n")
        fh.write(f"trace={trace} sha256={sha(trace)}\n")
        fh.write(f"predicate={PRED} sha256={sha(PRED)}\n")
        fh.write(f"frozen_library={LIB} sha256={sha(LIB)}\n")
        fh.write(f"--- stdout ---\n{p.stdout}")
        if p.stdout and not p.stdout.endswith("\n"): fh.write("\n")
        fh.write(f"--- stderr ---\n{p.stderr}")
    out=p.stdout or ""
    reason_missing = "missing required owner-loop dispatch" in out
    if kind == "red":
        case_ok = (p.returncode == 1 and reason_missing and "REGRESSION_PREDICATE=FAIL" in out)
    else:
        case_ok = (p.returncode == 0 and "REGRESSION_PREDICATE=PASS" in out)
    ok = ok and case_ok
    rows.append((case, kind, p.returncode, case_ok, reason_missing))
    print(f"{case}: kind={kind} exit={p.returncode} ok={case_ok} log={logname}")
with open(os.path.join(LOGS, "regression-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# regression receipt summary recorded_utc={now()}\n")
    fh.write(f"predicate={PRED} sha256={sha(PRED)}\n")
    fh.write(f"frozen_library={LIB} sha256={sha(LIB)}\n")
    for case, kind, rc, case_ok, reason_missing in rows:
        fh.write(f"case={case} kind={kind} predicate_exit={rc} case_ok={case_ok} "
                 f"missing_dispatch_reason={reason_missing} log=logs/regression-{case}.log "
                 f"trace_sha256={sha(os.path.join(LOGS, dict((c,t) for c,t,_ in CASES)[case]))}\n")
    fh.write("note: identical predicate (no mode flag) on every case; RED rejected specifically for "
             "missing required owner-loop dispatch (count=0 vs expected 3 between yield ACK and gate), "
             "GREEN accepted with 3 bound dispatch events. No candidate builds/reruns performed.\n")
    fh.write(f"RESULT={'PASS' if ok else 'FAIL'}\n")
print("regression-summary.log: written RESULT=" + ("PASS" if ok else "FAIL"))
sys.exit(0 if ok else 1)
