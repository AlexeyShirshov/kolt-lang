#!/usr/bin/env python3
"""Step 5 task-start compatibility comparison (in the first Step 5 packet,
not evidence-only-after-CHECK). Compares IN PLACE the full task-start
baseline SHA a35bd10c... to the frozen Step 5 candidate, covering:
  - cumulative tracked commits a35bd..HEAD (accepted Steps 1-4),
  - tracked worktree delta vs task-start and vs HEAD (uncommitted),
  - non-ignored untracked paths anywhere,
  - ignored candidate inputs under step5/ (isolated experiment surface).
No files/diffs copied, no product/build/test rerun, no status edit here.
Writes step5/logs/task-start-compat-step5.log; exit 0 iff no touched path
falls outside the allowed surface and no sensitive (test/src/build-config)
path is touched in any tracked list.
"""
import datetime
import hashlib
import json
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
TASK_START = "a35bd10c25993937e578e981adc92c2c908fc7a4"
EXPECTED_HEAD = "97d8bbfc6600cf5a7680fa0e2b5dfe0d4125f73f"
STEP5 = WT + "/.pdca/issue-104-105/rv1/step5"
HOST = STEP5 + "/src/host.cpp"
LOG = STEP5 + "/logs/task-start-compat-step5.log"
ALLOWED_PREFIXES = (".pdca/status/issue-104-105.md", ".pdca/issue-104-105/")
SENSITIVE_MARKERS = ("test", "src/", ".props", ".targets", ".csproj", ".sln",
                     "makefile", "directory.build", ".github/workflows/")


def git(args):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def classify(paths):
    violations = [p for p in paths if not p.startswith(ALLOWED_PREFIXES)]
    sensitive = [p for p in paths
                 if any(m in p.lower() for m in SENSITIVE_MARKERS)
                 and not p.startswith(".pdca/issue-104-105/")]
    return violations, sensitive


