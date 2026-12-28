#!/usr/bin/env python3
import re
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step38/make_ready_final38.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,cnt)
rep('OUT = STEP + "/check-receipt-step38-recheck-ready.md"','OUT = STEP + "/check-receipt-step38-final-recheck-ready.md"')
rep('PAIR_SHA = "cc9170fa849906f70f3d8cb3f5b1e02c8a248874fa696f6025dda428e4cc35c8"','PAIR_SHA = "0753132c0f151edb3b8a2890097edb11584a74186d9813aa74d55a07ff49c3e5"')
rep('PAIR_SIZE = 1751655','PAIR_SIZE = 1762111')
rep('PACKET_SHA = "302abcce70070747c9596fa96b8186e5fd167b2eb128959856ac11684bec55b4"','PACKET_SHA = "f4d63290074a1d2e9316e28d43330d16f64eb7182651b2201d8bb2ee0f476262"')
# ATTESTATION replace
att='''ATTESTATION = """PRIMARY ATTESTATION — step-38 final corrective-attempt checkpoint pair (N=38/r=1/n=3/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0753132c0f151edb3b8a2890097edb11584a74186d9813aa74d55a07ff49c3e5 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1762111/1762111; mtimes 2026-12-28 02:35:30 +0500 / 02:35:30 +0500.
- Git: ahead 7 (steps 31–37 local commits, not pushed); only status file modified-uncommitted; no step-38 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0753132c…ff49c3e5, superseding cc9170fa… pair.

Proceed with final recheck of step 38 (attempt n=3/3): report correction withdraws the zero attribution of pending resume-callbacks (measurements, sources and the previously CHECK-accepted feasibility conclusion unchanged; verifier over saved artifacts 83/83 PASS as reported). No commit before acceptance; no push/PR without fresh approval."""'''
start=t.index('ATTESTATION = """')
end=t.index('"""', start+len('ATTESTATION = """'))+3
t=t[:start]+att+t[end:]
# LIMITS replace
limits='''LIMITS = """
## Final recheck scope and known limits (judge transparently)
- Final recheck scope is the second CHECK defect `step38-await-cost-2/pending-callback-zero-attribution` (check-report-step38-r2.md pinned verbatim in the packet; first occurrence at n=2, not a recurrence; the first key `step38-e3-feasibility-and-remaining-work` was closed by that recheck with 105-E3 met, check-report-step38-r1.md likewise pinned). The corrective candidate at n=3 changes ONLY the §3 attribution text in the final comparative report (plus do-report/verifier bindings): the withdrawn n=2 wording attributed zero allocations to pending resume callbacks from the completed series; the corrected text states from the preserved trace that pending `is_completed` runs before yield and the post-resume group is `is_canceled`/`is_faulted`/`result`/`release`, that the process-wide precise counter does not isolate that group's allocations, and that its unobserved contribution must not be recorded as zero nor inferred from the completed median 0. §9 feasibility conclusion (CHECK-accepted at n=2), all raw 800-process measurements/logs, canonical traces, source/IR/bridge/hosts/fixtures and candidate behavior are unchanged; no new product/measurement runs were made (verifier rerun only against saved artifacts, current result 83/83; historical n=1 71/71 and n=2 78/78 are labelled history only). Judge whether the §3 correction now satisfies 105-AWAIT-COST-2 without crediting anything beyond the preserved measurements.
- Limits preserved: the +248 B pending difference (medians 392 vs 144) remains a process-median difference over the obtain-pending baseline, NOT an isolated continuation or resume-callback measurement, and its internal sub-split remains unobserved (not zero); the completed median 0 does NOT prove zero allocations of individual callbacks on either path. Native figures remain requested malloc/calloc bytes (token 88 + frames 40 + 32 = 160/op in await modes, 0 in obtain); allocator rounding and runtime native allocations remain unobserved, not zero. No speedup/time claim, no ABA, GC-overlap, migration-as-property, mixed-prototype, early/inline-completion or concurrent-operation claim is introduced by the correction.
- Measurement/instrumentation limits unchanged: one measured operation per fresh process (200/series) after token-free warmup because the accepted bridge supports one token cycle per process (single `g_released_token` guard; 128-record registries; preserved first failure in logs/first-failed-loop/); the quiet host excludes the canonical printing host's per-callback Console allocations by construction (unobserved there, not zero); bridge printf+fflush is native instrumentation with unmeasured time cost; idle precise-snapshot deltas 0 in 778/800, 80..4200 in 22; the quiet host does not print the continuation OS TID (off-loop coverage rests on callback thread-class deltas 3 on loop-owner A + 4 on pool, 200/200, plus the canonical same-library after trace). DT_TEXTREL recorded as in accepted Steps 29–37; portability beyond this host is not established.
- Freeze-log pin disclosure (verified explicitly at packaging): the packet pin for `logs/external-checkpoint-copy-freeze-step38.log` is the n=2 freeze log as of packet-build time, sha256 `f16a65dfd2c35d98156601fa0fe5e9a8be9f2d6ce88bc9497e1395e14ebb9fa3`, preserved verbatim at `logs/first-failed/external-checkpoint-copy-freeze-step38-n2.log` (same hash); the file currently at that path is the n=3 corrective freeze log, sha256 `f3209fd2114ecdd839172ed6e878404b3a0e0c72cb46e26f7a438ebd01ac0c02`, whose body binds `source_sha256=0753132c…ff49c3e5` (the attested pair) and `RESULT=PASS` — it is not presented as the pinned version; both hashes and the snapshot path are stated here and were verified by packaging.
"""'''
start=t.index('LIMITS = """')
end=t.index('"""', start+len('LIMITS = """'))+3
t=t[:start]+limits+t[end:]
# preserved path n1 -> n2 in pin special-case + note text
rep('preserved = os.path.join(STEP, "logs/first-failed/external-checkpoint-copy-freeze-step38-n1.log")',
    'preserved = os.path.join(STEP, "logs/first-failed/external-checkpoint-copy-freeze-step38-n2.log")')
