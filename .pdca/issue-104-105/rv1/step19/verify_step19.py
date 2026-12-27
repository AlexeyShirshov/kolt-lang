#!/usr/bin/env python3
"""Step 19 independent verifier: recomputes from artifacts (IR/objects,
executable objdump frame allocations, raw STACK lines embedded in run
logs) without rerunning stack executions. Exit 0 iff every check passes."""
import hashlib, math, os, re, subprocess, sys, datetime
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step19"
HOME=os.path.expanduser("~"); L=HOME+"/.local/llvm-14/usr/lib/llvm-14"; BIN=L+"/bin"
LD=L+"/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
checks=[]
def ck(name,ok,detail=""): checks.append((name,bool(ok),detail))
PIN={
 STEP+"/src/host.cpp":"42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721",
 WT+"/.pdca/issue-104-105/rv1/plan-step19-boundary.md":"b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8",
 WT+"/.pdca/issue-104-105/rv1/step17/ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
 WT+"/.pdca/issue-104-105/rv1/step17/ir/pre-lowering.ll":"a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a",
 WT+"/.pdca/issue-104-105/rv1/step17/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 WT+"/.pdca/issue-104-105/rv1/step17/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
 WT+"/.pdca/issue-104-105/rv1/step18/src/host.cpp":"8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9",
 WT+"/.pdca/issue-104-105/rv1/step15/src/host.cpp":"d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4",
}
for p,h in PIN.items(): ck("pin_"+os.path.basename(p)+"_"+os.path.basename(os.path.dirname(p)), sha(p)==h, sha(p)[:12])
CANON_OBJ={"o0":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0","o2":"63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925"}
CANON_IR={"o0":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88","o2":"6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b"}
for vn in ("o0","o2"):
    for ext in ("ll","o"):
        hs={sha(f"{STEP}/build/run-{r}/{vn}.{ext}") for r in ("001","002","003")}
        canon=(CANON_IR if ext=="ll" else CANON_OBJ)[vn]
        ck(f"runs_identical_{vn}_{ext}_canonical_step17", hs=={canon}, repr(list(hs)[:1]))
    hs={sha(f"{STEP}/build/run-{r}/host-{vn}") for r in ("001","002","003")}
    ck(f"runs_identical_host_{vn}", len(hs)==1, repr(list(hs)[:1]))
def parse_tokens(ln):
    d={}
    for t in ln.split():
        if "=" in t:
            k,v=t.split("=",1); d[k]=v
    return d
def iv(d,k,default=-999):
    try: return int(d.get(k,default))
    except (TypeError,ValueError): return default
def pv(d,k):
    try: return int(str(d.get(k,"")),16)
    except (TypeError,ValueError): return -1
def quantile(s,q):
    pos=q*(len(s)-1); lo=math.floor(pos); hi=math.ceil(pos)
    if lo==hi: return float(s[int(pos)])
    return float(s[lo]*(hi-pos)+s[hi]*(pos-lo))
def median(vals): return quantile(sorted(vals),0.5)
# --- independent static frame analysis of run-001 executables ---
INSTR_RE=re.compile(r"^\s*[0-9a-f]+:\s+(?:[0-9a-f]{2} )+\s*([a-z][a-z0-9.]*)\s*(.*?)\s*$")
def sections_of(text):
    secs={}; cur=None; buf=[]
    for ln in text.splitlines():
        m=re.match(r"^[0-9a-f]+ <([^>]+)>:\s*$",ln.strip())
        if m:
            if cur: secs[cur]=buf
            cur=m.group(1); buf=[ln]
        elif cur: buf.append(ln)
    if cur: secs[cur]=buf
    return secs
def frame_alloc(lines):
    alloc=0; sample=None
    for ln in lines:
        m=INSTR_RE.match(ln)
        if not m: continue
        mn,ops=m.group(1),m.group(2)
        if sample is None and mn=="movq" and re.match(r"^%rsp,%r\d+$",ops.replace(" ","")): sample=alloc
        if mn=="pushq": alloc+=8
        elif mn=="popq": alloc-=8
        elif mn in ("subq","addq") and "%rsp" in ops:
            mm=re.search(r"\$(-?\d+)",ops)
            if mm: alloc += int(mm.group(1)) if mn=="subq" else -int(mm.group(1))
        if mn in ("callq","jmpq","retq","jmp"): break
    return alloc,sample
def min_rsp(lines):
    vals=[int(x) for ln in lines for x in re.findall(r"(-?\d+)\(%rsp\)",ln)]
    return min(vals) if vals else None
env=dict(os.environ); env["LD_LIBRARY_PATH"]=LD
STATIC={}
for vn in ("o0","o2"):
    exe=f"{STEP}/build/run-001/host-{vn}"
    p=subprocess.run([BIN+"/llvm-objdump","-d",exe],cwd=WT,capture_output=True,text=True,env=env,timeout=180)
    ck(f"{vn}_exe_objdump_exit0", p.returncode==0, "")
    secs=sections_of(p.stdout)
    A={}
    for fn in ("call_entry_direct_small","call_entry_direct_large","call_entry_indirect","suspend_read_small","suspend_read_large","suspend_read_small.resume","suspend_read_large.resume","suspend_read_small.destroy","suspend_read_large.destroy","adapter_resume_or_destroy","__wrap_malloc","__wrap_free","adapter_submit_read","adapter_live_word","adapter_live_checksum","adapter_outcome_tag","adapter_store_result_valid"):
        a,sa=frame_alloc(secs.get(fn,[])); A[fn]=a
        ck(f"{vn}_exe_no_below_rsp_{fn}", (min_rsp(secs.get(fn,[])) or 0) >= 0, f"min={min_rsp(secs.get(fn,[]))}")
        if fn in ("adapter_submit_read","adapter_live_word","adapter_live_checksum","adapter_outcome_tag","adapter_store_result_valid","__wrap_malloc","__wrap_free"):
            ck(f"{vn}_exe_sample_alloc0_{fn}", sa==0, f"sample={sa}")
    helper_extra = 0 if vn=="o2" else 8 + A["adapter_resume_or_destroy"]
    for mode in ("direct","indirect"):
        for t in ("small","large"):
            caller = A["call_entry_direct_"+t] if mode=="direct" else A["call_entry_indirect"]
            entry = 8 + caller + 8 + A["suspend_read_"+t] + 8
            resume = 8 + helper_extra + A["suspend_read_"+t+".resume"] + 8
            destroy = 8 + helper_extra + A["suspend_read_"+t+".destroy"] + (0 if vn=="o2" else 8)
            STATIC[(vn,mode,t)]=(entry,resume,destroy)
    isec="\n".join(secs.get("call_entry_indirect",[]))
    ck(f"{vn}_exe_indirect_callq_star", re.search(r"callq\s+\*",isec) is not None and isec.count("callq")==1, isec.replace("\n"," | ")[:160])
    for t in ("small","large"):
        dj="\n".join(secs.get("suspend_read_"+t+".destroy",[]))
        if vn=="o2":
            ck(f"{vn}_destroy_{t}_tailjmp_wrap_free", re.search(r"\bjmp\s+0x[0-9a-f]+ <__wrap_free>",dj) is not None, "")
        else:
            ck(f"{vn}_destroy_{t}_call_wrap_free", re.search(r"callq\s+0x[0-9a-f]+ <__wrap_free>",dj) is not None, "")
    p2=subprocess.run([BIN+"/llvm-nm","-u",exe],cwd=WT,capture_output=True,text=True,env=env,timeout=120)
    syms=[ln.split()[-1].split("@")[0] for ln in p2.stdout.splitlines() if ln.strip()]
    ck(f"{vn}_exe_nm_u_exit0_no_uv", p2.returncode==0 and not any(s.startswith("uv_") for s in syms), repr([s for s in syms if s.startswith("uv_")]))
CELL_ORDER=[(v,m,t) for v in ("o0","o2") for m in ("direct","indirect") for t in ("small","large")]
for rid in ("001","002","003"):
    txt=open(f"{STEP}/logs/run-step19-run-{rid}.log").read()
    ck(f"log{rid}_pass437", "checks_passed=437/437" in txt and txt.rstrip().endswith("RESULT=PASS"), "")
    hdr=re.findall(r"^  (entry_depth|resume_depth|destroy_depth) n=(\d+) min=(-?\d+) p10=([-\d.]+) median=([-\d.]+) p90=([-\d.]+) p99=([-\d.]+) max=(-?\d+) mean=([-\d.]+) stdev=([-\d.]+)", txt, re.M)
    ck(f"log{rid}_header_stats_24", len(hdr)==24, str(len(hdr)))
    exp_hdr=[]
    for (vn,mode,t) in CELL_ORDER:
        label=f"[host run {vn} {mode} {t}]"
        assert label in txt, label
        seg=txt.split(label,1)[1].split("\n[",1)[0]
        stack=[parse_tokens(ln) for ln in seg.splitlines() if ln.startswith("STACK ")]
        meas=[d for d in stack if d.get("phase")=="measured"]
        warm=[d for d in stack if d.get("phase")=="warmup"]
        P=f"log{rid}_{vn}_{mode}_{t}"
        se,sr,sd = STATIC[(vn,mode,t)]
        ck(f"{P}_stack_counts", len(stack)==2500 and len(warm)==500 and len(meas)==2000, f"{len(stack)}/{len(warm)}/{len(meas)}")
        ck(f"{P}_all_ok_points", all(d.get("ok")=="1" and d.get("points_ok")=="1" and d.get("done_before")=="0" and d.get("done_after")=="1" and d.get("result_valid")=="1" for d in stack), "")
        ck(f"{P}_depths_equal_independent_static", all(iv(d,"entry_depth")==se and iv(d,"resume_depth")==sr and iv(d,"destroy_depth")==sd for d in stack), f"static={se}/{sr}/{sd}")
        ck(f"{P}_baselines_equal_min_sp", all(pv(d,"entry_baseline_sp")>0 and pv(d,"entry_baseline_sp")==pv(d,"resume_baseline_sp")==pv(d,"destroy_baseline_sp") and pv(d,"entry_min_sample_sp")==pv(d,"entry_baseline_sp")-se and pv(d,"resume_min_sample_sp")==pv(d,"resume_baseline_sp")-sr and pv(d,"destroy_min_sample_sp")==pv(d,"destroy_baseline_sp")-sd for d in stack) and len(set(pv(d,"entry_baseline_sp") for d in stack))==1, "")
        exp_live=(8,1) if t=="large" else (0,0)
        ck(f"{P}_live_calls", all(iv(d,"live_word_calls")==exp_live[0] and iv(d,"live_checksum_calls")==exp_live[1] for d in stack), "")
        for key,field in (("entry_depth","entry_depth"),("resume_depth","resume_depth"),("destroy_depth","destroy_depth")):
            vals=[iv(d,field) for d in meas]
            exp_hdr.append((key,len(vals),min(vals) if vals else -1,median(vals)))
        def kv_re(k):
            m=re.search(rf"^{k}=(-?\d+)$",seg,re.M); return m.group(1) if m else None
        exp_points={"POINT_COUNT_MALLOC_WRAP":"2500","POINT_COUNT_FREE_WRAP":"2500","POINT_COUNT_SUBMIT":"2500","POINT_COUNT_LIVE_WORD":str(20000 if t=="large" else 0),"POINT_COUNT_LIVE_CHECKSUM":str(2500 if t=="large" else 0),"POINT_COUNT_TAG":"2500","POINT_COUNT_COUNT":"2500","POINT_COUNT_FIRST":"2500","POINT_COUNT_STORE":"2500","POINT_COUNT_CLEANUP_ONCE":"0","POINT_COUNT_PUBLISH_REJECTED":"0",
                    "TOTAL_MAX_ENTRY_DEPTH":str(se),"TOTAL_MAX_RESUME_DEPTH":str(sr),"TOTAL_MAX_DESTROY_DEPTH":str(sd),
                    "SAMPLES_ENTRY":str((10 if t=="large" else 2)*2500),"SAMPLES_RESUME":str((5 if t=="large" else 4)*2500),"SAMPLES_DESTROY":"2500"}
        ck(f"{P}_summary_points_totals", all(kv_re(k)==v for k,v in exp_points.items()), repr({k:kv_re(k) for k in list(exp_points)[:4]}))
        ck(f"{P}_summary_denominator", "CONFIRMED_PAIRS_MEASURED=2000" in seg and "LIBUV_CALLED_TOTAL=0" in seg and "READ_CALLBACK_TOTAL=0" in seg, "")
    hdr_ok=True; hdr_detail=""
    if len(hdr)==24 and len(exp_hdr)==24:
        for h,e in zip(hdr,exp_hdr):
            if h[0]!=e[0] or int(h[1])!=e[1] or int(h[2])!=e[2] or abs(float(h[4])-e[3])>0.11:
                hdr_ok=False; hdr_detail=f"hdr={h} exp={e}"; break
    else:
        hdr_ok=False; hdr_detail=f"lens {len(hdr)} {len(exp_hdr)}"
    ck(f"log{rid}_header_stats_recomputed", hdr_ok, hdr_detail)
for rid in ("001","002","003"):
    pth=f"{STEP}/logs/run-step19-run-{rid}-first-failed.log"
    txt=open(pth).read() if os.path.exists(pth) else ""
    ck(f"firstfailed_run{rid}_preserved_433of437", "checks_passed=433/437" in txt, txt[-60:].replace("\n"," | "))
for name,needle in (("probe-wrongseed-step19.log","checks_passed=18/18"),("compat-step19.log","COMPAT_RESULT=PASS"),("task-start-compat-step19.log","COMPAT_RESULT=PASS")):
    txt=open(f"{STEP}/logs/{name}").read()
    ck(f"{name}_pass", needle in txt, txt[-80:].replace("\n"," | "))
for name in ("compat-step19-first-failed.log","task-start-compat-step19-first-failed.log"):
    txt=open(f"{STEP}/logs/{name}").read()
    ck(f"{name}_preserved_fail", "COMPAT_RESULT=FAIL" in txt, "")
passed=sum(1 for _,ok,_ in checks if ok)
log=STEP+"/logs/verify-step19.log"
with open(log,"w") as fh:
    fh.write("# Step 19 independent verifier (recomputed from artifacts/raw STACK lines + exe objdump, no stack reruns)\n")
    fh.write(f"recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
    fh.write(f"independent_static_entry_resume_destroy={ {str(k):v for k,v in sorted(STATIC.items())} !r}\n")
    fh.write("quantile_definition=linear interpolation on sorted samples at position q*(n-1); header medians compared with tolerance 0.11 for float formatting only\n")
    for n,ok,d in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {n} {d}\n")
    fh.write(f"checks_passed={passed}/{len(checks)}\nRESULT={'PASS' if passed==len(checks) else 'FAIL'}\n")
print(f"verify checks={passed}/{len(checks)} log={log}")
for n,ok,d in checks:
    if not ok: print("FAIL",n,d)
sys.exit(0 if passed==len(checks) else 1)
