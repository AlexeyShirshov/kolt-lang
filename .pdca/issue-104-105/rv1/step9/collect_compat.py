#!/usr/bin/env python3
"""Step 9 existing-test compatibility vs HEAD (backward-compatible).
Baseline = accepted Step 8 tree HEAD 23aae832347dfe257dc92bf3c0d0e12037a05f44.
Step 9 adds isolated files under step9/ and edits only the status file;
no existing test/production/normal-build file may be touched and accepted
Steps 1-8 artifacts must be unaltered. Writes logs/compat-step9.log."""
import datetime, json, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
EXPECTED_HEAD="23aae832347dfe257dc92bf3c0d0e12037a05f44"
ALLOWED=(".pdca/status/issue-104-105.md",".pdca/issue-104-105/rv1/step9/")
def git(a):
    p=subprocess.run(["git"]+a,cwd=WT,capture_output=True,text=True); return p.returncode,p.stdout,p.stderr
def main():
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rc_head,head,_=git(["rev-parse","HEAD"]); head=head.strip()
    rc_status,status,_=git(["status","--porcelain=v1","-uall"])
    rc_diff,diff_names,_=git(["diff","--name-only","HEAD"])
    paths=[ln[3:].strip().strip('"') for ln in status.splitlines() if len(ln)>3]
    violations=[p for p in paths if not p.startswith(ALLOWED)]
    test_touches=[p for p in paths if ("test" in p.lower() or p.startswith("src/")) and not p.startswith(".pdca/issue-104-105/rv1/step9/")]
    step_diffs={}
    for st in ("step2","step3","step4","step5","step6","step7","step8"):
        rc,out,_=git(["diff","--name-only","HEAD","--",f".pdca/issue-104-105/rv1/{st}/"])
        step_diffs[st]=(rc,out.strip())
    ok=(rc_head==0 and rc_status==0 and rc_diff==0 and head==EXPECTED_HEAD and not violations and not test_touches
        and all(rc==0 and out=="" for rc,out in step_diffs.values()))
    log=WT+"/.pdca/issue-104-105/rv1/step9/logs/compat-step9.log"
    with open(log,"w") as fh:
        fh.write("# Step 9 existing-test compatibility comparison (backward-compatible)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\nhead={head} (exit {rc_head}) expected_head={EXPECTED_HEAD} match={head==EXPECTED_HEAD}\n")
        fh.write("baseline=tree at HEAD 23aae832347dfe257dc92bf3c0d0e12037a05f44 (accepted Step 8); no existing test edited/deleted/skipped/weakened; accepted Steps 1-8 artifacts unaltered\n")
        fh.write(f"git_status_exit={rc_status}\ngit_diff_name_only_exit={rc_diff}\n")
        for st,(rc,out) in step_diffs.items(): fh.write(f"git_diff_{st}_exit={rc} git_diff_{st}_names={out!r}\n")
        fh.write("touched_paths="+json.dumps(paths,indent=2)+"\n")
        fh.write(f"diff_name_only_HEAD={diff_names!r}\nallowed_surface_violations={violations!r}\nexisting_test_or_src_touches={test_touches!r}\n")
        fh.write("existing_tests_run=not applicable: no existing test file changed; isolated generator exercised by step9 runner only (no JDK/full gate claimed)\n")
        fh.write(f"COMPAT_RESULT={'PASS' if ok else 'FAIL'}\n")
    print(f"compat_exit={0 if ok else 1} head_match={head==EXPECTED_HEAD} touched={len(paths)} violations={violations} log=.pdca/issue-104-105/rv1/step9/logs/compat-step9.log")
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main())
