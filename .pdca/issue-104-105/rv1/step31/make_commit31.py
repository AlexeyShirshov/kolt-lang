#!/usr/bin/env python3
"""Derive commit_local31.py from the accepted step30 commit builder."""
import hashlib
SRC="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step30/commit_local30.py"
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step31/commit_local31.py"
t=open(SRC,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,1)
rep("Step 30 only","Step 31 only")
rep("plan-step30-boundary + boundary/freeze\ncheckpoint logs + accepted step30 paths (observation, do-report,\nisolated compiler, native bridge, .kolt samples, fixture-completed/\nfixture-pending/fixture-inline/host/host-completed/host-pending/\nhost-inline/inspector sources, canonical generated IR/objects/\ndescriptor/capability, reproducible scripts, all run logs incl.\nregression receipt and preserved sensitivity snapshots, packets/\nreceipts, accepted CHECK verdict, independence, retrospective\nready+pinned).",
    "plan-step31-boundary + boundary/freeze\ncheckpoint logs + accepted step31 paths (observation, do-report,\nisolated compiler, native bridge, .kolt samples, fixture-completed/\nfixture-pending/fixture-fault/host/host-completed/host-fault/\ninspector sources, canonical generated IR/objects/\ndescriptor/capability, reproducible scripts, all run logs incl.\nregression receipt and preserved sensitivity snapshots, packets/\nreceipts, accepted CHECK verdict, independence, retrospective\nready+pinned).")
rep("(build/libhandoffawait.so, preserved sensitivity libs)","(build/libfaultawait.so, preserved sensitivity libs)")
rep('(obj/bin/out trees, build/host-*-out|fixture-*-out|inspector-out)','(obj/bin/out trees, build/host-*-out|fixture-*-out|inspector-out)')
rep('STEP_REL=RV1_REL+"/step30"','STEP_REL=RV1_REL+"/step31"')
rep('HEAD_BEFORE="23821e10b73408c46caf888862addb9f81aade60"','HEAD_BEFORE="2b7842d99d3b11150af07331fc7fc73db97de8f4"')
rep('MESSAGE="issue-104-105 Step 30: accepted CLR handoff orderings (ACT closed)"','MESSAGE="issue-104-105 Step 31: accepted Faulted Task across native ABI (ACT closed)"')
i=t.find('EXPECTED={'); j=t.find('}\nEXCLUDE_NAMES',i); assert i>=0 and j>i
NEW='''EXPECTED={
 f"{RV1_REL}/plan-step31-boundary.md":"bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63",
 f"{STEP_REL}/observation-step31.md":"d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
 f"{STEP_REL}/do-report-step31.md":"c507abc1e916c840071a8cc8e264ccca9e4901b02b80cde7dfd346331e5cea89",
 f"{STEP_REL}/compiler/kolt_fault_native.py":"0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
 f"{STEP_REL}/bridge/bridge.c":"e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
 f"{STEP_REL}/host/Program.cs":"042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/check-report-step31-accepted.md":"34c73849027bdf8e1166f47fc4f886d737cabb72c47e2601493849e8eb998360",
 f"{STEP_REL}/check-independence-actual-runs-step31.md":"51d2e600047e1abc3189433ce21a98284d1b152070c6a234ad51ca4622cf47a5",
 f"{STEP_REL}/retrospective-step31.md":"b858286becdf3ba1625aaf359e5125001fa8055679e458e22c2818df24615011",
 f"{STEP_REL}/retrospective-step31-ready.md":"72ca7e63da1686f8d920245b83d7015e90ae8685e3c91b3422731f42b8d9593d",
 f"{STEP_REL}/check-receipt-step31-ready.md":"f51ade87aefee0f9cafa928a473a3e0bc0f536efefa1f03e133a0256c6a08052",
 f"{STEP_REL}/check-packet-step31-pending-attestation.md":"38a58cadbe2b7c0566c113684ad310197e59cae9dc764eae2d794f73c327bac4",
 f"{STEP_REL}/logs/verify-step31.log":"d3a207820a3a18d18d72e9c206cc80870f54efbeb26e0d1c7b57640ea2c7ea75",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step31.log":"18e6b9cf31e3fbf26719046637983f48d658d7619073fccc718b5813c6f6a2c9",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step31.log":"178bb72d725c7d60f77607e2d11479c3e3ba4d221e22e6ebcb4e1ccff29b1718",
'''
t=t[:i]+NEW+t[j:]
rep('EXCLUDE_NAMES={"native-int-v1","native-int-v2","libhandoffawait.so"}','EXCLUDE_NAMES={"native-int-v1","native-int-v2","libfaultawait.so","libfaultawait.so"}')
# prune dirs: replace inline entries with fault entries (keep harmless extras)
rep('"host-inline-out","fixture-completed-out","fixture-pending-out","fixture-inline-out"',
    '"host-inline-out","fixture-completed-out","fixture-pending-out","fixture-inline-out","host-fault-out","fixture-fault-out"')
rep('for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 30): ACCEPTED","retrospective-step30.md","DT_TEXTREL"):',
    'for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 31): ACCEPTED","retrospective-step31.md","DT_TEXTREL"):')
rep('manifest={STATUS_REL, f"{RV1_REL}/plan-step30-boundary.md"}','manifest={STATUS_REL, f"{RV1_REL}/plan-step31-boundary.md"}')
rep('for lg in ("external-checkpoint-copy-boundary-step30.log","external-checkpoint-copy-freeze-step30.log"):',
    'for lg in ("external-checkpoint-copy-boundary-step31.log","external-checkpoint-copy-freeze-step31.log"):')
open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
