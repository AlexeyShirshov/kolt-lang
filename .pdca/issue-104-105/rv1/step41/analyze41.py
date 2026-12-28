#!/usr/bin/env python3
"""Step 41 analysis: parse raw timing rows, recompute stats + Python model.
Writes logs/analysis41.json and logs/analysis41-summary.log.
Transition estimate per batch = median(pinvoke ns/call) - median(nativeonly ns/call).
IL-vs-native difference is reported separately and never used as transition.
Resolvable iff q1(pinvoke) - q3(nativeonly) > 0; else marked inconclusive."""
import hashlib, json, os, statistics, sys
from fractions import Fraction
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
LOGS=S41+"/logs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()

def parse_host(path):
    rows=[]; freq=None
    for ln in open(path,encoding="utf-8"):
        ln=ln.strip()
        if ln.startswith("# Stopwatch.Frequency="):
            freq=int(ln.split("=")[1].split()[0])
        elif ln.startswith("il,") or ln.startswith("pinvoke,"):
            f=ln.split(",")
            rows.append(dict(path=f[0],batch=int(f[1]),rep=int(f[2]),t0=int(f[3]),t1=int(f[4]),
                             iters=int(f[5]),x=int(f[6]),a0=int(f[7]),amid=int(f[8]),alast=int(f[9]),
                             alloc0=int(f[10]),alloc1=int(f[11]),gc0b=int(f[12]),gc0a=int(f[13])))
    return rows,freq

def parse_control(path,label):
    rows=[]
    for ln in open(path,encoding="utf-8"):
        ln=ln.strip()
        if ln.startswith("nativeonly,"):
            f=ln.split(",")
            rows.append(dict(path="nativeonly",run=label,batch=int(f[1]),rep=int(f[2]),
                             t0=int(f[3])*10**9+int(f[4]),t1=int(f[5])*10**9+int(f[6]),
                             iters=int(f[7]),x=int(f[8]),a0=int(f[9]),amid=int(f[10]),alast=int(f[11])))
    return rows

def stats(vals):
    v=sorted(vals)
    q=statistics.quantiles(v,n=4,method="inclusive")
    return dict(n=len(v),min=float(v[0]),q1=float(q[0]),median=float(statistics.median(v)),
                q3=float(q[2]),max=float(v[-1]),iqr=float(q[2]-q[0]),
                mean=float(statistics.fmean(v)),
                stdev=float(statistics.pstdev(v)) if len(v)>1 else 0.0)

host,freq=parse_host(LOGS+"/host-timing-1.log")
ctrl=parse_control(LOGS+"/control-timing-1.log",1)+parse_control(LOGS+"/control-timing-2.log",2)
ns_per_tick=Fraction(10**9,freq)
def ns_call_host(r): return float(Fraction(r["t1"]-r["t0"],1)*ns_per_tick/r["iters"])
def ns_call_ctrl(r): return float(Fraction(r["t1"]-r["t0"],r["iters"]))
batches=[0,16,256,4096]
out={"freq":freq,"ns_per_tick":float(ns_per_tick),"timer_granularity_ns":float(ns_per_tick),
     "rows":{"host":len(host),"control":len(ctrl)},"batches":{},"checks":{}}
# checkpoint equality per (batch,rep): il vs pinvoke vs nativeonly(run1,run2)
def cp(r): return (r["x"],r["a0"],r["amid"],r["alast"])
cp_bad=[]
hmap={(r["path"],r["batch"],r["rep"]):r for r in host}
cmap={(r["run"],r["batch"],r["rep"]):r for r in ctrl}
for b in batches:
    for rep in range(31):
        ref=cp(hmap[("pinvoke",b,rep)])
        if cp(hmap[("il",b,rep)])!=ref: cp_bad.append(("il",b,rep))
        for run in (1,2):
            if cp(cmap[(run,b,rep)])!=ref: cp_bad.append((f"native{run}",b,rep))