def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    records = []

    def run(label, args):
        rc, out, err = git(args)
        records.append((label, args, rc, out, err))
        return rc, out, err

    rc_head, head, _ = run("head", ["rev-parse", "HEAD"])
    head = head.strip()
    rc_type, type_out, _ = run("task_start_type", ["cat-file", "-t", TASK_START])
    rc_log, log_out, _ = run("cumulative_commits", ["log", "--format=%H %s", f"{TASK_START}..HEAD"])
    rc_committed, committed_out, _ = run("committed_delta_names", ["diff", "--name-only", f"{TASK_START}..HEAD"])
    rc_worktree, worktree_out, _ = run("worktree_vs_task_start_names", ["diff", "--name-only", TASK_START])
    rc_uncommitted, uncommitted_out, _ = run("uncommitted_vs_head_names", ["diff", "--name-only", "HEAD"])
    rc_status, status_out, _ = run("status_porcelain", ["status", "--porcelain=v1", "-uall"])
    rc_untracked, untracked_out, _ = run("untracked_nonignored", ["ls-files", "--others", "--exclude-standard"])
    rc_ignored, ignored_out, _ = run("ignored_step5_inputs", ["ls-files", "--others", "--ignored", "--exclude-standard", "--", ".pdca/issue-104-105/rv1/step5/"])
    rc_checkignore, checkignore_out, checkignore_err = run("check_ignore_host", ["check-ignore", "-v", "--", ".pdca/issue-104-105/rv1/step5/src/host.cpp"])

    def names(out):
        return [ln.strip() for ln in out.splitlines() if ln.strip()]

    committed = names(committed_out)
    worktree = names(worktree_out)
    uncommitted = names(uncommitted_out)
    status_paths = [ln[3:].strip().strip('"') for ln in status_out.splitlines() if len(ln) > 3]
    untracked = names(untracked_out)
    ignored = names(ignored_out)
    commits = names(log_out)

    cv, cs = classify(committed)
    wv, ws = classify(worktree)
    uv, us = classify(uncommitted)
    sv, ss = classify(status_paths)
    tv, ts = classify(untracked)

    host_sha = sha(HOST)
    git_exits_ok = all(rc == 0 for rc in (rc_head, rc_type, rc_log, rc_committed,
                                          rc_worktree, rc_uncommitted, rc_status,
                                          rc_untracked, rc_ignored))
    # git check-ignore: exit 0 = ignored (expected for step5 host), 1 = not ignored.
    checkignore_ok = rc_checkignore in (0, 1)
    ok = (git_exits_ok and checkignore_ok
          and head == EXPECTED_HEAD
          and type_out.strip() == "commit"
          and not (cv or wv or uv or sv or tv)
          and not (cs or ws or us or ss or ts))

    with open(LOG, "w") as fh:
        fh.write("# Step 5 task-start compatibility comparison (cumulative from task-start, in first packet)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\n")
        fh.write("method=in-place git comparison in worktree (no copied diffs/products, no build/test rerun):\n")
        fh.write("  cumulative commits + tracked committed delta (task-start..HEAD),\n")
        fh.write("  tracked worktree delta vs task-start and vs HEAD (uncommitted),\n")
        fh.write("  non-ignored untracked enumeration, ignored step5 candidate inputs enumeration.\n")
        fh.write(f"worktree={WT}\nhead={head} (exit {rc_head}) expected_head={EXPECTED_HEAD} match={head == EXPECTED_HEAD}\n")
        fh.write(f"task_start={TASK_START} type={type_out.strip()!r} (exit {rc_type})\n")
        fh.write(f"cumulative_commits_count={len(commits)}\n")
        for c in commits:
            fh.write(f"  commit {c}\n")
        fh.write(f"frozen_candidate_host={HOST} sha256={host_sha}\n")
        fh.write("coverage:\n")
        fh.write(f"  committed_delta_task_start_to_head: {len(committed)} paths, allowed_surface_violations={cv!r}, sensitive={cs!r}\n")
        fh.write(f"  worktree_vs_task_start_tracked: {len(worktree)} paths, allowed_surface_violations={wv!r}, sensitive={ws!r}\n")
        fh.write(f"  uncommitted_tracked_vs_head: {len(uncommitted)} paths {uncommitted!r}, allowed_surface_violations={uv!r}, sensitive={us!r}\n")
        fh.write(f"  status_porcelain_paths: {len(status_paths)} paths, allowed_surface_violations={sv!r}, sensitive={ss!r}\n")
        fh.write(f"  untracked_nonignored: {len(untracked)} paths {untracked!r}, allowed_surface_violations={tv!r}, sensitive={ts!r}\n")
        fh.write(f"  ignored_step5_candidate_inputs: {len(ignored)} paths (isolated .pdca experiment surface; cannot be built/referenced by tracked build files)\n")
        fh.write(f"  check_ignore_host_exit={rc_checkignore} out={checkignore_out.strip()!r} err={checkignore_err.strip()!r} (0=ignored as expected)\n")
        fh.write("interpretation: existing tests/fixtures/shared helpers/configuration/normal-build/public-contract inputs are the tracked tree outside .pdca/; every tracked delta list above (committed cumulative through accepted Step 4 HEAD 97d8bbfc… plus uncommitted Step 5 status) is confined to .pdca/status + .pdca/issue-104-105/, and Step 5 product inputs are ignored files under step5/ only.\n")
        fh.write(f"git_exits_ok={git_exits_ok} checkignore_ok={checkignore_ok}\n")
        fh.write("--- command records ---\n")
        for label, args, rc, out, err in records:
            fh.write(f"\n[{label}] git {' '.join(args)} -> exit {rc}\n")
            fh.write("stdout:\n" + (out if out else "(empty)\n"))
            if err:
                fh.write("stderr:\n" + err)
        fh.write(f"\nCOMPAT_RESULT={'PASS' if ok else 'FAIL'}\n")
        fh.write("note: existing tests not rerun (no existing test changed; isolated successor host only, JDK/full gate not claimed); this log is the bound cumulative comparison report for CHECK.\n")
    print(f"task_start_compat_exit={0 if ok else 1} head_match={head == EXPECTED_HEAD} "
          f"commits={len(commits)} committed_paths={len(committed)} worktree_paths={len(worktree)} "
          f"uncommitted={uncommitted!r} ignored_step5={len(ignored)} host_sha256={host_sha} log={LOG}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
