#!/usr/bin/env python3
"""Verifier n=3 update: bridge/lib fix-2 pins, read/query refusal
source checks, round1-n3 targeted section; n1/n2 regressions stay
as preserved history (snapshot lib pin for n2)."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/verify_step39.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new):
    global t
    n=t.count(old); assert n==1,(n,old[:180]); t=t.replace(old,new,1)
rep('check(sha(S39+"/bridge/bridge.c")=="f5a600811a0bb4bd960fcfe52781ae97880fe2eb57dc4894b5929fec65ace510", "bridge corrective n2 sha pinned")',
    'check(sha(S39+"/bridge/bridge.c")=="b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "bridge corrective fix2 n3 sha pinned")')
rep('check(sha(S39+"/build/librepeat.so")=="7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666", "lib corrective n2 sha pinned")',
    'check(sha(S39+"/build/librepeat.so")=="b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987", "lib corrective fix2 n3 sha pinned")')
rep('check(sha(S39+"/build/librepeat.so")=="7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666", "round1-n2 lib pin")',
    'check(sha(S39+"/n2-snapshots/build__librepeat.so")=="7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666", "round1-n2 lib pin (preserved snapshot)")')
rep("""check("presented_token" in B and "kolt_clr_token_stale_trace" in B, "bridge: register forwards handle, stale trace exported")""",
"""check("presented_token" in B and "kolt_clr_token_stale_trace" in B, "bridge: register forwards handle, stale trace exported")
check("is_handle_gen && gen != presented_gen" in B, "bridge fix2: generation query refuses stale generation (-1, no record disclosure)")
check("return found ? 1 : -1" in B, "bridge fix2: is_retired handle mismatch refuses -1")
check("record_generation=%lld" not in B, "bridge fix2: stale refusal traces print no record generation")""")
rep('"105-repeat3-stale-token-alias-on-natural-reuse"):',
    '"105-repeat3-stale-token-alias-on-natural-reuse","b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987","6a4abefda133bc22f8cc4e5eb373c5b07af925a39ed7c660be81028ea9c1d343","savedGenObserved=9"):')
rep("""passed=sum(1 for ok,_ in results if ok)""",
"""# §10 round1-n3 targeted read/query probes (fix 2 regression vs preserved n2 disclosure traces)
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

passed=sum(1 for ok,_ in results if ok)""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_verify39_n3 OK pre_sha={pre} post_sha={sha(P)}")