out["checks"]["checkpoint_mismatches"]=cp_bad
alloc_bad=[r for r in host if r["alloc1"]!=r["alloc0"]]
gc_bad=[r for r in host if r["gc0a"]!=r["gc0b"]]
out["checks"]["alloc_nonzero_rows"]=[{"path":r["path"],"batch":r["batch"],"rep":r["rep"],"delta":r["alloc1"]-r["alloc0"]} for r in alloc_bad]
out["checks"]["gc0_delta_rows"]=[{"path":r["path"],"batch":r["batch"],"rep":r["rep"],"delta":r["gc0a"]-r["gc0b"]} for r in gc_bad]
min_positive=min((r["t1"]-r["t0"]) for r in host if r["t1"]>r["t0"])
out["checks"]["min_positive_host_interval_ticks"]=min_positive
for b in batches:
    series={}
    for p in ("il","pinvoke"):
        series[p]=stats([ns_call_host(r) for r in host if r["path"]==p and r["batch"]==b])
    series["nativeonly"]=stats([ns_call_ctrl(r) for r in ctrl if r["batch"]==b])
    series["nativeonly_run1"]=stats([ns_call_ctrl(r) for r in ctrl if r["batch"]==b and r["run"]==1])
    series["nativeonly_run2"]=stats([ns_call_ctrl(r) for r in ctrl if r["batch"]==b and r["run"]==2])
    est=series["pinvoke"]["median"]-series["nativeonly"]["median"]
    lo=series["pinvoke"]["q1"]-series["nativeonly"]["q3"]
    hi=series["pinvoke"]["q3"]-series["nativeonly"]["q1"]
    il_diff=series["il"]["median"]-series["nativeonly"]["median"]
    resolvable = lo>0
    out["batches"][str(b)]={
        "ns_per_call":series,
        "transition_estimate_ns_per_call":est,
        "transition_interval_q1q3_ns_per_call":[lo,hi],
        "resolvable":resolvable,
        "conclusion":"resolved" if resolvable else "INCONCLUSIVE",
        "il_minus_nativeonly_median_ns_per_call_NOT_transition":il_diff,
        "ns_per_element_pinvoke_median": (series["pinvoke"]["median"]/b if b>0 else None),
        "completed_verified_calls_per_rep": dict(il=series["il"]["n"],pinvoke=series["pinvoke"]["n"],nativeonly=series["nativeonly"]["n"]),
    }
# enforced python model of verify sequence
def fill():
    return [(((i+1)*2654435761)&0xFFFFFFFF)^0x9E3779B9 for i in range(4096)]
def batchfn(a,x,n):
    for i in range(n):
        j=i&4095
        x=((x^a[j])*1664525+1013904223)&0xFFFFFFFF
        a[j]=x
    return x
a=fill(); x=0x12345678
for b in batches:
    for _ in range(17): x=batchfn(a,x,b)
h=1469598103934665603
for v in a: h=((h^v)*1099511628211)&0xFFFFFFFFFFFFFFFF
model={"x":x,"a0":a[0],"amid":a[2048],"alast":a[4095],"fnv":h}
out["python_model_verify"]=model
# compare against logs
exp="verify,x=%d,a0=%d,amid=%d,alast=%d,fnv=%d"%(x,a[0],a[2048],a[4095],h)
logtxt=open(LOGS+"/control-verify.log",encoding="utf-8").read()
out["checks"]["control_verify_matches_model"]=exp in logtxt
htxt=open(LOGS+"/host-verify.log",encoding="utf-8").read()
out["checks"]["host_verify_matches_model"]=(
    exp.replace("verify,","verify-il,") in htxt and exp.replace("verify,","verify-pinvoke,") in htxt)
with open(LOGS+"/analysis41.json","w",encoding="utf-8") as f: json.dump(out,f,indent=1)
lines=[]
lines.append(f"freq={freq} ns_per_tick={ns_per_tick} host_rows={len(host)} control_rows={len(ctrl)}")
lines.append(f"checkpoint_mismatches={cp_bad} alloc_nonzero_rows={len(alloc_bad)} gc0_delta_rows={len(gc_bad)} min_positive_ticks={min_positive}")
lines.append(f"model={model} control_match={out['checks']['control_verify_matches_model']} host_match={out['checks']['host_verify_matches_model']}")
for b in batches:
    B=out["batches"][str(b)]; s=B["ns_per_call"]
    lines.append(f"batch={b} calls/rep={host[0]['iters'] if b==0 else ''} " +
        f"il_med={s['il']['median']:.3f} pinv_med={s['pinvoke']['median']:.3f} nat_med={s['nativeonly']['median']:.3f} " +
        f"nat_med_run1={s['nativeonly_run1']['median']:.3f} nat_med_run2={s['nativeonly_run2']['median']:.3f} " +
        f"transition_est={B['transition_estimate_ns_per_call']:.3f}ns/call interval_q1q3=[{B['transition_interval_q1q3_ns_per_call'][0]:.3f},{B['transition_interval_q1q3_ns_per_call'][1]:.3f}] {B['conclusion']} " +
        f"il_minus_native_med={B['il_minus_nativeonly_median_ns_per_call_NOT_transition']:.3f} (NOT transition) " +
        f"iqr il={s['il']['iqr']:.3f} pinv={s['pinvoke']['iqr']:.3f} nat={s['nativeonly']['iqr']:.3f}")
summary="\n".join(lines)+"\n"
open(LOGS+"/analysis41-summary.log","w",encoding="utf-8").write(summary)
print(summary)
print("analysis41.json sha256",sha(LOGS+"/analysis41.json"),"summary sha256",sha(LOGS+"/analysis41-summary.log"))
ok = not cp_bad and out["checks"]["control_verify_matches_model"] and out["checks"]["host_verify_matches_model"]
sys.exit(0 if ok else 1)
