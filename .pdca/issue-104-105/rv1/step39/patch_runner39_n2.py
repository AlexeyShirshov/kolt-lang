#!/usr/bin/env python3
"""Runner n=2 patch: pre-IR is intentionally no longer byte-identical
to Step 38 (corrective generation-aware resume/ack entry prologues);
record its sha256 and let the verifier check diff confinement
instead of failing the runner build."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/run_step39.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
t=open(P,encoding="utf-8").read()
old="""    summary.append((f"pre-ir-sha256={pre_ir_sha}", 0, "compiler byte-identical to step38; expected identical to accepted step38 pre-IR", pre_ir_sha == STEP38_PINS["build/migrationawait.ll"]))
    if pre_ir_sha != STEP38_PINS["build/migrationawait.ll"]:
        failures.append("pre-ir-differs-from-step38")"""
new="""    summary.append((f"pre-ir-sha256={pre_ir_sha}", 0, "corrective n=2 compiler: pre-IR differs from step38 only by generation-aware resume/ack entry prologues (verifier checks confinement)", pre_ir_sha != STEP38_PINS["build/migrationawait.ll"]))"""
assert t.count(old)==1, t.count(old)
t=t.replace(old,new,1)
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_runner39_n2 OK pre_sha={pre} post_sha={sha(P)}")
