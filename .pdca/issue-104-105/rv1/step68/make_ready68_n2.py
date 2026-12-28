import pathlib, hashlib, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
rv1=root/'.pdca/issue-104-105/rv1'; s68=rv1/'step68'
status=root/'.pdca/status/issue-104-105.md'
external=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md')
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
PINS={
 str(status):'99a2fe8800e4824e7a1907e3b4090d3293a05c2cf5c27e6e5ca763c7f6d46d3e',
 str(external):'99a2fe8800e4824e7a1907e3b4090d3293a05c2cf5c27e6e5ca763c7f6d46d3e',
 str(rv1/'plan-step68-boundary.md'):'0dbf84a1c91d9ce16a702a10f206520765dbcf66c239c95ae882dcd2346d53e6',
 str(s68/'final-report-105.md'):'f95b7693fddaa086ee178342596776ad581d4260fd511cf017670b1f681a606b',
 str(s68/'observation-step68-n2.md'):'c064acf84fd4f5f8758fbf6caf0fcd5247117f92fddebc03b3adb9c852c6c5c5',
 str(s68/'do-report-step68-n2.md'):'e5e51dfeff7e645ed99abc1a00fc26175a3d1b3e2ec34b23587b5a785ea402fb',
 str(s68/'check-packet-step68-n2-pending-attestation.md'):'64d73be0acdeee6dac80b8140b68d7a88a593202fea08dc001b6622a9f1964e0',
 str(s68/'logs/verify-step68-n2.log'):'43855c06f75edfc1b5c430439f8b5813f212a69c9895b078c219e974897161f1',
 str(s68/'logs/wg104-preserved-step68.log'):'8e345e78b87c8eb84e4add0598a8b7aea146616bcbaf733623dedb393f90ddc0',
 str(s68/'check-report-step68-r1.md'):'d80b1fa8e4975192f60493fe90eb72afa736a4198bbdc3e3ffb8d591f734647d',
 str(s68/'n1-snapshots/manifest.log'):'8fe9cad669e2b6028fab610474abbb7d1703cd607cd6e00d550b90949d07a361',
 str(s68/'logs/external-checkpoint-copy-freeze-step68-n2.log'):None,
 str(rv1/'step23/final-report-104.md'):'d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8',
}
bad=[]
for path,exp in PINS.items():
    p=pathlib.Path(path)
    if not p.exists(): bad.append(f"MISSING {path}"); continue
    h=sha(p); print(f"{path} sha256={h} size={p.stat().st_size}")
    if exp and h!=exp: bad.append(f"MISMATCH {path}")
if bad:
    print("HOLD:"); [print(" ",b) for b in bad]; sys.exit(1)
