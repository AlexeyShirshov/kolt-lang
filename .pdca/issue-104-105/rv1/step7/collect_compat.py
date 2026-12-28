#!/usr/bin/env python3
"""Step 7 compatibility comparisons (backward-compatible, in first packet).

Writes two logs: compat vs accepted Step 6 HEAD and cumulative task-start
comparison. Both are in-place git comparisons; no files/diffs copied, no
build/test rerun. Exit 0 iff every tracked touched path is confined to
.pdca/ and accepted Step 2-6 artifacts are unaltered vs HEAD.
"""
import datetime
import hashlib
import json
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
EXPECTED_HEAD = "69e34047f8ea742ac5f383f864d3717742fce75a"
TASK_START = "a35bd10c25993937e578e981adc92c2c908fc7a4"
STEP7 = WT + "/.pdca/issue-104-105/rv1/step7"
SKETCH = STEP7 + "/ir-text-sketch-104.md"
ALLOWED_PREFIXES = (".pdca/status/issue-104-105.md", ".pdca/issue-104-105/")


def git(args):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def names(out):
    return [ln.strip() for ln in out.splitlines() if ln.strip()]


def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rc_head, head, _ = git(["rev-parse", "HEAD"])
    head = head.strip()
    rc_status, status_out, _ = git(["status", "--porcelain=v1", "-uall"])
    status_paths = [ln[3:].strip().strip('"') for ln in status_out.splitlines() if len(ln) > 3]
    violations = [p for p in status_paths if not p.startswith(ALLOWED_PREFIXES)]
    diffs = {}
    for step in ("step2", "step3", "step4", "step5", "step6"):
        rc, out, _ = git(["diff", "--name-only", "HEAD", "--",
                          f".pdca/issue-104-105/rv1/{step}/"])
        diffs[step] = (rc, out)
    compat_log = STEP7 + "/logs/compat-step7.log"
    compat_ok = (rc_head == 0 and head == EXPECTED_HEAD and rc_status == 0
                 and not violations
                 and all(rc == 0 and out.strip() == "" for rc, out in diffs.values()))
    with open(compat_log, "w", encoding="utf-8") as fh:
        fh.write("# Step 7 existing-test compatibility comparison (backward-compatible)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\n")
        fh.write(f"head={head} (exit {rc_head}) expected={EXPECTED_HEAD}\n")
        fh.write("baseline=tree at HEAD 69e34047f8ea742ac5f383f864d3717742fce75a "
                 "(accepted Step 6); no existing test/product/build file changed; "
                 "accepted Step 2-6 artifacts unaltered\n")
        fh.write(f"git_status_exit={rc_status}\n")
        for step, (rc, out) in diffs.items():
            fh.write(f"git_diff_{step}_exit={rc} names={out!r}\n")
        fh.write("touched_paths=" + json.dumps(status_paths, indent=2) + "\n")
        fh.write(f"allowed_surface_violations={violations!r}\n")
        fh.write("existing_tests_run=not applicable: no existing test/product/build file changed; "
                 "documentary sketch only, no build/test run claimed (JDK/full gate not claimed)\n")
        fh.write(f"COMPAT_RESULT={'PASS' if compat_ok else 'FAIL'}\n")

    rc_type, type_out, _ = git(["cat-file", "-t", TASK_START])
    rc_log, log_out, _ = git(["log", "--format=%H %s", f"{TASK_START}..HEAD"])
    rc_committed, committed_out, _ = git(["diff", "--name-only", f"{TASK_START}..HEAD"])
    rc_worktree, worktree_out, _ = git(["diff", "--name-only", TASK_START])
    rc_uncommitted, uncommitted_out, _ = git(["diff", "--name-only", "HEAD"])
    rc_untracked, untracked_out, _ = git(["ls-files", "--others", "--exclude-standard"])
    rc_ignored, ignored_out, _ = git(["ls-files", "--others", "--ignored",
                                      "--exclude-standard", "--",
                                      ".pdca/issue-104-105/rv1/step7/"])
    committed, worktree, uncommitted = names(committed_out), names(worktree_out), names(uncommitted_out)
    untracked, ignored, commits = names(untracked_out), names(ignored_out), names(log_out)

    def bad(paths):
        return [p for p in paths if not p.startswith(ALLOWED_PREFIXES)]

    ts_ok = (all(rc == 0 for rc in (rc_head, rc_type, rc_log, rc_committed, rc_worktree,
                                    rc_uncommitted, rc_status, rc_untracked, rc_ignored))
             and head == EXPECTED_HEAD and type_out.strip() == "commit"
             and not bad(committed) and not bad(worktree) and not bad(uncommitted)
             and not bad(status_paths) and not untracked)
    ts_log = STEP7 + "/logs/task-start-compat-step7.log"
    with open(ts_log, "w", encoding="utf-8") as fh:
        fh.write("# Step 7 task-start compatibility comparison (cumulative, in first packet)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\n")
        fh.write("method=in-place git comparison in worktree (no copied diffs/products, no build/test rerun)\n")
        fh.write(f"worktree={WT}\nhead={head} expected={EXPECTED_HEAD} match={head == EXPECTED_HEAD}\n")
        fh.write(f"task_start={TASK_START} type={type_out.strip()!r} (exit {rc_type})\n")
        fh.write(f"cumulative_commits_count={len(commits)}\n")
        for c in commits:
            fh.write(f"  commit {c}\n")
        fh.write(f"candidate_sketch={SKETCH} sha256={sha(SKETCH)}\n")
        fh.write("coverage:\n")
        fh.write(f"  committed_delta_task_start_to_head: {len(committed)} paths, violations={bad(committed)!r}\n")
        fh.write(f"  worktree_vs_task_start_tracked: {len(worktree)} paths, violations={bad(worktree)!r}\n")
        fh.write(f"  uncommitted_tracked_vs_head: {len(uncommitted)} paths {uncommitted!r}, violations={bad(uncommitted)!r}\n")
        fh.write(f"  status_porcelain_paths: {len(status_paths)} paths, violations={bad(status_paths)!r}\n")
        fh.write(f"  untracked_nonignored: {len(untracked)} paths {untracked!r}\n")
        fh.write(f"  ignored_step7_candidate_inputs: {len(ignored)} paths (isolated .pdca surface)\n")
        fh.write("interpretation: every tracked delta is confined to .pdca/status + "
                 ".pdca/issue-104-105/; Step 7 deliverable is an ignored documentary "
                 "file under step7/ only; no existing test/product/build/public-contract "
                 "input changed.\n")
        fh.write(f"COMPAT_RESULT={'PASS' if ts_ok else 'FAIL'}\n")
        fh.write("note: existing tests not rerun (none changed; JDK/full gate not claimed)\n")
    print(f"compat_exit={0 if compat_ok else 1} task_start_exit={0 if ts_ok else 1} "
          f"head_match={head == EXPECTED_HEAD} committed_paths={len(committed)} "
          f"worktree_paths={len(worktree)} uncommitted={uncommitted!r} ignored_step7={len(ignored)} "
          f"violations={violations!r} logs={compat_log},{ts_log}")
    return 0 if (compat_ok and ts_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