rep('print(f"note: pin {rel} is the preserved n=1 freeze log; current file is the corrective freeze log bound to pair {PAIR_SHA}")',
    'print(f"note: pin {rel} is the preserved n=2 freeze log; current file is the n=3 corrective freeze log bound to pair {PAIR_SHA}")')
# body transport transforms: packet already consistent; replace asserts with current-state asserts (keep replacements harmless no-ops if absent)
rep('''    assert "Counters (from status): N=38, r=1, n=2/3 (current corrective attempt" in body
    assert "final verify for the CURRENT corrective attempt 78/78 PASS" in body
    assert "historical n=1 result 71/71" in body''',
    '''    assert "N=38, r=1, n=3/3 (current corrective round 2" in body
    assert "final verify for the CURRENT attempt (n=3) 83/83 PASS" in body
    assert "historical n=1 71/71 and n=2 78/78 preserved separately" in body''')
# packet-kind replacement target text update
rep('"Packet kind: Step 38 candidate freeze, READY recheck receipt (corrective freeze pair attested by primary; dispatch recheck CHECK from this receipt).", 1)',
    '"Packet kind: Step 38 candidate freeze, READY final recheck receipt (final corrective freeze pair attested by primary; dispatch final recheck CHECK from this receipt).", 1)')
# header counters/current + blocker segment -> prior checks segment
rep('Counters N=38/r=1/n=2/3 from status (current corrective attempt; n=1/3 / 71/71 references in the packet-derived body are historical and labelled separately, current verifier result is 78/78); prior CHECK r1 (not accepted, key step38-e3-feasibility-and-remaining-work) pinned in the packet body; transport blocker (ses_d4699acb6ffeKV3uBieiqQOv9K, no verdict) pinned verbatim at step38/check-blocker-recheck38-transport.md sha256 BLOCKERSHA.',
    'Counters N=38/r=1/n=3/3 from status (current final corrective attempt; n=1/3 / 71/71 and n=2/3 / 78/78 references in the packet-derived body are historical and labelled separately, current verifier result is 83/83); prior CHECK reports r1+r2 pinned verbatim in the packet body with both keys\' histories (step38-e3-feasibility-and-remaining-work closed at n=2 recheck; step38-await-cost-2/pending-callback-zero-attribution first occurrence at n=2, not a recurrence, corrected report-only at n=3).')
rep('# CHECK receipt — Step 38 READY recheck (corrective freeze pair attested by primary)\nREADY for independent recheck CHECK:',
    '# CHECK receipt — Step 38 READY final recheck (final corrective freeze pair attested by primary)\nREADY for independent final recheck CHECK:')
open(P,"w",encoding="utf-8").write(t)
print("patched final ready builder")
assert "0753132c0f151edb3b8a2890097edb11584a74186d9813aa74d55a07ff49c3e5" in t
assert "check-receipt-step38-final-recheck-ready.md" in t
