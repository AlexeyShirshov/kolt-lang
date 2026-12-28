#!/usr/bin/env python3
"""Evidence-round-1 checkpoint refresh for Step 6: copy the final status to
the designated external path only, with evidence (cp/cmp exits, both hashes,
sizes/mtimes, UTC, HEAD/branch) in
../logs/external-checkpoint-copy-evidence-round1-step6.log.
No status edit here; run AFTER the final status write and edit nothing after.
The frozen copy_checkpoint.py from the freeze is intentionally untouched."""
import datetime
import hashlib
import os
import subprocess
import sys

SRC = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md"
DST = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
LOG = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round1-step6.log"
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else "ABSENT"


def git(args):
    p = subprocess.run(["git"] + args, capture_output=True, text=True, cwd=WT)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def mtime(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if os.path.exists(p) else "ABSENT"


def main():
    pre_utc = utc_now()
    pre_src, pre_dst = sha(SRC), sha(DST)
    head_rc, head, head_err = git(["rev-parse", "HEAD"])
    br_rc, branch, br_err = git(["branch", "--show-current"])
    cp_argv = ["cp", SRC, DST]
    cp = subprocess.run(cp_argv, capture_output=True, text=True)
    post_utc = utc_now()
    post_src, post_dst = sha(SRC), sha(DST)
    cmp_argv = ["cmp", SRC, DST]
    cmp_p = subprocess.run(cmp_argv, capture_output=True, text=True)
    same = post_src == post_dst and os.path.getsize(SRC) == os.path.getsize(DST)
    with open(LOG, "w") as fh:
        fh.write("step6 evidence-round1 checkpoint copy — evidence record\n")
        fh.write(f"source:      {SRC}\n")
        fh.write(f"destination: {DST}\n")
        fh.write("mode: copy (overwrite; designated external path only)\n")
        fh.write(f"HEAD (verified pre-copy): {head} (git exit {head_rc})\n")
        fh.write(f"branch: {branch} (git exit {br_rc})\n")
        fh.write(f"pre-copy UTC: {pre_utc}\n")
        fh.write(f"pre-copy source sha256:      {pre_src}\n")
        fh.write(f"pre-copy destination sha256: {pre_dst}\n")
        fh.write(f"copy command: {' '.join(cp_argv)}\n")
        fh.write(f"copy exit: {cp.returncode}\n")
        fh.write(f"copy stdout: {cp.stdout!r} stderr: {cp.stderr!r}\n")
        fh.write(f"post-copy UTC: {post_utc}\n")
        fh.write(f"cmp command: {' '.join(cmp_argv)}\n")
        fh.write(f"cmp exit: {cmp_p.returncode}\n")
        fh.write(f"cmp stdout: {cmp_p.stdout!r} stderr: {cmp_p.stderr!r}\n")
        fh.write(f"post-copy sha256 source:      {post_src}\n")
        fh.write(f"post-copy sha256 destination: {post_dst}\n")
        fh.write(f"sizes: source={os.path.getsize(SRC)} destination={os.path.getsize(DST)}\n")
        fh.write(f"mtimes UTC: source={mtime(SRC)} destination={mtime(DST)}\n")
        fh.write(f"hashes equal post-copy: {'yes' if same else 'NO'}\n")
        fh.write(f"cmp exit 0 and hashes equal: {'yes' if (cmp_p.returncode == 0 and same) else 'NO'}\n")
        fh.write("authorization: standing primary designation for this exact external path "
                 "(boundary attestation); each refresh needs fresh primary pair "
                 "verification + attestation before reliance\n")
        fh.write("attestation: PENDING fresh primary independent comparison of this evidence pair; "
                 "status kept byte-identical pending attestation (no status modification after copy)\n")
        fh.write("scope: evidence-round1 copy only — no other external writes, no commit/push/PR/publication\n")
    print(f"copy_exit={cp.returncode} cmp_exit={cmp_p.returncode} equal={same} "
          f"src_sha256={post_src} dst_sha256={post_dst} log={LOG}")
    return 0 if (cp.returncode == 0 and cmp_p.returncode == 0 and same) else 1


if __name__ == "__main__":
    sys.exit(main())
