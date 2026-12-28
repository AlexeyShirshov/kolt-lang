#!/usr/bin/env python3
"""Step 63 verifier dev fix (candidate behavior/logs unchanged):
1) preserve the actual first verifier pass (181/183) verbatim into
   logs/first-failed/verify-step63-firstpass.log;
2) correct predicate-receipts expected reject count 18 -> 19
   (6 accept / 19 reject = 25 predicate cases in the runner list;
   regression-fault-summary.log grep exit=1 count was 19).
The sole other first-pass failure was first-verifier-pass-preserved
itself (snapshot did not exist yet), resolved by (1)."""
import os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S=WT+"/.pdca/issue-104-105/rv1/step63"
os.makedirs(S+"/logs/first-failed",exist_ok=True)
src=S+"/logs/verify-step63.log"; dst=S+"/logs/first-failed/verify-step63-firstpass.log"
assert os.path.isfile(src) and "181/183" in open(src,encoding="utf-8").read()
shutil.copyfile(src,dst)
print(f"preserved firstpass -> {dst}")
P=S+"/verify_step63.py"
t=open(P,encoding="utf-8").read()
old='check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 18'
assert old in t
t=t.replace(old,'check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 19',1)
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("verifier predicate count fixed 18->19")
