#!/usr/bin/env python3
"""Derive make_ready55_round1.py from make_ready55.py (round-0 packaging):
recheck packet/pair/log/script identities + literal round-1 attestation +
round-1 limits. Asserts counts."""
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P = WT + "/.pdca/issue-104-105/rv1/step55/make_ready55_round1.py"
t = open(P, encoding="utf-8").read()

def rep(old, new, label, cnt=1):
    global t
    n = t.count(old)
    assert n == cnt, (label, n, cnt, old[:140])
    t = t.replace(old, new)

rep('PACKET = STEP + "/check-packet-step55-pending-attestation.md"',
    'PACKET = STEP + "/check-packet-step55-recheck-pending-attestation.md"', "packet path")
rep('OUT = STEP + "/check-receipt-step55-ready.md"',
    'OUT = STEP + "/check-receipt-step55-recheck-ready.md"', "out path")
rep('PAIR_SHA = "87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e"',
    'PAIR_SHA = "a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb"', "pair sha")
rep('PAIR_SIZE = 2621388', 'PAIR_SIZE = 2629989', "pair size")
rep('PACKET_SHA = "1319d694d6f3b1d61968e0a94d8d236caa106f02bf54f75249ae3b2c04490ea6"',
    'PACKET_SHA = "a1952efc18e59db326f8b9dd80d0800b243ee3097fb06aaaedb8147c623ba43a"', "packet sha")
rep('FREEZELOG_SHA = "62f09e3e11a93eb14617914829dbc16653536aa09b7b4c072519045f03f75cb9"',
    'FREEZELOG_SHA = "209b3bb11257a3ea0d341e5d6c6579c67c33ff61dbfec9f73caa1377f5a62aac"', "freezelog sha")
rep('FREEZE_SCRIPT_SHA = "4d22f54eb8f98979cc749284f6fb133ea3fe57ccd60c1f83e942709f9e22fb3d"',
    'FREEZE_SCRIPT_SHA = "4fe65e2761bd942088bcc438592e68564ce7b6137cba193b97adb183b79ffe0a"', "freeze script sha")
rep('COPY_SCRIPT_SHA = "d89302afddf5c061711b54a7e66c16b361bafdbaed03585a3b4d95249ecc1558"',
    'COPY_SCRIPT_SHA = "09c317bbafadeca90b1ed267e7f94a944f0371d189afb9b01c43ee3981aef28e"', "copy script sha")
rep('freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step55.log"',
    'freezelog = STEP + "/evidence-round1/logs/external-checkpoint-copy-round1-step55.log"', "freezelog path")
rep('if sha(STEP + "/freeze_status55.py") != FREEZE_SCRIPT_SHA:',
    'if sha(STEP + "/freeze_round1_status55.py") != FREEZE_SCRIPT_SHA:', "freeze script path")
rep('if sha(STEP + "/copy_checkpoint_freeze55.py") != COPY_SCRIPT_SHA:',
    'if sha(STEP + "/evidence-round1/copy_checkpoint_round1_55.py") != COPY_SCRIPT_SHA:', "copy script path")
rep("make_ready55.py", "make_ready55_round1.py", "builder name in orig_block", 2)

# attestation literal block: replace between ATTESTATION = """ and closing """
i = t.find('ATTESTATION = """')
j = t.find('"""', i + len('ATTESTATION = """'))
assert i >= 0 and j > i
new_att = '''PRIMARY ATTESTATION — step-55 evidence-round-1 checkpoint pair (N=55/r=1/n=1/3; candidate unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb (identical on both copies, primary-computed)
- cmp exit 0; sizes 2629989/2629989; mtimes 2026-12-28 07:36:03 +0500 / 07:36:03 +0500.
- Git: ahead 24 (steps 31–54 local commits, not pushed); only status file modified-uncommitted; no step-55 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a140b794…f0d0fecb, superseding 87b9dc9d… pair.

Proceed with recheck of step 55 (evidence round): only before/inline preservation runs were performed on the unchanged candidate — on the new ABI both orderings delivered successful payload 42 with exactly one claim/resume and exactly-once cleanup; the target extreme-value runs were NOT repeated. No commit before acceptance; no push/PR without fresh approval.'''
t = t[:i] + 'ATTESTATION = """' + new_att + t[j:]

