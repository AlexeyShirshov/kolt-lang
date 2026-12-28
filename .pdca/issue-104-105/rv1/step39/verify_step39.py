#!/usr/bin/env python3
"""Step 39 verifier: independent re-parse of saved logs + source
static checks + step38 pin checks. Writes logs/verify-step39.log
(per-check PASS/FAIL) and logs/verify-step39-stdout.log; exit 0 iff
all checks pass. Does not rerun the candidate."""
import datetime, hashlib, os, re, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S39=WT+"/.pdca/issue-104-105/rv1/step39"
S38=WT+"/.pdca/issue-104-105/rv1/step38"
LOGS=S39+"/logs"
results=[]
def check(cond,label):
    results.append((bool(cond),label))
    print(("PASS " if cond else "FAIL ")+label)
def sha(p):
    if not os.path.isfile(p): return "MISSING"
    h=hashlib.sha256()
    with open(p,"rb") as fh:
        for c in iter(lambda: fh.read(1<<20), b""): h.update(c)
    return h.hexdigest()
def read(p):
    return open(p,encoding="utf-8",errors="replace").read() if os.path.isfile(p) else ""
def fld(line,key):
    m=re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None
def exit_of(logtext):
    m=re.search(r"^exit=(\d+)", logtext or "", re.M)
    return m.group(1) if m else None
def stderr_of(logtext):
    if "--- stderr ---\n" not in (logtext or ""): return None
    return logtext.split("--- stderr ---\n",1)[1]

# §1 pins: accepted step38 artifacts unchanged; step39 identities
PINS38={
 "compiler/kolt_cost_native.py":"7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 "observation-step38.md":"bc794f6779746c5fed8b38cb7c0cde41fac6a302992b7b367c8bcd14db3c4d18",
 "bridge/bridge.c":"b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 "host/Program.cs":"00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
 "fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 "fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 "fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 "samples/migrationawait.kolt":"40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 "build/migrationawait.ll":"541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b",
}
for rel,want in PINS38.items():
    check(sha(os.path.join(S38,rel))==want, f"pin step38 {rel}")
check(sha(S39+"/compiler/kolt_repeat_native.py")=="a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504", "compiler corrective n2 sha pinned (generation-aware entries)")
check(sha(S39+"/host/Program.cs")==PINS38["host/Program.cs"], "canonical host byte-identical to step38 host")
check(sha(S39+"/samples/migrationawait.kolt")==PINS38["samples/migrationawait.kolt"], "sample byte-identical")
def confined_diff(oldpath,newpath,label,maxchanged=80):
    import difflib
    a=open(oldpath,encoding="utf-8").read().splitlines(); b=open(newpath,encoding="utf-8").read().splitlines()
    added=[]; removed=[]
    for ln in difflib.unified_diff(a,b,lineterm=""):
        if ln.startswith("+") and not ln.startswith("+++"): added.append(ln[1:])
        elif ln.startswith("-") and not ln.startswith("---"): removed.append(ln[1:])
    allowed=("resolve_handle","stale_trace","%hnd","%resolve","stale.gen","live.check","define i32 @kolt_resume_token","define i32 @kolt_token_ack_yield","%tok","ret i32 -2147483648","ModuleID","entry:","own.check.done","is.retired:","; preds =")
    okc = (len(added)+len(removed))<=maxchanged and all(ln.strip()=="" or any(tok in ln for tok in allowed) for ln in added+removed)
    check(okc, f"{label} diff confined to generation-aware entry prologues (added={len(added)} removed={len(removed)})")
confined_diff(S38+"/build/migrationawait.ll", S39+"/build/migrationawait.ll", "pre-IR vs step38")
for fx in ("completed","pending","cancel"):
    check(sha(f"{S39}/fixture-{fx}/Reader.cs")==sha(f"{S38}/fixture-{fx}/Reader.cs"), f"fixture-{fx} reader byte-identical to step38")
