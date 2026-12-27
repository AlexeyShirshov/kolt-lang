#!/usr/bin/env python3
"""Freeze checkpoint copy n=2 (standing designated external path only):
status -> external, log cp/cmp exits, full hash pair, sizes, UTC, HEAD/branch.
Status is NOT modified after this copy in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
LOG=WT+"/.pdca/issue-104-105/rv1/step41/logs/external-checkpoint-copy-freeze-step41-n2.log"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
cp=subprocess.run(["cp",STATUS,EXT]).returncode
cmp_rc=subprocess.run(["cmp",STATUS,EXT]).returncode
lines=[f"utc={NOW}",f"src={STATUS}",f"dst={EXT}",f"cp_exit={cp}",f"cmp_exit={cmp_rc}",
 f"sha_src={sha(STATUS)}",f"sha_dst={sha(EXT)}",
 f"size_src={os.path.getsize(STATUS)}",f"size_dst={os.path.getsize(EXT)}",
 f"head={head}",f"branch={br}","status_unchanged_after_copy=true"]
os.makedirs(os.path.dirname(LOG),exist_ok=True)
open(LOG,"w",encoding="utf-8").write("\n".join(lines)+"\n")
print("\n".join(lines))
assert cp==0 and cmp_rc==0 and sha(STATUS)==sha(EXT)
