#!/usr/bin/env python3
"""Package READY recheck receipt for the corrected candidate (n=2).

Holds (exit 1, no receipt) if status/external/candidate SHA differ from the
attested/frozen values. Never modifies status or candidate. New write-once
receipt: verbatim TASK/RULES/REPORT BACK (extracted from preserved ready
receipt) + B4 re-attestation verbatim + prior CHECK/fix history refs +
complete check.md + cycle brief.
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
OUT = EV / "check-receipt-step1-recheck-n2.md"

STATUS_SHA = "f4d376f383c174d744e99560ccb7cb3e13b20666ebde0c5561f933143d5d1730"
CANDIDATE_SHA = "0e621cff38dd6917f84e4348032f0090ca71ce8b20f940dcc893cef7df10532d"
ORIGINAL_SHA = "c0e07f4b69033f7f0a9c28149f35e10228e7fb82293137939b28462ff3bc35f1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


problems = []
for label, path, expect in [
    ("status", STATUS, STATUS_SHA),
    ("external copy", EXT_COPY, STATUS_SHA),
    ("corrected candidate", EV / "baseline-b1-b4-corrected.md", CANDIDATE_SHA),
    ("frozen original candidate", EV / "baseline-b1-b4.md", ORIGINAL_SHA),
]:
    if not path.is_file():
        problems.append(f"{label}: missing {path}")
    elif sha(path) != expect:
        problems.append(f"{label}: sha256 {sha(path)} != expected {expect}")
for rel in ["check-report-step1-r1.md", "check-report-step1-recheck-r1.md",
            "b3-current-paths-observation.md", "logs/external-checkpoint-copy.log",
            "logs/external-checkpoint-copy-n2.log", "plan-r1.md",
            "preparation-r1.md", "logs/scout-compare.log",
            "logs/issue-body-compare.log", "logs/b1-git.log",
            "logs/b2-inventory.log", "logs/b1-verify-frontend.log",
            "check-handoff-step1.md", "check-receipt-step1.md",
            "check-receipt-step1-ready.md", "check-receipt-step1-recheck.md"]:
    if not (EV / rel).is_file():
        problems.append(f"ref missing: {rel}")
if problems:
    print("HOLD — verification failed; no receipt emitted:", file=sys.stderr)
    for p in problems:
        print(f"  {p}", file=sys.stderr)
    sys.exit(1)
print("delivery verified: status/external/candidate/original SHA all match")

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

ATTESTATION = """PRIMARY RE-ATTESTATION for B4 (corrected baseline, attempt N=1/r=1/n=2/3) — independent verification performed by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External copy: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256sum of BOTH: f4d376f383c174d744e99560ccb7cb3e13b20666ebde0c5561f933143d5d1730 (identical, matches executor report)
- `cmp` exit 0; sizes both 20917 bytes; mtimes 2026-12-27 13:59:14 +0500 (source) / 13:59:17 +0500 (copy).
- Git: only untracked `.pdca/status/issue-104-105.md` (pre-acceptance, not yet committed) — consistent with no commits yet.

Attested: the same current (corrected) record is accessible at the external checkpoint path, byte-identical to the in-worktree status. This attestation supersedes the previous a9e5d446… pair and binds to f4d376f3…d1730. If the record advances again before verdict, executor re-copies and primary re-attests the new pair.

Proceed with independent CHECK of the corrected baseline (`.pdca/issue-104-105/rv1/baseline-b1-b4-corrected.md` + updated status). Candidate/counters otherwise unchanged; no commits before acceptance; no publication."""

contract = CHECK_MD.read_text(encoding="utf-8")
assert contract.startswith("# CHECK:")

header = f"""# Receipt (READY, recheck n=2) — Step 1 corrected candidate; packaging only

Status and candidate SHA verified at packaging time against the B4
re-attestation and the freeze record; neither was modified for this packet
(no status update before verdict; no new tests, no attempt spend, no
commit, no publication). All prior packets preserved unchanged.

## Immutable source preamble

User request: «pdca 104 105 автономно автокомит от релизной ветки 2».

## TASK (verbatim, governing, not a revision)

{task_block}

## CAMPAIGN RULES (verbatim, governing, not a revision)

{rules_block}

## REPORT BACK (verbatim, governing, not a revision)

{report_block}

## B4 attestation for this recheck — PRIMARY RE-ATTESTATION (verbatim)

{ATTESTATION}

## Prior CHECK reports and fix history (exact refs)

- First CHECK (ses_d494d072fffenxBSS4sZ6MAzNd): `not accepted` — B1 met,
  B2 met, B3 unverified (`b3-current-paths`), B4 unverified
  (`b4-resume-checkpoint`). Verbatim:
  .pdca/issue-104-105/rv1/check-report-step1-r1.md
  (sha256 07a6231268278c019d1f9a447df8a17ef1d8ff303136e6e2a9e4860ca94fdaf0).
- Round-1 observation `b3-current-paths` (scout ses_d494bbee1ffenWimhjORjqxzWs),
  verbatim uninterpreted: .pdca/issue-104-105/rv1/b3-current-paths-observation.md
  (sha256 e2397543a450fbe83189657c1c87c06edd6eba0f6601fd06fdddf02e0db86ab8).
