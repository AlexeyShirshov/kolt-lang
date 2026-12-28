#!/usr/bin/env python3
"""Step 21 semantic verification (104-LOC-1/104-WORKER-1 anchors).
Recomputes the LOC headline by a second method, re-pins accepted
evidence, and parses accepted run logs/analysis (no product reruns,
no rebuilds). Writes logs/verify-step21.log."""
import hashlib, importlib.util, json, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step21"
RV=WT+"/.pdca/issue-104-105/rv1"
LOG=STEP+"/logs/verify-step21.log"
HEAD="7980b0696388473d53adccffede357255027e049"
PINS={
 "step17/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 "step17/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
 "step17/observation-step17.md":"9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b",
 "step17/check-report-step17-accepted.md":"621d5368516eaf97324e63087ac5d5809ebe65a844581e9ee0b7d5d9c5d7794d",
 "step18/src/host.cpp":"8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9",
 "step18/observation-step18.md":"6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a",
 "step18/check-report-step18-accepted.md":"4afd2295a23833279b7fcee70bcf4ec2f10bdad341053175efb7082dcaf1fe94",
 "step19/src/host.cpp":"42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721",
 "step19/observation-step19.md":"798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109",
 "step19/check-report-step19-accepted.md":"526314e704cfdfba5cc40ff5208f968d2ddfeae5524b14f30bc0a759c8de006b",
 "step20/src/host20.cpp":"3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7",
 "step20/observation-step20.md":"0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f",
 "step20/check-report-step20-accepted.md":"cc3df2db9c59f5b9b53a6c400bf6373ad40c0e7181162bce8ab38b3b093bad5d",
 "step15/src/host.cpp":"d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4",
 "step15/check-report-step15-accepted.md":"4b5fb3064185b6461f88300b2c6342ab35357dc64e01a9c5523e759c2ad45328",
}
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    rec=[]; checks=[]
    def w(s=""): rec.append(s)
    def chk(name, cond, detail=""):
        checks.append(bool(cond)); w(f"{'PASS' if cond else 'FAIL'} {name} {detail}".rstrip())
    spec=importlib.util.spec_from_file_location("count_loc21", STEP+"/count_loc21.py")
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    w("# Step 21 semantic verification")
    w(f"toplevel={top} head={head}")
    chk("root_head", top==WT and head==HEAD)
    for rel,h in PINS.items():
        got=sha(RV+"/"+rel); chk("pin "+rel, got==h, f"sha256={got}")
    man=json.load(open(STEP+"/loc-manifest21.json"))
    gen_lines=mod.read_lines(".pdca/issue-104-105/rv1/step17/src/gen17.cpp")
    host_lines=mod.read_lines(".pdca/issue-104-105/rv1/step17/src/host.cpp")
    chk("recount_gen_second_method", mod.naive_pinned(gen_lines)==mod.classify(gen_lines) and man["headline"]["ir_generator"]["code"]==267)
    chk("recount_host_second_method", mod.naive_pinned(host_lines)==mod.classify(host_lines) and man["headline"]["runtime_glue"]["code"]==858)
    chk("manifest_partitions_sum", sum(p["code"] for p in man["partitions"]["ir_generator"])==267 and sum(p["code"] for p in man["partitions"]["runtime_glue"])==858)
    chk("manifest_dedup_single_copies", len(man["dedup"]["ir_generator"]["identical_copies_under_rv1"])==1 and len(man["dedup"]["runtime_glue"]["identical_copies_under_rv1"])==1)
    obs=open(STEP+"/observation-step21.md").read()
    for needle in ["**267**","**858**","8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
                   "bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d","O0 / direct / small",
                   "UV_THREADPOOL_SIZE","uv_fs_read","adapter_submit_read","15, 18 hook","17, 20 реальное чтение"]:
        chk("observation_contains "+needle[:40], needle in obs)
    # Step 17 real-read anchor (run-001 log)
    log17=open(RV+"/step17/logs/run-step17-run-001.log").read()
    cell=[l for l in log17.splitlines() if "cell variant=o0 mode=direct target=small exit=0" in l]
    chk("step17_o0_direct_small_cell", len(cell)==1 and "recomputed_alloc=100 recomputed_bytes=4000" in cell[0] and "denominator=100" in cell[0], cell[0][:160] if cell else "missing")
    for tok in ["cell_o0_direct_small_submit_real_libuv","cell_o0_direct_small_pending_yield_mode_tokens",
                "cell_o0_direct_small_read_callback_result20_all","cell_o0_direct_small_store_true_all"]:
        chk("step17_token "+tok, tok in log17)
    # Step 20 analysis anchors (all runs, no rerun)
    for run in ("001","002","003"):
        d=json.load(open(f"{RV}/step20/build/run-{run}/analysis.json"))
        t=d["measured_totals"]
        ok=(d["denominator"]==100 and d["host_kv"].get("LIBUV_VERSION")=="1.43.0" and d["host_kv"].get("SEED")=="67"
            and t["frame"]=={"alloc":100,"bytes":4000,"free":100}
            and all(t[c]=={"alloc":0,"bytes":0,"free":0} for c in ("request","buffer","adapter","libuv","unattributed"))
            and d["worker_tids_measured"]==[])
        chk(f"step20_analysis_run{run}", ok, f"frame={t['frame']}")
    # Step 18 hook anchors (all runs parsed)
    host18=mod.read_lines(".pdca/issue-104-105/rv1/step18/src/host.cpp")
    cls18=mod.classify(host18)
    code_uv=[l for l,c in zip(host18,cls18) if c=="code" and "uv_fs_read" in l]
    chk("step18_host_no_uv_fs_read_code_lines", code_uv==[], f"found={len(code_uv)}")
    for run in ("001","002","003"):
        lines=open(f"{RV}/step18/logs/run-step18-run-{run}.log").read().splitlines()
        timing=[l for l in lines if l.startswith("TIMING iteration=")]
        libuv0=sum(1 for l in lines if "LIBUV_CALLED_TOTAL=0" in l)
        ok=(len(timing)==20000 and all("submit_source=3" in l and "done_before=0" in l and "done_after=1" in l and "result_valid=1" in l for l in timing) and libuv0==8)
        chk(f"step18_hook_run{run}", ok, f"timing={len(timing)} libuv_called_total0_lines={libuv0}")
    # Step 15 hook orderings (all runs)
    for run in ("001","002","003"):
        txt=open(f"{RV}/step15/logs/run-step15-run-{run}.log").read()
        ok=("kind=hook-outcome-before-yield-confirmation-no-libuv-read" in txt and "kind=hook-outcome-after-yield-confirmation-no-libuv-read" in txt
            and "source=HOOK libuv_called=0" in txt)
        chk(f"step15_hooks_run{run}", ok)
    passed=sum(1 for c in checks if c); total=len(checks)
    w(f"\nchecks {passed}/{total}")
    w(f"RESULT={'PASS' if passed==total else 'FAIL'}")
    w("note: accepted logs/analysis parsed in place; no product build/test rerun.")
    os.makedirs(os.path.dirname(LOG),exist_ok=True)
    with open(LOG,"w") as fh: fh.write("\n".join(rec)+"\n")
    print(f"verify checks={passed}/{total} log={LOG}")
    return 0 if passed==total else 1
if __name__=="__main__": sys.exit(main())
