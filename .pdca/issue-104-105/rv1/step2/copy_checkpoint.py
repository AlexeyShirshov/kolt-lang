#!/usr/bin/env python3
"""Freeze checkpoint refresh: copy final status to the designated external
path only, with evidence (argv/exit/paths/UTC/hashes/identity) in
../logs/external-checkpoint-copy-freeze-step2.log. No status edit here."""
import datetime
import hashlib
import os
import subprocess
import sys

SRC = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md"
DST = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
LOG = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step2.log"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else "ABSENT"


def git(args):
    p = subprocess.run(["git"] + args, capture_output=True, text=True,
                       cwd="/home/alex/sources/kolt-lang-worktrees/issue-104-105")
    return p.returncode, p.stdout.strip()


def main():
    pre_src, pre_dst = sha(SRC), sha(DST)
    head_rc, head = git(["rev-parse", "HEAD"])
    br_rc, branch = git(["branch", "--show-current"])
    argv = ["cp", SRC, DST]
    proc = subprocess.run(argv, capture_output=True, text=True)
    utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    post_src, post_dst = sha(SRC), sha(DST)
    cmp_rc = 0 if pre_src == pre_dst else None
    same = post_src == post_dst and os.path.getsize(SRC) == os.path.getsize(DST)
    with open(LOG, "w") as fh:
        fh.write("step2 freeze checkpoint copy — evidence record\n")
        fh.write(f"source:      {SRC}\n")
        fh.write(f"destination: {DST}\n")
        fh.write("mode: copy (overwrite; designated external path only)\n")
        fh.write(f"HEAD (verified pre-copy): {head} (git exit {head_rc})\n")
        fh.write(f"branch: {branch} (git exit {br_rc})\n")
        fh.write(f"pre-copy source sha256:      {pre_src}\n")
        fh.write(f"pre-copy destination sha256: {pre_dst}\n")
        fh.write(f"copy command: {' '.join(argv)}\n")
        fh.write(f"copy exit: {proc.returncode}\n")
        fh.write(f"UTC timestamp (observed immediately after copy in same run): {utc}\n")
        fh.write(f"post-copy sha256 source:      {post_src}\n")
        fh.write(f"post-copy sha256 destination: {post_dst}\n")
        fh.write(f"sizes: source={os.path.getsize(SRC)} destination={os.path.getsize(DST)}\n")
        fh.write(f"hashes equal post-copy: {'yes' if same else 'NO'}\n")
        fh.write("authorization: standing primary designation for this exact external path "
                 "(boundary attestation message); each refresh still needs fresh primary "
                 "pair verification + attestation before reliance\n")
        fh.write("attestation: PENDING fresh primary independent comparison of this freeze pair; "
                 "status kept byte-identical pending attestation (no status modification after copy)\n")
        fh.write("scope: freeze copy only — no other external writes, no commit/push/PR/publication\n")
    print(f"copy_exit={proc.returncode} equal={same} src_sha256={post_src} log={LOG}")
    return 0 if (proc.returncode == 0 and same) else 1


if __name__ == "__main__":
    sys.exit(main())
