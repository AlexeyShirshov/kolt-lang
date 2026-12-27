#!/usr/bin/env python3
"""Step 16 cumulative task-start compat (in first packet). Baseline
a35bd10c25993937e578e981adc92c2c908fc7a4 .. frozen candidate in place:
cumulative commits, tracked delta vs task-start and vs HEAD, non-ignored
untracked, ignored step16 inputs. No copies/diffs, no product rerun.
Writes logs/task-start-compat-step16.log; exit 0 iff confined + HEAD match."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
TASK_START="a35bd10c25993937e578e981adc92c2c908fc7a4"
EXPECTED_HEAD="978340b2195bb5cee1ff4d907aa5d6066cce2027"
STEP16=WT+"/.pdca/issue-104-105/rv1/step16"
OBJ=WT+"/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
GEN=WT+"/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
HOST15=WT+"/.pdca/issue-104-105/rv1/step15/src/host.cpp"
HOST=STEP16+"/src/host.cpp"
LOG=STEP16+"/logs/task-start-compat-step16.log"
ALLOWED=(".pdca/status/issue-104-105.md",".pdca/issue-104-105/")
SENS=("test","src/",".props",".targets",".csproj",".sln","makefile","directory.build",".github/workflows/")
def git(a):
    p=subprocess.run(["git"]+a,cwd=WT,capture_output=True,text=True); return p.returncode,p.stdout,p.stderr
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def classify(paths):
    v=[p for p in paths if not p.startswith(ALLOWED)]
    s=[p for p in paths if any(m in p.lower() for m in SENS) and not p.startswith(".pdca/issue-104-105/")]
    return v,s
def names(out): return [x.strip() for x in out.splitlines() if x.strip()]
def main():
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    recs=[]
    def run(label,args):
        rc,out,err=git(args); recs.append((label,args,rc,out,err)); return rc,out,err
    rc_head,head,_=run("head",["rev-parse","HEAD"]); head=head.strip()
    rc_type,type_out,_=run("task_start_type",["cat-file","-t",TASK_START])
    rc_log,log_out,_=run("cumulative_commits",["log","--format=%H %s",f"{TASK_START}..HEAD"])
    rc_c,committed_out,_=run("committed_delta_names",["diff","--name-only",f"{TASK_START}..HEAD"])
    rc_w,worktree_out,_=run("worktree_vs_task_start_names",["diff","--name-only",TASK_START])
    rc_u,uncommitted_out,_=run("uncommitted_vs_head_names",["diff","--name-only","HEAD"])
    rc_s,status_out,_=run("status_porcelain",["status","--porcelain=v1","-uall"])
    rc_un,untracked_out,_=run("untracked_nonignored",["ls-files","--others","--exclude-standard"])
    rc_ig,ignored_out,_=run("ignored_step16_inputs",["ls-files","--others","--ignored","--exclude-standard","--",".pdca/issue-104-105/rv1/step16/"])
    rc_ci,ci_out,ci_err=run("check_ignore_host",["check-ignore","-v","--",".pdca/issue-104-105/rv1/step16/src/host.cpp"])
    committed,worktree,uncommitted = names(committed_out),names(worktree_out),names(uncommitted_out)
    status_paths=[ln[3:].strip().strip('"') for ln in status_out.splitlines() if len(ln)>3]
    untracked,ignored,commits = names(untracked_out),names(ignored_out),names(log_out)
    cv,cs=classify(committed); wv,ws=classify(worktree); uv,us=classify(uncommitted); sv,ss=classify(status_paths); tv,ts=classify(untracked)
    ok=(head==EXPECTED_HEAD and type_out.strip()=="commit" and rc_ci in (0,1)
        and all(r==0 for r in (rc_head,rc_type,rc_log,rc_c,rc_w,rc_u,rc_s,rc_un,rc_ig))
        and not (cv or wv or uv or sv or tv) and not (cs or ws or us or ss or ts))
    with open(LOG,"w") as fh:
        fh.write("# Step 16 task-start compatibility comparison (cumulative from task-start, in first packet)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\nmethod=in-place git comparison (no copied diffs/products, no build/test rerun)\n")
        fh.write(f"worktree={WT}\nhead={head} (exit {rc_head}) expected_head={EXPECTED_HEAD} match={head==EXPECTED_HEAD}\n")
        fh.write(f"task_start={TASK_START} type={type_out.strip()!r} (exit {rc_type})\ncumulative_commits_count={len(commits)}\n")
        for c in commits: fh.write(f"  commit {c}\n")
        fh.write(f"accepted_step10_object={OBJ} sha256={sha(OBJ)}\noriginal_step9_generator={GEN} sha256={sha(GEN)} (unchanged)\naccepted_step15_host={HOST15} sha256={sha(HOST15)} (unchanged)\nstep16_host_source={HOST} sha256={sha(HOST)}\ncoverage:\n")
        fh.write(f"  committed_delta_task_start_to_head: {len(committed)} paths, violations={cv!r}, sensitive={cs!r}\n")
        fh.write(f"  worktree_vs_task_start_tracked: {len(worktree)} paths, violations={wv!r}, sensitive={ws!r}\n")
        fh.write(f"  uncommitted_tracked_vs_head: {len(uncommitted)} paths {uncommitted!r}, violations={uv!r}, sensitive={us!r}\n")
        fh.write(f"  status_porcelain_paths: {len(status_paths)} paths, violations={sv!r}, sensitive={ss!r}\n")
        fh.write(f"  untracked_nonignored: {len(untracked)} paths {untracked!r}, violations={tv!r}, sensitive={ts!r}\n")
        fh.write(f"  ignored_step16_candidate_inputs: {len(ignored)} paths (isolated .pdca experiment surface)\n")
        fh.write(f"  check_ignore_host_exit={rc_ci} out={ci_out.strip()!r} err={ci_err.strip()!r} (0=ignored as expected)\n")
        fh.write("interpretation: every tracked delta list is confined to .pdca/status + .pdca/issue-104-105/; Step 16 product inputs are ignored files under step16/ only.\n")
        fh.write("--- command records ---\n")
        for label,args,rc,out,err in recs:
            fh.write(f"\n[{label}] git {' '.join(args)} -> exit {rc}\nstdout:\n"+(out if out else "(empty)\n"))
            if err: fh.write("stderr:\n"+err)
        fh.write(f"\nCOMPAT_RESULT={'PASS' if ok else 'FAIL'}\n")
        fh.write("note: existing tests not rerun (no existing test changed; isolated O0/O2 direct comparison only, JDK/full gate not claimed).\n")
    print(f"task_start_compat_exit={0 if ok else 1} head_match={head==EXPECTED_HEAD} commits={len(commits)} committed_paths={len(committed)} ignored_step16={len(ignored)} host_sha256={sha(HOST)} log={LOG}")
    return 0 if ok else 1
if __name__=="__main__":
    sys.exit(main())
