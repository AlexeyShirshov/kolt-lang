#!/usr/bin/env python3
"""Build Step 69 retrospective-ready packet: complete act.md
§Retrospective verbatim (extracted live from the loaded pdca base) plus
exact Step 69 scope inputs only. No check.md, no overlay sections.
Asserts verbatim inclusion, absence of the CHECK contract, and the
end marker as the last line."""
import hashlib, pathlib, sys

WT = pathlib.Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
RV1 = WT / ".pdca/issue-104-105/rv1"
S69 = RV1 / "step69"
ACT = pathlib.Path("/home/alex/.agents/skills/pdca/references/act.md").read_text(encoding="utf-8")

def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

start = ACT.index("## Retrospective (mandatory, ACT)")
end = ACT.index("## Status file", start)
retro_section = ACT[start:end].rstrip() + "\n"
assert "Parent-only scope" in retro_section and "Single-writer completion" in retro_section

chk_sha = sha(S69 / "check-report-step69-accepted.md")
ind_sha = sha(S69 / "check-independence-actual-runs-step69.md")

text = f"""# Retrospective packet (ready) — Step 69, N=69/r=1/n=1/3
{retro_section}
## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source at campaign top of .pdca/status/issue-104-105.md): «pdca 104 105 автономно автокомит от релизной ветки 2»
- PLAN (boundary, complete original): .pdca/issue-104-105/rv1/plan-step69-boundary.md sha256 e0d58e52e94adabbb84002b16a753c152b0d9d33478ce2c3daddac724d0bbee8 (criteria 105-G1-1..3; overlay pdca-dotnet; local PASS permits local commit but is not campaign acceptance — whole-goal PASS in the same CHECK is the STOP/done condition, a separate final CHECK gets no new step number; conclusion limited to G1, not general registry thread-safety or arbitrary GC orderings)
- PLAN r1 / originals: plan-r1.md sha256 {sha(RV1/'plan-r1.md')}; check-receipt-step1-ready.md sha256 {sha(RV1/'check-receipt-step1-ready.md')}; scout-issue-104.md sha256 {sha(RV1/'scout-issue-104.md')}; scout-issue-105.md sha256 {sha(RV1/'scout-issue-105.md')}
- DO result (frozen candidate at n=1/3): observation-step69.md sha256 d053bba690d26aa1344bb23409693b830a29b5d702c1519b3635663b11854e3d; do-report-step69.md sha256 fc5329019f822fe2ba5a3ea4db2948424293de5fdb8463b0969165615506423b; check-packet-step69-pending-attestation.md sha256 b9f9f47cb262f2d8c7da2dcf8a0af0b427119c51726730ac166b6a74e59e0589 (superseded for dispatch by check-receipt-step69-ready.md sha256 7f4e1ea5e3bca5ef739e7d732a6f9d392a12bcbf74777532271258e96bf3c8c0); library build/librepeat69.so sha256 b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987 (byte-identical to accepted Step 39 fix2 library)
- CHECK report that actually ran (pinned verbatim): check-report-step69-accepted.md sha256 {chk_sha} (ses_d44b45518ffenTfqcBVn6sd3gy) — Step 69 `accepted` at N=69/r=1/n=1/3 (105-G1-1..3 met; 86/86 verify re-parse, not a rerun; no blocking defects; backward-compatible confirmed vs HEAD and a35bd10c) AND whole original goal #104/#105 separately `accepted` (B1–B4 and #104 gate preserved as met in original bounds; #104 preservation met on wg104 scope 1001/1001 paths 0 divergences; 105-D2 met with G1 closed on the executable slot-reuse line; G2–G7 do not expand original requirements); CHECK → ACT with STOP/done condition satisfied; remote CI not claimed, push/PR/publication not authorized
- Independence (separate pinned attestation): check-independence-actual-runs-step69.md sha256 {ind_sha} (Executor ses_d44ba45a5ffe4uh19xQxC0EqeU opencode-go/muse-ember-1.1#max 83 records vs CHECK ses_d44b45518ffenTfqcBVn6sd3gy openai/gpt-6.2-sol#high 14 records, live host DB read-only, 0 errors, no alternate/failover)
- Counters/defect history: N=69/r=1/n=1/3 at acceptance; no CHECK defect key at Step 69 (first CHECK accepted, no prior fix or recurrence); preserved DO dev iterations at n=1 before freeze (logs/first-failed/: runner pass 1 raw-blob vs resolved TypeRef identity, library unchanged; pass 2 runner ownershipActive expectation on POSTCOMPLETE) are process history, not defect-history keys; predecessor Step 68 closed N=68/r=1/n=2/3 with whole-goal not accepted (sole remainder 105-D2/G1) — that split verdict is the originating input of this step
- Evidence pointers: logs/verify-step69.log sha256 ec91207ed85b7195d06696c3c7ec89374ba63f17a17d65d1ad8d3a5418ca9f45 (86 PASS exit 0); logs/run-summary.log sha256 12c4c957750ac6ce8685b5a58aacec6837abd6fccdfbf3d663b60f2c3ef8b5f6 (runner PASS failures=[]); logs/run-g1reuse-seed7.log, logs/run-g1reuse-seed1000.log (station traces: TOKEN_CREATE gen1/gen9 same slot, ADMIT/REFUSE/HAMMER/POSTCOMPLETE, one outcome 50/1043, cleanup 1/0); logs/compat-step69.log + logs/task-start-compat-step69.log (PASS, cumulative 9676 paths confined to .pdca/); logs/external-checkpoint-copy-freeze-step69.log sha256 {sha(S69/'logs/external-checkpoint-copy-freeze-step69.log')} (freeze pair c5344024…c4e18fa4, cp/cmp exit 0); status .pdca/status/issue-104-105.md §Step 69
- Outcome to preserve (retrospective must not override): LOCAL Step 69 accepted at n=1/3 (105-G1-1..3 met) AND whole original goal separately accepted (105-D2 met via G1 closure on the executable slot-reuse line; #104 gate+preservation met in stated scopes; other 105-* met in checked bounds; G2–G7 explicit limits preserved); STOP/done condition satisfied per CHECK — declaration, local autocommit and checkpoint refresh happen only after retrospective closure in a later dispatch (not opened/chosen here); no push/PR/publication; general registry thread-safety, racing release/create at resolve, arbitrary GC orderings, pointer-form post-resolve boundary and production readiness remain not claimed.

## Dispatch

mode: retrospective — analysis only, no verdict/criteria matrix/transition authority, no new verification/reruns. Inputs above are the complete Step 69 scope (this step only, not campaign aggregation, except the originating split verdict preserved above). Return what worked / did not / differently next time with 0–3 lessons, categories, evidence pointers, limits/uncertainty; distinguish observed fact from inference. End with a completion signal.

<!-- end CHECK handoff -->
"""
assert retro_section.strip() in text, "act.md Retrospective verbatim missing"
assert "## Contract: pdca/references/check.md" not in text, "check.md must not be included"
assert "## Overlay contract:" not in text, "overlay must not be included"
assert text.rstrip().splitlines()[-1] == "<!-- end CHECK handoff -->", "end marker not last line"
out = S69 / "retrospective-step69-ready.md"
out.write_text(text, encoding="utf-8")
back = out.read_text(encoding="utf-8")
assert back == text
assert back.rstrip().splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"retro packet written sha256={sha(out)} size={out.stat().st_size} last_line_ok=True retro_verbatim=True no_check_contract=True")
print(f"chk_sha={chk_sha} ind_sha={ind_sha}")
