#!/usr/bin/env python3
import hashlib, math, os, re, statistics, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step22"
LOGS=STEP+"/logs"
OUT=open(LOGS+"/verify-step22.log","w")
fails=[]; total=0
def sha(p):
    try: return hashlib.sha256(open(p,"rb").read()).hexdigest()
    except Exception: return "missing"
def sz(p):
    try: return os.path.getsize(p)
    except Exception: return -1
def check(name,cond,detail=""):
    global total; total+=1
    OUT.write(f"{'PASS' if cond else 'FAIL'} {name} {detail}\n")
    if not cond: fails.append(name)
def parse_kv(line):
    return dict(re.findall(r"(\w+)=([^\s]+)",line))
# --- source-derived #62 patterns ---
kc=open(WT+"/.pdca/issue-62/rv1/gc/kernel.c").read()
pc=open(WT+"/.pdca/issue-62/rv1/gc/Program.cs").read()
OUT.write(f"kernel.c sha256={sha(WT+'/.pdca/issue-62/rv1/gc/kernel.c')} size={sz(WT+'/.pdca/issue-62/rv1/gc/kernel.c')}\n")
OUT.write(f"Program.cs sha256={sha(WT+'/.pdca/issue-62/rv1/gc/Program.cs')} size={sz(WT+'/.pdca/issue-62/rv1/gc/Program.cs')}\n")
OUT.write(f"report.md sha256={sha(WT+'/.pdca/issue-62/rv1/gc/report.md')} size={sz(WT+'/.pdca/issue-62/rv1/gc/report.md')}\n")
check("kernel_signature","uint32_t batch(uint32_t *a, uint32_t x, int n, int64_t *p)" in kc)
check("kernel_j_and_recurrence","unsigned j=i&4095" in kc and "x=(x^a[j])*1664525u+1013904223u" in kc and "a[j]=x" in kc)
check("kernel_stamps","if ((i&255)==255) *p++=stamp()" in kc and "*p=stamp()" in kc)
check("kernel_stamp_clock","clock_gettime(CLOCK_MONOTONIC" in kc)
check("program_init_4096","for(int j=0;j<4096;j++) a[j]=(uint)j+17" in pc)
check("program_hash31","hash=unchecked(hash*31+a[i])" in pc)
check("program_seed_carry","uint x=1" in pc and "x=batch(a,x,n,points+(long)b*stride)" in pc)
check("program_warmup_reset","Reset(a)" in pc and "512" in pc)
check("program_stamps_managed","if((i&255)==255) *p++=Stopwatch.GetTimestamp()" in pc)
# --- plan / gen / IR ---
plan=WT+"/.pdca/issue-104-105/rv1/plan-step22-boundary.md"
check("plan_sha",sha(plan)=="6936d90d30e541f1e7141260e1b0f1f44f1591ad5724f353c54965f027eae7a5",sha(plan))
gen=open(STEP+"/src/gen22.cpp").read()
check("gen_irbuilder","IRBuilder<>" in gen and "sync_kernel_batch" in gen)
check("gen_no_coro","coro." not in gen and "co_await" not in gen)
for fn,rel in [("raw","ir/sync_kernel.ll"),("o0","build/o0.ll"),("o2","build/o2.ll")]:
    txt=open(STEP+"/"+rel).read()
    check(f"{fn}_ir_signature","define i32 @sync_kernel_batch(i32" in txt and "i32* %a" in txt and "i64* %p" in txt,rel)
    check(f"{fn}_ir_target",'target triple = "x86_64-pc-linux-gnu"' in txt)
    check(f"{fn}_ir_constants","4095" in txt and "1664525" in txt and "1013904223" in txt)
    nstamp=txt.count("call i64 @stamp()")+txt.count("call i64 @stamp()")  # raw plain
    nstamp2=len(re.findall(r"call .*@stamp\(\)",txt))
    check(f"{fn}_ir_two_stamp_calls",nstamp2==2,f"calls={nstamp2}")
    check(f"{fn}_ir_no_coro","llvm.coro" not in txt)
    OUT.write(f"IR {fn} {rel} sha256={sha(STEP+'/'+rel)} size={sz(STEP+'/'+rel)}\n")
