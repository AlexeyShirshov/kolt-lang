#!/usr/bin/env python3
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S=WT+"/.pdca/issue-104-105/rv1/step36"
def sha(p):
    return hashlib.sha256(open(p,"rb").read()).hexdigest() if os.path.isfile(p) else "MISSING"
paths=[
 "compiler/kolt_own_native.py","bridge/bridge.c","host/Program.cs",
 "fixture-cancel/Reader.cs","fixture-race/Reader.cs","own_predicate36.py",
 "run_step36.py","verify_step36.py","scaffold36.py","adapt_runner36.py",
 "adapt_verify36.py","adapt_compat36.py","collect_compat36.py","fix_predicate36.py","open_status36.py",
 "samples/migrationawait.kolt",
 "build/migrationawait.ll","build/migrationawait-lowered.ll","build/migrationawait.o",
 "build/libownawait.so","build/metadata-descriptor.json","build/ownawait-capability.json",
 "logs/own-summary.log","logs/regression-own-summary.log","logs/sensitivity-summary.log",
 "logs/int-summary.log","logs/unsupported-summary.log","logs/metadata-blob-compare.log",
 "logs/artifact-manifest.log","logs/verify-step36.log","logs/compat-step36.log",
 "logs/task-start-compat-step36.log","logs/first-failed/verify-step36-firstpass.log",
 "logs/run-own-resume-seed7.log","logs/run-own-resume-seed0.log",
 "logs/run-own-teardown-seed7.log","logs/run-own-teardown-seed0.log",
 "logs/run-gc-seed7.log","logs/run-gc-seed0.log","logs/run-late-seed7.log",
 "logs/run-cancel-seed7.log","logs/run-faultreg-seed7.log","logs/run-after-seed7.log",
 "logs/run-race-success-seed7.log","logs/run-race-cancel-seed7.log",
 "logs/run-fastcompleted-001.log","logs/run-obtain-001.log",
 "logs/first-failed/runner1/own-summary.log",
 "logs/first-failed/runner1/regression-own-summary.log",
]
out=[]
for rel in paths:
    p=os.path.join(S,rel)
    sz=os.path.getsize(p) if os.path.isfile(p) else 0
    out.append(f"{rel} sha256={sha(p)} size={sz}")
open(S+"/logs/hashes-step36.log","w",encoding="utf-8").write("\n".join(out)+"\n")
print("\n".join(out))
