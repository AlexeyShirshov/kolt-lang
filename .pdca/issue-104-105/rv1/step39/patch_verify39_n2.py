#!/usr/bin/env python3
"""Verifier n=2 update: new compiler/bridge/lib pins, IR diff
confinement vs step38, generation-aware handle/stage-13 checks,
round1-n2 targeted probe section. Step38 artifact pins unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/verify_step39.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new):
    global t
    n=t.count(old); assert n==1,(n,old[:180]); t=t.replace(old,new,1)

rep("""check(sha(S39+"/compiler/kolt_repeat_native.py")==PINS38["compiler/kolt_cost_native.py"], "compiler byte-identical to step38 compiler")""",
"""check(sha(S39+"/compiler/kolt_repeat_native.py")=="a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504", "compiler corrective n2 sha pinned (generation-aware entries)")""")
rep("""check(sha(S39+"/build/migrationawait.ll")==PINS38["build/migrationawait.ll"], "pre-IR byte-identical to step38 pre-IR")""",
"""def confined_diff(oldpath,newpath,label,maxchanged=80):
    import difflib
    a=open(oldpath,encoding="utf-8").read().splitlines(); b=open(newpath,encoding="utf-8").read().splitlines()
    added=[]; removed=[]
    for ln in difflib.unified_diff(a,b,lineterm=""):
        if ln.startswith("+") and not ln.startswith("+++"): added.append(ln[1:])
        elif ln.startswith("-") and not ln.startswith("---"): removed.append(ln[1:])
    allowed=("resolve_handle","stale_trace","%hnd","%resolve","stale.gen","live.check","define i32 @kolt_resume_token","define i32 @kolt_token_ack_yield","%tok","ret i32 -2147483648","ModuleID")
    okc = (len(added)+len(removed))<=maxchanged and all(any(tok in ln for tok in allowed) for ln in added+removed)
    check(okc, f"{label} diff confined to generation-aware entry prologues (added={len(added)} removed={len(removed)})")
confined_diff(S38+"/build/migrationawait.ll", S39+"/build/migrationawait.ll", "pre-IR vs step38")""")
rep("""low38=read(S38+"/build/migrationawait-lowered.ll").splitlines()
low39=read(S39+"/build/migrationawait-lowered.ll").splitlines()
check(len(low38)==len(low39) and low38[1:]==low39[1:] and low38[0]!=low39[0], "lowered IR identical to step38 except ModuleID path line")
check(sha(S39+"/bridge/bridge.c")=="12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a", "bridge sha pinned")""",
"""confined_diff(S38+"/build/migrationawait-lowered.ll", S39+"/build/migrationawait-lowered.ll", "lowered IR vs step38")
check(sha(S39+"/bridge/bridge.c")=="f5a600811a0bb4bd960fcfe52781ae97880fe2eb57dc4894b5929fec65ace510", "bridge corrective n2 sha pinned")
check(sha(S39+"/build/librepeat.so")=="7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666", "lib corrective n2 sha pinned")""")
rep("""check("g_ownership[idx].state = KOLT_OWNERSHIP_RESUME_HELD" in seg, "bridge: ownership acquire path retained")""",
"""check("g_ownership[idx].state = KOLT_OWNERSHIP_RESUME_HELD" in seg, "bridge: ownership acquire path retained")
check("kolt_clr_token_resolve_handle" in B and "stage=13" in B, "bridge: generation-aware resolve + stage13 refusal")
check("kolt_token_decode_handle" in B and "kolt_token_encode_handle" in B, "bridge: handle decode/encode present")
check("OWNERSHIP_TEARDOWN_CLOSE_STALE_REFUSED" in B and "OWNERSHIP_RESUME_STALE_REFUSED" in B, "bridge: ownership stale-generation refusals")
check("presented_token" in B and "kolt_clr_token_stale_trace" in B, "bridge: register forwards handle, stale trace exported")""")
rep('check(seg_rel.index("kolt_token_live_index(token) >= 0") < seg_rel.index("live->claim_count"), "bridge: release live-check precedes dereference")',
    'check(seg_rel.index("kolt_token_live_index(slotptr)") < seg_rel.index("live->claim_count"), "bridge: release live/gen-check precedes dereference")')
rep("""        check(len(set(vals))==8 and all(vals[i]==vals[i-8] for i in range(8,len(vals))) and all(vals[i]!=vals[i-1] for i in range(1,len(vals))), f"{logname} token pointers: 8 pool values stride-reused, successive distinct")""",
"""        check(len(set(vals))==len(vals) and all((vals[i]>>3)==i+1 and (vals[i]&7)==i%8 for i in range(len(vals))), f"{logname} token handles: generation<<3|slot, generations 1..N, slots cycle 0..7")""")
rep("""    check(txt.count("entry=resume_token")==2*cycles-1 and txt.count("entry=ack_yield")==2*cycles-1, f"{logname} stage10 retired refusals resume/ack == {2*cycles-1} each")""",
"""    check(txt.count("RESUME_TRACE stage=13")==4*cycles-2, f"{logname} stage13 resolve refusals == {4*cycles-2} (predecessor resume+ack and cleanup retired resume+ack)")
    check(txt.count("TOKEN_CREATE token=")==cycles and txt.count(" handle=0x")==cycles, f"{logname} TOKEN_CREATE lines with handle == cycles")""")
rep('"kolt_clr_token_generation","caller","kolt_resume_token","kolt_token_ack_yield"',
    '"kolt_clr_token_generation","caller","kolt_resume_token","kolt_token_ack_yield","kolt_clr_token_resolve_handle","kolt_clr_token_stale_trace"')
rep("""               "e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3"):""",
"""               "e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3",
               "stage=13","generation-aware","7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666","105-repeat3-stale-token-alias-on-natural-reuse"):""")
rep("""passed=sum(1 for ok,_ in results if ok)""",
"""# §9 round1-n2 targeted natural-reuse probes (post-fix regression vs preserved n1 interference logs)
R1N2=LOGS+"/round1-n2"
r2summ=read(R1N2+"/round1-n2-summary.log")
check("RESULT=PASS" in r2summ, "round1-n2 summary RESULT PASS")
check(sha(S39+"/logs/round1/round1-summary.log")=="f48efebd87337c2152fee6aade854376a9eb3adec5768809e221a48d6e801dac", "n1 round1 summary preserved unchanged (regression baseline)")
check(sha(S39+"/build/librepeat.so")=="7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666", "round1-n2 lib pin")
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

passed=sum(1 for ok,_ in results if ok)""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_verify39_n2 OK pre_sha={pre} post_sha={sha(P)}")
