#!/usr/bin/env python3
"""Step 16 semantic probe (candidate executables from run-001):
wrong seed (0) must FAIL through the generated validation (store=false),
exit 1 expected-negative, successful denominator 0, while the frame
allocation for that failed iteration is still classified (matched=1,
40 bytes). This distinguishes a real generated-result binding from a
host-fabricated success and shows the denominator excludes failures.
Writes logs/probe-wrongseed-step16.log; exit 0 iff probe expectations hold."""
import datetime, hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
FIX=STEP+"/build/run-001/input.txt"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def parse_events(text):
    ev={}
    for ln in text.splitlines():
        if not ln.startswith("EVENT "): continue
        d={}
        for t in ln.split():
            if "=" in t:
                k,v=t.split("=",1); d[k]=v
        if d.get("name"): ev.setdefault(d["name"],[]).append(d)
    return ev
def parse_kv(text):
    kv={}
    for ln in text.splitlines():
        m=re.match(r"^([A-Z0-9_]+)=(.*)$",ln.strip())
        if m: kv[m.group(1)]=m.group(2).strip()
    return kv
def main():
    started=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    checks=[]; recs=[]
    def check(n,ok,d=""): checks.append((n,bool(ok),d))
    for vname in ("o0","o2"):
        exe=f"{STEP}/build/run-001/host-{vname}"
        check(f"{vname}_exe_exists", os.path.exists(exe), sha(exe) if os.path.exists(exe) else "ABSENT")
        argv=[exe,FIX,"0","1","2"]
        p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,timeout=60)
        recs.append((vname,argv,p.returncode,p.stdout,p.stderr))
        ev=parse_events(p.stdout); kv=parse_kv(p.stdout)
        def cc(n,ok,d=""): check(f"{vname}_{n}",ok,d)
        cc("exit1_expected_negative", p.returncode==1, f"exit={p.returncode}")
        cc("result_fail", kv.get("RESULT")=="FAIL_MEASURED_REPEATED_READS", kv.get("RESULT",""))
        cc("no_successful_reads", kv.get("SUCCESSFUL_READS_TOTAL")=="0" and kv.get("SUCCESSFUL_WARMUP_READS")=="0" and kv.get("SUCCESSFUL_MEASURED_READS")=="0", "")
        cc("one_iteration_completed_failed", kv.get("ITERATIONS_COMPLETED")=="1" and len(ev.get("iteration_complete",[]))==1 and ev["iteration_complete"][0].get("ok")=="0" and ev["iteration_complete"][0].get("result_valid")=="0", "")
        cc("generated_store_false", len(ev.get("adapter_store_result_valid",[]))==1 and ev["adapter_store_result_valid"][0].get("value")=="0", "")
        cc("read_bytes_still_real20", ev.get("iteration_complete",[{}])[0].get("read_n")=="20")
        cc("frame_alloc_still_classified", len(ev.get("frame_allocation_classified",[]))==1 and ev["frame_allocation_classified"][0].get("matched")=="1" and ev["frame_allocation_classified"][0].get("requested_size")=="40", "")
        cc("denominator_zero_per_read_undefined", kv.get("FRAME_ALLOC_PER_SUCCESSFUL_READ_DEN")=="0" and kv.get("FRAME_ALLOC_PER_SUCCESSFUL_READ_Q6")=="-1", f"q6={kv.get('FRAME_ALLOC_PER_SUCCESSFUL_READ_Q6')} (sentinel -1 = undefined, not 0)")
        # seed 0: trunc(0+41)=41 != 'l'(108), so generated validate must store false
        check(f"{vname}_seed0_expected_byte_mismatch", (0+41)%256 != 108, "expected=41 fixture_first=108")
    ended=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    passed=sum(1 for _,ok,_ in checks if ok)
    log=STEP+"/logs/probe-wrongseed-step16.log"
    with open(log,"w") as fh:
        fh.write("# Step 16 wrong-seed semantic probe (candidate run-001 executables)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\nfixture={FIX} sha256={sha(FIX)}\n")
        fh.write("checks:\n")
        for n,ok,d in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {n} {d}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\n")
        for vname,argv,rc,o,e in recs:
            fh.write(f"\n[{vname} wrong-seed] argv={argv!r} -> exit {rc}\nstdout:\n"+(o if o else "(empty)\n"))
            if e: fh.write("stderr:\n"+e)
        fh.write(f"\nPROBE_RESULT={'PASS' if passed==len(checks) else 'FAIL'}\n")
    print(f"wrongseed probe: {passed}/{len(checks)} log={log}")
    return 0 if passed==len(checks) else 1
if __name__=="__main__":
    sys.exit(main())
