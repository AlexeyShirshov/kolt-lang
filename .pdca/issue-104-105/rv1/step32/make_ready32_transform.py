#!/usr/bin/env python3
"""Derive make_ready32.py from the accepted step31 ready-receipt builder (assembly/hold logic preserved)."""
import hashlib
SRC="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step31/make_ready31.py"
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step32/make_ready32.py"
t=open(SRC,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,1)
rep('"""Assemble Step 31 READY CHECK receipt','"""Assemble Step 32 READY CHECK receipt')
rep("/.pdca/issue-104-105/rv1/step31\"","/.pdca/issue-104-105/rv1/step32\"")
rep('PACKET = STEP + "/check-packet-step31-pending-attestation.md"','PACKET = STEP + "/check-packet-step32-pending-attestation.md"')
rep('OUT = STEP + "/check-receipt-step31-ready.md"','OUT = STEP + "/check-receipt-step32-ready.md"')
rep('PAIR_SHA = "eabedd85fd82d8f2e0d1d29cdbcd37b272504fd28bdaebe28c6d3b402a1f4e00"','PAIR_SHA = "5561901c5beaa8f80be07879dc467ca1cf0b8daa36e7b9fa207affb075094ac4"')
rep('PAIR_SIZE = 1330866','PAIR_SIZE = 1387681')
rep('PACKET_SHA = "38a58cadbe2b7c0566c113684ad310197e59cae9dc764eae2d794f73c327bac4"','PACKET_SHA = "cb756bb884f281097b5297936840e8078e0b2bf5aa43429d17b99a8b01b995b3"')
rep("/.pdca/issue-104-105/rv1/plan-step31-boundary.md\"","/.pdca/issue-104-105/rv1/plan-step32-boundary.md\"")
rep('PLAN_SHA = "bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63"','PLAN_SHA = "df09683732d95ecd4407b898089dc46482d45b4fbd1a14a8007369d74f379e93"')
rep('HEAD = "2b7842d99d3b11150af07331fc7fc73db97de8f4"','HEAD = "531a2aa4e2dee710e9e758b7106fb40aabcd8e94"')
i=t.find('ATTESTATION = """PRIMARY ATTESTATION'); j=t.find('"""\nLIMITS',i); assert i>=0 and j>i
ATT='''ATTESTATION = """PRIMARY ATTESTATION — step-32 freeze checkpoint pair (N=32/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 5561901c5beaa8f80be07879dc467ca1cf0b8daa36e7b9fa207affb075094ac4 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1387681/1387681; mtimes 2026-12-28 00:45:16 +0500 / 00:45:16 +0500.
- Git: ahead 1 (step-31 local commit 531a2aa4e, not pushed); only status file modified-uncommitted; no step-32 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 5561901c…b075094ac4, superseding 796a7a78… pair.

Proceed with independent CHECK of the frozen step-32 candidate (cancellation of the same Task after yield confirmation produced exactly one terminal canceled outcome with no successful value delivery; executor checks 132/132 as reported; resources retained until cancellation actually completed per plan). No commit before acceptance; no push/PR without fresh approval."""'''
t=t[:i]+ATT+t[j+3:]
i=t.find('LIMITS = """'); j=t.find('"""', i+len('LIMITS = """')); assert i>=0 and j>i
LIM='''LIMITS = """
## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the controlled-cancellation method and the ABI outcome representation); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Exactly one controlled ordering is exercised for the cancellation path (yield acknowledgement proven first, then the cancellation request on the same task, with the terminal Canceled state observed before the continuation runs). Cancel before the ack, inline cancellation, fault at other orderings, general completion/cancellation/release/destroy races, late teardown callbacks, GC stress/concurrency, arbitrary CLR scheduler behaviour, and measurements are NOT asserted; no migration credit is claimed on the cancellation path (the continuation thread is an observed consequence of the accepted Step 30 claim protocol, and migration proof remains the accepted Step 29 success-completion slice).
- The terminal canceled representation is the DO-chosen ABI mapping (result=-987654322, outcome_kind=3 (+72), outcome_code=32031 (+76), cancel_flag=1 (+80) only for Status=Canceled with IsCanceled observed on the same task; other statuses map to 0 and decode errors to 32039). It is distinguished from the retained fault outcome (result=-987654321, kind=2, code=31031) and the success outcome (seed+35, kind=0) by tested runs on the same canonical library/binary.
- Request vs terminal state: the fixture request returns success only when the same task is observed IsCanceled after Cancel(); host, predicate and verifier additionally require the gate status=Canceled, continuation antecedentStatus=Canceled and TASK_CANCEL_EXTRACT on the same handle/taskId. The first and only handle release occurs in the generated cancel segment strictly after the cancel extract; no general claim is made for cancellation racing completion, release or destroy (the checked scenario is non-racing per plan).
- Retired-token refusal is by bridge pointer-value registry: a retired pointer value is refused without dereference, and a newly created live token removes a reused address from the retired registry. The general ABA case (stale pointer aliasing a later live token) outside the controlled path (no token is allocated between release and the probes) is NOT proven, and refusal in the checked scenario does not prove safety under concurrent reuse.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main cancel traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the live reprobe after the cancel outcome is a diagnostic claim-guard probe, not a delivery mechanism; host event waits only observe outcomes after ack/gate and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29-31.
"""
'''
t=t[:i]+LIM+t[j+3:]
rep('"Packet kind: Step 31 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",\n        "Packet kind: Step 31 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)',
    '"Packet kind: Step 32 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",\n        "Packet kind: Step 32 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)')
rep('header = """# CHECK receipt — Step 31 READY (freeze pair attested by primary)','header = """# CHECK receipt — Step 32 READY (freeze pair attested by primary)')
rep('Counters N=31/r=1/n=1/3 from status.','Counters N=32/r=1/n=1/3 from status.')
open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
