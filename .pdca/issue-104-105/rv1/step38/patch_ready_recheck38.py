#!/usr/bin/env python3
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step38/make_ready_recheck38.py"
t=open(P,encoding="utf-8").read()
att='''ATTESTATION = """PRIMARY ATTESTATION — step-38 corrective-attempt checkpoint pair (N=38/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: cc9170fa849906f70f3d8cb3f5b1e02c8a248874fa696f6025dda428e4cc35c8 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1751655/1751655; mtimes 2026-12-28 02:30:19 +0500 / 02:30:22 +0500.
- Git: ahead 7 (steps 31–37 local commits, not pushed); only status file modified-uncommitted; no step-38 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to cc9170fa…cc35c8, superseding 5a6bb238… pair.

Proceed with recheck of step 38 (attempt n=2/3): feasibility/applicability + remaining-work conclusion added from the already-saved measurements (200 processes/series; no reruns): the +248 B difference is NOT attributed to separate continuation allocations, and the completed path's median zero does NOT mean zero pending callback allocations. No commit before acceptance; no push/PR without fresh approval."""'''
start=t.index('ATTESTATION = """')
end=t.index('"""', start+len('ATTESTATION = """'))+3
t=t[:start]+att+t[end:]
limits='''LIMITS = """
## Recheck scope and known limits (judge transparently)
- Recheck scope is exactly the first CHECK defect `step38-e3-feasibility-and-remaining-work` (check-report-step38-r1.md pinned in the packet; first occurrence at n=1, no prior fix): the corrective candidate at n=2 adds ONLY the mandatory 105-E3 feasibility / remaining-work conclusion (observation §9 + do-report Corrective n=2 section) and necessary bindings to the already-saved 800-process measurements and canonical traces. Source, IR, bridge, hosts, fixtures and raw measurements are unchanged from the n=1 frozen candidate (n=1 report snapshots preserved as *-n1.md); no new product runs were made for the correction. Judge whether §9 now satisfies the plan-required conclusion (plan-step38-boundary.md:17, plan-r1.md:70) without crediting anything beyond the preserved measurements.
- Limits preserved verbatim in substance from the first CHECK: the +248 B pending difference (medians 392 vs 144) is a process-median difference, NOT an isolated continuation or resume-callback measurement, and its internal sub-split remains unobserved (not zero); the completed median difference of 0 B (120 vs 120) does NOT prove zero allocations of individual callbacks on the pending path (no segment-isolated callback measurement exists). Native figures remain requested malloc/calloc bytes (token 88 + frames 40 + 32 = 160/op in await modes, 0 in obtain); allocator rounding and runtime native allocations remain unobserved, not zero. No speedup/time claim, no ABA, GC-overlap, migration-as-property, mixed-prototype, early/inline-completion or concurrent-operation claim is introduced by the correction.
- Measurement construction limit unchanged (accepted envelope, logs/first-failed-loop/): one measured operation per fresh process (200/series) after token-free warmup, because the accepted bridge supports one token cycle per process (single `g_released_token` guard; 128-record registries). The quiet host excludes the canonical printing host's per-callback Console allocations by construction (unobserved there, not zero); bridge printf+fflush is native instrumentation with unmeasured time cost. Idle precise-snapshot deltas: 0 in 778/800, 80..4200 in 22. The quiet host does not print the continuation OS TID; off-loop coverage rests on callback thread-class deltas (3 on loop-owner A, 4 on pool, 200/200) plus the canonical same-library after trace. DT_TEXTREL recorded as in accepted Steps 29–37; portability beyond this host is not established.
"""'''
start=t.index('LIMITS = """')
end=t.index('"""', start+len('LIMITS = """'))+3
t=t[:start]+limits+t[end:]
t=t.replace(
 '        "Packet kind: Step 38 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",\n        "Packet kind: Step 38 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)',
 '        "Packet kind: Step 38 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",\n        "Packet kind: Step 38 candidate freeze, READY recheck receipt (corrective freeze pair attested by primary; dispatch recheck CHECK from this receipt).", 1)')
t=t.replace(
 '# CHECK receipt — Step 38 READY (freeze pair attested by primary)\nREADY for independent CHECK:',
 '# CHECK receipt — Step 38 READY recheck (corrective freeze pair attested by primary)\nREADY for independent recheck CHECK:')
t=t.replace('Counters N=38/r=1/n=1/3 from status.','Counters N=38/r=1/n=2/3 from status; prior CHECK r1 (not accepted, key step38-e3-feasibility-and-remaining-work) pinned in the packet body.')
open(P,"w",encoding="utf-8").write(t)
print("patched ready recheck builder")
assert "cc9170fa849906f70f3d8cb3f5b1e02c8a248874fa696f6025dda428e4cc35c8" in t
assert "READY recheck receipt" in t
assert "n=2/3" in t
