#!/usr/bin/env python3
"""Existing-test compatibility comparison for Step 2 (backward-compatible).

Baseline = tests/files present at task start (HEAD f9232616a...).
This step adds isolated files under step2/ and edits only the status file;
it must touch no existing test, production, or normal-build file.
Writes logs/compat-step2.log and exits 0 iff the touched set is confined
to the allowed surface (.pdca/status/issue-104-105.md, step2/**).
"""
import datetime
import json
import subprocess
import sys

ALLOWED_PREFIXES = (".pdca/status/issue-104-105.md", ".pdca/issue-104-105/rv1/step2/")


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
    log_path = ".pdca/issue-104-105/rv1/step2/logs/compat-step2.log"
    ok = rc_head == 0 and rc_status == 0 and rc_diff == 0 and not violations and not test_touches
    with open(log_path, "w") as fh:
        fh.write("# Step 2 existing-test compatibility comparison (backward-compatible)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\n")
        fh.write(f"head={head.strip()} (exit {rc_head})\n")
        fh.write("baseline=tree at HEAD f9232616a2cf2a795f57e41c740aa4852e8f171a "
                 "(accepted Step 1); no existing test edited/deleted/skipped/weakened\n")
        fh.write(f"git_status_exit={rc_status}\ngit_diff_name_only_exit={rc_diff}\n")
        fh.write("touched_paths=" + json.dumps(paths, indent=2) + "\n")
        fh.write(f"diff_name_only_HEAD={diff_names!r}\n")
        fh.write(f"allowed_surface_violations={violations!r}\n")
        fh.write(f"existing_test_or_src_touches={test_touches!r}\n")
        fh.write("existing_tests_run=not applicable: no existing test file changed; "
                 "isolated host exercised by step2 runner only (no JDK/full gate claimed)\n")
        fh.write(f"COMPAT_RESULT={'PASS' if ok else 'FAIL'}\n")
    print(f"compat_exit={0 if ok else 1} touched={len(paths)} violations={violations} log={log_path}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