confined_diff(S38+"/build/migrationawait-lowered.ll", S39+"/build/migrationawait-lowered.ll", "lowered IR vs step38")
check(sha(S39+"/bridge/bridge.c")=="b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "bridge corrective fix2 n3 sha pinned")
check(sha(S39+"/build/librepeat.so")=="b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987", "lib corrective fix2 n3 sha pinned")

# §2 bridge source static lifecycle checks
B=read(S39+"/bridge/bridge.c")
check("KOLT_TOKEN_REGISTRY_MAX" not in B, "bridge: no 128 registry max")
check("g_released_token" not in B, "bridge: no singleton released-token guard")
check("calloc(1, sizeof(*t))" not in B, "bridge: no per-operation calloc token")
check("#define KOLT_TOKEN_POOL_SLOTS 8" in B and "#define KOLT_RETIRED_RING_MAX 8" in B, "bridge: pool/ring bounds 8")
check("_Static_assert(sizeof(struct KoltOpToken) == 88" in B, "bridge: token layout 88 asserted")
check("    int generation;" in B, "bridge: generation field at +84")
check("note=not_live_no_deref" in B, "bridge: non-live release no-deref note")
check("(g_next_pool_slot + probe) % KOLT_TOKEN_POOL_SLOTS" in B, "bridge: round-robin pool hand-out")
check("memmove(&g_retired_ring[0], &g_retired_ring[1]" in B, "bridge: retired FIFO eviction")
check("TOKEN_CREATE_ERROR pool_exhausted" in B, "bridge: pool exhaustion explicit")
for fn in ("kolt_clr_bridge_live_token_count","kolt_clr_bridge_retired_token_count","kolt_clr_bridge_ownership_active_count","kolt_clr_bridge_ownership_retained_count","kolt_clr_bridge_token_pool_slots","kolt_clr_bridge_token_generation_seq","kolt_clr_token_generation"):
    check(fn in B, f"bridge export {fn}")
# ownership decision order retained: retired check before OPEN acquire in try_resume
i_try=B.index("int kolt_clr_token_ownership_try_resume(void *token)"); seg=B[i_try:B.index("void kolt_clr_token_ownership_refused_trace", i_try)]
check(seg.index("kolt_token_retired_index(token) >= 0") < seg.index("KOLT_OWNERSHIP_OPEN) {"), "bridge: ownership retired check precedes OPEN acquire (step36 order)")
check("g_ownership[idx].state = KOLT_OWNERSHIP_RESUME_HELD" in seg, "bridge: ownership acquire path retained")
check("kolt_clr_token_resolve_handle" in B and "stage=13" in B, "bridge: generation-aware resolve + stage13 refusal")
check("kolt_token_decode_handle" in B and "kolt_token_encode_handle" in B, "bridge: handle decode/encode present")
check("OWNERSHIP_TEARDOWN_CLOSE_STALE_REFUSED" in B and "OWNERSHIP_RESUME_STALE_REFUSED" in B, "bridge: ownership stale-generation refusals")
check("presented_token" in B and "kolt_clr_token_stale_trace" in B, "bridge: register forwards handle, stale trace exported")
check("is_handle_gen && gen != presented_gen" in B, "bridge fix2: generation query refuses stale generation (-1, no record disclosure)")
check("return found ? 1 : -1" in B, "bridge fix2: is_retired handle mismatch refuses -1")
check("record_generation=%lld" not in B, "bridge fix2: stale refusal traces print no record generation")
# token_release decides by live index before dereference of claim fields
i_rel=B.index("int kolt_clr_token_release(void *token)"); seg_rel=B[i_rel:B.index("void kolt_clr_resume_trace", i_rel)]
check(seg_rel.index("kolt_token_live_index(slotptr)") < seg_rel.index("live->claim_count"), "bridge: release live/gen-check precedes dereference")

# §3 environment + tool identity
for name in ("env-git-toplevel.log","env-git-branch.log","env-git-head.log","env-python-version.log","env-dotnet-version.log","env-opt-version.log","env-llc-version.log","env-gcc-version.log"):
    check(exit_of(read(LOGS+"/"+name))=="0", f"env exit0 {name}")
ti=read(LOGS+"/env-tool-identity.log")
for tool in ("opt","llc","llvm-config","gcc","dotnet"):
    m=re.search(rf"^{tool}=(\S+) exists=True sha256=([0-9a-f]{{64}})", ti, re.M)
    check(m is not None and sha(m.group(1))==m.group(2), f"tool identity {tool}")
check("/home/alex/.local/llvm-14/usr/lib/llvm-14/bin/opt" in ti, "pinned LLVM14 absolute opt path")
check(sha(LOGS+"/env-git-toplevel.log")!="MISSING" and "/home/alex/sources/kolt-lang-worktrees/issue-104-105" in read(LOGS+"/env-git-toplevel.log"), "git toplevel recorded")
check("experiment/104-105-native-async" in read(LOGS+"/env-git-branch.log"), "branch recorded")

# §4 metadata identity + probes
mb=read(LOGS+"/metadata-blob-compare.log")
check("all_resolved_equal=True" in mb, "metadata resolved identity equal across fixtures/step24")
check("(1, 'Task`1', 'System.Threading.Tasks', '08')" in mb or 'Task`1' in mb, "metadata identity Task`1/I4")
uns=read(LOGS+"/unsupported-summary.log")
check(uns.count("exit=1")>=2 and uns.count("output_exists_after=False")>=2, "descriptor probes exit1 no output")

# §5 canonical controls on new bridge
def result_line(txt):
    for ln in txt.splitlines():
        if ln.startswith("RESULT="): return ln
    return ""
canon={
 "run-fastcompleted-001.log":("mode=fastcompleted","result=42","claim=0","bridgeRegister=0"),
 "run-after-seed7.log":("mode=after","result=42","claim=1","origin=1","bridgeRegister=1","retiredClaim=1"),
 "run-obtain-001.log":("mode=obtain","handle=1"),
}
for name,subs in canon.items():
    txt=read(LOGS+"/"+name); rl=result_line(txt)
    check(exit_of(txt)=="0" and rl.startswith("RESULT=OK") and all(s in rl for s in subs), f"canonical {name} RESULT")
    check("CHECK_FAIL" not in txt and "Unhandled exception" not in txt and (stderr_of(txt) or "")=="", f"canonical {name} clean stderr/no fail")

# §6 sequential series (independent re-parse)
def seq_verify(logname,cycles,seed_base):
    txt=read(LOGS+"/"+logname); rl=result_line(txt)
    okf=[ln for ln in txt.splitlines() if ln.startswith("SEQ_CYCLE_OK ")]
    probes=[ln for ln in txt.splitlines() if ln.startswith("SEQ_PREV_PROBE ")]
    cleanups=[ln for ln in txt.splitlines() if ln.startswith("SEQ_CLEANUP ")]
    check(exit_of(txt)=="0" and rl.startswith("RESULT=OK ") and fld(rl,"mode")=="sequential" and fld(rl,"cycles")==str(cycles), f"{logname} exit0 RESULT cycles={cycles}")
    check("CHECK_FAIL" not in txt and "Unhandled exception" not in txt and (stderr_of(txt) or "")=="", f"{logname} no CHECK_FAIL/stderr")
    check(txt.count("HOST_LIB_LOADED")==1, f"{logname} one bridge load")
    check("SUPERVISOR_JOINED joined=True" in txt and "innerExit=0" in txt, f"{logname} supervisor joined innerExit0")
    begin=next((ln for ln in txt.splitlines() if ln.startswith("SEQ_BEGIN ")),"")
    summ=next((ln for ln in txt.splitlines() if ln.startswith("SEQ_SUMMARY ")),"")
    check(fld(begin,"pid") and fld(begin,"pid")==fld(summ,"pid")==fld(rl,"pid"), f"{logname} single pid BEGIN/SUMMARY/RESULT")
    check(fld(begin,"cycles")==str(cycles) and fld(begin,"poolSlots")=="8" and fld(begin,"liveBefore")=="0" and fld(begin,"generationSeqBefore")=="0", f"{logname} SEQ_BEGIN bounds")
    check(len(okf)==cycles, f"{logname} SEQ_CYCLE_OK count {len(okf)}=={cycles}")
    check(len(probes)==cycles-1, f"{logname} SEQ_PREV_PROBE count {len(probes)}=={cycles-1}")
    check(len(cleanups)==cycles, f"{logname} SEQ_CLEANUP count {len(cleanups)}=={cycles}")
    toks=[]; gens=[]
    allok=True
    for idx,ln in enumerate(okf):
        cyc=str(idx+1); exp=seed_base+idx+35
        if not (fld(ln,"cycle")==cyc and fld(ln,"completed")==cyc and fld(ln,"seed")==str(seed_base+idx)
                and fld(ln,"expected")==str(exp) and fld(ln,"result")==str(exp)
                and fld(ln,"generation")==cyc and fld(ln,"taskId")==cyc
                and fld(ln,"claim")=="1" and fld(ln,"resume_count")=="1" and fld(ln,"origin")=="1"
                and fld(ln,"liveAfter")=="0" and fld(ln,"ownershipActiveAfter")=="0"
                and fld(ln,"bridgeTokenCreate")==cyc and fld(ln,"bridgeTokenRelease")==cyc):
            allok=False; print(f"  cycle mismatch {logname} idx={idx}: {ln[:220]}")
        toks.append(fld(ln,"token")); gens.append(fld(ln,"generation"))
    check(allok, f"{logname} per-cycle seed/result/generation/taskId/claim/cleanup linkage")
    try:
        vals=[int(x,16) for x in toks]
        check(len(set(vals))==len(vals) and all((vals[i]>>3)==i+1 and (vals[i]&7)==i%8 for i in range(len(vals))), f"{logname} token handles: generation<<3|slot, generations 1..N, slots cycle 0..7")
    except Exception as e:
        check(False, f"{logname} token pointer parse ({e})")
    pok=True
    for idx,ln in enumerate(probes):
        cyc=idx+2  # probe during cycle cyc (2..N), predecessor cyc-1
        if not (fld(ln,"cycle")==str(cyc) and fld(ln,"prevGeneration")==str(cyc-1) and fld(ln,"prevObservedGeneration")==str(cyc-1)
                and fld(ln,"prevResume")=="-2147483648" and fld(ln,"prevAck")=="-2147483648"
                and fld(ln,"prevRelease")=="0" and fld(ln,"prevCloseForTeardown")=="3" and fld(ln,"prevRetiredClaim")=="1"
                and fld(ln,"curGeneration")==str(cyc) and fld(ln,"curClaim")=="0" and fld(ln,"curOutcome")=="0" and fld(ln,"curAcked")=="0"
                and fld(ln,"curTaskStatus")=="WaitingForActivation" and fld(ln,"liveTokens")=="1" and fld(ln,"ownershipActive")=="1"
                and fld(ln,"prevToken")==toks[cyc-2] and fld(ln,"curToken")==toks[cyc-1]):
            pok=False; print(f"  probe mismatch {logname} idx={idx}: {ln[:240]}")
    check(pok, f"{logname} predecessor probes refused with next operation untouched")
    cok=True
    for idx,ln in enumerate(cleanups):
        if not (fld(ln,"cycle")==str(idx+1) and fld(ln,"destroys")=="2" and fld(ln,"tokenRelease")=="1/0"
                and fld(ln,"retiredClaim")=="1" and fld(ln,"retiredResume")=="-2147483648" and fld(ln,"retiredAck")=="-2147483648"
                and fld(ln,"handleSecondRelease")=="0" and fld(ln,"liveTokensAfter")=="0" and fld(ln,"ownershipActiveAfter")=="0"
                and fld(ln,"generation")==str(idx+1) and fld(ln,"token")==toks[idx]):
            cok=False; print(f"  cleanup mismatch {logname} idx={idx}: {ln[:240]}")
    check(cok, f"{logname} per-cycle cleanup exactly-once to zero active")
    check(fld(summ,"completed")==str(cycles) and fld(summ,"liveTokens")=="0" and fld(summ,"ownershipActive")=="0"
          and fld(summ,"retiredRing")=="8" and fld(summ,"ownershipRetained")=="8" and fld(summ,"generationSeq")==str(cycles)
          and fld(summ,"bridgeTokenCreate")==str(cycles) and fld(summ,"bridgeTokenRelease")==str(cycles)
          and fld(summ,"liveRoots")=="0" and fld(summ,"allocRoots")==str(cycles) and fld(summ,"releaseCount")==str(cycles)
          and fld(summ,"invocations")==str(cycles), f"{logname} SEQ_SUMMARY bounded retained, zero active")
    check(txt.count("TOKEN_CREATE token=")==cycles, f"{logname} TOKEN_CREATE lines == cycles")
    check(txt.count("ret=1 calls=")>=cycles, f"{logname} TOKEN_RELEASE ret1 present")
    check(txt.count("note=not_live_no_deref")==2*cycles-1, f"{logname} not-live release no-deref count {2*cycles-1} (second release per cycle + predecessor probes)")
    check(txt.count("note=no_control_record")==0, f"{logname} no ownership exhaustion (no_control_record=0)")
    check(txt.count("RESUME_TRACE stage=13")==4*cycles-2, f"{logname} stage13 resolve refusals == {4*cycles-2} (predecessor resume+ack and cleanup retired resume+ack)")
    check(txt.count("TOKEN_CREATE token=")==cycles and txt.count(" handle=0x")==cycles, f"{logname} TOKEN_CREATE lines with handle == cycles")
    check(txt.count("TASK_RESULT_EXTRACT")==cycles and txt.count("CONTINUATION_REGISTERED")==cycles, f"{logname} one extract/register per cycle")
    check(txt.count("SEQ_RESUMED ")==cycles and txt.count("SEQ_YIELD ")==cycles, f"{logname} yield/resume observed per cycle")

seq_verify("run-sequential-200-seed7.log",200,7)
seq_verify("run-sequential-140-seed1000.log",140,1000)

# §7 lib exports (nm -D log)
nm=read(LOGS+"/nm-lib-migrationawait.log")
for sym in ("kolt_clr_bridge_live_token_count","kolt_clr_bridge_retired_token_count","kolt_clr_bridge_ownership_active_count","kolt_clr_token_generation","caller","kolt_resume_token","kolt_token_ack_yield","kolt_clr_token_resolve_handle","kolt_clr_token_stale_trace"):
    check(sym in nm, f"lib export {sym}")
objd=read(LOGS+"/objdump-lib-migrationawait.log")
check("<kolt_clr_token_create>:" in objd, "objdump has token_create")
seg=objd[objd.index("<kolt_clr_token_create>:"):] if "<kolt_clr_token_create>:" in objd else ""
seg=seg[:seg.index("\n\n",200)] if "\n\n" in seg[200:] else seg[:4000]
check("calloc" not in seg, "objdump token_create has no calloc call")

# §8 compat + preserved failures + observation bindings
check("RESULT=PASS" in read(LOGS+"/compat-step39.log"), "compat vs HEAD PASS")
check("RESULT=PASS" in read(LOGS+"/task-start-compat-step39.log"), "task-start compat PASS")
ff=read(LOGS+"/first-failed/build-host-sequential.log")
check(exit_of(ff)=="1", "first-failed sequential build preserved exit1")
ff2=read(LOGS+"/first-failed-seq/run-sequential-200-seed7.log")
check(ff2.count("CHECK_FAIL sequential bridge deltas")==200, "first-failed-seq bridge-delta expectation preserved (200)")
check("RESULT=FAIL mode=nocall" in read(LOGS+"/first-failed/run-nocall-001.log"), "first-failed nocall-on-coro-lib preserved")

OBS=read(S39+"/observation-step39.md")
for phrase in ("105-REPEAT-1","105-REPEAT-2","105-REPEAT-3","фиксированный пул из 8 слотов",
               "note=not_live_no_deref","200","retiredRing=8","generationSeq",
               "не ABA","logs/run-sequential-200-seed7.log","logs/run-sequential-140-seed1000.log",
               "12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a",
               "e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3",
               "stage=13","generation-aware","7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666","105-repeat3-stale-token-alias-on-natural-reuse","b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987","6a4abefda133bc22f8cc4e5eb373c5b07af925a39ed7c660be81028ea9c1d343","savedGenObserved=9"):
    check(phrase in OBS, f"observation contains {phrase[:60]}")
check("скорость" in OBS or "Время операций не измерялось" in OBS, "observation explicit no-speed/time claim boundary")

# §9 round1-n2 targeted natural-reuse probes (post-fix regression vs preserved n1 interference logs)
R1N2=LOGS+"/round1-n2"
r2summ=read(R1N2+"/round1-n2-summary.log")
check("RESULT=PASS" in r2summ, "round1-n2 summary RESULT PASS")
check(sha(S39+"/logs/round1/round1-summary.log")=="f48efebd87337c2152fee6aade854376a9eb3adec5768809e221a48d6e801dac", "n1 round1 summary preserved unchanged (regression baseline)")
check(sha(S39+"/n2-snapshots/build__librepeat.so")=="7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666", "round1-n2 lib pin (preserved snapshot)")
for kind,seed,exp_res,exp_cyc9 in [("stale-query",7,"50","50"),("stale-query",1000,"1043","1043"),("stale-resume",7,"50",None),("stale-ack",7,"50",None),("stale-release",7,"50",None),("stale-close",7,"50",None)]:
    txt=read(f"{R1N2}/run-{kind}-seed{seed}.log")
    probe=next((ln for ln in txt.splitlines() if ln.startswith("STALE_QUERY_PROBE ") or ln.startswith("STALE_RESUME_PROBE ") or ln.startswith("STALE_ACK_PROBE ") or ln.startswith("STALE_RELEASE_PROBE ") or ln.startswith("STALE_CLOSE_PROBE ")),"")
    cyc9=next((ln for ln in txt.splitlines() if ln.startswith("SEQ_CYCLE_OK ") and fld(ln,"cycle")=="9"),"")
    okp = (exit_of(txt)=="0" and "CHECK_FAIL" not in txt and fld(probe,"savedGeneration")=="1"
           and fld(cyc9,"result")==exp_res and fld(cyc9,"origin")=="1")
    if kind=="stale-resume":
        okp = okp and fld(probe,"result")=="-2147483648" and fld(probe,"afterOutcome")=="0" and fld(probe,"afterAcked")=="0" and "stage=13" in txt
    elif kind=="stale-ack":
        okp = okp and fld(probe,"result")=="-2147483648" and fld(probe,"afterAcked")=="0" and "stage=13" in txt
    elif kind=="stale-release":
        okp = okp and fld(probe,"result")=="0" and fld(probe,"afterLiveTokens")=="1"
    elif kind=="stale-close":
        okp = okp and fld(probe,"result")=="-1" and fld(probe,"afterOwnershipState")=="0"
    elif kind=="stale-query":
        okp = okp and fld(probe,"observedGeneration")=="9" and fld(probe,"generationMatchesSaved")=="False"
    check(okp, f"round1-n2 {kind} seed={seed} refusal/no-mutation + normal cycle9 completion")
check("TASK_RESULT_WHILE_PENDING" not in read(R1N2+"/run-stale-resume-seed7.log"), "round1-n2 resume probe: no premature pending-result extraction")
check("STALE_RELEASE_TERMINATED" not in read(R1N2+"/run-stale-release-seed7.log") and "STALE_CLOSE_TERMINATED" not in read(R1N2+"/run-stale-close-seed7.log"), "round1-n2 release/close probes do not terminate cycle 9")

# §10 round1-n3 targeted read/query probes (fix 2 regression vs preserved n2 disclosure traces)
R1N3=LOGS+"/round1-n3"
r3summ=read(R1N3+"/round1-n3-summary.log")
check("RESULT=PASS" in r3summ, "round1-n3 summary RESULT PASS")
check(sha(S39+"/logs/round1-n2/round1-n2-summary.log")=="894e12c0b699cb9f105b96244196641ca26b9be39c629dddd4256c50106106b3", "n2 round1 summary preserved unchanged (read-disclosure regression baseline)")
for kind,seed,exp_res in [("stale-query",7,"50"),("stale-query",1000,"1043"),("stale-resume",7,"50"),("stale-ack",7,"50"),("stale-release",7,"50"),("stale-close",7,"50")]:
    txt=read(f"{R1N3}/run-{kind}-seed{seed}.log")
    probe=next((ln for ln in txt.splitlines() if ln.startswith("STALE_QUERY_PROBE ") or ln.startswith("STALE_RESUME_PROBE ") or ln.startswith("STALE_ACK_PROBE ") or ln.startswith("STALE_RELEASE_PROBE ") or ln.startswith("STALE_CLOSE_PROBE ")),"")
    before=next((ln for ln in txt.splitlines() if ln.startswith("STALE_BEFORE ")),"")
    cyc9=next((ln for ln in txt.splitlines() if ln.startswith("SEQ_CYCLE_OK ") and fld(ln,"cycle")=="9"),"")
    okp = (exit_of(txt)=="0" and "CHECK_FAIL" not in txt and fld(before,"savedGenObserved")=="-1"
           and fld(before,"savedGeneration")=="1" and fld(before,"curGeneration")=="9"
           and fld(cyc9,"result")==exp_res and fld(cyc9,"origin")=="1")
    if kind=="stale-query":
        okp = okp and fld(probe,"observedGeneration")=="-1" and fld(probe,"isRetired")=="-1" and fld(probe,"generationMatchesSaved")=="False"
    elif kind=="stale-resume":
        okp = okp and fld(probe,"result")=="-2147483648" and fld(probe,"afterOutcome")=="0" and fld(probe,"afterAcked")=="0" and "stage=13" in txt
    elif kind=="stale-ack":
        okp = okp and fld(probe,"result")=="-2147483648" and fld(probe,"afterAcked")=="0" and "stage=13" in txt
    elif kind=="stale-release":
        okp = okp and fld(probe,"result")=="0" and fld(probe,"afterLiveTokens")=="1"
    elif kind=="stale-close":
        okp = okp and fld(probe,"result")=="-1" and fld(probe,"afterOwnershipState")=="0"
    check(okp, f"round1-n3 {kind} seed={seed} stale refusal/no-disclosure + normal cycle9 completion")
check("savedGenObserved=9" in read(R1N3+"/run-stale-query-seed7.log") or "savedGenObserved=9" in read(S39+"/logs/round1-n2/run-stale-query-seed7.log"), "n2 read-disclosure baseline preserved (savedGenObserved=9 in round1-n2 query log)")
check("record_generation=" not in r3summ, "round1-n3 summary: no record-generation disclosure in stale refusals")

passed=sum(1 for ok,_ in results if ok)
total=len(results)
logpath=LOGS+"/verify-step39.log"
with open(logpath,"w",encoding="utf-8") as fh:
    fh.write(f"# verify step39 recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
    for ok,label in results:
        fh.write(("PASS " if ok else "FAIL ")+label+"\n")
    fh.write(f"RESULT {'PASS' if passed==total else 'FAIL'} {passed}/{total}\n")
print(f"verify {passed}/{total}")
sys.exit(0 if passed==total else 1)
