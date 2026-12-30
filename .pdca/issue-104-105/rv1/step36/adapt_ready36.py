#!/usr/bin/env python3
"""Derive make_ready36.py from accepted step35 ready builder."""
import hashlib, re
SRC="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step35/make_ready35.py"
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step36/make_ready36.py"
t=open(SRC,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new,1)
rep('"""Assemble Step 35 READY CHECK receipt','"""Assemble Step 36 READY CHECK receipt')
rep("/.pdca/issue-104-105/rv1/step35\"","/.pdca/issue-104-105/rv1/step36\"")
rep('PACKET = STEP + "/check-packet-step35-pending-attestation.md"','PACKET = STEP + "/check-packet-step36-pending-attestation.md"')
rep('OUT = STEP + "/check-receipt-step35-ready.md"','OUT = STEP + "/check-receipt-step36-ready.md"')
rep('PAIR_SHA = "262a53ed3cf8b38f78041d436d32993dcd51f6a427d7472818dea030b567e237"','PAIR_SHA = "a059b0b193153b5e0470aeea092ee650ea63993a1f9bb99a2ec25cb79b439711"')
rep('PAIR_SIZE = 1565113','PAIR_SIZE = 1623619')
rep('PACKET_SHA = "2d98a1d6863e47b109d763ccfef5378dbf7965d16fc64038774891b27056facf"','PACKET_SHA = "efa8971b3278f1c81bc2814425b82892928ecde758f5b0163d4d2a26eb8bb957"')
rep("/.pdca/issue-104-105/rv1/plan-step35-boundary.md\"","/.pdca/issue-104-105/rv1/plan-step36-boundary.md\"")
rep('PLAN_SHA = "217541f0c4fc9c678fe7856336b2efff910eac51095f468c27702b824da723e8"','PLAN_SHA = "96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891"')
rep('HEAD = "7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a"','HEAD = "1bfac8f95ab788ebdbb5db333193346bb4626e38"')
# ATTESTATION block replace (between ATTESTATION = """ and closing """)
ATTESTATION = '''ATTESTATION = """PRIMARY ATTESTATION — step-36 freeze checkpoint pair (N=36/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a059b0b193153b5e0470aeea092ee650ea63993a1f9bb99a2ec25cb79b439711 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1623619/1623619; mtimes 2026-12-28 01:49:45 +0500 / 01:49:48 +0500.
- Git: ahead 5 (steps 31–35 local commits, not pushed); only status file modified-uncommitted; no step-36 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a059b0b1…b439711, superseding 3aa671de… pair.

Proceed with independent CHECK of the frozen step-36 candidate (concurrent callback-vs-teardown ownership race after confirmed yield with overlapping attempts: callback-win ordering resumes the frame exactly once; teardown-win ordering safely rejects the continuation before the closed state; no simultaneous resume/destroy execution; executor checks 293/293 as reported). No commit before acceptance; no push/PR without fresh approval."""'''
t2, n = re.subn(r'ATTESTATION = """.*?"""\nLIMITS = ', ATTESTATION + '\nLIMITS = ', t, count=1, flags=re.S)
assert n==1
t=t2
LIMITS = '''LIMITS = """
## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose synchronization and how the order is controlled); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Only the two deterministic scenarios are exercised: own-resume (callback acquires ownership, holds inside the resumed frame while teardown close is told RESUME_HELD, waits on the bridge condition, resumes exactly once with seed+35, teardown joins deferred before any destroy) and own-teardown (actual continuation entered and held before the trampoline while teardown close wins OPEN->TEARDOWN_CLOSED; loop owner then destroys/releases exactly once and only then releases the continuation to a stage-12 refusal before freed-state access). Attempts overlap as intervals with deterministic gates inside the attempts (the accepted Step-33 pattern); the winner decision itself is serialized by the single bridge mutex, which is the protocol under test — simultaneous execution of internal CAS instructions is not claimed, and no resume/destroy simultaneity is claimed or needed for the verdict.
- General thread-safety of the bridge registries/counters beyond the tested callback/teardown paths is not claimed: the ownership mutex guards the live/retired/ownership registries used by the gate, while other bridge counters and token-field getters keep their inherited prototype behavior. ABA/token-pointer reuse is not claimed: token_create resets retired/control records for a reused pointer value, and the scenarios create no token after release; retired-token identity is therefore not proof under reuse.
- The ack entry (@kolt_token_ack_yield) keeps its inherited retired-first form and runs before both attempts in these scenarios; an ack-vs-teardown race is not exercised or claimed. GC overlap, migration (distinct attempt TIDs earn no migration credit), concurrent completions of independent operations, error/timing measurements and a mixed synchronous prototype are not claimed; gc/late traces are regressions only. The link step argv has no -pthread flag (pthread symbols resolved via the observed host libc, link exit 0) and recorded DT_TEXTREL as in Steps 29–35; portability beyond this host is not established.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main own traces plus pre-/post-lowering IR and the preserved verifier first pass recorded in the observation.
"""'''
t2, n = re.subn(r'LIMITS = """.*?"""\n\n\ndef sha', LIMITS + '\n\n\ndef sha', t, count=1, flags=re.S)
assert n==1, n
t=t2
rep('"Packet kind: Step 35 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",\n        "Packet kind: Step 35 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt)."',
    '"Packet kind: Step 36 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",\n        "Packet kind: Step 36 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt)."')
rep('# CHECK receipt — Step 35 READY (freeze pair attested by primary)','# CHECK receipt — Step 36 READY (freeze pair attested by primary)')
rep('Counters N=35/r=1/n=1/3 from status.','Counters N=36/r=1/n=1/3 from status.')
open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
