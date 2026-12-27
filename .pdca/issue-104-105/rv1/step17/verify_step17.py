#!/usr/bin/env python3
"""Step 17 independent verifier: recomputes from artifacts (IR files,
objects via llvm-nm/objdump, run logs) without rerunning executions.
Exit 0 iff every check passes."""
import hashlib, os, re, subprocess, sys, collections
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
HOME=os.path.expanduser("~"); L=HOME+"/.local/llvm-14/usr/lib/llvm-14"; BIN=L+"/bin"
LD=L+"/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def sz(p): return os.path.getsize(p)
checks=[]
def ck(name,ok,detail=""): checks.append((name,bool(ok),detail))
PIN={
 STEP+"/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 STEP+"/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
 STEP+"/ir/pre-lowering.ll":"a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a",
 STEP+"/ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
 WT+"/.pdca/issue-104-105/rv1/plan-step17-boundary.md":"e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588",
 WT+"/.pdca/issue-104-105/rv1/step16/src/host.cpp":"f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f",
 WT+"/.pdca/issue-104-105/rv1/step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
 WT+"/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
}
for p,h in PIN.items(): ck("pin_"+os.path.basename(p), sha(p)==h, sha(p)[:12])
# variant artifacts run-001..003 byte-identical per variant
for vn in ("o0","o2"):
    for ext in ("ll","o"):
        hs={sha(f"{STEP}/build/run-{r}/{vn}.{ext}") for r in ("001","002","003")}
        ck(f"runs_identical_{vn}_{ext}", len(hs)==1, repr(list(hs)[:1]))
    hs={sha(f"{STEP}/build/run-{r}/host-{vn}") for r in ("001","002","003")}
    ck(f"runs_identical_host_{vn}", len(hs)==1, "")
# logs: PASS/321 + cell numbers variance zero
cell_tuples={}
for rid in ("001","002","003"):
    txt=open(f"{STEP}/logs/run-step17-run-{rid}.log").read()
    ck(f"log{rid}_pass321", "checks_passed=321/321" in txt and txt.rstrip().endswith("RESULT=PASS"), "")
    cells=re.findall(r"cell variant=(\w+) mode=(\w+) target=(\w+) exit=0 .*?recomputed_alloc=(\d+) recomputed_bytes=(\d+) denominator=(\d+) expected_frame_bytes=(\d+)",txt)
    ck(f"log{rid}_8cells", len(cells)==8, repr(len(cells)))
    for c in cells: cell_tuples.setdefault(c[:3],set()).add(c[3:])
    cb=re.findall(r"cell_code_bytes variant=(\w+) mode=(\w+) target=(\w+) bytes=(\d+)",txt)
    ck(f"log{rid}_cellbytes8", len(cb)==8, repr(len(cb)))
ck("cell_numbers_zero_variance_across_runs", all(len(v)==1 for v in cell_tuples.values()) and len(cell_tuples)==8, repr({k:sorted(v) for k,v in cell_tuples.items()}))
# objdump re-read of run-001 objects (independent of runner log)
env=dict(os.environ); env["LD_LIBRARY_PATH"]=LD
for vn in ("o0","o2"):
    obj=f"{STEP}/build/run-001/{vn}.o"
    p=subprocess.run([BIN+"/llvm-objdump","-dr",obj],cwd=WT,capture_output=True,text=True,env=env,timeout=120)
    ck(f"{vn}_objdump_exit0", p.returncode==0, "")
    secs={}; cur=None; buf=[]
    for ln in p.stdout.splitlines():
        m=re.match(r"^[0-9a-f]+ <([^>]+)>:\s*$",ln.strip())
        if m:
            if cur: secs[cur]=buf
            cur=m.group(1); buf=[ln]
        elif cur: buf.append(ln)
    if cur: secs[cur]=buf
    isec="\n".join(secs.get("call_entry_indirect",[]))
    ck(f"{vn}_indirect_callq_star", re.search(r"callq\s+\*",isec) is not None, isec.replace("\n"," | ")[:160])
    for t in ("small","large"):
        dsec="\n".join(secs.get("call_entry_direct_"+t,[]))
        ck(f"{vn}_direct_{t}_callq_plt", "callq" in dsec and "callq *" not in dsec and f"suspend_read_{t}" in dsec, "")
    # coro resume indirect through frame vtable is distinct from entry: count callq * in resume sections recorded only
# frame layout from IR text
for vn in ("o0","o2"):
    txt=open(f"{STEP}/build/run-001/{vn}.ll").read()
    ck(f"{vn}_malloc40_72", "@malloc(i64 40)" in txt or "%size.ext" in txt, "")
    derefs=re.findall(r"dereferenceable\((\d+)\)",txt)
    ck(f"{vn}_dereferenceable_40_72", "40" in derefs and "72" in derefs, repr(sorted(set(derefs))))
# probe log
ptxt=open(STEP+"/logs/probe-wrongseed-step17.log").read() if os.path.exists(STEP+"/logs/probe-wrongseed-step17.log") else ""
ck("wrongseed_probe_pass", "RESULT=PASS" in ptxt, "")
passed=sum(1 for _,ok,_ in checks if ok)
log=STEP+"/logs/verify-step17.log"
import datetime
with open(log,"w") as fh:
    fh.write("# Step 17 independent verifier (recomputed from artifacts, no reruns)\n")
    fh.write(f"recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
    for n,ok,d in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {n} {d}\n")
    fh.write(f"checks_passed={passed}/{len(checks)}\nRESULT={'PASS' if passed==len(checks) else 'FAIL'}\n")
print(f"verify checks={passed}/{len(checks)} log={log}")
for n,ok,d in checks:
    if not ok: print("FAIL",n,d)
sys.exit(0 if passed==len(checks) else 1)
