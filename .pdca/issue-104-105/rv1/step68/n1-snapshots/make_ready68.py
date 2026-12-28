import pathlib, hashlib, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
rv1=root/'.pdca/issue-104-105/rv1'; s68=rv1/'step68'
status=root/'.pdca/status/issue-104-105.md'
external=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md')
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
PINS={
 str(status):'f8856e889bdf06046c86d993bd1ba96b312d2d6c361f7b7c37baa0939be7bdff',
 str(external):'f8856e889bdf06046c86d993bd1ba96b312d2d6c361f7b7c37baa0939be7bdff',
 str(rv1/'plan-step68-boundary.md'):'0dbf84a1c91d9ce16a702a10f206520765dbcf66c239c95ae882dcd2346d53e6',
 str(s68/'final-report-105.md'):'a7624e256eb435811e0ab42397ba2c2fb5f44814549e7c33ce9e87ef9e01552f',
 str(s68/'do-report-step68.md'):'2ea9983611aecf5c8338f5f589cb56d815dd4f032bcd5bb1703bc9c783ac4b98',
 str(s68/'check-packet-step68-pending-attestation.md'):'c13c2926dc8e228431910f4d630de1d975d540954f434da788fa27aab38855fa',
 str(s68/'logs/verify-step68.log'):'e9a6a3544e1608166c47aac9123f8a4ac47b103d721bb5370e1b7d5456fa88b7',
 str(s68/'logs/external-checkpoint-copy-freeze-step68.log'):None, # computed, disclosed post-packet
 str(rv1/'step23/final-report-104.md'):'d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8',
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
plan=(rv1/'plan-step68-boundary.md').read_text(encoding='utf-8')
def h(p): return sha(rv1/p)
freeze_log_sha=sha(s68/'logs/external-checkpoint-copy-freeze-step68.log')
attestation="""PRIMARY ATTESTATION — step-68 freeze checkpoint pair (N=68/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: f8856e889bdf06046c86d993bd1ba96b312d2d6c361f7b7c37baa0939be7bdff (identical on both copies, primary-computed)
- cmp exit 0; sizes 3369065/3369065; mtimes 2026-12-28 10:54:56 +0500 / 10:55:02 +0500.
- Git: ahead 2 (steps 66–67 local commits, not pushed); only status file modified-uncommitted; no step-68 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to f8856e88…3be7bdff, superseding f05d84b6… pair.

Proceed with independent CHECK of the frozen step-68 candidate as the WHOLE-GOAL stop condition: the final report ties #104/#105 requirements to accepted evidence and separately names remaining gaps G1–G7 (executor checks 42/42 as reported); judge both the report itself and whole-goal coverage, preserving every marked boundary. No commit before acceptance; no push/PR without fresh approval."""

brief=f"""## Cycle brief

- mode: candidate
- task: issue-104-105 · form: incremental · overlay: none (Step 68 documentary; no overlay sections follow — none selected)
- counters: N=68 · r=1 · n=1/3 (from frozen status sha256 f8856e88…3be7bdff, attested above) · defect history (Step 68): none; predecessor Step 67 closed accepted N=67/r=1/n=1/3 (verify 271/271)
- worktree root: /home/alex/sources/kolt-lang-worktrees/issue-104-105 · branch: experiment/104-105-native-async · HEAD: 42e6dfb823d7b10c56e3f0501f19f20b8ed96eaf (ahead 2, steps 66–67 local only per attestation)
- status path: .pdca/status/issue-104-105.md · evidence_root: .pdca/issue-104-105/rv1/step68/
- original task (verbatim, sole source at campaign top): «pdca 104 105 автономно автокомит от релизной ветки 2»
- criteria sources (exact refs): plan-step68-boundary.md below verbatim (105-FINAL-RESULT-1..2, sha256 0dbf84a1c91d9ce16a702a10f206520765dbcf66c239c95ae882dcd2346d53e6); plan-r1.md sha256 {h('plan-r1.md')} (104-ST/E/O/H/N, 105-T/P/M/E/D/S); check-receipt-step1-ready.md sha256 {h('check-receipt-step1-ready.md')} (TASK/RULES/REPORT BACK + full originals); scout-issue-104.md sha256 {h('scout-issue-104.md')}; scout-issue-105.md sha256 {h('scout-issue-105.md')}
- compatibility: backward-compatible documentary step; no code/build/test/#104 changes; task-start baseline a35bd10c25993937e578e981adc92c2c908fc7a4 make verify-frontend exit 0 32 passed (not full gate)
- Git policy: local autocommit only after independent acceptance; no push/PR/fetch/tracking/publication without fresh approval (steps 66–67 unpushed)
- candidate (frozen): final-report-105.md sha256 a7624e256eb435811e0ab42397ba2c2fb5f44814549e7c33ce9e87ef9e01552f — single final #105 report; do-report-step68.md sha256 2ea9983611aecf5c8338f5f589cb56d815dd4f032bcd5bb1703bc9c783ac4b98; pending packet sha256 c13c2926dc8e228431910f4d630de1d975d540954f434da788fa27aab38855fa (superseded by this ready receipt for dispatch; content frozen)
- evidence: logs/verify-step68.log sha256 e9a6a3544e1608166c47aac9123f8a4ac47b103d721bb5370e1b7d5456fa88b7 (42 PASS exit 0: pins, originals, per-step accepted presence 2–67, numeric anchors, compat cumulative 9613 paths confined to .pdca/); logs/first-failed/verify-step68-firstpass.log (first pass exit 1 verifier-only typo + INCONCLUSIVE term, candidate numbers unchanged); logs/external-checkpoint-copy-freeze-step68.log sha256 {freeze_log_sha} (post-packet freeze disclosure: cp/cmp exit 0, binds source f8856e88…3be7bdff 3369065 bytes — not a pending-packet pin, verified live at packaging)
- verdict scope requested: (1) local Step 68 verdict on 105-FINAL-RESULT-1..2; (2) separately in the same report, if assessed, the whole-original-goal verdict as the STOP/done condition: closed #104 gate (step23 accepted §B, final-report-104 sha256 d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8 preserved) + preservation, all mandatory #105 criteria per report §6 mapping, constraints, applicability of inherited evidence across prototype lineages. If only local scope is covered, state explicitly that a separate whole-goal CHECK (not a new numbered step) is required. Judge gaps G1–G7 (report §5) transparently: absence of A→B in before/inline is not itself a gap per frozen PLAN; a real gap in an original requirement cannot be closed by citing a successful run in another ordering.
"""

ready_scope=f"""## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 68 candidate at N=68/r=1/n=1/3: one final #105 report (final-report-105.md sha256 a7624e25…01552f) tying conclusions to applicable accepted evidence without replacing that evidence by retelling and without claiming production-backend readiness. It shows what was executed from actual Kolt source on async paths (Task-only/fast/pending/migration-after/fault/cancel/early/inline/race/GC/retired) and mixed-sync paths (chain 49/6007, lend, containment, eligibility subset), with applicable constraints and remaining compiler/runtime work (§7 of the report).
- Numbers carry conditions and units: await-cost (step38: completed +0 median managed B over obtain / pending +248 B, native requested 160 B/op, 1 handle/op, time NOT measured — await-cost is not speed); transition (step44 batch0 +8.181 ns/call [6.250, 10.938], batch256 INCONCLUSIVE [−6.526, +9.094]); native-progress (step42 batch65536 stamped, strict lower-bound median 27392 iterations/pause, ~+5% stamp cost); callback-delay (step43 forced-confirmed p50 16 847 124 ns n=229 vs control p50 128 ns, includes post-restart entry wait — not pure transition price); batch-crossover (step45 not established in either mode; only batch0 resolved +, all nonzero primary intervals cover 0). Each retains its separate boundary and inconclusive cases; none is folded into another.
- Proven vs limits are marked separately in the report and must be preserved in any verdict: same-coroutine migration in after (steps 29/64/65, 7+35=42); early orderings before/inline without migration credit (steps 56/62/63/66/67, delivery after ack-claim on A); observed race/GC orderings only (steps 33–37/59/60, mutex/gate-serialized overlaps, GC in exercised placements 35/59/60); sequential retired-token checking (steps 39 generation-aware natural-reuse incl. read/query, 55 stage13, 34 stage10 on its lineage) — concurrent ABA stale-vs-live overlap NOT observed (G1); lend runtime behavior single-threaded overlapping lifetimes (steps 46/50–54) — no static ownership, no concurrent lend, no movable-storage/#34 claim (G5).
- Not claimed anywhere in the candidate: general thread safety of bridge registries (G2), concurrent ABA safety (G1), static ownership/borrow-checking, containment for unchecked paths or diagnostic accessors beyond protected Message reading (G4), arbitrary forced-GC placements (G3), production ABI/backend readiness (consistent with #104 scoped GO-prototype / NO-GO-production), a crossover point (G6: inconclusive is the reported bound), loop-progress/migration credit in before/inline (G7). For every material conclusion the report shows original requirement + applicable accepted evidence + its limit (§6 matrix); G1–G7 name concrete original requirements and missing observations for whole-goal judgement rather than inventing mandatory combination coverage.
- Executor verification reported: verify68 42 PASS exit 0 over preserved artifacts (first pass exit 1 was verifier-only: task-start hash typo + missing INCONCLUSIVE term in report, preserved under logs/first-failed/, candidate numbers unchanged between passes; term added once); compat cumulative vs task-start a35bd10c… (9613 paths) and working diff confined to .pdca/. No new product runs in Step 68. #105 whole-goal acceptance and campaign done are NOT established by the local candidate — they are exactly what the independent CHECK above must judge.
- Freeze-log disclosure (verified at packaging): logs/external-checkpoint-copy-freeze-step68.log sha256 {freeze_log_sha} was necessarily written after the pending packet and is not a packet pin; all pending-packet pins were verified live against the attested freeze pair before assembling this receipt (make_ready68.py holds on any mismatch). This receipt's builder make_ready68.py is post-packet packaging; candidate, status and counters unchanged by packaging.
"""

receipt=(f"# CHECK receipt — Step 68 READY (freeze pair attested by primary)\n"
f"READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin before assembling this receipt (mismatch would hold packaging). Counters N=68/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests, no overlay sections (none selected for Step 68).\n\n"
f"## Primary attestation (literal, supplied by driver)\n\n{attestation}\n\n"
f"===== pdca references/check.md =====\n{check_ref.rstrip()}\n\n"
f"## PLAN Step 68 boundary (complete, verbatim)\n\n{plan.rstrip()}\n\n"
f"{brief}\n{ready_scope}\n<!-- end CHECK handoff -->\n")
out=s68/'check-receipt-step68-ready.md'
out.write_text(receipt,encoding='utf-8')
# readback verification
back=out.read_text(encoding='utf-8')
assert back.rstrip().splitlines()[-1]=='<!-- end CHECK handoff -->', "end marker not last line"
assert check_ref.strip() in back, "check.md verbatim missing"
assert plan.strip() in back, "PLAN verbatim missing"
assert 'f8856e889bdf06046c86d993bd1ba96b312d2d6c361f7b7c37baa0939be7bdff' in back
assert 'a7624e256eb435811e0ab42397ba2c2fb5f44814549e7c33ce9e87ef9e01552f' in back
print(f"READY WROTE {out} sha256={sha(out)} size={out.stat().st_size} last_line_ok=True check_verbatim=True plan_verbatim=True")
print(f"status_sha256_after={sha(status)} (must remain f8856e88…)")
