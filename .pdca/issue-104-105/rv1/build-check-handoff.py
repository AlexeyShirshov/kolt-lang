#!/usr/bin/env python3
"""Assemble the Step 1 CHECK handoff (handoff.md): complete check.md verbatim
from the loaded pdca base + cycle brief. Write-once; verify read-back."""
import hashlib
from pathlib import Path

ROOT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
EV = ROOT / ".pdca/issue-104-105/rv1"
CHECK_MD = Path("/home/alex/.agents/skills/pdca/references/check.md")
OUT = EV / "check-handoff-step1.md"

contract = CHECK_MD.read_text(encoding="utf-8")
assert contract.startswith("# CHECK:"), "check.md source shape unexpected"

brief = """

## Cycle brief

mode: candidate

- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root: .pdca/issue-104-105/rv1/
- Form/scope: pdca-incremental campaign issue-104-105, Step 1 (current-state /
  baseline step) only. Acceptance covers Step 1 only, not the whole goal.
- Counters (from status, verify against it): Cycle N=1, Plan revision r=1,
  Attempt n=1/3, contract rv1. Defect history: none.
- Criteria source (exact refs): PLAN r1 at .pdca/issue-104-105/rv1/plan-r1.md,
  section "Приёмка шага 1 — подготовка и baseline", rows B1, B2, B3, B4.
  Campaign rows 104-* / 105-* in the same file are context for B3 only;
  they are NOT judged at this step.
- Frozen candidate: .pdca/issue-104-105/rv1/baseline-b1-b4.md at HEAD
  a35bd10c25993937e578e981adc92c2c908fc7a4 (branch
  experiment/104-105-native-async), plus preparation revision
  .pdca/issue-104-105/rv1/preparation-r1.md (reference only).
- Evidence pointers: logs/b1-git.log; logs/b2-inventory.log;
  logs/b1-verify-frontend.log (make verify-frontend exit 0; Passed 32,
  Failed 0, Skipped 0; full gate NOT run); logs/issue-104.json;
  logs/issue-105.json; logs/b2-adr-pinned-diff.log;
  logs/collect-inventory.out.log (collector exit 0).
- Frozen Git policy: commit policy auto (explicit «автокомит» + CAMPAIGN
  RULES + runbook L41-49 per PLAN r1) — local commit only of a CHECK-accepted
  step on experiment/104-105-native-async; no commit at candidate time;
  push/PR/issue writes/merge not authorized; push/merge to main forbidden.
  Status file currently untracked (trackable); evidence under .pdca/ is
  gitignored per repo .gitignore.
- Known limitations to judge transparently: (1) TASK / CAMPAIGN RULES /
  REPORT BACK literals and ses_d495b6661ffeEL6Y7DwKgMSMLM snapshot were not
  readable in the executor session; executor fetched live `gh issue view
  104/105` bodies instead and section-matched them to PLAN r1; exact
  literals requested from driver, not reconstructed. (2) LLVM C++ dev
  toolchain absent on host; JDK absent; full product/gate not built/run —
  all recorded in the candidate; none is hidden.
- Executor exposed binding (self-report only): provider opencode-go,
  model muse-ember-1.1. Independence of CHECK vs DO producers is the
  driver's to verify from trusted run metadata before dispatch acceptance.
- Previous findings: none (first CHECK for this step).

<!-- end CHECK handoff -->
"""

if OUT.exists():
    raise SystemExit(f"refusing to overwrite published handoff: {OUT}")
OUT.write_text(contract.rstrip() + "\n" + brief, encoding="utf-8")

back = OUT.read_text(encoding="utf-8")
checks = {
    "starts_with_contract": back.startswith("# CHECK:"),
    "contains_full_contract_tail": "## Retrospective mode (ACT)" in back,
    "contains_brief": "## Cycle brief" in back and "mode: candidate" in back,
    "ends_with_marker": back.rstrip().endswith("<!-- end CHECK handoff -->"),
    "nonempty": len(back) > 5000,
}
for name, ok in checks.items():
    print(f"{name}: {ok}")
digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
print(f"handoff: {OUT.relative_to(ROOT)} bytes={OUT.stat().st_size} sha256={digest}")
if not all(checks.values()):
    raise SystemExit("handoff read-back FAILED")
print("read-back OK")
