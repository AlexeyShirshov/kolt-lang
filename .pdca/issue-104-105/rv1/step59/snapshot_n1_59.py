#!/usr/bin/env python3
"""Preserve Step 59 n=1 candidate/evidence BEFORE substantive correction
(confirmed defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end).
Copies host/compiler/bridge/runner/verify/predicate/observation/do-report/
packet/ready/check-report and both gc-own traces + verify/compat logs."""
import datetime, hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S59=WT+"/.pdca/issue-104-105/rv1/step59"
DST=S59+"/n1-snapshots"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
FILES=[
 "host/Program.cs","compiler/kolt_own_native.py","bridge/bridge.c",
 "run_step59.py","verify_step59.py","own_predicate59.py","collect_compat59.py",
 "observation-step59.md","do-report-step59.md",
 "check-packet-step59-pending-attestation.md","check-receipt-step59-ready.md",
 "make_ready59.py","build_packet59.py","freeze_status59.py","copy_checkpoint_freeze59.py",
 "check-report-step59-r1.md",
 "logs/run-gc-own-resume-seed7.log","logs/run-gc-own-resume-seed0.log",
 "logs/run-own-resume-seed7.log","logs/own-summary.log","logs/regression-own-summary.log",
 "logs/verify-step59.log","logs/compat-step59.log","logs/task-start-compat-step59.log",
 "logs/first-failed/verify-step59-firstpass.log",
 "logs/external-checkpoint-copy-freeze-step59.log",
]
os.makedirs(DST,exist_ok=True)
lines=[f"# step59 n1 snapshots (before corrective n=2) recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}"]
for rel in FILES:
    s=os.path.join(S59,rel); d=os.path.join(DST,rel)
    assert os.path.isfile(s), rel
    os.makedirs(os.path.dirname(d),exist_ok=True)
    shutil.copyfile(s,d)
    assert sha(s)==sha(d), rel
    lines.append(f"{rel} sha256={sha(d)} size={os.path.getsize(d)}")
man=os.path.join(DST,"manifest.log")
open(man,"w",encoding="utf-8").write("\n".join(lines)+"\n")
print(f"snapshot done files={len(FILES)} manifest_sha256={sha(man)} size={os.path.getsize(man)}")
