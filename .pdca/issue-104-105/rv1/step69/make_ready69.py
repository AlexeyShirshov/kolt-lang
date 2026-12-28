import pathlib, hashlib, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
rv1=root/'.pdca/issue-104-105/rv1'; s69=rv1/'step69'
status=root/'.pdca/status/issue-104-105.md'
external=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md')
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
PAIR='c53440247ceb8d69809294bacb89cf051aed0fb614853d8e82888386c4e18fa4'
PINS={
 str(status):PAIR,
 str(external):PAIR,
 str(rv1/'plan-step69-boundary.md'):'e0d58e52e94adabbb84002b16a753c152b0d9d33478ce2c3daddac724d0bbee8',
 str(s69/'observation-step69.md'):'d053bba690d26aa1344bb23409693b830a29b5d702c1519b3635663b11854e3d',
 str(s69/'do-report-step69.md'):'fc5329019f822fe2ba5a3ea4db2948424293de5fdb8463b0969165615506423b',
 str(s69/'check-packet-step69-pending-attestation.md'):'b9f9f47cb262f2d8c7da2dcf8a0af0b427119c51726730ac166b6a74e59e0589',
 str(s69/'logs/verify-step69.log'):'ec91207ed85b7195d06696c3c7ec89374ba63f17a17d65d1ad8d3a5418ca9f45',
 str(s69/'logs/run-summary.log'):'12c4c957750ac6ce8685b5a58aacec6837abd6fccdfbf3d663b60f2c3ef8b5f6',
 str(s69/'build/librepeat69.so'):'b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987',
 str(s69/'proto/bridge/bridge.c'):'b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383',
 str(s69/'proto/compiler/kolt_repeat_native.py'):'a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504',
 str(s69/'proto/host69/Program.cs'):'1afbeba84a27556d15a519ef6f8d8c0c999f65187fcdcc285d15ed0e14673ea8',
 str(s69/'logs/external-checkpoint-copy-freeze-step69.log'):None, # computed, disclosed post-packet
}
bad=[]
for path,exp in PINS.items():
    p=pathlib.Path(path)
    if not p.exists(): bad.append(f"MISSING {path}"); continue
    h=sha(p)
    print(f"{path} sha256={h} size={p.stat().st_size} expected={exp}")
    if exp and h!=exp: bad.append(f"MISMATCH {path}")
if bad:
    print("HOLD packaging on mismatch:"); [print(" ",b) for b in bad]; sys.exit(1)
print("ALL PINS MATCH attestation/candidate")

check_ref=pathlib.Path('/home/alex/.agents/skills/pdca/references/check.md').read_text(encoding='utf-8')
plan=(rv1/'plan-step69-boundary.md').read_text(encoding='utf-8')
packet=(s69/'check-packet-step69-pending-attestation.md').read_text(encoding='utf-8')
ov_start=packet.index("## Overlay contract: pdca-coder selected sections (verbatim, exact headings)")
ov_end=packet.index("## PLAN Step 69 boundary (complete, verbatim)")
overlay_segment=packet[ov_start:ov_end].rstrip()+"\n"
for needle in ["## Existing-test compatibility","## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)","## .NET toolchain and commands","### Freeze order and line endings","### Test host safety (DO and CHECK)"]:
    assert needle in overlay_segment, needle
def h(p): return sha(rv1/p)
freeze_log_sha=sha(s69/'logs/external-checkpoint-copy-freeze-step69.log')
attestation="""PRIMARY ATTESTATION — step-69 freeze checkpoint pair (N=69/r=1/n=1/3; 105-D2 concurrent ABA), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c53440247ceb8d69809294bacb89cf051aed0fb614853d8e82888386c4e18fa4 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3411450/3411450; mtimes 2026-12-28 11:15:59 +0500 / 11:16:03 +0500.
- Git: ahead 3 vs local tracking (steps 66–68 commits; server ref at step 65 per earlier ls-remote, push needs fresh user show+approve); only status file modified-uncommitted; no step-69 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to c5344024…c4e18fa4, superseding 362bf8d6… pair.

Proceed with independent CHECK of the frozen step-69 candidate (105-D2: the old generation-aware identity was rejected on the SAME physical slot while a new operation was live; repeated stale probes did not change its state; the new operation received exactly one outcome with exactly-once cleanup; executor checks 86/86 as reported). No commit before acceptance; no push/PR without fresh approval."""

