#!/usr/bin/env python3
import datetime, hashlib, os, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step29"
LOGS = STEP + "/logs"
PRED = STEP + "/migration_predicate29.py"

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

cases = [
    ("migration-001", LOGS + "/run-migration-001.log", 0),
    ("migration-002", LOGS + "/run-migration-002.log", 0),
    ("migration-003", LOGS + "/run-migration-003.log", 0),
    ("migration-seed0", LOGS + "/run-migration-seed0.log", 0),
    ("migration-seed10", LOGS + "/run-migration-seed10.log", 0),
    ("fastcompleted-001", LOGS + "/run-fastcompleted-001.log", 1),
    ("obtain-001", LOGS + "/run-obtain-001.log", 1),
    ("sens-nocall", LOGS + "/run-sens-nocall.log", 1),
]
rows = []
all_ok = True
for label, trace, expected in cases:
    start = now()
    p = subprocess.run([sys.executable, PRED, trace], cwd=WT, capture_output=True, text=True, timeout=60)
    end = now()
    out, err, rc = p.stdout, p.stderr, p.returncode
    logname = f"regression-{label}.log"
    with open(os.path.join(LOGS, logname), "w", encoding="utf-8") as fh:
        fh.write(f"# same-executable migration predicate case={label}\n")
        fh.write(f"recorded_utc_start={start}\nrecorded_utc_end={end}\n")
        fh.write(f"cwd={WT}\nargv={[sys.executable, PRED, trace]!r}\n")
        fh.write(f"predicate_sha256={sha(PRED)}\ntrace={trace}\ntrace_sha256={sha(trace)}\n")
        fh.write(f"expected_exit={expected}\nexit={rc}\n--- stdout ---\n{out}")
        if out and not out.endswith("\n"):
            fh.write("\n")
        fh.write(f"--- stderr ---\n{err}")
    ok = rc == expected
    all_ok = all_ok and ok
    rows.append((label, rc, expected, ok, out.strip()))
    print(f"{label}: exit={rc} expected={expected} match={ok} :: {out.strip()}")

with open(os.path.join(LOGS, "regression-migration-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# same-executable migration predicate summary recorded_utc={now()}\n")
    fh.write(f"predicate=migration_predicate29.py sha256={sha(PRED)}\n")
    fh.write("one predicate, no mode flag, applied unchanged to each trace log file\n")
    for label, rc, expected, ok, detail in rows:
        fh.write(f"case={label} exit={rc} expected_exit={expected} match={ok} {detail}\n")
    fh.write(f"RESULT={'PASS' if all_ok else 'FAIL'}\n")
print("regression-migration-summary.log written all_ok=", all_ok)
sys.exit(0 if all_ok else 1)
