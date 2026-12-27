#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 8 only (after ACT closure write).

Manifest: the status file, the Step 8 external-checkpoint copy logs under
rv1/logs/ (boundary log only if not already tracked), and every regular
file under step8/ excluding build/ and __pycache__/ (no compiled binaries,
no fixtures). Verifies before staging: worktree root, HEAD a00a3915…,
branch experiment/104-105-native-async, ACT-closed markers in status,
host/retrospective hashes, and a credential-pattern scan of manifest file
contents. Stages with `git add -f`, verifies the staged set equals the
manifest exactly, commits locally, and reports exit + new HEAD. No push,
no fetch, no remote/tracking changes, no tests.
"""
import hashlib
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
STEP8_REL = ".pdca/issue-104-105/rv1/step8"
LOGS_REL = ".pdca/issue-104-105/rv1/logs"
HEAD_BEFORE = "a00a39152ec8acb780f174b810626bc964515fc7"
HOST_SHA = "1e134196f877d4f2d2d5a35d4920c0e03ce1ddbec38c5bbf014abcc8e74c6b24"
MESSAGE = "issue-104-105 Step 8: accepted late uv_cancel refusal before callback (ACT closed)"
CRED_PATTERNS = [re.compile(p) for p in (
    r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}",
    r"xox[bpars]-[A-Za-z0-9-]{10,}",
)]


def git(args, check=True):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True, text=True)
    if check and p.returncode != 0:
        print(f"git {' '.join(args)} FAILED exit={p.returncode} stderr={p.stderr.strip()}")
        sys.exit(1)
    return p


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    assert git(["rev-parse", "--show-toplevel"]).stdout.strip() == WT
    assert git(["rev-parse", "HEAD"]).stdout.strip() == HEAD_BEFORE
    assert git(["branch", "--show-current"]).stdout.strip() == "experiment/104-105-native-async"

    status_text = open(os.path.join(WT, STATUS_REL)).read()
    for marker in ("Ретроспектива шага 8 завершена", "record: `completed`",
                   "Outcome (шаг 8): ACCEPTED", "retrospective-step8.md"):
        if marker not in status_text:
            print(f"HOLD: ACT closure marker missing in status: {marker}")
            return 1
    if sha(os.path.join(WT, STEP8_REL, "src/host.cpp")) != HOST_SHA:
        print("HOLD: host.cpp hash mismatch")
        return 1

    manifest = {STATUS_REL}
    tracked = set(git(["ls-files"]).stdout.split())
    for name in ("external-checkpoint-copy-boundary-step8.log",
                 "external-checkpoint-copy-freeze-step8.log"):
        rel = f"{LOGS_REL}/{name}"
        if rel not in tracked:
            manifest.add(rel)
    for dirpath, dirnames, filenames in os.walk(os.path.join(WT, STEP8_REL)):
        dirnames[:] = [d for d in dirnames if d not in ("build", "__pycache__")]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            if not os.path.isfile(full) or os.path.islink(full):
                continue
            manifest.add(os.path.relpath(full, WT).replace(os.sep, "/"))
    manifest = sorted(manifest)
    for rel in manifest:
        if "/build/" in rel or rel.endswith((".o", ".so", ".a")):
            print(f"HOLD: binary/build path in manifest: {rel}")
            return 1
        data = open(os.path.join(WT, rel), "rb").read()
        text = data.decode("utf-8", errors="ignore")
        for pat in CRED_PATTERNS:
            if pat.search(text):
                print(f"HOLD: credential pattern {pat.pattern} in {rel}")
                return 1
    print(f"manifest_count={len(manifest)}")
    for rel in manifest:
        print(f"  {rel} sha256={sha(os.path.join(WT, rel))}")

    # Nothing staged yet; ensure no pre-staged surprises.
    pre = git(["diff", "--cached", "--name-only"]).stdout.split()
    if pre:
        print(f"HOLD: pre-staged paths exist: {pre}")
        return 1
    git(["add", "-f", "--"] + manifest)
    staged = sorted(git(["diff", "--cached", "--name-only"]).stdout.split())
    if staged != manifest:
        print(f"HOLD: staged set != manifest\nstaged={staged}\nmanifest={manifest}")
        git(["reset", "-q"])
        return 1
    p = subprocess.run(["git", "commit", "-m", MESSAGE], cwd=WT,
                       capture_output=True, text=True)
    print(f"commit_exit={p.returncode}")
    print(p.stdout.strip())
    if p.returncode != 0:
        print(p.stderr.strip())
        return p.returncode
    new_head = git(["rev-parse", "HEAD"]).stdout.strip()
    committed = sorted(git(["show", "--name-only", "--format=", "HEAD"]).stdout.split())
    if committed != manifest:
        print(f"HOLD: committed set != manifest\ncommitted={committed}")
        return 1
    porcelain = git(["status", "--porcelain=v1"]).stdout
    print(f"new_head={new_head}")
    print(f"committed_count={len(committed)}")
    print(f"tracked_porcelain={'CLEAN' if porcelain.strip() == '' else porcelain!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
