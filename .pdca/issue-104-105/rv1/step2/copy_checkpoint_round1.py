#!/usr/bin/env python3
"""Evidence-round1 checkpoint refresh: copy final status to the designated
external path only; evidence (cp argv/exit, cmp exit, paths, UTC, both
hashes, HEAD/branch) to ../logs/external-checkpoint-copy-evidence-round1-step2.log.
No status edit here."""
import datetime
import hashlib
import os
import subprocess
import sys

SRC = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md"
DST = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
LOG = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round1-step2.log"
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else "ABSENT"


def git(args):
    p = subprocess.run(["git"] + args, capture_output=True, text=True, cwd=WT)
    return p.returncode, p.stdout.strip()


def main():
    pre_src, pre_dst = sha(SRC), sha(DST)
    head_rc, head = git(["rev-parse", "HEAD"])
    br_rc, branch = git(["branch", "--show-current"])
    cp = subprocess.run(["cp", SRC, DST], capture_output=True, text=True)
    utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cmp_proc = subprocess.run(["cmp", SRC, DST], capture_output=True, text=True)
    post_src, post_dst = sha(SRC), sha(DST)
    with open(LOG, "w") as fh:
        fh.write("step2 evidence-round1 checkpoint copy — evidence record (supersedes attested pair 393c63df…4016d for reliance)\n")
        fh.write(f"source:      {SRC}\n")
        fh.write(f"destination: {DST}\n")
        fh.write("mode: copy (overwrite; designated external path only)\n")
        fh.write(f"HEAD (verified pre-copy): {head} (git exit {head_rc})\n")
        fh.write(f"branch: {branch} (git exit {br_rc})\n")
        fh.write(f"pre-copy source sha256:      {pre_src}\n")
        fh.write(f"pre-copy destination sha256: {pre_dst}\n")
        fh.write(f"copy command: cp {SRC} {DST}\n")
        fh.write(f"copy exit: {cp.returncode}\n")
        fh.write(f"UTC timestamp (observed immediately after copy in same run): {utc}\n")
        fh.write(f"post-copy sha256 source:      {post_src}\n")
        fh.write(f"post-copy sha256 destination: {post_dst}\n")
        fh.write(f"sizes: source={os.path.getsize(SRC)} destination={os.path.getsize(DST)}\n")
        fh.write(f"cmp command: cmp {SRC} {DST}\n")
        fh.write(f"cmp exit: {cmp_proc.returncode}\n")
        fh.write("authorization: standing primary designation for this exact external path; "
                 "each refresh still needs fresh primary pair verification + attestation before reliance\n")
        fh.write("attestation: PENDING fresh primary independent comparison of this round-1 pair; "
                 "status kept byte-identical pending attestation (no status modification after copy)\n")
        fh.write("scope: evidence-round1 freeze copy only — no other external writes, no product/test/commit/push/PR/publication\n")
    ok = cp.returncode == 0 and cmp_proc.returncode == 0 and post_src == post_dst
    print(f"copy_exit={cp.returncode} cmp_exit={cmp_proc.returncode} src_sha256={post_src} log={LOG}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