# raw IR phi/order specifics
raw=open(STEP+"/ir/sync_kernel.ll").read()
check("raw_ir_j_and", "%j = and i32 %i, 4095" in raw)
check("raw_ir_stamp_cond","%i.mod256 = and i32 %i, 255" in raw and "%is.stamp = icmp eq i32 %i.mod256, 255" in raw)
# master log exits
master=open(LOGS+"/run-step22.log").read()
check("master_RESULT_PASS","RESULT=PASS" in master and "FAILURES=[]" in master)
for lbl in ["build gen22","run gen22 (LD unset, rpath)","opt o0","llc o0","opt o2","llc o2","build host_verify o0","build host_timing o0","build host_verify o2","build host_timing o2","run verify o0","run verify o2"]:
    m=re.search(r"\["+re.escape(lbl)+r"\].*? exit=(\S+)",master,re.S)
    check(f"master_exit0_{lbl}",bool(m) and m.group(1)=="0",m.group(1) if m else "absent")
check("master_nm_sync_o0","sync_kernel_batch" in master)
# first failed run preserved
ff=LOGS+"/run-step22-first-failed.log"
check("first_failed_preserved",os.path.exists(ff) and "undefined reference to `batch'" in open(ff).read(),f"sha256={sha(ff)} size={sz(ff)}")
# --- pure python simulation ---
def sim(seq,x0):
    a=[j+17 for j in range(4096)]; x=x0
    for n in seq:
        for i in range(n if n>0 else 0):
            j=i&4095
            x=((x^a[j])*1664525+1013904223)&0xFFFFFFFF
            a[j]=x
    h=0
    for v in a: h=(h*31+v)&0xFFFFFFFFFFFFFFFF
    return x,h
def slots(n):
    return 1+sum(1 for i in range(n if n>0 else 0) if i%256==255)
for var in ["o0","o2"]:
    lines=open(LOGS+f"/verify-{var}.log").read().splitlines()
    cases=[l for l in lines if l.startswith("CASE ")]
    check(f"{var}_verify_cases16",len(cases)==16,f"cases={len(cases)}")
    check(f"{var}_verify_done","VERIFY_DONE cases=16" in lines[-1] if lines else False)
    for l in cases:
        kv=parse_kv(l); idx=kv.get("#","?")
        # idx is positional token after CASE; parse_kv misses it, recover
        m=re.match(r"CASE (\d+) kind=(\w+)",l); idx=m.group(1); kind=m.group(2)
        if kind=="single": seq=[int(kv["n"])]
        else: seq=[int(s) for s in kv["seq"].split(",")]
        x0=int(kv["x0"]); ex,eh=sim(seq,x0); es=sum(slots(n) for n in seq)
        ok=(int(kv["ref_x"])==ex and int(kv["gen_x"])==ex and int(kv["ref_hash"])==eh and int(kv["gen_hash"])==eh and kv["buf_eq"]=="1" and int(kv["pslots_ref"])==es and int(kv["pslots_gen"])==es and int(kv["pexp"])==es and kv["sentinel_tail_ref"]=="1" and kv["sentinel_tail_gen"]=="1" and kv["mono_ref"]=="1" and kv["mono_gen"]=="1")
        check(f"{var}_case{idx}_py_sim_eq_ref_gen",ok,f"exp_x={ex} exp_hash={eh} exp_slots={es} line={l[:80]}")
# --- timing stats + refchain confirmation ---
TABLE={0:(1000,20000),256:(1000,10000),4096:(512,2000),65536:(100,300),1048576:(20,60)}
def nr(sortedv,q):
    k=max(1,math.ceil(q*len(sortedv))); return sortedv[min(k,len(sortedv))-1]