brief=f"""## Cycle brief

- mode: candidate (READY receipt; supersedes the PENDING packet for dispatch — packet content frozen, sha256 b9f9f47cb262f2d8c7da2dcf8a0af0b427119c51726730ac166b6a74e59e0589)
- task: issue-104-105 · form: incremental · overlay: pdca-dotnet (selected pdca-coder/pdca-dotnet sections inline above, verbatim)
- counters: N=69 · r=1 · n=1/3 (from frozen status sha256 {PAIR}, attested above) · defect history (Step 69): none from CHECK at n=1 (no prior CHECK/fix/recurrence); preserved DO dev iterations in logs/first-failed/ (runner pass1 raw-blob vs resolved identity; pass2 POSTCOMPLETE ownershipActive expectation; library sha unchanged)
- worktree root: /home/alex/sources/kolt-lang-worktrees/issue-104-105 · branch: experiment/104-105-native-async · HEAD: bdb5f420d051372527ac1b06c25d3a796aef533f (ahead 3 per attestation; only status modified-uncommitted)
- status path: .pdca/status/issue-104-105.md · evidence_root: .pdca/issue-104-105/rv1/step69/
- original task (verbatim, sole source at campaign top): «pdca 104 105 автономно автокомит от релизной ветки 2»
- criteria sources (exact refs): plan-step69-boundary.md below verbatim (105-G1-1..3, sha256 e0d58e52e94adabbb84002b16a753c152b0d9d33478ce2c3daddac724d0bbee8); plan-r1.md sha256 {h('plan-r1.md')} (105-D2, 105-P4, 105-E2); check-receipt-step1-ready.md sha256 {h('check-receipt-step1-ready.md')} (TASK/RULES/REPORT BACK + full originals); scout-issue-104.md sha256 {h('scout-issue-104.md')}; scout-issue-105.md sha256 {h('scout-issue-105.md')}
- compatibility: backward-compatible prototype-only step; no production/build/test/#104 changes; task-start baseline a35bd10c25993937e578e981adc92c2c908fc7a4 make verify-frontend exit 0 32 passed (not full gate); cumulative a35..HEAD 9676 paths confined to .pdca/
- Git policy: local commit only after independent acceptance; no push/PR/fetch/tracking/publication without fresh approval (push needs fresh user show+approve per attestation)
- candidate (frozen): observation-step69.md sha256 d053bba690d26aa1344bb23409693b830a29b5d702c1519b3635663b11854e3d; do-report-step69.md sha256 fc5329019f822fe2ba5a3ea4db2948424293de5fdb8463b0969165615506423b; build/librepeat69.so sha256 b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987 (byte-identical to accepted Step 39 fix2 library); proto/bridge/bridge.c sha256 b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383; proto/compiler/kolt_repeat_native.py sha256 a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504; proto/host69/Program.cs sha256 1afbeba84a27556d15a519ef6f8d8c0c999f65187fcdcc285d15ed0e14673ea8 (only g1reuse delta vs accepted Step 39 probe host f1374a60… unchanged)
- evidence: logs/verify-step69.log sha256 ec91207ed85b7195d06696c3c7ec89374ba63f17a17d65d1ad8d3a5418ca9f45 (86 PASS exit 0: pins, both g1reuse traces re-parsed, IR resolve-first prologues, bridge per-entry anchors, preserved first-failed, compat recomputed); logs/run-summary.log sha256 12c4c957750ac6ce8685b5a58aacec6837abd6fccdfbf3d663b60f2c3ef8b5f6 (runner PASS failures=[]); logs/first-failed/ (pass1 identity, pass2 expectation snapshots); logs/external-checkpoint-copy-freeze-step69.log sha256 {freeze_log_sha} (post-packet freeze disclosure: cp/cmp exit 0, binds source {PAIR} 3411450 bytes — not a pending-packet pin, verified live at packaging)
- verdict scope requested: (1) local Step 69 verdict on 105-G1-1..3; (2) separately in the same report, if assessed, the whole-original-goal verdict as the STOP/done condition: applicable accepted evidence preserved (#104 gate + preservation per Step 68 wg104 scope, other 105-* met in checked bounds per Step 68 CHECK) AND G1 closed by this candidate. If only local scope is covered, state explicitly that a separate whole-goal CHECK (not a new numbered step) is required before STOP/done. Judge the equivalence/boundary claims transparently (observation §§1,5,9): conclusion limited to G1 considered overlaps, not general registry thread-safety or arbitrary GC orderings.
"""

