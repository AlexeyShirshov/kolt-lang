#!/usr/bin/env python3
"""Step 18 independent verifier: recomputes from artifacts (IR/objects
via llvm-nm/objdump, raw TIMING lines embedded in run logs) without
rerunning timing executions. Exit 0 iff every check passes."""
import hashlib, math, os, re, subprocess, sys, datetime
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
HOME=os.path.expanduser("~"); L=HOME+"/.local/llvm-14/usr/lib/llvm-14"; BIN=L+"/bin"
LD=L+"/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
checks=[]
def ck(name,ok,detail=""): checks.append((name,bool(ok),detail))
PIN={
 STEP+"/src/host.cpp":"8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9",
 WT+"/.pdca/issue-104-105/rv1/plan-step18-boundary.md":"a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3",
 WT+"/.pdca/issue-104-105/rv1/step17/ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
 WT+"/.pdca/issue-104-105/rv1/step17/ir/pre-lowering.ll":"a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a",
 WT+"/.pdca/issue-104-105/rv1/step17/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 WT+"/.pdca/issue-104-105/rv1/step17/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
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
def quantile(s,q):
    pos=q*(len(s)-1); lo=math.floor(pos); hi=math.ceil(pos)
    if lo==hi: return float(s[int(pos)])
    return float(s[lo]*(hi-pos)+s[hi]*(pos-lo))
def median(vals):
    s=sorted(vals); return quantile(s,0.5)
CELL_ORDER=[(v,m,t) for v in ("o0","o2") for m in ("direct","indirect") for t in ("small","large")]
calib_medians=[]
for rid in ("001","002","003"):
    txt=open(f"{STEP}/logs/run-step18-run-{rid}.log").read()
    ck(f"log{rid}_pass190", "checks_passed=190/190" in txt and txt.rstrip().endswith("RESULT=PASS"), "")
    # header stats in order: 8 cells x 5 metrics
    hdr=re.findall(r"^  (entry_ns|resume_ns|pair_ns|gap_ns_excluded|destroy_ns_separate) n=(\d+) min=(-?\d+) p10=([-\d.]+) median=([-\d.]+) p90=([-\d.]+) p99=([-\d.]+) max=(-?\d+) mean=([-\d.]+) stdev=([-\d.]+)", txt, re.M)
    ck(f"log{rid}_header_stats_40", len(hdr)==40, str(len(hdr)))
    exp_hdr=[]
    for (vn,mode,t) in CELL_ORDER:
        label=f"[host run {vn} {mode} {t}]"
        assert label in txt, label
        seg=txt.split(label,1)[1]
        seg=seg.split("\n[",1)[0]
        timing=[parse_tokens(ln) for ln in seg.splitlines() if ln.startswith("TIMING ")]
        meas=[d for d in timing if d.get("phase")=="measured"]
        warm=[d for d in timing if d.get("phase")=="warmup"]
        P=f"log{rid}_{vn}_{mode}_{t}"
        ck(f"{P}_timing_counts", len(timing)==2500 and len(warm)==500 and len(meas)==2000, f"{len(timing)}/{len(warm)}/{len(meas)}")
        ck(f"{P}_all_ok_pairs", all(d.get("ok")=="1" and d.get("done_before")=="0" and d.get("done_after")=="1" and d.get("result_valid")=="1" and d.get("resume_count")=="1" and d.get("destroy_count")=="1" and d.get("submit_source")=="3" for d in timing), "")
        ck(f"{P}_pair_arithmetic", all(iv(d,"pair_ns")==iv(d,"entry_ns")+iv(d,"resume_ns") for d in timing), "")
        exp_live=(8,1) if t=="large" else (0,0)
        ck(f"{P}_live_calls", all(iv(d,"live_word_calls")==exp_live[0] and iv(d,"live_checksum_calls")==exp_live[1] for d in timing), "")
        for key, field in (("entry_ns","entry_ns"),("resume_ns","resume_ns"),("pair_ns","pair_ns"),("gap_ns_excluded","gap_ns"),("destroy_ns_separate","destroy_ns")):
            vals=[iv(d,field) for d in meas]
            exp_hdr.append((key, len(vals), min(vals) if vals else -1, median(vals)))
        for sfx, field in (("ENTRY","entry_ns"),("RESUME","resume_ns"),("PAIR","pair_ns"),("GAP","gap_ns"),("DESTROY","destroy_ns")):
            m=re.search(rf"^SUM_{sfx}_NS_MEASURED=(-?\d+)$", seg, re.M)
            recomputed=sum(iv(d,field) for d in meas)
            ck(f"{P}_sum_{field}", m is not None and int(m.group(1))==recomputed, f"kv={m.group(1) if m else None} recomputed={recomputed}")
        cm=re.search(r"^CALIB .*median_ns=(\d+)", seg, re.M)
        if cm: calib_medians.append(int(cm.group(1)))
        ck(f"{P}_summary_denominator", "CONFIRMED_PAIRS_MEASURED=2000" in seg and "LIBUV_CALLED_TOTAL=0" in seg and "READ_CALLBACK_TOTAL=0" in seg, "")
    # compare header sequence to recomputed
    hdr_ok=True; hdr_detail=""
    if len(hdr)==40 and len(exp_hdr)==40:
        for h,e in zip(hdr,exp_hdr):
            if h[0]!=e[0] or int(h[1])!=e[1] or int(h[2])!=e[2] or abs(float(h[4])-e[3])>0.11:
                hdr_ok=False; hdr_detail=f"hdr={h} exp={e}"; break
    else:
        hdr_ok=False; hdr_detail=f"lens {len(hdr)} {len(exp_hdr)}"
    ck(f"log{rid}_header_stats_recomputed", hdr_ok, hdr_detail)
ck("calib_medians_all_cells", len(calib_medians)==24 and all(0 < x <= 64 for x in calib_medians), repr(sorted(set(calib_medians))))
# objdump + nm -u re-read of run-001 (independent of runner log)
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
    ck(f"{vn}_indirect_callq_star", re.search(r"callq\s+\*",isec) is not None and "R_X86_64_PLT32" not in isec, isec.replace("\n"," | ")[:160])
    for t in ("small","large"):
        dsec="\n".join(secs.get("call_entry_direct_"+t,[]))
        ck(f"{vn}_direct_{t}_callq_plt", "callq" in dsec and "callq *" not in dsec and "R_X86_64_PLT32" in dsec and f"suspend_read_{t}" in dsec, "")
    exe=f"{STEP}/build/run-001/host-{vn}"
    p2=subprocess.run([BIN+"/llvm-nm","-u",exe],cwd=WT,capture_output=True,text=True,env=env,timeout=120)
    syms=[ln.split()[-1].split("@")[0] for ln in p2.stdout.splitlines() if ln.strip()]
    ck(f"{vn}_exe_nm_u_exit0_no_uv", p2.returncode==0 and not any(s.startswith("uv_") for s in syms), repr([s for s in syms if s.startswith("uv_")]))
    ck(f"{vn}_exe_steady_clock_undef", any("steady_clock" in s for s in syms), "")
for name in ("probe-wrongseed-step18.log","compat-step18.log","task-start-compat-step18.log"):
    pth=f"{STEP}/logs/{name}"
    txt=open(pth).read() if os.path.exists(pth) else ""
    if name.startswith("probe"):
        oklog = "checks_passed=15/15" in txt and txt.rstrip().endswith("RESULT=PASS")
    else:
        oklog = "COMPAT_RESULT=PASS" in txt
    ck(f"{name}_pass", oklog, txt[-80:].replace("\n"," | "))
passed=sum(1 for _,ok,_ in checks if ok)
log=STEP+"/logs/verify-step18.log"
with open(log,"w") as fh:
    fh.write("# Step 18 independent verifier (recomputed from artifacts/raw TIMING lines, no timing reruns)\n")
    fh.write(f"recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
    fh.write(f"calib_medians_sorted_unique={sorted(set(calib_medians))} count={len(calib_medians)}\n")
    fh.write("quantile_definition=linear interpolation on sorted samples at position q*(n-1); header medians compared with tolerance 0.11 ns for float formatting only\n")
    for n,ok,d in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {n} {d}\n")
    fh.write(f"checks_passed={passed}/{len(checks)}\nRESULT={'PASS' if passed==len(checks) else 'FAIL'}\n")
print(f"verify checks={passed}/{len(checks)} log={log}")
for n,ok,d in checks:
    if not ok: print("FAIL",n,d)
sys.exit(0 if passed==len(checks) else 1)