print("ALL PINS MATCH live attestation (64-hex) / frozen n=2 candidate")
check_ref=pathlib.Path('/home/alex/.agents/skills/pdca/references/check.md').read_text(encoding='utf-8')
plan=(rv1/'plan-step68-boundary.md').read_text(encoding='utf-8')
def h(p): return sha(rv1/p)
freeze_log_sha=sha(s68/'logs/external-checkpoint-copy-freeze-step68-n2.log')
attestation="""PRIMARY ATTESTATION — step-68 corrective-attempt checkpoint pair (N=68/r=1/n=2/3), independent verification by primary (live reads, this session). NOTE on hash binding: the orchestrator summary quoted a 60-hex-char abbreviation ("99a2fe88…a05c27e6e5ca763c7f6d46d3e" with a "cf5c" segment dropped); the LIVE primary-computed hash below (64 hex, both copies identical, cmp 0, sizes matching the quoted 3,375,524) is authoritative — bind to it:

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH (live): 99a2fe8800e4824e7a1907e3b4090d3293a05c2cf5c27e6e5ca763c7f6d46d3e
- cmp exit 0; sizes 3375524/3375524; mtimes 2026-12-28 11:02:28 +0500 / 11:02:33 +0500.
- Git: ahead 2 (steps 66–67 local commits, not pushed); only status file modified-uncommitted; no step-68 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 99a2fe88…6d46d3e (live full hash above), superseding f8856e88… pair.

Proceed with recheck of step 68 (attempt n=2/3; whole-goal stop condition preserved): correction — §4 now names the 425 windows precisely as windows with strictly counted marks, and the #104 preservation reconciliation from step-23 closure found no discrepancies within the checked coverage; executor checks 51/51 as reported. No commit before acceptance; no push/PR without fresh approval."""
brief=f"""## Cycle brief

- mode: candidate (recheck after corrective DO n=2)
- task: issue-104-105 · form: incremental · overlay: none (no overlay sections — none selected for Step 68)
- counters: N=68 · r=1 · n=2/3 (live attested status sha256 99a2fe8800e4824e7a1907e3b4090d3293a05c2cf5c27e6e5ca763c7f6d46d3e)
- worktree root: /home/alex/sources/kolt-lang-worktrees/issue-104-105 · branch: experiment/104-105-native-async · HEAD: 42e6dfb823d7b10c56e3f0501f19f20b8ed96eaf (ahead 2, steps 66–67 local only)
- status path: .pdca/status/issue-104-105.md · evidence_root: .pdca/issue-104-105/rv1/step68/
- original task (verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- criteria sources (exact refs): plan-step68-boundary.md below verbatim (105-FINAL-RESULT-1..2, sha256 0dbf84a1c91d9ce16a702a10f206520765dbcf66c239c95ae882dcd2346d53e6); plan-r1.md sha256 {h('plan-r1.md')}; check-receipt-step1-ready.md sha256 {h('check-receipt-step1-ready.md')}; scout-issue-104.md sha256 {h('scout-issue-104.md')}; scout-issue-105.md sha256 {h('scout-issue-105.md')}
- compatibility: backward-compatible documentary step; no code/build/test/#104 changes in Step 68; task-start baseline a35bd10c… make verify-frontend exit 0 32 passed (not full gate)
- Git policy: local autocommit only after recheck acceptance; no push/PR/fetch/tracking/publication without fresh approval
- prior CHECK r1 (pinned verbatim): step68/check-report-step68-r1.md sha256 d80b1fa8e4975192f60493fe90eb72afa736a4198bbdc3e3ffb8d591f734647d (ses_d44c7aed9ffe7kyut357TCOXyT) — Step 68 `not accepted` at n=1/3: 105-FINAL-RESULT-1 unmet solely for confirmed defect step68-native-progress-window-classification (§4 called 425/444 windows 'with progress' and 30208 median over 'windows with progress'; accepted step42 recomputation = windows with strictly counted marks, one-mark window strict LB 0); 105-FINAL-RESULT-2 met; non-blocking §8 absent logs/verify68-summary.log. Whole-goal in same report: `not accepted` (STOP/done not reached) — #104 gate met; #104 preservation unverified (→ evidence-only wg104 round 1 below); all 105-* met except 105-D2 unverified (G1 concurrent stale-token) routed to PLAN boundary; G2–G7 no independent blockers.
- fix history (key step68-native-progress-window-classification): first confirmed at N=68/r=1/n=1/3; fixes applied before n=2: 0; n=1 candidate preserved byte-identical in n1-snapshots/ (manifest sha256 8fe9cad669e2b6028fab610474abbb7d1703cd607cd6e00d550b90949d07a361; n=1 report a7624e25… is labelled history only, NOT the candidate); corrective DO at n=2 (fix 1, no recurrence, no escalation hold) changed only final-report §4/§8 + status bindings (observation-step68-n2.md sha256 c064acf84fd4f5f8758fbf6caf0fcd5247117f92fddebc03b3adb9c852c6c5c5). No prototype/code change, no product rerun.
- corrected bindings to recheck: §4 now states 425/444 windows with strictly counted marks (one-mark window strict LB 0; positive iteration progress not proven for every marked window), medians preserved labelled 27392 over all 444 windows and 30208 over the 425 marked-window subset, per step42/logs/analysis42-corrected-summary.log:2 + step42/check-report-step42-accepted.md; §8 now cites actual logs/verify-step68.log.
- wg104 preservation evidence (round 1, evidence-only): logs/wg104-preserved-step68.log sha256 8e345e78b87c8eb84e4add0598a8b7aea146616bcbaf733623dedb393f90ddc0 — exact scope: all 1001 paths at Step 23 closure commit 65a4c180e8251d6e7321ae925b1e27329a9c28de under .pdca/issue-104-105/rv1/; limit: no exhaustive manifest exists in step23/final-report-104.md (19 distinct 64-hex pins only), so commit tree is the manifest basis and living status (outside rv1/) is excluded; method: git ls-tree (exit 0) + per-path rev-parse blob step23-vs-HEAD comparison, cross git diff --name-status (exit 0); result compared=1001 divergences=0 missing=0, diff kinds A=8611 only (post-step23 additions); key hashes bound in log (final-report-104 d3b0bb45…, step23 accepted 8e9958e3…); #104 NOT rerun. Machine manifest: wg104-preserved-manifest-step68.json.
- candidate (frozen corrective): final-report-105.md sha256 f95b7693fddaa086ee178342596776ad581d4260fd511cf017670b1f681a606b; observation-step68-n2.md sha256 c064acf84fd4f5f8758fbf6caf0fcd5247117f92fddebc03b3adb9c852c6c5c5; do-report-step68-n2.md sha256 e5e51dfeff7e645ed99abc1a00fc26175a3d1b3e2ec34b23587b5a785ea402fb; pending packet step68-n2 sha256 64d73be0acdeee6dac80b8140b68d7a88a593202fea08dc001b6622a9f1964e0 (superseded by this ready receipt)
- evidence: logs/verify-step68-n2.log sha256 43855c06f75edfc1b5c430439f8b5813f212a69c9895b078c219e974897161f1 (51 PASS exit 0 incl. corrective anchors, n1-snapshot pin, wg104 pin, compat cumulative a35 9613 paths confined .pdca/); logs/first-failed/verify68-n2-firstpass.log (verifier-generation NameError exit 1, candidate unchanged between passes); n=1 verify log logs/verify-step68.log sha256 e9a6a354… preserved/restored from snapshot
- verdict scope: recheck local 105-FINAL-RESULT-1..2 on the corrected candidate (defect key above), and whole-goal coverage preserved as stop condition: #104 gate + now-evidenced preservation (scope/limit above for your judgement), 105-D2 unverified G1 remains routed to PLAN per CHECK r1 unless you judge otherwise on preserved evidence — do not close it by another ordering's success. G2–G7 judgements of CHECK r1 stand as prior findings to confirm/refute. Local acceptance alone is not campaign done.
"""
ready_scope=f"""## Ready scope and known limits (judge transparently)
- Ready scope is the frozen corrective Step 68 candidate at N=68/r=1/n=2/3 bound to live attested pair 99a2fe88…6d46d3e (64-hex above; the 60-char abbreviation in an orchestrator summary dropped a 'cf5c' segment — live hash authoritative, verified at packaging on both copies, cmp exit 0, 3375524/3375524).
- The only substantive correction vs n=1 is the §4 window-classification wording and §8 log path (exact replacements in observation-step68-n2.md §2–3); n=1 report wording survives only as labelled history in n1-snapshots/. Medians 27392 (all 444) and 30208 (425 strictly-counted-mark subset) are preserved with corrected subset labels; the one-mark LB-0 caveat is now in the report text itself.
- wg104 round 1 covers exactly the Step-23-commit-tree scope (1001 paths under rv1/, 0 divergences, additions-only diff); it does not rerun #104 and does not extend to an external exhaustive manifest (none exists in Step 23 evidence) or to the living status file. Judge preservation only within that stated scope.
- All other report boundaries are unchanged from CHECK r1's assessed candidate: await-cost is not speed; transition/native-progress/callback-delay/batch-crossover keep separate boundaries and inconclusive cases; migration credited only in after; early before/inline deliveries without migration/loop-progress credit; observed race/GC orderings only; sequential retired-token only (G1 concurrent ABA still unobserved → 105-D2 unverified); lend runtime only (no static ownership); containment only for exercised paths/accessors (G4). No production-readiness claim.
- Executor verification reported: verify68_n2 51 PASS exit 0 (first n=2 verifier run exit 1 NameError in generated adapter, preserved in logs/first-failed/, candidate unchanged between passes); compat cumulative vs a35bd10c… confined to .pdca/.
- Freeze-log disclosure (verified at packaging): logs/external-checkpoint-copy-freeze-step68-n2.log sha256 {freeze_log_sha} was necessarily written after the n=2 pending packet and is not a packet pin; all pending-packet pins verified live against the attested pair before assembling this receipt (make_ready68_n2.py holds on mismatch). This builder is post-packet packaging; candidate, status, counters unchanged by packaging.
"""
receipt=(f"# CHECK receipt — Step 68 corrective n=2 READY (freeze pair attested by primary)\n"
f"READY for independent recheck: live freeze pair attested by primary (literal attestation below); packaging verified pair/plan/originals/frozen-packet hashes and every candidate pin (mismatch would hold packaging). Counters N=68/r=1/n=2/3. Packaging only: candidate, status, counters unchanged; no reruns/tests/edits; no overlay sections.\n\n"
f"## Primary attestation (literal, supplied by driver)\n\n{attestation}\n\n"
f"===== pdca references/check.md =====\n{check_ref.rstrip()}\n\n"
f"## PLAN Step 68 boundary (complete, verbatim)\n\n{plan.rstrip()}\n\n{brief}\n{ready_scope}\n<!-- end CHECK handoff -->\n")
out=s68/'check-receipt-step68-n2-ready.md'
out.write_text(receipt,encoding='utf-8')
back=out.read_text(encoding='utf-8')
assert back.rstrip().splitlines()[-1]=='<!-- end CHECK handoff -->'
assert check_ref.strip() in back and plan.strip() in back
assert '99a2fe8800e4824e7a1907e3b4090d3293a05c2cf5c27e6e5ca763c7f6d46d3e' in back
assert 'step68-native-progress-window-classification' in back
assert 'Overlay contract' not in back
print(f"READY WROTE {out} sha256={sha(out)} size={out.stat().st_size} last_ok=True check_verbatim=True plan_verbatim=True no_overlay=True")
print(f"status_after={sha(status)} (must remain 99a2fe88…)")
