#!/usr/bin/env python3
"""Step 16 existing-test compatibility vs HEAD (backward-compatible).
Baseline = accepted Step 15 tree HEAD 978340b2195bb5cee1ff4d907aa5d6066cce2027.
Step 16 adds isolated files under step16/ and edits only the status file;
no existing test/production/normal-build file may be touched and accepted
Steps 1-15 artifacts must be unaltered. Writes logs/compat-step16.log."""
import datetime, json, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
EXPECTED_HEAD="978340b2195bb5cee1ff4d907aa5d6066cce2027"
ALLOWED=(".pdca/status/issue-104-105.md",".pdca/issue-104-105/rv1/step16/")
def git(a):
    p=subprocess.run(["git"]+a,cwd=WT,capture_output=True,text=True); return p.returncode,p.stdout,p.stderr
def main():
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rc_head,head,_=git(["rev-parse","HEAD"]); head=head.strip()
    rc_status,status,_=git(["status","--porcelain=v1","-uall"])
    rc_diff,diff_names,_=git(["diff","--name-only","HEAD"])
    paths=[ln[3:].strip().strip('"') for ln in status.splitlines() if len(ln)>3]
    violations=[p for p in paths if not p.startswith(ALLOWED)]
    test_touches=[p for p in paths if ("test" in p.lower() or p.startswith("src/")) and not p.startswith(".pdca/issue-104-105/rv1/step16/")]
    step_diffs={}
    for st in ("step2","step3","step4","step5","step6","step7","step8","step9","step10","step11","step12","step13","step14","step15"):
        rc,out,_=git(["diff","--name-only","HEAD","--",f".pdca/issue-104-105/rv1/{st}/"])
        step_diffs[st]=(rc,out.strip())
    rc,out,_=git(["diff","--name-only","HEAD","--",".pdca/issue-104-105/rv1/step9/ir/post-lowering.ll",".pdca/issue-104-105/rv1/step9/src/gen.cpp",".pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o",".pdca/issue-104-105/rv1/step11/src/host.cpp",".pdca/issue-104-105/rv1/step12/src/host.cpp",".pdca/issue-104-105/rv1/step13/src/host.cpp",".pdca/issue-104-105/rv1/step14/src/host.cpp",".pdca/issue-104-105/rv1/step15/src/host.cpp",".pdca/issue-104-105/rv1/step5/src/host.cpp"])
    step10_product_diff=(rc,out.strip())
    ok=(rc_head==0 and rc_status==0 and rc_diff==0 and head==EXPECTED_HEAD and not violations and not test_touches
        and all(rc==0 and out=="" for rc,out in step_diffs.values()) and step10_product_diff[0]==0 and step10_product_diff[1]=="")
    log=WT+"/.pdca/issue-104-105/rv1/step16/logs/compat-step16.log"
    with open(log,"w") as fh:
        fh.write("# Step 16 existing-test compatibility comparison (backward-compatible)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\nhead={head} (exit {rc_head}) expected_head={EXPECTED_HEAD} match={head==EXPECTED_HEAD}\n")
        fh.write("baseline=tree at HEAD 978340b2195bb5cee1ff4d907aa5d6066cce2027 (accepted Step 15); no existing test edited/deleted/skipped/weakened; accepted Steps 1-15 artifacts unaltered; accepted Step 15 host, Step 14 host, Step 13 host, Step 12 host, Step 11 host, Step 10 object, Step 9 generator/post-lowering IR and Step 5 standalone host byte-unchanged\n")
        fh.write(f"git_status_exit={rc_status}\ngit_diff_name_only_exit={rc_diff}\n")
        for st,(rc,out) in step_diffs.items(): fh.write(f"git_diff_{st}_exit={rc} git_diff_{st}_names={out!r}\n")
        fh.write(f"git_diff_accepted_products_exit={step10_product_diff[0]} git_diff_accepted_products_names={step10_product_diff[1]!r}\n")
        fh.write("touched_paths="+json.dumps(paths,indent=2)+"\n")
        fh.write(f"diff_name_only_HEAD={diff_names!r}\nallowed_surface_violations={violations!r}\nexisting_test_or_src_touches={test_touches!r}\n")
        fh.write("existing_tests_run=not applicable: no existing test file changed; isolated O0/O2 direct-read comparison exercised by step16 runner only (no JDK/full gate claimed)\n")
        fh.write(f"COMPAT_RESULT={'PASS' if ok else 'FAIL'}\n")
    print(f"compat_exit={0 if ok else 1} head_match={head==EXPECTED_HEAD} touched={len(paths)} violations={violations} log=.pdca/issue-104-105/rv1/step16/logs/compat-step16.log")
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main())
