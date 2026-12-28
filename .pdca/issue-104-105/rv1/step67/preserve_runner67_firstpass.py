#!/usr/bin/env python3
"""Preserve step67 runner first pass: exit 1, NameError STEP66 is not
defined at run_step67.py line 261 (env inventory logs written, no build/run
logs yet; adapt_runner67.py STEP66-var insertion anchor missed because the
step65 path never contained step66). Candidate fixture/host/compiler files
unchanged by the failure; fix confined to adapt_runner67.py + runner."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S67=WT+"/.pdca/issue-104-105/rv1/step67"
LOGS=S67+"/logs"
DST=LOGS+"/first-failed-runner"
os.makedirs(DST,exist_ok=True)
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
for fn in sorted(os.listdir(LOGS)):
    p=os.path.join(LOGS,fn)
    if os.path.isfile(p) and fn.endswith(".log"):
        shutil.copyfile(p, os.path.join(DST,fn))
        print(f"preserved {fn} sha256={sha(p)}")
note=( "# step67 runner first pass (preserved verbatim)\n"
       "exit=1\n"
       "failure: NameError: name 'STEP66' is not defined (run_step67.py line 261, step66-pin list)\n"
       "cause: adapt_runner67.py STEP66 variable insertion missed (step65 path contains no step66 substring)\n"
       "fix: adapt_runner67.py adds STEP66 after the STEP65 line; runner restored from accepted step66 copy and re-adapted\n"
       "candidate fixture/host/compiler/bridge files unchanged by this failure (no build/run logs produced)\n")
open(os.path.join(DST,"firstpass-note.log"),"w",encoding="utf-8").write(note)
print("firstpass-note.log written")
