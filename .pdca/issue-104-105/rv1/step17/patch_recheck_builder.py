#!/usr/bin/env python3
import re
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/build_recheck_receipt17.py"
t=open(p).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
rep('OUT=STEP+"/check-receipt-step17-ready.md"','OUT=STEP+"/check-receipt-step17-recheck-ready.md"')
rep('PAIR_SHA="9c6de795f935cd3d1c9e76d9c07b3bce2c086605eec4a41d436e8f21a01855f6"','PAIR_SHA="2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049"')
rep('"observation-step17.md":"43ee9334cf44c8d8641bb062d558340e7b977973a4726be35ed9781264d9d17c",','"observation-step17.md":"9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b",')
rep('"do-report-step17.md":"77c23faf621591ae4561fc569cd3568fda0153da1668f6e597b8cf4ed78f6970",','"do-report-step17.md":"18c5b3318b000ea797fcf6c728e9cca97b641a39b1d9b866d3dfd4a1e25c03e9",')
rep(' "logs/gen-run001.log":"ac922e626163510173157ace22c528c4b874b391c3847069cb49210b39c868fb",\n}',
    ''' "logs/gen-run001.log":"ac922e626163510173157ace22c528c4b874b391c3847069cb49210b39c868fb",
 "check-report-step17-r1.md":"014c4e7805fe30fab9fb13f6401f5d87edde04bbb592e2860fcfc2fd30ce5392",
 "observation-step17-n1-superseded.md":"43ee9334cf44c8d8641bb062d558340e7b977973a4726be35ed9781264d9d17c",
 "do-report-step17-n1-superseded.md":"77c23faf621591ae4561fc569cd3568fda0153da1668f6e597b8cf4ed78f6970",
 "advance_status17.py":"5492cbc3a282e4a938b2c55e2bdb3363dbf44a616a69e899dc7137193ddd6165",
 "freeze_correct_status17.py":"1cd6fc6adbe9d70ba21468f41651d359f07093c02dc67d7295d6f7c5c898ef79",
}''')
# attestation block replace
m=re.search(r'ATTESTATION="""(.*?)"""',t,re.S)
assert m
new_att='''PRIMARY ATTESTATION — step-17 corrective-attempt checkpoint pair (N=17/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-corrective-step17.log`)
- cmp exit 0; sizes 651237/651237; mtimes 2026-12-27 19:06:37 +0500 / 19:06:37 +0500.
- Git: ahead 2 (steps 15–16 local commits, not pushed); only status file modified-uncommitted; no step-17 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2c1a6a57…ddada0049, superseding 9c6de795… pair.

Proceed with recheck of step 17 (corrective attempt n=2/3): comparative report corrected — frame-preserved state is `seed` (plus eight source words for the large target); derived values are computed after resume; the .cleanup-merger claim is withdrawn (O2: absence of a separate .cleanup body confirmed, merger not claimed); code, IR and raw logs unchanged; no new runs. No commit before acceptance; no push/PR without fresh approval.'''
t=t[:m.start()]+'ATTESTATION="""'+new_att+'"""'+t[m.end():]
rep('if os.path.getsize(STATUS)!=643210 or os.path.getsize(EXT)!=643210: errs.append("pair sizes")','if os.path.getsize(STATUS)!=651237 or os.path.getsize(EXT)!=651237: errs.append("pair sizes")')
rep('parts.append("# CHECK receipt — Step 17 READY (freeze pair attested by primary)\\n")','parts.append("# CHECK receipt — Step 17 READY RECHECK (corrective freeze pair attested by primary)\\n")')
rep('Counters N=17/r=1/n=1/3 from status.','Counters N=17/r=1/n=2/3 from status (corrective attempt).')
# prior CHECK section: insert after plan append
rep('''    parts.append("\\n## Cycle brief\\n\\n")''','''    prior_check=open(os.path.join(STEP,"check-report-step17-r1.md")).read()
    parts.append("\\n## Prior CHECK report r1 (complete, verbatim; ses_d4832176cffeZZ0enJ2Z58rs0o)\\n\\n")
    parts.append(prior_check.rstrip()+"\\n")
    parts.append("\\n## Cycle brief\\n\\n")''')
# brief adjustments
rep('- Receipt kind: Step 17 candidate freeze, READY for CHECK (freeze pair attested above).','- Receipt kind: Step 17 RECHECK of corrected candidate (corrective attempt n=2/3; corrective freeze pair attested above). Prior CHECK r1 (inline above): not accepted at n=1/3 — MATRIX-1/2/4 met, MATRIX-3 unmet on confirmed key 104-INDIRECT-MATRIX-3/retained-state-attribution; route CHECK -> corrective DO -> recheck.')
rep('- Status path: .pdca/status/issue-104-105.md (sha256 9c6de795f935cd3d1c9e76d9c07b3bce2c086605eec4a41d436e8f21a01855f6, == external copy, cmp exit 0 — attested above)','- Status path: .pdca/status/issue-104-105.md (sha256 2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049, == external copy, cmp exit 0 — attested above; supersedes n=1 freeze pair 9c6de795...)')
rep('- Counters (from status): Cycle N=17, Plan revision r=1, Attempt n=1/3, contract rv1.','- Counters (from status): Cycle N=17, Plan revision r=1, Attempt n=2/3 (corrective; first CHECK r1 at n=1 preserved as outgoing attempt), contract rv1.')
rep('- Defect history: Step 17 candidate-first-check — no candidate defect recorded (formal runs 321/321 x3).','- Defect history: 104-INDIRECT-MATRIX-3/retained-state-attribution — first occurrence N=17/r=1/n=1 (CHECK r1 confirmed; grep of status before correction: 0 prior occurrences/fixes/recurrences); fix 1 applied at n=2 corrective DO (observation/do-report attribution only + builder brief alignment; n=1 snapshots preserved; product untouched, no new runs); recurrence pending this recheck.')
rep('Boundary pair for this step sha256 2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26 (cmp exit 0, 626656/626656; log `../logs/external-checkpoint-copy-boundary-step17.log`), superseded as current record by the attested freeze pair above.',
    'Boundary pair for this step sha256 2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26 (cmp exit 0, 626656/626656; log `../logs/external-checkpoint-copy-boundary-step17.log`); n=1 freeze pair 9c6de795... superseded as current record by the attested corrective freeze pair above (log `../logs/external-checkpoint-copy-corrective-step17.log`).')
rep('- Frozen candidate (Step 17, source-bound; run-001..003 IR/objects/executables byte-identical by sha256):','- Frozen CORRECTED candidate (Step 17 n=2, source-bound; product/IR/raw logs identical to n=1 freeze — pins below include corrected docs, prior CHECK and n=1 snapshots; run-001..003 IR/objects/executables byte-identical by sha256):')
# readback asserts: add prior check presence (insert before files loop assert)
rep('''    for n,d in files.items():
        assert d in text, f"hash missing {n}"''','''    assert prior_check.rstrip() in text, "prior CHECK verbatim missing"
    for n,d in files.items():
        assert d in text, f"hash missing {n}"''')
open(p,"w").write(t)
print("patched builder")
