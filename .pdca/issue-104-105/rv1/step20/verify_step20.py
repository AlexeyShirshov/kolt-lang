#!/usr/bin/env python3
"""Step 20 independent verifier: recomputes separated allocation
totals directly from the persisted binary traces (run-001..003) with
its own classifier, and compares against runner logs/analysis.json.
Also re-checks pins, cross-run byte identity, dropped counters,
probe semantics log, and libuv uv_fs_read embedded-bufs structure."""
import collections, datetime, hashlib, json, os, re, struct, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step20"
S17 = WT + "/.pdca/issue-104-105/rv1/step17"
HOME = os.path.expanduser("~")
L = HOME + "/.local/llvm-14/usr/lib/llvm-14"; BIN = L + "/bin"
LD = L + "/lib:" + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu"
FMT = "<QIIQQQQqIIQQQQQ32s"; SZ = struct.calcsize(FMT)
MN = {1:"SNAPSHOT",2:"ITER_BEGIN",3:"SUBMIT_BEGIN",4:"SUBMIT_END",5:"RAMP_RETURN",6:"YIELD",
      7:"CALLBACK_BEGIN",8:"REQ_CLEANUP_BEGIN",9:"REQ_CLEANUP_END",10:"OUTCOME",11:"RESUME_BEGIN",
      12:"RESUME_END",13:"DESTROY_BEGIN",14:"DESTROY_END",15:"ITER_COMPLETE",16:"HOST_END"}