# limits block similarly
i = t.find('LIMITS = """')
j = t.find('"""', i + len('LIMITS = """'))
assert i >= 0 and j > i
new_limits = '''
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 55 candidate at N=55/r=1/n=1/3 rechecked after evidence-only round 1 (no candidate code/library change in the round; counters unchanged): the round-0 verdict was `not accepted` solely because PLAN preservation of the accepted Step 30 `before`/`inline` handoff variants on the new two-channel async ABI was unverified, while 105-ASYNC-OUTCOME-1..3 were met (`check-report-step55-r1.md`, literal prior CHECK pinned in the packet). Round 1 adds only two targeted preservation runs on the unchanged candidate library via a hash-bound evidence-only harness (accepted Step 30 host adapted solely to the two-channel ABI and the 9-callback registration; ordering logic unchanged); the target extreme-value, fault and missing-callback runs were NOT repeated.
- Preservation evidence to judge: `step55-handoff-before-preservation` (exit 0, payload 42) — yield confirmed pending, gate/CompletePending(35) published BEFORE ack: continuation deferred (RESUME_TRACE stage=4, trampoline_outcome=1 with dummy payload 0, claim=0/resume_count=0, no TASK_RESULT_EXTRACT and no resume before the confirmed yield ack), then the ack path claimed exactly once (origin=2, ack_outcome=0 ack_payload=42), the resume segment extracted 35 from the same rooted handle and computed seed+35=42 (stage=2 result=42, probe_after on loop-owner A = ack-path resume of the same frame), cleanup exactly once (destroys=2, tokenRelease=1/0), retired probes outcome=2 after closure. `step55-handoff-inline-preservation` (exit 0, payload 42) — gate completed inside the still-unreturned registration callback on thread A (REGISTER_INLINE_GATE_BEFORE/DONE, inline fixture without RunContinuationsAsynchronously): the ExecuteSynchronously continuation ran inline during registration, before CONTINUATION_REGISTERED and before coro.suspend, published the outcome and deferred (stage=4 on A, trampoline_outcome=1 dummy), the genuine yield was then observed Completed/outcome=1/acked=0, and the ack claimed exactly once (origin=2) resuming the same frame (extract 35, stage=2 result=42, probe_after seq=1 on A), cleanup exactly once, retired outcome=2. In both orderings the successful 42 is classified only by the separate outcome channel (deferred continuation outcome=1/dummy 0 vs ack-published outcome=0/payload 42); verify_round1_55.py is 54/54 PASS over the saved logs and pins. Claim trace (stage=6) precedes extraction inside the resume segment in these traces — the do-report claim-order sentence was corrected for that point only, with the original preserved in n1-snapshots/.
- NOT proven and not to be credited by this round: any repetition or re-verification of the round-0 extreme payloads (-2147483647/-2147483648, not rerun), fault/cancel/missing-callback paths (unchanged round-0 evidence carries them), other orderings with these payloads, migration in new scenarios, concurrent ABA, cleanup under forced GC, containment of other exceptions, exhaustive Int enumeration, or timing. Results are limited to the exercised before/inline orderings on the unchanged candidate (library sha256 c424b4a9… verified identical before and after the runs; dotnet 10.0.401, pinned user-local LLVM 14 environment recorded in the round-1 logs, target x86_64-pc-linux-gnu). Executor verification: round-1 verify 54/54 PASS exit 0 (two harness build failures preserved under evidence-round1/logs/first-failed/ and first-failed2/ — host probe-log line fixes only, candidate untouched); round-0 verify 141/141 and compat PASS are carried unchanged by pin. #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `evidence-round1/logs/external-checkpoint-copy-round1-step55.log` was written after the recheck pending packet was built in the same dispatch, so it is not among the packet pins; its current sha256 is `209b3bb11257a3ea0d341e5d6c6579c67c33ff61dbfec9f73caa1377f5a62aac` and its body binds `sha_src=a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). `freeze_round1_status55.py` (sha256 `4fe65e2761bd942088bcc438592e68564ce7b6137cba193b97adb183b79ffe0a`) and `evidence-round1/copy_checkpoint_round1_55.py` (sha256 `09c317bbafadeca90b1ed267e7f94a944f0371d189afb9b01c43ee3981aef28e`) were authored alongside the recheck packet builder; the copy script is a packet pin, the freeze script is disclosed here and verified live at packaging. This receipt's own builder `make_ready55_round1.py` is post-packet packaging (derived from `make_ready55.py` by `patch_make_ready_round1.py`). Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging; the literal CHECK r1 report is pinned in the packet and verified live.
'''
t = t[:i] + 'LIMITS = """' + new_limits + t[j:]

rep('old_title = "# CHECK packet — Step 55 (PENDING primary attestation; NOT a ready receipt)"',
    'old_title = "# CHECK packet — Step 55 evidence round 1 (PENDING recheck attestation; NOT a ready receipt)"', "old title")
rep('preamble.replace(old_title, "# CHECK receipt — Step 55 READY (freeze pair attested by primary)", 1)',
    'preamble.replace(old_title, "# CHECK receipt — Step 55 evidence round 1 READY (freeze pair attested by primary)", 1)', "new title")
rep('''    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\\n"
                  "this pending packet.")''',
    '''    old_status = ("Status: PENDING attestation of the round-1 freeze checkpoint pair by primary.\\n"
                  "Ready recheck receipt is issued only after that attestation; do not run recheck CHECK from\\n"
                  "this pending packet.")''', "old status")
rep('"Packet kind: Step 55 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)',
    '"Packet kind: Step 55 evidence round 1, READY recheck receipt (freeze pair attested by primary; dispatch independent recheck CHECK from this receipt).", 1)', "packet kind")
rep('# CHECK receipt — Step 55 READY (freeze pair attested by primary)\nREADY for independent CHECK:',
    '# CHECK receipt — Step 55 evidence round 1 READY (freeze pair attested by primary)\nREADY for independent recheck CHECK:', "header title", 1)
rep("Assemble Step 55 READY receipt from the frozen PENDING packet.",
    "Assemble Step 55 evidence-round-1 READY recheck receipt from the frozen recheck PENDING packet.", "docstring", 1)

open(P, "w", encoding="utf-8", newline="\n").write(t)
print("make_ready55_round1.py derived OK")
