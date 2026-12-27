#!/usr/bin/env python3
"""Existing-test compatibility comparison for Step 8 (backward-compatible).

Baseline = tree at accepted Step 7 (HEAD a00a39152ec8acb780f174b810626bc964515fc7).
This step adds isolated files under step8/ and edits only the status file;
it must touch no existing test, production, or normal-build file, and must
not alter the accepted Step 2, Step 3, Step 4, Step 5, Step 6 or Step 7 artifacts.
Writes logs/compat-step8.log and exits 0 iff the touched set is confined
to the allowed surface (.pdca/status/issue-104-105.md, step8/**) and the
git diffs over step2/, step3/, step4/ and step5/ are empty (step6/step7 artifacts are tracked/committed at HEAD and covered by
the task-start cumulative comparison).
"""
import datetime
import json
import subprocess
import sys

ALLOWED_PREFIXES = (".pdca/status/issue-104-105.md", ".pdca/issue-104-105/rv1/step8/")


def git(args):
    p = subprocess.run(["git"] + args, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rc_head, head, _ = git(["rev-parse", "HEAD"])
    rc_status, status, _ = git(["status", "--porcelain=v1", "-uall"])
    rc_diff, diff_names, _ = git(["diff", "--name-only", "HEAD"])
    paths = []
    for line in status.splitlines():
        paths.append(line[3:].strip().strip('"'))
    violations = [p for p in paths if not p.startswith(ALLOWED_PREFIXES)]
    test_touches = [p for p in paths if "test" in p.lower() or p.startswith("src/")]
    rc_step2, step2_diff, _ = git(["diff", "--name-only", "HEAD", "--",
                                   ".pdca/issue-104-105/rv1/step2/"])
    rc_step3, step3_diff, _ = git(["diff", "--name-only", "HEAD", "--",
                                   ".pdca/issue-104-105/rv1/step3/"])
    rc_step4, step4_diff, _ = git(["diff", "--name-only", "HEAD", "--",
                                   ".pdca/issue-104-105/rv1/step4/"])
    rc_step5, step5_diff, _ = git(["diff", "--name-only", "HEAD", "--",
                                   ".pdca/issue-104-105/rv1/step5/"])
    log_path = ".pdca/issue-104-105/rv1/step8/logs/compat-step8.log"
    ok = (rc_head == 0 and rc_status == 0 and rc_diff == 0 and not violations
          and not test_touches and rc_step2 == 0 and step2_diff.strip() == ""
          and rc_step3 == 0 and step3_diff.strip() == ""
          and rc_step4 == 0 and step4_diff.strip() == ""
          and rc_step5 == 0 and step5_diff.strip() == "")
    with open(log_path, "w") as fh:
        fh.write("# Step 8 existing-test compatibility comparison (backward-compatible)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\n")
        fh.write(f"head={head.strip()} (exit {rc_head})\n")
        fh.write("baseline=tree at HEAD a00a39152ec8acb780f174b810626bc964515fc7 "
                 "(accepted Step 7); no existing test edited/deleted/skipped/weakened; "
                 "accepted Step 2-7 artifacts unaltered\n")
        fh.write(f"git_status_exit={rc_status}\ngit_diff_name_only_exit={rc_diff}\n")
        fh.write(f"git_diff_step2_exit={rc_step2} git_diff_step2_names={step2_diff!r}\n")
        fh.write(f"git_diff_step3_exit={rc_step3} git_diff_step3_names={step3_diff!r}\n")
        fh.write(f"git_diff_step4_exit={rc_step4} git_diff_step4_names={step4_diff!r}\n")
        fh.write(f"git_diff_step5_exit={rc_step5} git_diff_step5_names={step5_diff!r}\n")
        fh.write("touched_paths=" + json.dumps(paths, indent=2) + "\n")
        fh.write(f"diff_name_only_HEAD={diff_names!r}\n")
        fh.write(f"allowed_surface_violations={violations!r}\n")
        fh.write(f"existing_test_or_src_touches={test_touches!r}\n")
        fh.write("existing_tests_run=not applicable: no existing test file changed; "
                 "isolated successor host exercised by step8 runner only (no JDK/full gate claimed)\n")
        fh.write(f"COMPAT_RESULT={'PASS' if ok else 'FAIL'}\n")
    print(f"compat_exit={0 if ok else 1} touched={len(paths)} violations={violations} log={log_path}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