stats={}
for var in ["o0","o2"]:
    pooled={}
    for runidx in [1,2,3]:
        for n,(warm,meas) in TABLE.items():
            p=f"{LOGS}/timing-{var}-run{runidx:03d}-n{n}.log"
            txt=open(p).read().splitlines()
            batches=[]; seq_ok=True; res=None; meta=None
            for li,l in enumerate(txt):
                if l.startswith("BATCH "):
                    kv=parse_kv(l); batches.append((int(kv["idx"]),int(kv["ns"])))
                elif l.startswith("RESULT_CHAIN "): res=parse_kv(l)
                elif l.startswith("TIMING_META "): meta=parse_kv(l)
            idxs_ok=[b[0] for b in batches]==list(range(meas))
            ns=[b[1] for b in batches]
            ref=open(f"{LOGS}/refchain-n{n}.log").read().splitlines()
            rkv=parse_kv(ref[0]) if ref else {}
            chain_ok=bool(res) and int(res["measured_completed"])==meas and int(res["final_x"])==int(rkv.get("final_x",-1)) and res["buffer_hash"]==rkv.get("buffer_hash") and int(res["n"])==n
            check(f"timing_{var}_run{runidx}_n{n}_count_idx",len(ns)==meas and idxs_ok,f"count={len(ns)} req={meas}")
            check(f"timing_{var}_run{runidx}_n{n}_ns_nonneg",all(v>=0 for v in ns),f"min={min(ns) if ns else 'na'}")
            check(f"timing_{var}_run{runidx}_n{n}_refchain_final",chain_ok,f"res={res} ref={rkv}")
            check(f"timing_{var}_run{runidx}_n{n}_slots",bool(res) and int(res["stamp_slots_per_batch"])==slots(n))
            s=sorted(ns); pooled.setdefault(n,[]).extend(ns)
            mean=sum(ns)/len(ns); sd=statistics.stdev(ns) if len(ns)>1 else 0.0; varv=statistics.variance(ns) if len(ns)>1 else 0.0
            med=nr(s,0.5); p99=nr(s,0.99)
            stats[(var,runidx,n)]=dict(count=len(ns),min=s[0],median=med,mean=mean,sd=sd,var=varv,p99=p99,max=s[-1])
            OUT.write(f"STAT {var} run={runidx} n={n} count={len(ns)} min_ns={s[0]} median_nr_ns={med} mean_ns={mean:.3f} sd_ns={sd:.3f} var_ns2={varv:.3f} p99_nr_ns={p99} max_ns={s[-1]}\n")
    for n in TABLE:
        ns=pooled[n]; s=sorted(ns); mean=sum(ns)/len(ns); sd=statistics.stdev(ns); varv=statistics.variance(ns); med=nr(s,0.5); p99=nr(s,0.99)
        OUT.write(f"POOLED {var} n={n} count={len(ns)} min_ns={s[0]} median_nr_ns={med} mean_ns={mean:.3f} sd_ns={sd:.3f} var_ns2={varv:.3f} p99_nr_ns={p99} max_ns={s[-1]} median_ns_per_iter={(med/n if n else 0):.6f}\n")
        stats[(var,0,n)]=dict(count=len(ns),min=s[0],median=med,mean=mean,sd=sd,var=varv,p99=p99,max=s[-1])
# harness floor from n=0 pooled medians
for var in ["o0","o2"]:
    st=stats[(var,0,0)]
    OUT.write(f"HARNESS_FLOOR {var} n0_median_nr_ns={st['median']} n0_mean_ns={st['mean']:.3f} n0_min_ns={st['min']} note=two external stamp calls plus kernel final stamp and call/ret; not subtracted from other sizes\n")
    check(f"{var}_n0_floor_sane",0<st['median']<1000,f"median={st['median']}")
OUT.write(f"CHECKS total={total} passed={total-len(fails)} failed={len(fails)} fails={fails}\n")
OUT.write("RESULT="+("PASS" if not fails else "FAIL")+"\n")
OUT.close()
print(f"verify total={total} passed={total-len(fails)} failed={len(fails)} fails={fails}")
print("log sha256=",sha(LOGS+"/verify-step22.log"))
sys.exit(0 if not fails else 4)
