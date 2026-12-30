#!/usr/bin/env python3
"""Corrective evidence recomputation (NO new experimental runs):
parse saved TIMING lines from the three frozen run logs, recompute
entry/resume/pair distributions per cell, and the direct-vs-indirect
and O0-vs-O2 median differences with p10-p90 interval overlap.
Writes logs/corrective-stats-step18.log."""
import datetime, math, os, re, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
def parse_tokens(ln):
    d={}
    for t in ln.split():
        if "=" in t:
            k,v=t.split("=",1); d[k]=v
    return d
def iv(d,k):
    return int(d.get(k,-999))
def quantile(s,q):
    pos=q*(len(s)-1); lo=math.floor(pos); hi=math.ceil(pos)
    if lo==hi: return float(s[int(pos)])
    return float(s[lo]*(hi-pos)+s[hi]*(pos-lo))
def stats(vals):
    s=sorted(vals)
    return {"n":len(s),"min":s[0],"p10":quantile(s,0.10),"median":quantile(s,0.5),"p90":quantile(s,0.90),"p99":quantile(s,0.99),"max":s[-1],"mean":sum(s)/len(s)}
def overlap(a,b):
    lo=max(a["p10"],b["p10"]); hi=min(a["p90"],b["p90"])
    return ("DISJOINT" if hi<lo else f"overlap_width={hi-lo:.1f}")
def main():
    out=[]
    out.append("# Step 18 corrective recomputation from saved TIMING lines (no new runs)")
    out.append(f"recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    out.append("quantile=linear interpolation at q*(n-1); intervals below are p10-p90 of pair_ns")
    cells={}  # (run,variant,mode,target) -> {entry,resume,pair stats}
    for rid in ("001","002","003"):
        txt=open(f"{STEP}/logs/run-step18-run-{rid}.log").read()
        for vn in ("o0","o2"):
            for mode in ("direct","indirect"):
                for t in ("small","large"):
                    label=f"[host run {vn} {mode} {t}]"
                    seg=txt.split(label,1)[1].split("\n[",1)[0]
                    meas=[parse_tokens(ln) for ln in seg.splitlines() if ln.startswith("TIMING ") and "phase=measured" in ln]
                    assert len(meas)==2000, (rid,vn,mode,t,len(meas))
                    st={f:stats([iv(d,f+"_ns") for d in meas]) for f in ("entry","resume","pair")}
                    cells[(rid,vn,mode,t)]=st
                    out.append(f"run-{rid} {vn} {mode} {t} entry_med={st['entry']['median']:.1f} entry_p10={st['entry']['p10']:.1f} entry_p90={st['entry']['p90']:.1f} resume_med={st['resume']['median']:.1f} resume_p10={st['resume']['p10']:.1f} resume_p90={st['resume']['p90']:.1f} pair_med={st['pair']['median']:.1f} pair_p10={st['pair']['p10']:.1f} pair_p90={st['pair']['p90']:.1f} pair_mean={st['pair']['mean']:.1f} pair_min={st['pair']['min']} pair_max={st['pair']['max']}")
    out.append("")
    out.append("## direct vs indirect (pair_ns median difference = |direct-indirect|, rounded texts use exact medians)")
    for rid in ("001","002","003"):
        for vn in ("o0","o2"):
            for t in ("small","large"):
                a=cells[(rid,vn,"direct",t)]["pair"]; b=cells[(rid,vn,"indirect",t)]["pair"]
                out.append(f"run-{rid} {vn} {t} direct_med={a['median']:.1f}[{a['p10']:.1f},{a['p90']:.1f}] indirect_med={b['median']:.1f}[{b['p10']:.1f},{b['p90']:.1f}] absdiff={abs(a['median']-b['median']):.1f} {overlap(a,b)}")
    out.append("")
    out.append("## O0 vs O2 (pair_ns)")
    for rid in ("001","002","003"):
        for mode in ("direct","indirect"):
            for t in ("small","large"):
                a=cells[(rid,"o0",mode,t)]["pair"]; b=cells[(rid,"o2",mode,t)]["pair"]
                out.append(f"run-{rid} {mode} {t} o0_med={a['median']:.1f}[{a['p10']:.1f},{a['p90']:.1f}] o2_med={b['median']:.1f}[{b['p10']:.1f},{b['p90']:.1f}] absdiff={abs(a['median']-b['median']):.1f} signed_o0_minus_o2={a['median']-b['median']:.1f} {overlap(a,b)}")
    out.append("")
    out.append("## small vs large entry_ns medians (per variant/mode/run)")
    for rid in ("001","002","003"):
        for vn in ("o0","o2"):
            for mode in ("direct","indirect"):
                s=cells[(rid,vn,mode,"small")]["entry"]; l=cells[(rid,vn,mode,"large")]["entry"]
                out.append(f"run-{rid} {vn} {mode} small={s['median']:.1f} large={l['median']:.1f} diff_large_minus_small={l['median']-s['median']:.1f}")
    out.append("")
    out.append("## summary ranges")
    pair_meds=[c["pair"]["median"] for c in cells.values()]
    out.append(f"pair_median_min={min(pair_meds):.1f} pair_median_max={max(pair_meds):.1f} cells={len(cells)}")
    with open(STEP+"/logs/corrective-stats-step18.log","w") as fh:
        fh.write("\n".join(out)+"\n")
    print("\n".join(out))
    return 0
if __name__=="__main__": sys.exit(main())