- Recheck CHECK (same session handle, next judging): `not accepted` —
  B1/B2/B4 met, B3 unmet; confirmed keys `B3-managed-await-boundary` and
  `B3-native-gap-evidence` (N=1/r=1/n=1, no prior fixes); route
  CHECK → DO corrective B3 only. Verbatim:
  .pdca/issue-104-105/rv1/check-report-step1-recheck-r1.md
  (sha256 40a19182a1f218de2adf17eb78927c90a4a410cbf0d9c8bc43dd0c7f4fd40a36).
- Fix history (status §Defect history): both keys — first fix applied at
  n=2 in the corrected candidate; no recurrence recorded; no escalation
  (first fixes). Outgoing attempt n=1 preserved in status Progress log
  (2026-12-27T08:58:52Z rows).
- B4 copy records: logs/external-checkpoint-copy.log (n=1 pair, superseded
  attestation) and logs/external-checkpoint-copy-n2.log (this pair).

"""

brief = f"""

## Cycle brief

mode: candidate

- Receipt kind: READY recheck packet for attempt n=2 (corrective DO,
  B3 only). Packaging only: status/candidate untouched, no new tests.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
  (sha256 {STATUS_SHA}; byte-identical external copy attested above)
- Evidence root: .pdca/issue-104-105/rv1/
- Form/scope: pdca-incremental campaign issue-104-105, Step 1 only.
- Counters (from status; verify against it): Cycle N=1, Plan revision r=1,
  Attempt n=2/3, contract rv1.
- Criteria sources (exact refs): verbatim TASK / CAMPAIGN RULES /
  REPORT BACK above; PLAN r1 .pdca/issue-104-105/rv1/plan-r1.md
  (§Приёмка шага 1, B1–B4); pinned scout bodies scout-issue-104.md /
  scout-issue-105.md with logs/scout-compare.log, logs/issue-body-compare.log.
- Frozen corrected candidate (judge THIS): .pdca/issue-104-105/rv1/baseline-b1-b4-corrected.md
  sha256 {CANDIDATE_SHA} at HEAD a35bd10c25993937e578e981adc92c2c908fc7a4
  (branch experiment/104-105-native-async). Original frozen candidate
  baseline-b1-b4.md (sha256 {ORIGINAL_SHA}) preserved unchanged for
  history comparison.
- Reused evidence (unaffected inputs, no rerun): logs/b1-git.log;
  logs/b2-inventory.log; logs/b1-verify-frontend.log (exit 0, 32/32);
  logs/collect-inventory.out.log; logs/b2-adr-pinned-diff.log.
- Defect/fix history: keys `B3-managed-await-boundary`,
  `B3-native-gap-evidence` — observed N=1/r=1/n=1 confirmed, first fix
  each applied at n=2; no recurrence, no escalation. Prior CHECK refs in
  the section above.
- Frozen Git policy: AUTOCOMMIT local commits on
  experiment/104-105-native-async after CHECK acceptance only; NO push,
  NO PR, NO issue writes/comments, NO merges; never push to main; no
  commits before acceptance. Status untracked pre-acceptance.
- Binding note: B4 re-attestation binds to status sha256 {STATUS_SHA};
  if the record advances before verdict, re-copy + fresh attestation are
  required before B4 is relied on again.
- Producer/judge bindings (coordinator metadata, per driver dispatch):
  DO configured opencode-go/muse-ember-1.1#max (producer self-reported
  muse-ember-1.1, no reported failover); judge configured
  openai/gpt-6.2-sol#high. Actual CHECK run model metadata is for the
  driver to verify from trusted run metadata; no acceptance is granted
  by this packet.
- Preserved packets: check-handoff-step1.md, check-receipt-step1.md,
  check-receipt-step1-ready.md, check-receipt-step1-recheck.md.

<!-- end CHECK handoff -->
"""

if OUT.exists():
    raise SystemExit(f"refusing to overwrite: {OUT}")
OUT.write_text(header + contract.rstrip() + "\n" + brief, encoding="utf-8")

back = OUT.read_text(encoding="utf-8")
checks = {
    "status_sha": STATUS_SHA in back,
    "candidate_sha": CANDIDATE_SHA in back,
    "attestation": "PRIMARY RE-ATTESTATION for B4" in back,
    "prior_checks": "check-report-step1-recheck-r1.md" in back and "B3-managed-await-boundary" in back,
    "full_contract": "# CHECK:" in back and "## Retrospective mode (ACT)" in back,
    "brief": "mode: candidate" in back and "n=2/3" in back,
    "end_marker": back.rstrip().endswith("<!-- end CHECK handoff -->"),
    "status_unchanged": sha(STATUS) == STATUS_SHA,
    "candidate_unchanged": sha(EV / "baseline-b1-b4-corrected.md") == CANDIDATE_SHA,
}
for name, ok in checks.items():
    print(f"{name}: {ok}")
print(f"receipt: {OUT.relative_to(ROOT)} bytes={OUT.stat().st_size} sha256={sha(OUT)}")
if not all(checks.values()):
    raise SystemExit("receipt read-back FAILED")
print("read-back OK; READY recheck-n2 receipt emitted; status/candidate untouched")
