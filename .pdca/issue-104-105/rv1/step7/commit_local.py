#!/usr/bin/env python3
"""Step 7 LOCAL autocommit (accepted paths only).

Verifies HEAD/branch/candidate hashes, builds the exact manifest
(status + plan-step7 + 4 rv1/logs checkpoint logs + step7/** text files),
force-adds only that manifest, checks the staged set equals the manifest,
commits locally on experiment/104-105-native-async, and prints manifest
sha256 values, commit exit and the new HEAD. No push/PR/publication, no
status edit, no unrelated files, no binaries (extension allowlist enforced).
"""
import hashlib
import os
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
EXPECTED_HEAD = "69e34047f8ea742ac5f383f864d3717742fce75a"
EXPECTED_SKETCH = "62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3"
EXPECTED_RETRO = "d8d753e64d8cae92322f820388a71c4874c297b77a0ec39d8da977b65cc5bb4e"
EXPECTED_PLAN = "aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352"
STEP7_REL = ".pdca/issue-104-105/rv1/step7"
ALLOWED_EXT = {".md", ".py", ".log"}
MSG = "issue-104-105 Step 7: accepted annotated pre-lowering IR sketch (ACT closed)"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def git(args, check=True):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True, text=True)
    if check and p.returncode != 0:
        print(f"GIT FAIL {args}: exit={p.returncode} stdout={p.stdout!r} stderr={p.stderr!r}", file=sys.stderr)
        sys.exit(1)
    return p


def main():
    head = git(["rev-parse", "HEAD"]).stdout.strip()
    branch = git(["branch", "--show-current"]).stdout.strip()
    assert head == EXPECTED_HEAD, head
    assert branch == "experiment/104-105-native-async", branch
    assert sha(os.path.join(WT, STEP7_REL, "ir-text-sketch-104.md")) == EXPECTED_SKETCH
    assert sha(os.path.join(WT, STEP7_REL, "retrospective-step7.md")) == EXPECTED_RETRO
    assert sha(os.path.join(WT, ".pdca/issue-104-105/rv1/plan-step7-boundary.md")) == EXPECTED_PLAN
    st = git(["status", "--porcelain=v1"]).stdout
    tracked = [ln[3:].strip() for ln in st.splitlines() if len(ln) > 3]
    # Either the pre-stage state (only status modified) or a rerun after a
    # previous failed attempt (manifest already staged) is acceptable; the
    # exact staged-set equality below is the binding manifest check.
    assert tracked == [".pdca/status/issue-104-105.md"] or all(
        p == ".pdca/status/issue-104-105.md" or p.startswith(".pdca/issue-104-105/rv1/")
        for p in tracked), tracked

    manifest = [
        ".pdca/status/issue-104-105.md",
        ".pdca/issue-104-105/rv1/plan-step7-boundary.md",
        ".pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step7.log",
        ".pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step7.log",
        ".pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round1-step7.log",
        ".pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round2-step7.log",
    ]
    step7_files = []
    for dirpath, _dirs, names in os.walk(os.path.join(WT, STEP7_REL)):
        for n in sorted(names):
            rel = os.path.relpath(os.path.join(dirpath, n), WT)
            ext = os.path.splitext(n)[1]
            assert ext in ALLOWED_EXT, (rel, ext)
            step7_files.append(rel)
    manifest += sorted(step7_files)
    assert len(manifest) == len(set(manifest)), "duplicate manifest paths"
    for rel in manifest:
        assert os.path.isfile(os.path.join(WT, rel)), rel
    print(f"manifest_count={len(manifest)} head_before={head} branch={branch}")
    for rel in manifest:
        print(f"  {rel} sha256={sha(os.path.join(WT, rel))}")

    add = git(["add", "-f", "--"] + manifest)
    staged = [ln.strip() for ln in git(["diff", "--cached", "--name-only"]).stdout.splitlines() if ln.strip()]
    assert sorted(staged) == sorted(manifest), (staged, manifest)
    print(f"staged_matches_manifest=True staged_count={len(staged)} add_exit={add.returncode}")

    commit = git(["commit", "-m", MSG], check=False)
    print(f"commit_exit={commit.returncode}")
    print(f"commit_stdout={commit.stdout.strip()!r}")
    print(f"commit_stderr={commit.stderr.strip()!r}")
    if commit.returncode != 0:
        return 1
    new_head = git(["rev-parse", "HEAD"]).stdout.strip()
    status_after = git(["status", "--porcelain=v1"]).stdout
    branch_after = git(["status", "--short", "--branch"]).stdout.strip().splitlines()[0]
    print(f"new_head={new_head}")
    print(f"status_after_porcelain={status_after!r} (empty=clean tracked tree)")
    print(f"branch_line={branch_after}")
    print(f"show_stat:")
    print(git(["show", "--stat", "--oneline", "HEAD"]).stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
