#!/usr/bin/env python3
"""Step 16 verifier (no product rerun): re-checks frozen candidate files,
persisted run/probe/compat logs, IR features, ELF .text/symbols and layout
computation. Writes logs/verify-step16.log; exit 0 iff all checks pass."""
import collections, hashlib, os, re, struct, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
HOST=STEP+"/src/host.cpp"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step16-boundary.md"
POST=WT+"/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
def sha(p):
    try: return hashlib.sha256(open(p,"rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def sz(p):
    try: return os.path.getsize(p)
    except FileNotFoundError: return -1
def elf_text(path):
    data=open(path,"rb").read()
    e_shoff=struct.unpack_from("<Q",data,0x28)[0]
    e_shentsize,e_shnum,e_shstrndx=struct.unpack_from("<HHH",data,0x3A)
    secs=[]
    for i in range(e_shnum):
        off=e_shoff+i*e_shentsize
        name,_t,_f,_a,offset,size=struct.unpack_from("<IIQQQQ",data,off)
        secs.append((name,offset,size))
    so,ss=secs[e_shstrndx][1],secs[e_shstrndx][2]
    tab=data[so:so+ss]; out={}
    for ni,off,size in secs:
        end=tab.find(b"\x00",ni); out[tab[ni:end].decode()]= (off,size)
    off,size=out[".text"]
    return size, hashlib.sha256(data[off:off+size]).hexdigest(), {k:v[1] for k,v in out.items()}
def layout(frame_type):
    inner=frame_type[frame_type.find("{")+1:frame_type.rfind("}")].strip()
    fields=[f.strip() for f in inner.split(",")]
    info=[]
    for f in fields:
        if f.endswith("*"): info.append((8,8))
        elif f=="i32": info.append((4,4))
        elif f=="i1": info.append((1,1))
        elif f=="i8": info.append((1,1))
        elif f=="i64": info.append((8,8))
        else: info.append((-1,-1))
    off=0; offs=[]; align=1
    for size,al in info:
        align=max(align,al); off=(off+al-1)//al*al; offs.append(off); off+=size
    total=(off+align-1)//align*align
    return fields,info,offs,total,align
def main():
    checks=[]
    def check(n,ok,d=""): checks.append((n,bool(ok),d))
    # candidate file identities (run-001 canonical; equality across runs)
    cand={}
    for v in ("o0","o2"):
        irs=[f"{STEP}/build/run-00{i}/{v}.ll" for i in (1,2,3)]
        objs=[f"{STEP}/build/run-00{i}/{v}.o" for i in (1,2,3)]
        cand[v]={"ir_sha":sha(irs[0]),"ir_size":sz(irs[0]),"ir_equal":len({sha(p) for p in irs})==1,
                 "obj_sha":sha(objs[0]),"obj_size":sz(objs[0]),"obj_equal":len({sha(p) for p in objs})==1}
        check(f"{v}_ir_identical_across_runs", cand[v]["ir_equal"], cand[v]["ir_sha"])
        check(f"{v}_obj_identical_across_runs", cand[v]["obj_equal"], cand[v]["obj_sha"])
    check("host_exists", os.path.exists(HOST), sha(HOST))
    check("plan_sha", sha(PLAN)=="f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39", sha(PLAN))
    check("post_sha_preserved", sha(POST)=="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df", sha(POST))
    # IR features + layout
    for v in ("o0","o2"):
        irp=f"{STEP}/build/run-001/{v}.ll"; t=open(irp).read(); lines=t.splitlines()
        defines=[ln.strip() for ln in lines if ln.startswith("define")]
        frame=next((ln.strip() for ln in lines if ".Frame = type" in ln),"")
        fields,info,offs,total,align=layout(frame)
        cand[v].update({"frame_type":frame,"layout_fields":fields,"layout_info":info,"layout_offsets":offs,"layout_size":total,"layout_align":align,
                        "has_cleanup_define": any("@suspend_read.cleanup(" in d for d in defines),
                        "has_resume_define": any("@suspend_read.resume(" in d for d in defines),
                        "has_resumers": any(ln.startswith("@suspend_read.resumers") for ln in lines),
                        "dereferenceable40": "dereferenceable(40)" in t,
                        "malloc_call_lines":[ln.strip() for ln in lines if "@malloc(" in ln and "call" in ln],
                        "spill_store_lines": sum(1 for ln in lines if ".spill.addr" in ln and ln.strip().startswith("store "))})
        check(f"{v}_frame_layout_40_align8", total==40 and align==8 and offs==[0,8,16,24,32,36], f"offs={offs} size={total} align={align}")
        check(f"{v}_frame_dereferenceable40", cand[v]["dereferenceable40"], "")
        check(f"{v}_resume_define_and_no_presplit", cand[v]["has_resume_define"] and "coroutine.presplit" not in t, "")
        ts,tsha,sects=elf_text(f"{STEP}/build/run-001/{v}.o")
        cand[v].update({"text_size":ts,"text_sha":tsha,"sections":sects})
        check(f"{v}_elf_text_positive", ts>0, f"text={ts} sha={tsha}")
    check("frame_type_identical_both", cand["o0"]["frame_type"]==cand["o2"]["frame_type"], cand["o0"]["frame_type"])
    check("cleanup_define_o0_present_o2_absent_observed", cand["o0"]["has_cleanup_define"] and not cand["o2"]["has_cleanup_define"], "")
    check("resumers_o0_present_o2_absent_observed", cand["o0"]["has_resumers"] and not cand["o2"]["has_resumers"], "")
    check("malloc_call_present_both_ir", len(cand["o0"]["malloc_call_lines"])==1 and len(cand["o2"]["malloc_call_lines"])==1, f"{cand['o0']['malloc_call_lines']} | {cand['o2']['malloc_call_lines']}")
    check("spill_stores_retained_both", cand["o0"]["spill_store_lines"]>=1 and cand["o2"]["spill_store_lines"]>=1, f"o0={cand['o0']['spill_store_lines']} o2={cand['o2']['spill_store_lines']}")
    # run logs: RESULT PASS 118/118; first-failed preserved FAIL
    for i in (1,2,3):
        rid=f"00{i}"; lp=f"{STEP}/logs/run-step16-run-{rid}.log"; txt=open(lp).read() if os.path.exists(lp) else ""
        check(f"run{rid}_log_pass_118", "checks_passed=118/118" in txt and "\nRESULT=PASS\n" in txt, sha(lp))
        check(f"run{rid}_both_variants_measured100_4000", txt.count("recomputed_measured_frame_allocations=100 recomputed_measured_frame_bytes=4000 denominator_successful_measured=100")==2, str(txt.count("MEASURED_FRAME_ALLOCATIONS=100")))
        check(f"run{rid}_frame_alloc_events_240_matched40", txt.count("name=frame_allocation_classified")==240 and txt.count("matched=1 requested_size=40")==240, f"events={txt.count('name=frame_allocation_classified')}")
        check(f"run{rid}_iteration_complete_ok_240", txt.count("name=iteration_complete")==240 and txt.count("ok=1 successful=1")==240, "")
        check(f"run{rid}_measured_summary_100_per_variant", txt.count("MEASURED_FRAME_ALLOCATIONS=100")==2 and txt.count("MEASURED_FRAME_ALLOCATED_BYTES=4000")==2, "")
    for i in (1,2,3):
        fp=f"{STEP}/logs/run-step16-run-00{i}-first-failed.log"
        if os.path.exists(fp):
            txt=open(fp).read()
            check(f"run00{i}_first_failed_preserved", "checks_passed=116/118" in txt and "NOTEXT" in txt, sha(fp))
        else:
            check(f"run00{i}_first_failed_preserved", False, "missing")
    # probes + compat
    probes={"probe-wrongseed-step16.log":("checks_passed=20/20","PROBE_RESULT=PASS"),"probe-opt-llc-step16.log":("PROBE_RESULT=RECORDED",None),"probe-smoke-step16.log":(None,None),"compat-step16.log":("COMPAT_RESULT=PASS",None),"task-start-compat-step16.log":("COMPAT_RESULT=PASS",None)}
    for fn,(a,b) in probes.items():
        p=f"{STEP}/logs/{fn}"; txt=open(p).read() if os.path.exists(p) else ""
        ok = os.path.exists(p) and (a is None or a in txt) and (b is None or b in txt)
        check(f"log_{fn}", ok, sha(p) if os.path.exists(p) else "MISSING")
    # host source binds: wrap + ptr==handle classification text present
    hs=open(HOST).read()
    check("host_wrap_and_handle_classification", "__wrap_malloc" in hs and "__wrap_free" in hs and "ptr == h" in hs and "MEASURED_FRAME_ALLOCATIONS" in hs, "")
    check("host_no_timing_claim_tokens", "CLOCK_" not in hs and "std::chrono" not in hs and "steady_clock" not in hs and "clock_gettime" not in hs, "no clock API in measurement host (no timing claim)")
    passed=sum(1 for _,ok,_ in checks if ok); failed=len(checks)-passed
    log=f"{STEP}/logs/verify-step16.log"
    with open(log,"w") as fh:
        fh.write("# Step 16 verification (no product rerun)\n")
        fh.write(f"host={HOST} sha256={sha(HOST)} size={sz(HOST)}\n")
        fh.write(f"cand={cand!r}\n")
        fh.write("checks:\n")
        for n,ok,d in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {n} {d}\n")
        fh.write(f"checks_passed={passed}/{len(checks)} checks_failed={failed}\n")
        fh.write(f"RESULT={'PASS' if failed==0 else 'FAIL'}\n")
    print(f"verify: {passed}/{len(checks)} log={log}")
    return 0 if failed==0 else 1
if __name__=="__main__":
    sys.exit(main())
