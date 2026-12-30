#!/usr/bin/env python3
"""Package the Step 1 READY recheck receipt (evidence-only packaging).

Verifies the attested status SHA first; holds (exit 1, no receipt) on any
mismatch. Does NOT modify status or the frozen candidate. New write-once
receipt = verbatim TASK/RULES/REPORT BACK (extracted from the preserved
ready receipt) + B4 primary attestation verbatim + complete check.md +
cycle brief with exact refs to prior CHECK and both round-1 observations.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
EV = ROOT / ".pdca/issue-104-105/rv1"
STATUS = ROOT / ".pdca/status/issue-104-105.md"
EXT_COPY = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md")
CHECK_MD = Path("/home/alex/.agents/skills/pdca/references/check.md")
PREV_READY = EV / "check-receipt-step1-ready.md"
OUT = EV / "check-receipt-step1-recheck.md"

ATTESTED_SHA = "a9e5d446e800fc1dde19f17624d4c6bf9467ccdc951e703f953b96e95280b9f6"
CANDIDATE_SHA = "c0e07f4b69033f7f0a9c28149f35e10228e7fb82293137939b28462ff3bc35f1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --- delivery verification (hold on mismatch) -------------------------------
problems = []
for label, path, expect in [
    ("status", STATUS, ATTESTED_SHA),
    ("external copy", EXT_COPY, ATTESTED_SHA),
    ("frozen candidate", EV / "baseline-b1-b4.md", CANDIDATE_SHA),
]:
    if not path.is_file():
        problems.append(f"{label}: missing {path}")
    elif sha(path) != expect:
        problems.append(f"{label}: sha256 {sha(path)} != expected {expect}")
for rel in ["check-report-step1-r1.md", "b3-current-paths-observation.md",
            "logs/external-checkpoint-copy.log", "check-receipt-step1-ready.md",
            "plan-r1.md", "preparation-r1.md", "logs/scout-compare.log",
            "logs/issue-body-compare.log", "logs/b1-git.log",
            "logs/b2-inventory.log", "logs/b1-verify-frontend.log"]:
    if not (EV / rel).is_file():
        problems.append(f"ref missing: {rel}")
if problems:
    print("HOLD — delivery verification failed; no receipt emitted:", file=sys.stderr)
    for p in problems:
        print(f"  {p}", file=sys.stderr)
    sys.exit(1)
print(f"delivery verified: status/external sha={ATTESTED_SHA[:12]}… candidate={CANDIDATE_SHA[:12]}…")

# --- verbatim blocks extracted from preserved ready receipt ------------------
old = PREV_READY.read_text(encoding="utf-8")


def between(text: str, start_marker: str, end_marker: str) -> str:
    i = text.index(start_marker)
    i = text.index("\n", i) + 1
    j = text.index(end_marker, i)
    return text[i:j].strip("\n")


task_block = between(old, "## TASK (verbatim", "## CAMPAIGN RULES (verbatim")
rules_block = between(old, "## CAMPAIGN RULES (verbatim", "## REPORT BACK (verbatim")
report_block = between(old, "## REPORT BACK (verbatim", "## Issue bodies")
for name, blk, needle in [("TASK", task_block, "NO C++ co_await"),
                          ("RULES", rules_block, "AUTOCOMMIT: local commits"),
                          ("REPORT", report_block, "No publication claims.")]:
    assert needle in blk, f"{name} extraction failed"

ATTESTATION = """PRIMARY ATTESTATION for B4 — independent verification performed by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External copy: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256sum of BOTH files: a9e5d446e800fc1dde19f17624d4c6bf9467ccdc951e703f953b96e95280b9f6 (identical)
- `cmp` exit 0; sizes both 18110 bytes; mtimes 2026-12-27 13:56:04 +0500 (source) / 13:56:06 +0500 (copy) = 08:56:04Z/08:56:06Z, consistent with executor log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy.log`.
- Git state at verification: branch experiment/104-105-native-async tracking origin/release/0.2.0, status file untracked (not yet committed — correct pre-acceptance), no other changes reported in the head of `git status`.

Attested: the same current record IS accessible at the designated external checkpoint path, byte-identical to the in-worktree status at copy/freeze time. This attestation binds to sha256 a9e5d446…9f6; if the in-worktree record legitimately advances before recheck verdict, executor must re-copy and primary re-attests the new pair before B4 is relied on again.

Proceed with the independent recheck of step 1 (N=1/r=1/n=1/3, candidate unchanged unless CHECK routes otherwise). No commits before acceptance; no publication."""

contract = CHECK_MD.read_text(encoding="utf-8")
assert contract.startswith("# CHECK:")

header = f"""# Receipt (READY, recheck) — Step 1, evidence round 1 complete; packaging only

Status SHA verified at packaging time against the B4 attestation below
({ATTESTED_SHA}); candidate and status were NOT modified for this packet
(no status update before verdict; no new tests, attempt, commit or
publication). Prior packets are preserved unchanged.

## Immutable source preamble

User request: «pdca 104 105 автономно автокомит от релизной ветки 2».

## TASK (verbatim, governing, not a revision)

{task_block}

## CAMPAIGN RULES (verbatim, governing, not a revision)

{rules_block}

## REPORT BACK (verbatim, governing, not a revision)

{report_block}

## Round-1 proving observation b4-resume-checkpoint — PRIMARY ATTESTATION (verbatim)

{ATTESTATION}

## Round-1 proving observation b3-current-paths (exact reference)

Independent scout observation (ses_d494bbee1ffenWimhjORjqxzWs), pinned
verbatim and unchanged at .pdca/issue-104-105/rv1/b3-current-paths-observation.md
(sha256 e2397543a450fbe83189657c1c87c06edd6eba0f6601fd06fdddf02e0db86ab8).
It is presented without executor interpretation or reconciliation; the
apparent tension with the frozen candidate's B3 wording is for CHECK
alone to judge at recheck. Copy record for the B4 external checkpoint:
.pdca/issue-104-105/rv1/logs/external-checkpoint-copy.log
(sha256 9fd8ea48c8f745f8f9ea4f9bb3f84b3a0bceba373585222fcb0123725ace5498).

## Prior CHECK (exact reference, preserved unchanged)

Completed CHECK ses_d494d072fffenxBSS4sZ6MAzNd, verdict `not accepted`
(step 1 only; B1 met, B2 met, B3 unverified via `b3-current-paths`,
B4 unverified via `b4-resume-checkpoint`; route CHECK → DO evidence-only),
pinned verbatim at .pdca/issue-104-105/rv1/check-report-step1-r1.md
(sha256 07a6231268278c019d1f9a447df8a17ef1d8ff303136e6e2a9e4860ca94fdaf0).

"""

brief = f"""

## Cycle brief

mode: candidate

- Receipt kind: READY recheck packet, evidence round 1 for both proving
  actions (`b3-current-paths` round 1; `b4-resume-checkpoint` round 1).
  Packaging only: no candidate change, no status update before verdict,
  no new tests, no attempt spend, no commit, no publication.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
  (sha256 {ATTESTED_SHA} at packaging; byte-identical external copy at
  /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md,
  attestation binding above)
- Evidence root: .pdca/issue-104-105/rv1/
- Form/scope: pdca-incremental campaign issue-104-105, Step 1 only; this
  recheck judges the same frozen candidate plus the two round-1
  observations above.
- Counters (from status; verify against it): Cycle N=1, Plan revision r=1,
  Attempt n=1/3, contract rv1. Defect history: none.
- Criteria sources (exact refs): verbatim TASK / CAMPAIGN RULES /
  REPORT BACK above; PLAN r1 .pdca/issue-104-105/rv1/plan-r1.md
  (§Приёмка шага 1, B1–B4); pinned scout issue bodies
  .pdca/issue-104-105/rv1/scout-issue-104.md / scout-issue-105.md with
  logs/scout-compare.log and logs/issue-body-compare.log.
- Frozen candidate (unchanged): .pdca/issue-104-105/rv1/baseline-b1-b4.md
  sha256 {CANDIDATE_SHA} at HEAD a35bd10c25993937e578e981adc92c2c908fc7a4
  (branch experiment/104-105-native-async). Preparation r1 unchanged.
- Evidence pointers: logs/b1-git.log; logs/b2-inventory.log;
  logs/b1-verify-frontend.log (exit 0; Passed 32/32; full gate NOT run);
  logs/collect-inventory.out.log; logs/issue-body-compare.log;
  logs/scout-compare.log; logs/external-checkpoint-copy.log.
- Round-1 observations: b3-current-paths =
  .pdca/issue-104-105/rv1/b3-current-paths-observation.md (verbatim,
  uninterpreted); b4-resume-checkpoint = PRIMARY ATTESTATION above.
- Prior CHECK: .pdca/issue-104-105/rv1/check-report-step1-r1.md (verbatim;
  preserved). Earlier packets preserved unchanged:
  check-handoff-step1.md, check-receipt-step1.md,
  check-receipt-step1-ready.md.
- Frozen Git policy (per CAMPAIGN RULES above): AUTOCOMMIT local commits on
  experiment/104-105-native-async after CHECK-accepted steps only; NO push,
  NO PR, NO issue writes/comments, NO merges; never push to main. No commit
  before acceptance; status file untracked pre-acceptance.
- Binding note: B4 attestation binds to status sha256 {ATTESTED_SHA}; if
  the in-worktree record legitimately advances before the recheck verdict,
  re-copy + primary re-attestation are required before B4 is relied on.
- Executor exposed binding (self-report only): provider opencode-go,
  model muse-ember-1.1. CHECK independence is the driver's to verify from
  trusted run metadata (fresh checker for recheck per base rules).

<!-- end CHECK handoff -->
"""

if OUT.exists():
    raise SystemExit(f"refusing to overwrite: {OUT}")
OUT.write_text(header + contract.rstrip() + "\n" + brief, encoding="utf-8")

back = OUT.read_text(encoding="utf-8")
checks = {
    "preamble": "«pdca 104 105 автономно автокомит от релизной ветки 2»" in back,
    "task": "NO C++ co_await" in back,
    "rules": "AUTOCOMMIT: local commits" in back,
    "report": "No publication claims." in back,
    "attestation": "PRIMARY ATTESTATION for B4" in back and ATTESTED_SHA in back,
    "b3_ref": "b3-current-paths-observation.md" in back and "e2397543" in back,
    "prior_check_ref": "check-report-step1-r1.md" in back and "07a62312" in back,
    "candidate_sha": CANDIDATE_SHA in back,
    "full_contract": "# CHECK:" in back and "## Retrospective mode (ACT)" in back,
    "brief": "mode: candidate" in back and "b4-resume-checkpoint" in back,
    "end_marker": back.rstrip().endswith("<!-- end CHECK handoff -->"),
    "status_unchanged": sha(STATUS) == ATTESTED_SHA,
}
for name, ok in checks.items():
    print(f"{name}: {ok}")
print(f"receipt: {OUT.relative_to(ROOT)} bytes={OUT.stat().st_size} sha256={sha(OUT)}")
if not all(checks.values()):
    raise SystemExit("receipt read-back FAILED")
print("read-back OK; READY recheck receipt emitted; status untouched")
