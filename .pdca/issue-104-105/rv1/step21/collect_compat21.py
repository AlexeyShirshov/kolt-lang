#!/usr/bin/env python3
"""Step 21 existing-test compatibility (backward-compatible).
Baseline vs HEAD 7980b0696 (accepted Step 20) and cumulative vs
task-start a35bd10c. Compares in place; no copies/diffs of products,
no product build/test runs (documentary step). Writes
logs/compat-step21.log and logs/task-start-compat-step21.log."""
import datetime, hashlib, json, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step21"
HEAD="7980b0696388473d53adccffede357255027e049"
START="a35bd10c25993937e578e981adc92c2c908fc7a4"
ALLOWED=(".pdca/status/issue-104-105.md",".pdca/issue-104-105/rv1/step21/")
def git(a):
    p=subprocess.run(["git"]+a,cwd=WT,capture_output=True,text=True); return p.returncode,p.stdout,p.stderr
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def names(out): return [x.strip() for x in out.splitlines() if x.strip()]
def main():
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    recs=[]
    def run(label,args):
        rc,out,err=git(args); recs.append((label,args,rc,out,err)); return rc,out,err
    rc_head,head,_=run("head",["rev-parse","HEAD"]); head=head.strip()
    rc_status,status,_=run("status",["status","--porcelain=v1","-uall"])
    rc_diff,diff_names,_=run("diff_head",["diff","--name-only","HEAD"])
    paths=[ln[3:].strip().strip('"') for ln in status.splitlines() if len(ln)>3]
    violations=[p for p in paths if not p.startswith(ALLOWED)]
    rc_type,type_out,_=run("task_start_type",["cat-file","-t",START])
    rc_log,log_out,_=run("cumulative_commits",["log","--format=%H %s",f"{START}..HEAD"])
    rc_c,committed_out,_=run("committed_delta",["diff","--name-only",f"{START}..HEAD"])
    rc_w,worktree_out,_=run("worktree_vs_start",["diff","--name-only",START])
    rc_ig,ignored_out,_=run("ignored_step21",["ls-files","--others","--ignored","--exclude-standard","--",".pdca/issue-104-105/rv1/step21/"])
    committed,worktree,commits,ignored=names(committed_out),names(worktree_out),names(log_out),names(ignored_out)
    cum_viol=[p for p in committed+worktree if not p.startswith((".pdca/status/issue-104-105.md",".pdca/issue-104-105/"))]
    accepted={
      ".pdca/issue-104-105/rv1/step17/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
      ".pdca/issue-104-105/rv1/step17/ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
      ".pdca/issue-104-105/rv1/step17/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
      ".pdca/issue-104-105/rv1/step18/src/host.cpp":"8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9",
      ".pdca/issue-104-105/rv1/step18/observation-step18.md":"6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a",
      ".pdca/issue-104-105/rv1/step19/src/host.cpp":"42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721",
      ".pdca/issue-104-105/rv1/step19/observation-step19.md":"798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109",
      ".pdca/issue-104-105/rv1/step20/src/host20.cpp":"3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7",
      ".pdca/issue-104-105/rv1/step20/observation-step20.md":"0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f",
      ".pdca/issue-104-105/rv1/step20/check-report-step20-accepted.md":"cc3df2db9c59f5b9b53a6c400bf6373ad40c0e7181162bce8ab38b3b093bad5d",
      ".pdca/issue-104-105/rv1/step15/src/host.cpp":"d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4",
      ".pdca/issue-104-105/rv1/step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
      ".pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
    }
    acc_ok=all(sha(WT+"/"+p)==h for p,h in accepted.items())
    sens=[p for p in paths if ("test" in p.lower() or p.startswith("src/")) and not p.startswith(".pdca/issue-104-105/rv1/step21/")]
    ok1=(rc_head==0 and head==HEAD and rc_status==0 and rc_diff==0 and not violations and not sens and acc_ok)
    with open(STEP+"/logs/compat-step21.log","w") as fh:
        fh.write("# Step 21 existing-test compatibility vs HEAD (backward-compatible)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\nhead={head} expected={HEAD} match={head==HEAD}\n")
        fh.write("baseline=tree at HEAD 7980b0696 (accepted Step 20); no existing test edited/deleted/skipped/weakened; accepted Steps 9/10/15/17/18/19/20 artifacts unaltered (hash-checked step17 gen/IR/host, step18 host+observation, step19 host+observation, step20 host20+observation+accepted report, step15 host, step9 gen, step10 object)\n")
        fh.write(f"git_status_exit={rc_status} git_diff_exit={rc_diff}\ntouched_paths={json.dumps(paths,indent=2)}\ndiff_name_only_HEAD={diff_names!r}\nallowed_surface_violations={violations!r}\nexisting_test_or_src_touches={sens!r}\naccepted_products_hash_ok={acc_ok}\n")
        for p,h in accepted.items(): fh.write(f"  {p} sha256={sha(WT+'/'+p)} expected={h}\n")
        fh.write("existing_tests_run=not applicable: documentary step, no existing test file changed and no product build/test run in this step; task-start make verify-frontend baseline exit 0 32/32 preserved from Step 1 (not rerun, not claimed as rerun)\n")
        fh.write(f"COMPAT_RESULT={'PASS' if ok1 else 'FAIL'}\n")
    ok2=(ok1 and type_out.strip()=="commit" and rc_log==0 and rc_c==0 and rc_w==0 and not cum_viol)
    with open(STEP+"/logs/task-start-compat-step21.log","w") as fh:
        fh.write("# Step 21 cumulative task-start compatibility (backward-compatible)\n")
        fh.write(f"recorded_utc={now}\nmode=backward-compatible\nmethod=in-place git comparison (no copies/diffs, no rerun)\n")
        fh.write(f"head={head} match={head==HEAD}\ntask_start={START} type={type_out.strip()!r}\ncumulative_commits_count={len(commits)}\n")
        for c in commits: fh.write(f"  commit {c}\n")
        fh.write(f"committed_delta_task_start_to_head: {len(committed)} paths, violations={cum_viol!r}\n")
        fh.write(f"worktree_vs_task_start_tracked: {len(worktree)} paths, violations={cum_viol!r}\n")
        fh.write(f"ignored_step21_candidate_inputs_at_recording: {len(ignored)} paths\n")
        for p,h in accepted.items(): fh.write(f"  accepted {p} sha256={sha(WT+'/'+p)}\n")
        fh.write("interpretation: every tracked delta confined to .pdca/status + .pdca/issue-104-105/; Step 21 inputs ignored under step21/ only (count is at this log's recording time; later bookkeeping files change the ignored listing, not the tracked delta or violations).\n")
        fh.write("--- command records ---\n")
        for label,args,rc,out,err in recs:
            fh.write(f"\n[{label}] git {' '.join(args)} -> exit {rc}\nstdout:\n"+(out if out else "(empty)\n"))
            if err: fh.write("stderr:\n"+err)
        fh.write(f"\nCOMPAT_RESULT={'PASS' if ok2 else 'FAIL'}\n")
        fh.write("note: existing tests not rerun (none changed; JDK/full gate not claimed); documentary step runs no product build/test.\n")
    print(f"compat_vs_head={'PASS' if ok1 else 'FAIL'} task_start={'PASS' if ok2 else 'FAIL'} commits={len(commits)} committed_paths={len(committed)} ignored_step21={len(ignored)} violations={violations} sens={sens}")
    return 0 if (ok1 and ok2) else 1
if __name__=="__main__": sys.exit(main())
