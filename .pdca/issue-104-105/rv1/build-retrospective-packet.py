#!/usr/bin/env python3
"""Build the Step 1 ACT retrospective packet (handoff.md, retrospective mode):
ONLY act.md §Retrospective inline + scope/inputs brief. No candidate
check.md contract. Write-once; read-back verified."""
import hashlib
from pathlib import Path

ROOT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
EV = ROOT / ".pdca/issue-104-105/rv1"
ACT_MD = Path("/home/alex/.agents/skills/pdca/references/act.md")
OUT = EV / "retrospective-step1-ready.md"

text = ACT_MD.read_text(encoding="utf-8")
start = text.index("## Retrospective (mandatory, ACT)")
end = text.index("## Status file", start)
section = text[start:end].rstrip() + "\n"

brief = """

## Cycle brief

mode: retrospective

- Scope: pdca-incremental campaign issue-104-105, Step 1 (preparation /
  baseline B1–B4) ACT closure after accepted CHECK. This retrospective
  covers Step 1 only; it is analysis, not a verdict, and it must not
  override the accepted outcome.
- Original task (verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Counters (from status): Cycle N=1, Plan revision r=1, Attempt n=3/3,
  contract rv1. Phase reached: CHECK → ACT (accepted).
- Phase reports that actually ran (exact refs, all present; none absent):
  - PLAN r1: .pdca/issue-104-105/rv1/plan-r1.md (verbatim original;
    preparation revision r1: preparation-r1.md).
  - DO results: baseline-b1-b4.md (n=1 frozen),
    baseline-b1-b4-corrected.md (n=2),
    baseline-b1-b4-corrected-n3.md (n=3, ACCEPTED snapshot,
    sha256 f1a702364a8327fc9516c4a189b4b4e2234b7bec52ca7d5bcb75d1656e1f85b3);
    evidence logs under logs/ (b1-git, b2-inventory, b1-verify-frontend
    exit 0 Passed 32/32, scout-compare, issue-body-compare,
    external-checkpoint-copy*.log).
  - CHECK reports (all ses_d494d072fffenxBSS4sZ6MAzNd):
    check-report-step1-r1.md (not accepted; B3/B4 unverified),
    check-report-step1-recheck-r1.md (not accepted; B3 unmet, keys
    B3-managed-await-boundary + B3-native-gap-evidence),
    check-report-step1-recheck-n2.md (not accepted; B3 unmet
    B3-llvm-free-scope, B4 unmet B4-checkpoint-current-attempt; prior
    fixes confirmed, no recurrence),
    check-report-step1-accepted.md (accepted; B1–B4 met).
  - Independence (actual-run attestation):
    check-independence-actual-runs.md (DO opencode-go/muse-ember-1.1#max
    vs CHECK openai/gpt-6.2-sol#high, no failover).
  - Observation: b3-current-paths-observation.md (scout, verbatim).
- Defect history (from status): B3-managed-await-boundary (n=1 obs.,
  fix confirmed n=2, no recurrence); B3-native-gap-evidence (same);
  B3-llvm-free-scope (n=2 obs., fix confirmed at acceptance);
  B4-checkpoint-current-attempt (n=2 obs., fix confirmed at acceptance).
- Status/evidence pointers: .pdca/status/issue-104-105.md (ACT open;
  external checkpoint copy attested for the frozen candidate pair —
  checkpoint reconciliation at the next boundary is separate and not
  part of this retrospective's evidence to re-judge).
- Accepted snapshot identity: HEAD a35bd10c25993937e578e981adc92c2c908fc7a4
  on experiment/104-105-native-async; accepted candidate file above;
  status SHA at acceptance f28b0761e21ab31bb46fb6eacddcc082f997e6f3a8d50b1ad9533e888b60beb9
  (ACT bookkeeping edits after acceptance do not change the candidate).
- Limits to respect: full gate, LLVM lowering and #104/#105 execution
  were never verified; they are not Step 1 results. No new verification,
  proving or research; use the reports/evidence above only.

<!-- end CHECK handoff -->
"""

if OUT.exists():
    raise SystemExit(f"refusing to overwrite: {OUT}")
OUT.write_text(section + brief, encoding="utf-8")

back = OUT.read_text(encoding="utf-8")
checks = {
    "starts_with_retrospective": back.startswith("## Retrospective (mandatory, ACT)"),
    "has_single_writer": "Single-writer completion" in back,
    "no_candidate_contract": "# CHECK: evidence, criteria and verdict" not in back,
    "brief_mode": "mode: retrospective" in back,
    "inputs_present": "check-report-step1-accepted.md" in back and "b3-current-paths-observation.md" in back,
    "end_marker": back.rstrip().endswith("<!-- end CHECK handoff -->"),
}
for name, ok in checks.items():
    print(f"{name}: {ok}")
digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
print(f"packet: {OUT.relative_to(ROOT)} bytes={OUT.stat().st_size} sha256={digest}")
if not all(checks.values()):
    raise SystemExit("retrospective packet read-back FAILED")
print("read-back OK; retrospective packet ready")
