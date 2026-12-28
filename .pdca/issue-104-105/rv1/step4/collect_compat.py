#!/usr/bin/env python3
"""Existing-test compatibility comparison for Step 4 (backward-compatible).

Baseline = tree at accepted Step 3 (HEAD 83dc1f64040ede00752b1e07b152854bc115a68f).
This step adds isolated files under step4/ and edits only the status file;
it must touch no existing test, production, or normal-build file, and must
not alter the accepted Step 2 or Step 3 artifacts.
Writes logs/compat-step4.log and exits 0 iff the touched set is confined
to the allowed surface (.pdca/status/issue-104-105.md, step4/**) and the
git diffs over step2/ and step3/ are empty.
"""
import datetime
import json
import subprocess
import sys

ALLOWED_PREFIXES = (".pdca/status/issue-104-105.md", ".pdca/issue-104-105/rv1/step4/")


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
    log_path = ".pdca/issue-104-105/rv1/step4/logs/compat-step4.log"
    ok = (rc_head == 0 and rc_status == 0 and rc_diff == 0 and not violations
          and not test_touches and rc_step2 == 0 and step2_diff.strip() == ""
          and rc_step3 == 0 and step3_diff.strip() == "")
    with open(log_path, "w") as fh:
        fh.write("# Step 4 existing-test compatibility comparison (backward-compatible)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\n")
        fh.write(f"head={head.strip()} (exit {rc_head})\n")
        fh.write("baseline=tree at HEAD 83dc1f64040ede00752b1e07b152854bc115a68f "
                 "(accepted Step 3); no existing test edited/deleted/skipped/weakened; "
                 "accepted Step 2 and Step 3 artifacts unaltered\n")
        fh.write(f"git_status_exit={rc_status}\ngit_diff_name_only_exit={rc_diff}\n")
        fh.write(f"git_diff_step2_exit={rc_step2} git_diff_step2_names={step2_diff!r}\n")
        fh.write(f"git_diff_step3_exit={rc_step3} git_diff_step3_names={step3_diff!r}\n")
        fh.write("touched_paths=" + json.dumps(paths, indent=2) + "\n")
        fh.write(f"diff_name_only_HEAD={diff_names!r}\n")
        fh.write(f"allowed_surface_violations={violations!r}\n")
        fh.write(f"existing_test_or_src_touches={test_touches!r}\n")
        fh.write("existing_tests_run=not applicable: no existing test file changed; "
                 "isolated successor host exercised by step4 runner only (no JDK/full gate claimed)\n")
        fh.write(f"COMPAT_RESULT={'PASS' if ok else 'FAIL'}\n")
    print(f"compat_exit={0 if ok else 1} touched={len(paths)} violations={violations} log={log_path}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
