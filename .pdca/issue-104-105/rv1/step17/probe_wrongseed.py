#!/usr/bin/env python3
"""Semantic probe: wrong seed (0) must FAIL in generated code for both
targets/modes sampled; host must not fabricate success. Expected-negative:
exit 1, generated store=false, successful=0, but frame allocation still
classified (large 72B with 8 word + 1 checksum calls on the failed
iteration; small 40B with no live calls)."""
import datetime, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
B=STEP+"/build/run-001"
FIX=B+"/input.txt"
def run(argv):
    p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,timeout=120)
    return p.returncode,p.stdout,p.stderr
def main():
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cases=[("o0","direct","large",72,8,1),("o2","indirect","small",40,0,0),("o2","indirect","large",72,8,1)]
    checks=[]; recs=[]
    for vn,mode,t,exp,words,sums in cases:
        exe=f"{B}/host-{vn}"
        argv=[exe,FIX,"0","1","1",mode,t]
        rc,out,err=run(argv); recs.append((vn,mode,t,argv,rc,out,err))
        def c(name,ok,detail=""): checks.append((f"{vn}_{mode}_{t}_{name}",bool(ok),detail))
        c("exit1_expected_negative",rc==1,f"exit={rc}")
        c("store_false", "name=adapter_store_result_valid" in out and "value=0" in out, "")
        c("no_success", "SUCCESSFUL_READS_TOTAL=0" in out and "RESULT=FAIL_MEASURED_REPEATED_READS" in out, "")
        fa=re.findall(r"name=frame_allocation_classified .*matched=(\d+) requested_size=(-?\d+)",out)
        c("frame_still_matched_expected", len(fa)>=1 and fa[0]==("1",str(exp)), repr(fa[:2]))
        ic=re.search(r"name=iteration_complete .*live_word_calls=(\d+) live_checksum_calls=(\d+)",out)
        c("live_calls_on_failed_iter", ic is not None and (int(ic.group(1)),int(ic.group(2)))==(words,sums), repr(ic.groups() if ic else None))
    passed=sum(1 for _,ok,_ in checks if ok)
    log=STEP+"/logs/probe-wrongseed-step17.log"
    with open(log,"w") as fh:
        fh.write(f"# Step 17 wrong-seed semantic probe (expected-negative)\nrecorded_utc={now}\n")
        for name,ok,detail in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\n")
        for vn,mode,t,argv,rc,out,err in recs:
            fh.write(f"\n[{vn} {mode} {t}] argv={argv!r} -> exit {rc}\nstdout:\n"+out)
            if err: fh.write("stderr:\n"+err)
        fh.write(f"\nRESULT={'PASS' if passed==len(checks) else 'FAIL'}\n")
    print(f"wrongseed probe checks={passed}/{len(checks)} log={log}")
    return 0 if passed==len(checks) else 1
if __name__=="__main__": sys.exit(main())
