#!/usr/bin/env python3
"""Round1 freeze checkpoint copy (standing designated external path only):
status -> external, log cp/cmp exits, full hash pair, sizes, UTC, HEAD/branch.
Status is NOT modified after this copy in this dispatch."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
LOG = WT + "/.pdca/issue-104-105/rv1/step58/evidence-round1/logs/external-checkpoint-copy-freeze58-round1.log"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
pre = sha(STATUS)
cp = subprocess.run(["cp", "-v", STATUS, EXT], capture_output=True, text=True)
cmp_rc = subprocess.run(["cmp", STATUS, EXT]).returncode
post = sha(STATUS)
lines = [f"utc={NOW}", f"argv_cp=cp -v {STATUS} {EXT}", f"src={STATUS}", f"dst={EXT}",
         f"cp_exit={cp.returncode}", f"cp_stdout={cp.stdout.strip()}", f"cmp_exit={cmp_rc}",
         f"sha_src={post}", f"sha_dst={sha(EXT)}", f"sha_src_pre_copy={pre}",
         f"size_src={os.path.getsize(STATUS)}", f"size_dst={os.path.getsize(EXT)}",
         f"head={head}", f"branch={br}", "status_unchanged_after_copy=true"]
os.makedirs(os.path.dirname(LOG), exist_ok=True)
open(LOG, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
assert cp.returncode == 0 and cmp_rc == 0 and post == sha(EXT) == pre
