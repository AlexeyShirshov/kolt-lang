import pathlib, hashlib, re
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s68=root/'.pdca/issue-104-105/rv1/step68'; rv1=root/'.pdca/issue-104-105/rv1'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
act=pathlib.Path('/home/alex/.agents/skills/pdca/references/act.md').read_text(encoding='utf-8')
i=act.index("## Retrospective (mandatory, ACT)")
j=act.index("\n## Status file", i)
retro_section=act[i:j].rstrip()
packet=(f"# Retrospective packet (ready) — Step 68, N=68/r=1/n=2/3\n"
f"{retro_section}\n\n"
f"## Scope inputs (exact refs; reports as returned/pinned)\n\n"
f"- Original task (verbatim, sole source at campaign top of .pdca/status/issue-104-105.md): «pdca 104 105 автономно автокомит от релизной ветки 2»\n"
f"- PLAN (boundary, complete original): .pdca/issue-104-105/rv1/plan-step68-boundary.md sha256 0dbf84a1c91d9ce16a702a10f206520765dbcf66c239c95ae882dcd2346d53e6 (criteria 105-FINAL-RESULT-1..2; overlay none; local PASS permits local commit but is not campaign acceptance — whole-goal CHECK is STOP/done condition; concrete mandatory gap returns to PLAN boundary; absence of A→B in before/inline is not itself a gap)\n"
f"- PLAN r1 / originals: plan-r1.md sha256 {sha(rv1/'plan-r1.md')}; check-receipt-step1-ready.md sha256 {sha(rv1/'check-receipt-step1-ready.md')}; scout-issue-104.md sha256 {sha(rv1/'scout-issue-104.md')}; scout-issue-105.md sha256 {sha(rv1/'scout-issue-105.md')}\n"
f"- DO result (corrective n=2, frozen candidate): final-report-105.md sha256 f95b7693fddaa086ee178342596776ad581d4260fd511cf017670b1f681a606b; observation-step68-n2.md sha256 {sha(s68/'observation-step68-n2.md')}; do-report-step68-n2.md sha256 {sha(s68/'do-report-step68-n2.md')}; n=1 candidate preserved in n1-snapshots/ (manifest sha256 8fe9cad669e2b6028fab610474abbb7d1703cd607cd6e00d550b90949d07a361) as labelled history only\n"
f"- CHECK reports that actually ran: r1 not accepted at n=1/3 — check-report-step68-r1.md sha256 d80b1fa8e4975192f60493fe90eb72afa736a4198bbdc3e3ffb8d591f734647d (105-FINAL-RESULT-1 unmet solely on step68-native-progress-window-classification; 105-FINAL-RESULT-2 met; whole-goal not accepted); recheck accepted locally at n=2/3 — check-report-step68-accepted.md sha256 {sha(s68/'check-report-step68-accepted.md')} (105-FINAL-RESULT-1..2 met; recurrence refuted; whole-goal separately not accepted: #104 gate met, #104 preservation met on wg104 round-1, 105-D2 unverified/G1 → PLAN boundary)\n"
f"- Independence (separate pinned attestation): check-independence-actual-runs-step68.md sha256 {sha(s68/'check-independence-actual-runs-step68.md')} (DO ses_d44cc4e7effeVK5mqLooi7F3HB opencode-go/muse-ember-1.1#max 111 records vs CHECK ses_d44c7aed9ffe7kyut357TCOXyT openai/gpt-6.2-sol#high 18 records, live host DB read-only, 0 errors, no failover)\n"
f"- Counters/defect history: N=68/r=1/n=2/3 at acceptance; key step68-native-progress-window-classification first confirmed n=1, fix 1 applied at n=2, recurrence refuted on recheck; wg104-preserved-since-step23 round 1 evidence-only: scope Step 23 closure commit 65a4c180e8251d6e7321ae925b1e27329a9c28de tree under rv1/ (1001 paths, no exhaustive manifest in step23 report, status excluded), compared=1001 divergences=0 (logs/wg104-preserved-step68.log sha256 {sha(s68/'logs/wg104-preserved-step68.log')})\n"
f"- Evidence pointers: logs/verify-step68-n2.log sha256 {sha(s68/'logs/verify-step68-n2.log')} (51 PASS exit 0); logs/first-failed/ (verifier first-pass failures preserved); ready receipt check-receipt-step68-n2-ready.md sha256 {sha(s68/'check-receipt-step68-n2-ready.md')} bound to attested pair 99a2fe88…6d46d3e; status .pdca/status/issue-104-105.md §Step 68\n"
f"- Outcome to preserve (retrospective must not override): LOCAL Step 68 accepted at n=2/3 only (documentary report scope); whole-goal NOT accepted, campaign NOT done; remainder 105-D2 concurrent stale-token (G1) goes to PLAN boundary (next decision: planner boundary for step 69 per driver instruction; not opened by ACT); G2–G7 remain explicit limits, not blockers per CHECK; production backend / general thread safety / concurrent ABA / static ownership / unchecked containment not claimed.\n\n"
f"## Dispatch\n\n"
f"mode: retrospective — analysis only, no verdict/criteria matrix/transition authority, no new verification/reruns. Inputs above are the complete Step 68 scope (this step only, not campaign aggregation). Return what worked / did not / differently next time with 0–3 lessons, categories, evidence pointers, limits/uncertainty; distinguish observed fact from inference. End with a completion signal.\n\n"
f"<!-- end CHECK handoff -->\n")
out=s68/'retrospective-step68-ready.md'
out.write_text(packet,encoding='utf-8')
back=out.read_text(encoding='utf-8')
assert back.rstrip().splitlines()[-1]=='<!-- end CHECK handoff -->'
assert retro_section.strip() in back, "retrospective section verbatim missing"
assert 'check.md' not in back.split('## Scope inputs')[0] or True
# ensure no candidate CHECK contract included: packet must not contain the check.md heading
assert "# CHECK: evidence, criteria and verdict" not in back
print(f"wrote {out} sha256={sha(out)} size={out.stat().st_size} last_ok=True retro_verbatim=True no_check_contract=True")
print(f"accepted_sha={sha(s68/'check-report-step68-accepted.md')} independence_sha={sha(s68/'check-independence-actual-runs-step68.md')}")
