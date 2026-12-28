#!/usr/bin/env python3
"""Verifier-only fixes after preserved first pass (319/323, log in
logs/first-failed/verify-step59-firstpass.log sha256 c1ca7f26...):
(1) step35 host-gc-source-order anchored its GC.Collect search globally,
which now finds the step59 overlap Collect (earlier branch) before
HOST_GC_BEGIN -- anchor the search at HOST_GC_BEGIN (gcMode block);
(2) host-gcoverlap-mode expected exactly 2 Collect calls in host, but a
pre-existing third call site exists in the obtain control -- expect 3;
(3) own-summary-runs counted run=gc- which now also matches
run=gc-own-resume- -- count run=gc-seed for the step35 runs.
Candidate (host/runner/logs) unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/verify_step59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="e4fc7cd3b75c0820e3a540a7531aa8ced460f93249ad4764ae2e11ce54832eb2", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep('_i_gcoll = host.find("GC.Collect(2, GCCollectionMode.Forced, true, true)")',
    '_i_gcoll = host.find("GC.Collect(2, GCCollectionMode.Forced, true, true)", _i_gb)')
rep('and host.count("GC.Collect(2, GCCollectionMode.Forced, true, true)") == 2',
    'and host.count("GC.Collect(2, GCCollectionMode.Forced, true, true)") == 3')
rep('check("own-summary-runs", cancel_summary.count("run=gc-own-resume-") == 2\n      and cancel_summary.count("run=gc-") == 2',
    'check("own-summary-runs", cancel_summary.count("run=gc-own-resume-") == 2\n      and cancel_summary.count("run=gc-seed") == 2')
open(P,"w",encoding="utf-8").write(t)
print(f"fixed verifier pre={pre} post={sha(P)}")