CATS = ["frame","request","buffer","adapter","libuv","unattributed"]
PINS = {
  S17+"/ir/post-lowering.ll": "8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
  S17+"/ir/pre-lowering.ll": "a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a",
  S17+"/src/gen17.cpp": "8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
  S17+"/src/host.cpp": "bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
  WT+"/.pdca/issue-104-105/rv1/plan-step20-boundary.md": "450ec4408de0f14ffbfe70f5c56db45f7bb3cb4a8224073d85206a0c22792f2f",
}
def sha(p):
    try: return hashlib.sha256(open(p,"rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def run(argv, env_extra=None, timeout=120):
    env = dict(os.environ)
    if env_extra: env.update(env_extra)
    p = subprocess.run(argv, cwd=WT, capture_output=True, text=True, env=env, timeout=timeout)
    return p.returncode, p.stdout, p.stderr
def recs_of(path):
    data = open(path,"rb").read(); out=[]; mods=[]
    for off in range(0, len(data)-SZ+1, SZ):
        (seq,kind,func,size,ptr,oldptr,tid,it,stage,mark,a1,a2,c0,c1,c2,mod)=struct.unpack_from(FMT,data,off)
        r={"seq":seq,"kind":kind,"func":func,"size":size,"ptr":ptr,"oldptr":oldptr,"tid":tid,
           "iter":it,"stage":stage,"mark":mark,"a1":a1,"a2":a2,"c0":c0,"c1":c1,"c2":c2}
        out.append(r)
        if kind==4: mods.append((mod.split(b"\x00")[0].decode("utf-8","replace"),a1,a2))
    return out, mods
def mod_of(addr, mods):
    for n,b,e in mods:
        if b<=addr<e: return n, addr-b
    return "?", addr
def sym_at(off, syms):
    for n,(a,s) in sorted(syms.items(), key=lambda kv: kv[1][0]):
        if a<=off and (s<0 or off<a+s): return n, True
    return "?", False
def s64(u): return u-(1<<64) if u>=(1<<63) else u

def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    checks=[]; recs=[]
    def check(name, ok, detail=""): checks.append((name,bool(ok),detail))
    def rec(label, argv, env_extra=None, timeout=120):
        rc,o,e = run(argv, env_extra, timeout); recs.append((label,argv,rc,o,e)); return rc,o,e
    for p,h in PINS.items(): check(f"pin_{os.path.basename(p)}_{h[:8]}", sha(p)==h, sha(p))
    # exe symbols from run-001 (other runs proven byte-identical below)
    exe1 = STEP+"/build/run-001/host20"
    rc,o,e = rec("llvm-nm exe run-001", [os.path.join(BIN,"llvm-nm"),"-g","-S","--defined-only",exe1], {"LD_LIBRARY_PATH":LD})
    check("nm_exe_exit0", rc==0, f"exit={rc}")
    syms={}
    for ln in o.splitlines():
        m=re.match(r"^([0-9a-f]+)\s+([0-9a-f]+)\s+([Tt])\s+(\S+)\s*$", ln.strip())
        if m: syms[m.group(4)]=(int(m.group(1),16),int(m.group(2),16))
    check("exe_syms_present", all(s in syms for s in ("suspend_read_small","call_entry_direct_small","adapter_submit_read")), repr(sorted(syms)[:8]))
    # libuv embedded bufs
    libuv_path = os.path.realpath("/lib/x86_64-linux-gnu/libuv.so.1")
    rc,o,e = rec("objdump uv_fs_read", ["objdump","-d","--disassemble=uv_fs_read",libuv_path])
    compact = o.replace(" ","").replace("\t","")
    check("libuv_nbufs_le4_cmp", "$0x4,%r8d" in compact, "")
    check("libuv_bufs_embedded_0x178", "0x178(%rsi)" in compact, "")
    ins=[]; parsed=[]
    for ln in o.splitlines():
        m=re.match(r"^\s+([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*\t?(.*)$", ln)
        if m: parsed.append((int(m.group(1),16), m.group(2)))
    bufs_ret={parsed[i+1][0] for i,(a,t) in enumerate(parsed) if "call" in t and ("*" in t or "malloc" in t) and i+1<len(parsed)}
    check("libuv_bufs_heap_callsite_exists", len(bufs_ret)>=1, repr(sorted(hex(x) for x in bufs_ret)))
    hashes_exe=[]; hashes_so=[]; hashes_obj=[]; hashes_ll=[]
    per_run={}
    for rid in ("001","002","003"):
        bdir = STEP+f"/build/run-{rid}"
        hashes_exe.append(sha(bdir+"/host20")); hashes_so.append(sha(bdir+"/alloctrace.so"))
        hashes_obj.append(sha(bdir+"/o0.o")); hashes_ll.append(sha(bdir+"/o0.ll"))
        analysis = json.load(open(bdir+"/analysis.json"))
        trace = bdir+"/trace.bin"
        rs, mods = recs_of(trace)
        exe_mods = {n for n,_,_ in mods if n.startswith("host") or n=="(main)"}
        # windows + handles
        win={}; handle={}
        for r in rs:
            if r["kind"]!=3: continue
            nm=MN.get(r["mark"])
            it = r["a1"] if nm in ("ITER_BEGIN","ITER_COMPLETE") else r["iter"]
            w = win.setdefault(it,{})
            if nm=="ITER_BEGIN": w["begin"]=r["seq"]
            if nm=="ITER_COMPLETE": w["end"]=r["seq"]; w["ok"]=(r["a2"]&1)==1
            if nm=="RAMP_RETURN": handle[it]=r["a1"]
        def classify(r):
            m0,o0 = mod_of(r["c0"],mods); m1,o1 = mod_of(r["c1"],mods)
            if "alloctrace" in m0: return "unattributed"
            if m0 in exe_mods and r["ptr"] and handle.get(r["iter"])==r["ptr"]:
                sn,inr = sym_at(o0,syms)
                if sn=="suspend_read_small" and inr: return "frame"
            if "libuv" in m0 and o0 in bufs_ret: return "request"
            if "libuv" in m0 or (m0 not in exe_mods and "libuv" in m1): return "libuv"
            if m0 in exe_mods:
                sn,inr = sym_at(o0,syms)
                if sn.startswith("adapter_") or sn in ("start_iteration","on_read","cleanup_read_req_once","submit_close","on_open","on_close","main"):
                    return "adapter"
            return "unattributed"
        ptrcat={}
        tot={c:{"alloc":0,"bytes":0,"free":0} for c in CATS}
        wtot={c:{"alloc":0,"bytes":0,"free":0} for c in CATS}
        measured=[i for i,w in win.items() if i>=20 and w.get("ok")]
        warm=[i for i,w in win.items() if i<20 and w.get("ok")]
        for r in rs:
            if r["kind"]==1:
                c=classify(r)
                if r["oldptr"]: ptrcat.pop(r["oldptr"],None)
                if r["ptr"]: ptrcat[r["ptr"]]=c
            elif r["kind"]==2:
                c=ptrcat.pop(r["ptr"],"unattributed") if r["ptr"] else "unattributed"
            else: continue
            for scope,iters in (("m",measured),("w",warm)):
                for i in iters:
                    if win[i]["begin"] < r["seq"] <= win[i]["end"] and r["iter"]==i:
                        t = tot if scope=="m" else wtot
                        if r["kind"]==1: t[c]["alloc"]+=1; t[c]["bytes"]+=r["size"]
                        else: t[c]["free"]+=1
                        break
        per_run[rid]={"tot":tot,"wtot":wtot,"measured":len(measured),"warm":len(warm)}
        check(f"run{rid}_denominator_100", len(measured)==100 and len(warm)==20, f"m={len(measured)} w={len(warm)}")
        check(f"run{rid}_totals_match_analysis_json", analysis["measured_totals"]==tot and analysis["warmup_totals"]==wtot and analysis["denominator"]==100, "")
        for c in CATS:
            e=tot[c]
            check(f"run{rid}_{c}_frame_or_zero", (e["alloc"]==100 and e["bytes"]==4000 and e["free"]==100) if c=="frame" else (e["alloc"]==0 and e["bytes"]==0), repr(e))
        check(f"run{rid}_warmup_frame", wtot["frame"]["alloc"]==20 and wtot["frame"]["bytes"]==800, repr(wtot["frame"]))
        # dropped counters
        snap=[r for r in rs if r["kind"]==3 and r["mark"]==1]
        hend=[r for r in rs if r["kind"]==3 and r["mark"]==16]
        check(f"run{rid}_dropped_zero_after_snapshot", len(snap)==1 and len(hend)==1 and snap[0]["a2"]==hend[0]["a2"], f"snap={snap[0]['a2'] if snap else '?'} end={hend[0]['a2'] if hend else '?'}")
        # worker tids whole trace + measured windows
        loop_tid = analysis["loop_tid"]
        wtids = sorted({r["tid"] for r in rs if r["tid"]!=loop_tid})
        check(f"run{rid}_worker_tids_recorded", True, f"other_tids_in_trace={wtids} loop_tid={loop_tid}")
        # runner log lines
        logtxt = open(STEP+f"/logs/run-step20-run-{rid}.log").read()
        check(f"run{rid}_log_pass_73", "checks_passed=73/73" in logtxt and "\nRESULT=PASS\n" in logtxt, "")
        mlines = dict()
        for ln in logtxt.splitlines():
            m=re.match(r"^MEASURED category=(\S+) alloc=(\d+) bytes=(\d+) free=(\d+)", ln)
            if m: mlines[m.group(1)]=(int(m.group(2)),int(m.group(3)),int(m.group(4)))
        check(f"run{rid}_log_measured_lines_match", all(mlines.get(c)==(tot[c]["alloc"],tot[c]["bytes"],tot[c]["free"]) for c in CATS), repr(mlines))
        check(f"run{rid}_o0_canonical", hashes_obj[-1]=="f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0" and hashes_ll[-1]=="7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88", "")
    check("crossrun_exe_byte_identical", len(set(hashes_exe))==1, repr(hashes_exe))
    check("crossrun_so_byte_identical", len(set(hashes_so))==1, repr(hashes_so))
    check("crossrun_obj_ll_identical", len(set(hashes_obj))==1 and len(set(hashes_ll))==1, "")
    check("crossrun_totals_identical", per_run["001"]["tot"]==per_run["002"]["tot"]==per_run["003"]["tot"], "")
    # probes log + worker trace reparse
    plog = open(STEP+"/logs/probe-semantics-step20.log").read()
    check("probe_semantics_pass", "checks_passed=13/13" in plog and "RESULT=PASS" in plog, "")
    wrs,_ = recs_of(STEP+"/probes/worker-trace.bin")
    wa=[r for r in wrs if r["kind"]==1 and r["size"] in (1234,77)]
    check("worker_probe_trace_reparse", len(wa)==2 and len({r["tid"] for r in wa})==1 and all(r["stage"]==2 and r["iter"]==0 for r in wa), repr([(r["size"],r["tid"],r["stage"]) for r in wa]))
    failed=[c for c in checks if not c[1]]
    log = STEP+"/logs/verify-step20.log"
    with open(log,"w") as fh:
        fh.write("# Step 20 independent verification (recompute from traces; run-001 exe symbols, cross-run byte identity proven)\n")
        fh.write(f"recorded_utc={now}\nlibuv={libuv_path} sha256={sha(libuv_path)}\nbufs_heap_return_offsets={[hex(x) for x in sorted(bufs_ret)]}\n")
        for rid in ("001","002","003"):
            fh.write(f"run-{rid} measured={per_run[rid]['tot']!r} warmup={per_run[rid]['wtot']!r}\n")
        fh.write(f"hashes exe={hashes_exe!r} so={hashes_so!r} obj={hashes_obj!r} ll={hashes_ll!r}\n")
        fh.write("checks:\n")
        for name,ok,detail in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={len(checks)-len(failed)}/{len(checks)}\n--- command records ---\n")
        for label,argv,rc,o,e in recs:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc}\nstdout:\n"+(o if o else "(empty)\n"))
            if e: fh.write("stderr:\n"+e)
        fh.write(f"\nRESULT={'PASS' if not failed else 'FAIL'}\n")
    print(f"verify: {len(checks)-len(failed)}/{len(checks)} RESULT={'PASS' if not failed else 'FAIL'} log={log}")
    for name,ok,detail in checks:
        if not ok: print(f"  FAIL {name} {detail}")
    return 0 if not failed else 1

if __name__=="__main__":
    sys.exit(main())