ready_scope=f"""## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 69 candidate at N=69/r=1/n=1/3: protective evidence for 105-D2/G1 on the checked Step 39 fix2 generation-aware prototype line (library byte-identical to the accepted Step 39 fix2 library). Two g1reuse processes (seed 7 / seed 1000) run 9 pending cycles from the actual generated Kolt path in one process each; cycle 1 (generation 1, handle 0x8) is closed and released, then cycle 9 (generation 9, handle 0x48) reoccupies the same physical pool slot 0 (TOKEN_CREATE same slot pointer, natural round-robin reuse — no forced address coincidence, no freed-memory access).
- Distinction shown on the live cycle 9: current-identity admission (G1_CURRENT_ADMIT_1/2: resolve returns the slot pointer, generation query 9, ownership OPEN, child frame via current) vs old-identity refusal (G1_STALE_REFUSE_1: generation/isRetired/retiredClaim/ownershipState all -1 with no disclosure of the new operation, resolve=NULL, try/close/wait/releaseResume/tokenRelease refused, generated resume/ack return INT_MIN via stage=13 before ownership/frame access). Ordering in the logs is strict: ADMIT_1 < first stage=13 < REFUSE_1 < ADMIT_2 < HAMMER < SEQ_RESUMED(9) < POSTCOMPLETE < CLEANUP(9); stage=13 traces 622 per process.
- No-effect / no-substitution: the live operation's claim/outcome/acked/done/resume_count, frame done flags, Task status, live/active bridge counts and current generation query are verified unchanged after the stale station, after a second-thread hammer (300 iterations x 12 stale presentations while pending, all refused, joined), and at the post-completion station (liveTokens still 1, stale release/close refused). Every bridge entry revalidates the presented generation per call; generated entries resolve first (lowered IR lines 218/259) — the candidate's equivalence justification (observation §5) is that a rejected entry never receives the slot pointer, so it cannot alter the observable lifecycle; judge that justification on the same executable protocol, not on a separate model.
- Exactly one outcome, exactly one cleanup, bound to the same checked operation: ack(current) -> gate -> SEQ_RESUMED cycle=9 (pool continuation, origin=1, claim=1, resume_count=1, result 50 / 1043, exactly one TASK_RESULT_EXTRACT for the cycle-9 handle) -> G1_STALE_POSTCOMPLETE -> SEQ_CLEANUP (destroys=2, tokenRelease 1/0, handle second release 0, live/active 0). Bridge per-cycle deltas are asserted inside the host and re-parsed by runner/verifier.
- Not claimed anywhere in the candidate: general thread-safety of the bridge registries (including unlocked generation read paths under concurrent release/create), concurrent ABA under racing live entries at resolve, arbitrary forced-GC placements, pointer-form internal protocol after a successful resolve as an external boundary, all-8-slots-live behaviour, production readiness. Conclusion is limited to G1 in the considered overlaps (observation §9); G2-G7 from Step 68 are not re-judged here. STOP/done is NOT established by the local candidate — it requires the explicit independent whole-goal PASS described in the brief.
- Executor verification reported: runner exit 0 failures=[] (g1reuse x2, after result42 claim=1, obtain, 2 binding probes exit 1 without output); verify69 86/86 PASS exit 0 (re-parses persisted logs only, prototype not rerun; first-failed attempts preserved in logs/first-failed/, library sha unchanged between attempts); compat PASS backward-compatible confined to .pdca/.
- Freeze-log disclosure (verified at packaging): logs/external-checkpoint-copy-freeze-step69.log sha256 {freeze_log_sha} was necessarily written after the pending packet and is not a packet pin; all pending-packet pins were verified live against the attested freeze pair before assembling this receipt (make_ready69.py holds on any mismatch). This receipt's builder make_ready69.py is post-packet packaging; candidate, status and counters unchanged by packaging.
"""

receipt=(f"# CHECK receipt — Step 69 READY (freeze pair attested by primary)\n"
f"READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin before assembling this receipt (mismatch would hold packaging). Counters N=69/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.\n\n"
f"## Primary attestation (literal, supplied by driver)\n\n{attestation}\n\n"
f"## Contract: pdca/references/check.md (complete, verbatim)\n\n{check_ref.rstrip()}\n\n"
f"{overlay_segment}\n"
f"## PLAN Step 69 boundary (complete, verbatim)\n\n{plan.rstrip()}\n\n"
f"{brief}\n{ready_scope}\n<!-- end CHECK handoff -->\n")
out=s69/'check-receipt-step69-ready.md'
out.write_text(receipt,encoding='utf-8')
# readback verification
back=out.read_text(encoding='utf-8')
assert back.rstrip().splitlines()[-1]=='<!-- end CHECK handoff -->', "end marker not last line"
assert check_ref.strip() in back, "check.md verbatim missing"
assert overlay_segment.strip() in back, "overlay sections verbatim missing"
assert plan.strip() in back, "PLAN verbatim missing"
assert PAIR in back and 'd053bba690d26aa1344bb23409693b830a29b5d702c1519b3635663b11854e3d' in back
assert 'b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987' in back
print(f"READY WROTE {out} sha256={sha(out)} size={out.stat().st_size} last_line_ok=True check_verbatim=True overlay_verbatim=True plan_verbatim=True")
print(f"status_sha256_after={sha(status)} (must remain {PAIR})")
assert sha(status)==PAIR, "status changed during packaging!"
print("status unchanged OK")
