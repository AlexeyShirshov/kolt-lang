#!/usr/bin/env python3
"""Diagnostic readout (evidence-only round 1, separate from the frozen
predicate): from the SAME preserved n=1 traces, show the actual
root-release event order per seed — file line numbers and stdout order
of the immediate release versus trampoline return, teardown wait
return and join, plus absence of the n=2 deferred markers. Read-only;
no predicate/candidate change. Writes logs/order-readout.log."""
import datetime, hashlib, os, re, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S59=WT+"/.pdca/issue-104-105/rv1/step59"
LOG=S59+"/evidence-round1/logs/order-readout.log"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
EVENTS=[
 ("immediate_release", "TASK_RELEASE_CALLBACK "),
 ("deferred_marker", "TASK_RELEASE_CALLBACK_DEFERRED"),
 ("actual_handle_release", "HOST_GCOVERLAP_HANDLE_RELEASE"),
 ("ownership_released", "OWNERSHIP_RESUME_RELEASED"),
 ("trampoline_return", "CLR_CONTINUATION_AFTER_TRAMPOLINE"),
 ("teardown_wait_returned", "OWNERSHIP_TEARDOWN_WAIT_RETURNED"),
 ("teardown_joined", "HOST_OWN_TEARDOWN_JOINED"),
 ("destroy_child", "HOST_DESTROY_CHILD "),
 ("release_probe", "HOST_RELEASE_PROBE"),
]
out_lines=[f"# root-release order readout (evidence-only round 1) recorded_utc={now()}",
           f"argv={sys.argv!r}",
           "purpose: link the gc-own-resume predicate rejection on each preserved n=1 trace to the actual early-release order (root release BEFORE trampoline return and teardown wait/join), from the same traces; n=1 labelled baseline only, candidate n=2 unchanged."]
all_ok=True
for seed in ("7","0"):
    path=S59+f"/n1-snapshots/logs/run-gc-own-resume-seed{seed}.log"
    text=open(path,encoding="utf-8",errors="replace").read()
    m=re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", text, re.S)
    stdout=m.group(1) if m else text
    file_lines=text.splitlines()
    out_lines.append(f"\n## seed={seed} trace={path}")
    out_lines.append(f"trace_sha256={sha(path)}")
    found={}
    for label,marker in EVENTS:
        idx=stdout.find(marker)
        if idx<0:
            found[label]=None
            out_lines.append(f"event={label} marker={marker!r} ABSENT")
        else:
            # file line number: count newlines before stdout offset, offset by stdout header position in file
            base=text.find(stdout[:60]) if stdout else 0
            abspos=(base if base>=0 else 0)+idx
            lineno=text[:abspos].count("\n")+1
            line=file_lines[lineno-1] if 0<lineno<=len(file_lines) else ""
            found[label]=(lineno,idx)
            out_lines.append(f"event={label} marker={marker!r} file_line={lineno} stdout_index={idx}")
            out_lines.append(f"  line: {line}")
    rel=found["immediate_release"]; tramp=found["trampoline_return"]; wait=found["teardown_wait_returned"]; join=found["teardown_joined"]
    checks={
        "release_before_trampoline_return": bool(rel and tramp and rel[1]<tramp[1]),
        "release_before_teardown_wait_return": bool(rel and wait and rel[1]<wait[1]),
        "release_before_teardown_join": bool(rel and join and rel[1]<join[1]),
        "deferred_marker_absent": found["deferred_marker"] is None,
        "actual_handle_release_absent": found["actual_handle_release"] is None,
    }
    for k,v in checks.items():
        out_lines.append(f"check seed={seed} {k}={v}")
    ok=all(checks.values())
    all_ok=all_ok and ok
    out_lines.append(f"verdict seed={seed} early_release_order_proven={ok} (the n=1 rooted handle was freed before the trampoline returned and before the teardown attempt waited/joined; the corrected n=2 deferred markers are absent in this n=1 trace)")
out_lines.append(f"\nRESULT={'PASS' if all_ok else 'FAIL'} (both preserved n=1 traces show the actual early-release order; diagnostic only, predicate/candidate unchanged)")
open(LOG,"w",encoding="utf-8").write("\n".join(out_lines)+"\n")
print(f"readout written log={LOG} sha256={sha(LOG)} all_ok={all_ok}")
sys.exit(0 if all_ok else 1)
