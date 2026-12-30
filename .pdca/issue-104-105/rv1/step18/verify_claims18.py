#!/usr/bin/env python3
"""N=3 corrective verification from SAVED logs only (no experimental runs):
checks every summary assertion the recurrence/expert flagged -- resume vs
entry small->large distributions separately, calibration/quantum ranges
over all 24 processes, exact sequential cell order, episode cells, pair
median ranges, and p10-p90 touching(=overlap) cases."""
import collections, datetime, math, re, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
def parse_tokens(ln):
    d={}
    for t in ln.split():
        if "=" in t:
            k,v=t.split("=",1); d[k]=v
    return d
def iv(d,k): return int(d.get(k,-999))
def quantile(s,q):
    pos=q*(len(s)-1); lo=math.floor(pos); hi=math.ceil(pos)
    if lo==hi: return float(s[int(pos)])
    return float(s[lo]*(hi-pos)+s[hi]*(pos-lo))
def stats(vals):
    s=sorted(vals)
    return {"n":len(s),"min":s[0],"p10":quantile(s,0.10),"median":quantile(s,0.5),"p90":quantile(s,0.90),"max":s[-1],"mean":sum(s)/len(s)}
def main():
    out=[]
    out.append("# Step 18 n=3 claims verification from saved logs (no new runs)")
    out.append(f"recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    cells={}; calibs=[]; order=[]
    global_min_entry=None; global_min_resume=None
    for rid in ("001","002","003"):
        txt=open(f"{STEP}/logs/run-step18-run-{rid}.log").read()
        for m in re.finditer(r"\[host run (\w+) (\w+) (\w+)\]", txt):
            order.append((rid,)+m.groups())
        for vn in ("o0","o2"):
            for mode in ("direct","indirect"):
                for t in ("small","large"):
                    seg=txt.split(f"[host run {vn} {mode} {t}]",1)[1].split("\n[",1)[0]
                    cal=parse_tokens(next(ln for ln in seg.splitlines() if ln.startswith("CALIB ")))
                    calibs.append(cal)
                    meas=[parse_tokens(ln) for ln in seg.splitlines() if ln.startswith("TIMING ") and "phase=measured" in ln]
                    assert len(meas)==2000
                    st={f:stats([iv(d,f+"_ns") for d in meas]) for f in ("entry","resume","pair")}
                    cells[(rid,vn,mode,t)]=st
                    emin=min(iv(d,"entry_ns") for d in meas); rmin=min(iv(d,"resume_ns") for d in meas)
                    global_min_entry=emin if global_min_entry is None else min(global_min_entry,emin)
                    global_min_resume=rmin if global_min_resume is None else min(global_min_resume,rmin)
    out.append(f"calib_processes={len(calibs)} min_set={sorted(set(c['min_ns'] for c in calibs))} median_set={sorted(set(c['median_ns'] for c in calibs))} p90_set={sorted(set(c['p90_ns'] for c in calibs))} max_range_ns={[min(int(c['max_ns']) for c in calibs), max(int(c['max_ns']) for c in calibs)]} zero_counts={sorted(set(c['zero_count'] for c in calibs))}")
    out.append(f"global_measured_min_entry_ns={global_min_entry} global_measured_min_resume_ns={global_min_resume}")
    out.append("sequential_order_per_run:")
    for rid in ("001","002","003"):
        seq=[f"{v}/{m}/{t}" for (r,v,m,t) in order if r==rid]
        out.append(f"  run-{rid}: {' -> '.join(seq)}")
    out.append("resume small medians (12): "+str(sorted(set(cells[k]['resume']['median'] for k in cells if k[3]=='small')))+" values="+str([cells[k]['resume']['median'] for k in sorted(cells) if k[3]=='small']))
    out.append("resume large medians range: "+str((min(cells[k]['resume']['median'] for k in cells if k[3]=='large'), max(cells[k]['resume']['median'] for k in cells if k[3]=='large'))))
    for field in ("resume","entry"):
        diffs=[]
        for rid in ("001","002","003"):
            for vn in ("o0","o2"):
                for mode in ("direct","indirect"):
                    d=cells[(rid,vn,mode,"large")][field]['median']-cells[(rid,vn,mode,"small")][field]['median']
                    diffs.append((int(d),f"{rid}/{vn}/{mode}"))
        cnt=collections.Counter(d for d,_ in diffs)
        le11=[x for x in diffs if x[0]<=11]
        out.append(f"{field} large-small median diffs distribution={dict(sorted(cnt.items()))} <=11 count={len(le11)}/12 exceptions={[(d,w) for d,w in diffs if d>11]}")
    for field in ("pair",):
        for tt in ("small","large"):
            vals=[cells[k][field]['median'] for k in cells if k[3]==tt]
            out.append(f"{field} medians {tt}: min={min(vals)} max={max(vals)} all={sorted(vals)}")
        vals=[cells[k][field]['median'] for k in cells]
        out.append(f"{field} medians all24: min={min(vals)} max={max(vals)} count_in_54_97={sum(1 for v in vals if 54<=v<=97)}")
    def overlap_kind(a,b):
        lo=max(a["p10"],b["p10"]); hi=min(a["p90"],b["p90"])
        if hi<lo: return "DISJOINT"
        if hi==lo: return "TOUCHING(=overlap)"
        return "overlap"
    out.append("direct-vs-indirect pair p10-p90 kinds:")
    kinds=collections.Counter()
    for rid in ("001","002","003"):
        for vn in ("o0","o2"):
            for t in ("small","large"):
                a=cells[(rid,vn,"direct",t)]["pair"]; b=cells[(rid,vn,"indirect",t)]["pair"]
                k=overlap_kind(a,b); kinds[k]+=1
                out.append(f"  run-{rid} {vn}/{t} {k} med {a['median']:.1f} vs {b['median']:.1f}")
    out.append(f"  kinds={dict(kinds)}")
    out.append("O0-vs-O2 pair p10-p90 kinds:")
    kinds=collections.Counter()
    for rid in ("001","002","003"):
        for mode in ("direct","indirect"):
            for t in ("small","large"):
                a=cells[(rid,"o0",mode,t)]["pair"]; b=cells[(rid,"o2",mode,t)]["pair"]
                k=overlap_kind(a,b); kinds[k]+=1
                out.append(f"  run-{rid} {mode}/{t} {k} med {a['median']:.1f} vs {b['median']:.1f} signed={a['median']-b['median']:.1f}")
    out.append(f"  kinds={dict(kinds)}")
    out.append("episode cells (entry/resume/pair medians):")
    for key in [("003","o0","direct","large"),("003","o2","direct","large"),("002","o0","indirect","large"),("001","o0","direct","large"),("002","o0","direct","large")]:
        st=cells[key]
        out.append(f"  {key} entry={st['entry']['median']:.1f} resume={st['resume']['median']:.1f} pair={st['pair']['median']:.1f} pair_p10={st['pair']['p10']:.1f} pair_p90={st['pair']['p90']:.1f}")
    text="\n".join(out)+"\n"
    with open(STEP+"/logs/corrective-claims-check-step18.log","w") as fh: fh.write(text)
    print(text)
    return 0
if __name__=="__main__": sys.exit(main())
