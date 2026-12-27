#!/usr/bin/env python3
"""Adapt commit_local36.py -> commit_local37.py (narrow Step 37 manifest)."""
import re
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step37/commit_local37.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt,(t.count(old),old[:200])
    t=t.replace(old,new,cnt)
rep("Local autocommit of ACCEPTED Step 36 only (after ACT closure write).","Local autocommit of ACCEPTED Step 37 only (after ACT closure write).")
rep('STEP_REL=RV1_REL+"/step36"','STEP_REL=RV1_REL+"/step37"')
rep('HEAD_BEFORE="1bfac8f95ab788ebdbb5db333193346bb4626e38"','HEAD_BEFORE="5a43431cae97dc75780af9811b8f491644aee68b"')
rep('MESSAGE="issue-104-105 Step 36: accepted teardown ownership race (ACT closed)"','MESSAGE="issue-104-105 Step 37: accepted concurrent completions (ACT closed)"')
expected = '''EXPECTED={
 f"{RV1_REL}/plan-step37-boundary.md":"de345bcbd3bae7eab3722917d614eb71815fcdc29bdcf7a183d70271a2ce75b2",
 f"{STEP_REL}/observation-step37.md":"eee86eea580b9b5dd3b9982bede0d541026dacc489d59636492f4c38ee1a7b40",
 f"{STEP_REL}/do-report-step37.md":"94c906b8a7df5c13c5a2822780d766a3750d9be72ede2d7001e19fe5247b8b67",
 f"{STEP_REL}/compiler/kolt_multi_native.py":"7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 f"{STEP_REL}/bridge/bridge.c":"b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 f"{STEP_REL}/host/Program.cs":"00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/fixture-race/Reader.cs":"ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
 f"{STEP_REL}/fixture-multi/Reader.cs":"1d890039ba700e380a27a20cc18d24a61361aa9114a1168b2ee151534d095841",
 f"{STEP_REL}/check-report-step37-accepted.md":"44b87f713d52ac538bd75cc4bcfa0ea40ad16819d3303478ef9bd4b6c768cf78",
 f"{STEP_REL}/check-independence-actual-runs-step37.md":"b7c7d8be5018a3c4f9355f43ceddb18946d741cbed39d9740291695508f3e021",
 f"{STEP_REL}/retrospective-step37.md":"26bf9706fe37c0c518566195aa49f658f1cba4dfbc9c312390a74b580b0a0e17",
 f"{STEP_REL}/retrospective-step37-ready.md":"1b7fc66884a4c516c0f677b80dab0653c09865773394d2931f19feccc37ef666",
 f"{STEP_REL}/check-receipt-step37-ready.md":"51367e4335263140ae865dc8d6cc7e7c7fe869a0873a3a05dc9fc1245702a55c",
 f"{STEP_REL}/check-packet-step37-pending-attestation.md":"403e08a20b3dd20f319b2ae1ff52e486f6d3eaeda103b90e1169e0f07f79ed39",
 f"{STEP_REL}/logs/verify-step37.log":"85f86e3b176e47616823720f1df8dfaaf4604dd06a4c4089ff57c1efd35e6b88",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step37.log":"35916f44136c151cbb540a08c2219fdf3d5ce1b836db4c7da65d45f9423ca59b",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step37.log":"1a8267af03358873011831fe317c00a99be3a2d8c46e8cd7eb285253b0cfb7a6",
}
'''
t2=re.sub(r'EXPECTED=\{.*?\n\}\n', lambda mm: expected, t, flags=re.S)
assert t2!=t; t=t2
rep('EXCLUDE_NAMES={"native-int-v1","native-int-v2","libownawait.so"}','EXCLUDE_NAMES={"native-int-v1","native-int-v2","libmultiawait.so"}')
rep('"host-race-out","fixture-race-out"}','"host-race-out","fixture-race-out","host-multi-out","fixture-multi-out"}')
rep('for m in ("ретроспектива готова к сохранению","record: `completed`","Outcome (шаг 36): ACCEPTED","retrospective-step36.md","DT_TEXTREL"):',
    'for m in ("ретроспектива шага 37 завершена","record: `completed`","Outcome (шаг 37): ACCEPTED","retrospective-step37.md"):')
rep('manifest={STATUS_REL, f"{RV1_REL}/plan-step36-boundary.md"}','manifest={STATUS_REL, f"{RV1_REL}/plan-step37-boundary.md"}')
rep('for lg in ("external-checkpoint-copy-boundary-step36.log","external-checkpoint-copy-freeze-step36.log","external-checkpoint-copy-round1-step36.log"):',
    'for lg in ("external-checkpoint-copy-boundary-step37.log",):')
# docstring step references
t=t.replace("plan-step36-boundary","plan-step37-boundary").replace("step36 paths","step37 paths")
t=t.replace("fixture-completed/\nfixture-pending/fixture-fault/fixture-cancel/fixture-race/host/","fixture-completed/\nfixture-pending/fixture-fault/fixture-cancel/fixture-race/fixture-multi/host/")
t=t.replace("host-completed/host-fault/host-cancel/host-race/inspector sources,","host-completed/host-fault/host-cancel/host-race/host-multi/inspector sources,")
t=t.replace("(build/libownawait.so, preserved sensitivity libs)","(build/libmultiawait.so, preserved sensitivity libs)")
open(P,"w",encoding="utf-8").write(t)
print("adapted commit",P)
