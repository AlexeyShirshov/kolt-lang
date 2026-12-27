#!/usr/bin/env python3
"""Build commit_local28.py from the step27 commit script copy:
step28 manifest constants, expected hashes, exclusions."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step28/commit_local28.py"
src=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global src
    assert old in src, old[:180]
    src=src.replace(old,new,cnt)
rep('"""Local autocommit of ACCEPTED Step 27 only (after ACT closure write).',
    '"""Local autocommit of ACCEPTED Step 28 only (after ACT closure write).')
rep("(build/libfastawait.so, preserved libfastawait.so)", "(build/libpendingawait.so, preserved libpendingawait.so; standalone red-old apphost copy)")
rep('STEP_REL=RV1_REL+"/step27"', 'STEP_REL=RV1_REL+"/step28"')
rep('HEAD_BEFORE="f61ca1d8cb7c9216861c04741368175669532bd6"', 'HEAD_BEFORE="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"')
rep('MESSAGE="issue-104-105 Step 27: accepted native await fast-path slice (ACT closed)"',
    'MESSAGE="issue-104-105 Step 28: accepted pending await with loop dispatch (ACT closed)"')
i0 = src.index("EXPECTED={")
i1 = src.index("}\nEXCLUDE_NAMES", i0) + 1
NEWEXP = '''EXPECTED={
 f"{RV1_REL}/plan-step28-boundary.md":"15e16afd20b5737fa9c71a73e0fbca6a19919af92c60c192da2a6eda5a7c546a",
 f"{STEP_REL}/observation-step28.md":"83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6",
 f"{STEP_REL}/do-report-step28.md":"40fd4060b4c10dd421762c77c03ff97a5f46b6c29c44e7710ddf4a616c764a80",
 f"{STEP_REL}/compiler/kolt_pending_native.py":"eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387",
 f"{STEP_REL}/bridge/bridge.c":"a15d862a461c13bf70b4fd12b9d03e83c3f2e94faa790b44a711f5d5c3027385",
 f"{STEP_REL}/host/Program.cs":"ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/check-report-step28-accepted.md":"7c6add7453ccdfe978d0a342f273618fd4edbcdcf425d87eae8940f1f9a23043",
 f"{STEP_REL}/check-independence-actual-runs-step28.md":"b0c63ae491d035fe416effdc7d56f4e7d7e57095a1c12462e9582936f61d08a1",
 f"{STEP_REL}/retrospective-step28.md":"c8ed00ce92dcf79d4380fcda861565a0deb2c99b1d08e808f6c41091ac658722",
 f"{STEP_REL}/retrospective-step28-ready.md":"7b6bfc3b083065ce5ba22c2abe4f64d8b6b6e73ee8696a5f86a05b434fff0a7c",
 f"{STEP_REL}/check-receipt-step28-regression-recheck-ready.md":"249ccdcf14d0e76f398553f28985ad09339a57a08c74fb3b50cf0975059b4e3a",
 f"{STEP_REL}/check-packet-step28-pending-attestation.md":"d3710c5b046b2d25bd9d3805ebae7dc792f598346e9fa4a2d5ab234e47f92781",
 f"{STEP_REL}/logs/verify-step28.log":"068124312f9e426290c78faa807dcd737a5ca0ac929bff55b9dbf73b07558eb0",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step28.log":"2a728129919cd53437a40f5a62d87a6c541121cb0de57b22cf136275b41c44ad",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step28.log":"4ac598c301dfe5318d4ceb55c81fe20f9c0060f9e2aa07ab68599130fd0427e3",
 f"{RV1_REL}/logs/external-checkpoint-copy-round1-step28.log":"9f576ede15666ea880088ae19b219672407991cdf45d4bd6afc5da94a5f8a246",
 f"{RV1_REL}/logs/external-checkpoint-copy-regression-step28.log":"ae0ae805d1e8f4bb563c4df18cff1814a906bafc7b9ae6d61dfafd137bf31d77",
}'''
src = src[:i0] + NEWEXP + src[i1:]
rep('EXCLUDE_NAMES={"native-int-v1","native-int-v2","libfastawait.so"}',
    'EXCLUDE_NAMES={"native-int-v1","native-int-v2","libpendingawait.so","PendingPendingHost"}')
rep('''    manifest={STATUS_REL, f"{RV1_REL}/plan-step27-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step27.log","external-checkpoint-copy-freeze-step27.log"):''',
'''    manifest={STATUS_REL, f"{RV1_REL}/plan-step28-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step28.log","external-checkpoint-copy-freeze-step28.log","external-checkpoint-copy-round1-step28.log","external-checkpoint-copy-regression-step28.log"):''')
rep('''    for m in ("ретроспектива шага 27 завершена","record: `completed`","Outcome (шаг 27): ACCEPTED","retrospective-step27.md"):''',
'''    for m in ("ретроспектива шага 28 завершена","record: `completed`","Outcome (шаг 28): ACCEPTED","retrospective-step28.md"):''')
open(P, "w", encoding="utf-8", newline="\n").write(src)
print("commit28 built sha256=" + hashlib.sha256(src.encode()).hexdigest() + " size=" + str(len(src.encode())))
