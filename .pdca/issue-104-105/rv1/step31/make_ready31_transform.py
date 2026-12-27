#!/usr/bin/env python3
"""Derive make_ready31.py from the accepted step30 ready-receipt builder (assembly/hold logic preserved)."""
import hashlib
SRC="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step30/make_ready30.py"
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step31/make_ready31.py"
t=open(SRC,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,1)
rep('"""Assemble Step 30 READY CHECK receipt','"""Assemble Step 31 READY CHECK receipt')
rep("/.pdca/issue-104-105/rv1/step30\"","/.pdca/issue-104-105/rv1/step31\"")
rep('PACKET = STEP + "/check-packet-step30-pending-attestation.md"','PACKET = STEP + "/check-packet-step31-pending-attestation.md"')
rep('OUT = STEP + "/check-receipt-step30-ready.md"','OUT = STEP + "/check-receipt-step31-ready.md"')
rep('PAIR_SHA = "4b1851ef56c62ec3af6435882b971e3686b86b88fea80ceedfd7514b7853b90c"','PAIR_SHA = "eabedd85fd82d8f2e0d1d29cdbcd37b272504fd28bdaebe28c6d3b402a1f4e00"')
rep('PAIR_SIZE = 1275409','PAIR_SIZE = 1330866')
rep('PACKET_SHA = "a51a26366897067dbf42cadc5eddbfef2d771b71a0f4162daad6b21d62678781"','PACKET_SHA = "38a58cadbe2b7c0566c113684ad310197e59cae9dc764eae2d794f73c327bac4"')
rep("/.pdca/issue-104-105/rv1/plan-step30-boundary.md\"","/.pdca/issue-104-105/rv1/plan-step31-boundary.md\"")
rep('PLAN_SHA = "3dad7c2635c2e9ca72344926016d53e7fe35ffe480908d19f94f0aace5bb00ab"','PLAN_SHA = "bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63"')
rep('HEAD = "23821e10b73408c46caf888862addb9f81aade60"','HEAD = "2b7842d99d3b11150af07331fc7fc73db97de8f4"')
# ATTESTATION block
i=t.find('ATTESTATION = """PRIMARY ATTESTATION'); j=t.find('"""\nLIMITS',i); assert i>=0 and j>i
ATT='''ATTESTATION = """PRIMARY ATTESTATION — step-31 freeze checkpoint pair (N=31/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: eabedd85fd82d8f2e0d1d29cdbcd37b272504fd28bdaebe28c6d3b402a1f4e00 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1330866/1330866; mtimes 2026-12-28 00:28:31 +0500 / 00:28:37 +0500.
- Git: HEAD 2b7842d99 (step 30; server branch verified at same SHA via ls-remote earlier); only status file modified-uncommitted; no step-31 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to eabedd85…a1f4e00, superseding 9e4b27e7… pair.

Proceed with independent CHECK of the frozen step-31 candidate (a real Faulted CLR Task transitions Pending→Faulted after yield confirmation and produces exactly one terminal native fault without a managed exception crossing the C ABI boundary; executor checks 91/91 as reported). No commit before acceptance; no push/PR without fresh approval."""'''
t=t[:i]+ATT+t[j+3:]
# LIMITS block
i=t.find('LIMITS = """'); j=t.find('"""\n\ndef sha',i); assert i>=0 and j>i
LIM='''LIMITS = """
## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the route, the fixture exception and its ABI representation); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Exactly one controlled ordering is exercised for the fault path (yield acknowledgement proven first, then the fixture faults the same task). Fault before the ack, inline fault, cancellation, general completion/cancellation/release/destroy races, GC stress/concurrency, arbitrary CLR scheduler behaviour, and measurements are NOT asserted; no migration credit is claimed on the error path (the continuation thread is an observed consequence of the accepted Step 30 claim protocol, and migration proof remains the accepted Step 29 success-completion slice).
- The terminal fault representation is the DO-chosen ABI mapping (result=-987654321, fault_kind=2 (+72), fault_code=31031 (+76) for exactly System.InvalidOperationException with message containing kolt-step31-fixture-fault; other faulted exceptions map to 31030). Cancellation has no representation in this slice and is not distinguished by a tested run; success/cancellation confusion is excluded only by the distinct success branch values and the absence of any cancellation scenario.
- Retired-token refusal is by bridge pointer-value registry: a retired pointer value is refused without dereference, and a newly created live token removes a reused address from the retired registry. The general ABA case (stale pointer aliasing a later live token) outside the controlled path (no token is allocated between release and the probes) is NOT proven, and refusal in the checked scenario does not prove safety under concurrent reuse.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `fault` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main fault traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the live reprobe after the fault outcome is a diagnostic claim-guard probe, not a delivery mechanism; host event waits only observe outcomes after ack/gate and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29-30.
'''
t=t[:i]+LIM+t[j+3:]
rep('"Packet kind: Step 30 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",\n        "Packet kind: Step 30 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)',
    '"Packet kind: Step 31 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",\n        "Packet kind: Step 31 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)')
rep('header = """# CHECK receipt — Step 30 READY (freeze pair attested by primary)','header = """# CHECK receipt — Step 31 READY (freeze pair attested by primary)')
rep('Counters N=30/r=1/n=1/3 from status.','Counters N=31/r=1/n=1/3 from status.')
open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
