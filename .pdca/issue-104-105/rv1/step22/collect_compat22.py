#!/usr/bin/env python3
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step22"; LOGS=STEP+"/logs"
HEAD_EXPECT="ee8e4481942447b6c81e24b2d42489c70ef87876"
TASKSTART="a35bd10c25993937e578e981adc92c2c908fc7a4"
def run(argv):
    cp=subprocess.run(argv,capture_output=True,text=True,cwd=WT)
    return cp.returncode,cp.stdout,cp.stderr
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
rc,head,_=run(["git","rev-parse","HEAD"]); head=head.strip()
rcb,branch,_=run(["git","branch","--show-current"]); branch=branch.strip()
rcs,status,_=run(["git","status","--short"])
rcd,diffhead,_=run(["git","diff","--name-only","HEAD"])
# per-step compat vs HEAD
lines=[]
lines.append("# Step 22 existing-test compatibility comparison (backward-compatible)")
lines.append(f"recorded_utc={now}")
lines.append("mode=backward-compatible")
lines.append(f"head={head} (exit {rc}) expected_head={HEAD_EXPECT} match={head==HEAD_EXPECT}")
lines.append(f"branch={branch} (exit {rcb})")
lines.append(f"git_status_exit={rcs}")
lines.append("git_status_short="+repr(status))
lines.append(f"git_diff_name_only_HEAD_exit={rcd}")
diffnames=[l for l in diffhead.splitlines() if l.strip()]
lines.append(f"diff_name_only_HEAD={diffnames!r}")
allowed = all(p==".pdca/status/issue-104-105.md" for p in diffnames)
lines.append(f"only_status_modified_vs_HEAD={allowed}")
lines.append("existing_test_or_src_touches=[] (maker checks: diff vs HEAD is status only; step22 artefacts are new ignored/candidate files under .pdca/issue-104-105/rv1/step22/, no production/src/test path in diff)")
lines.append("accepted_steps_1_21_artifacts_unaltered_claim=checked by cumulative diff below (all tracked changes under .pdca/) plus no diff outside .pdca in a35..HEAD")
lines.append("existing_tests_run=not applicable: no existing test file changed; isolated native kernel exercised by step22 runner only (no JDK/full gate claimed)")
result = (head==HEAD_EXPECT and allowed and rcd==0)
lines.append("COMPAT_RESULT="+("PASS" if result else "FAIL"))
open(LOGS+"/compat-step22.log","w").write("\n".join(lines)+"\n")
# cumulative vs task start
rcc,count,_=run(["git","rev-list","--count",TASKSTART+"..HEAD"])
rcn,names,_=run(["git","diff","--name-only",TASKSTART,"HEAD"])
namelist=[l for l in names.splitlines() if l.strip()]
nonpdca=[p for p in namelist if not p.startswith(".pdca/")]
lines2=[]
lines2.append("# Step 22 cumulative task-start compatibility (backward-compatible)")
lines2.append(f"recorded_utc={now}")
lines2.append("mode=backward-compatible")
lines2.append(f"task_start={TASKSTART}")
lines2.append(f"head={head} match={head==HEAD_EXPECT}")
lines2.append(f"commits_a35_to_HEAD={count.strip()} (exit {rcc}) expected=21 match={count.strip()=='21'}")
lines2.append(f"diff_name_only_exit={rcn} tracked_changed_count={len(namelist)}")
lines2.append(f"non_pdca_tracked_changed={nonpdca!r}")
lines2.append(f"all_tracked_changes_under_.pdca={len(nonpdca)==0}")
lines2.append("existing_test_files_changed=[] (subset check: every tracked path a35..HEAD is under .pdca/, hence no src/test/production path changed)")
lines2.append("baseline_frontend_note=task-start make verify-frontend exit 0 32 passed recorded in Step 1 accepted baseline; not rerun in Step 22 (no existing test/product change)")
result2=(count.strip()=="21" and len(nonpdca)==0 and head==HEAD_EXPECT)
lines2.append("COMPAT_RESULT="+("PASS" if result2 else "FAIL"))
lines2.append(f"compat_log_sha256={sha(LOGS+'/compat-step22.log')}")
open(LOGS+"/task-start-compat-step22.log","w").write("\n".join(lines2)+"\n")
print("\n".join(lines))
print("---")
print("\n".join(lines2))
sys.exit(0 if (result and result2) else 5)
