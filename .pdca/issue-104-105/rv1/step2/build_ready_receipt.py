#!/usr/bin/env python3
"""Build the READY Step 2 CHECK receipt from the recovery packet.

Preserves the recovery packet byte-for-byte except: header lines replaced
with ready status, and verbatim blocks inserted before the end marker
(frozen boundary PLAN complete, TASK/CAMPAIGN RULES/REPORT BACK verbatim
extract from the pinned step-1 receipt, primary attestation verbatim as
supplied in the dispatch, accepted-baseline evidence refs). Candidate,
status and run logs are never modified. Fails (hold) if any source hash
differs from the attested/expected value.
"""
import hashlib
import os
import sys

STEP2 = os.path.dirname(os.path.abspath(__file__))
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
REC = os.path.join(STEP2, "check-packet-step2-recovery-pending-attestation.md")
OUT = os.path.join(STEP2, "check-receipt-step2-ready.md")
PLAN = os.path.join(WT, ".pdca/issue-104-105/rv1/plan-step2-boundary.md")
STEP1_RECEIPT = os.path.join(WT, ".pdca/issue-104-105/rv1/check-receipt-step1-ready.md")
STATUS = os.path.join(WT, ".pdca/status/issue-104-105.md")
MARKER = "<!-- end CHECK handoff -->"

EXPECTED = {
    "status": "393c63df76d038cff18b3aff74f01fa28dae4279a830dcbd780e463a6804016d",
    "recovery_packet": "78e4d5841fc7b4c07b6f715561817bc8a613960843b2a4fd94b6c18ef59f4568",
    "plan": "3087f845f5f05cb178b69ad0397809b4aa3ca44207b987ca66c95c10844f41a1",
}


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


ATTESTATION = """PRIMARY ATTESTATION — step-2 freeze checkpoint pair (N=2/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External copy: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256sum of BOTH: 393c63df76d038cff18b3aff74f01fa28dae4279a830dcbd780e463a6804016d (identical, matches executor report + log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-recovery-step2.log`)
- `cmp` exit 0; sizes both 44890 bytes; mtimes 2026-12-27 14:17:50 +0500 (source) / 14:17:56 +0500 (copy).
- Git at verification: HEAD still f9232616a (step 1), only `.pdca/status/issue-104-105.md` modified in porcelain output — no step-2 commit yet, as reported.

Attested: same current record accessible externally, byte-identical. Binds to 393c63df…4016d, superseding 8638d30c… pair."""


def extract_governing(text):
    start = text.index("## TASK (verbatim, as supplied by the driver; governing, not a revision)")
    end = text.index("## Issue bodies")
    return text[start:end].rstrip() + "\n"


def main():
    problems = []
    for name, path in (("status", STATUS), ("recovery_packet", REC), ("plan", PLAN)):
        actual = sha_file(path)
        if actual != EXPECTED[name]:
            problems.append(f"{name} sha256={actual} != expected {EXPECTED[name]}")
    if problems:
        print("HOLD — source differs: " + "; ".join(problems), file=sys.stderr)
        return 1

    text = open(REC).read()
    lines = text.splitlines(keepends=True)
    # Recovery packet header occupies first lines up to the check.md heading.
    idx = next(i for i, l in enumerate(lines) if l.startswith("## Contract: pdca/references/check.md"))
    header = (
        "# CHECK receipt (ready) — Step 2 libuv host candidate (N=2/r=1/n=1/3)\n"
        "Status of this receipt: READY for independent CHECK routing. Derived packaging-only from "
        "`check-packet-step2-recovery-pending-attestation.md` after fresh primary attestation of the "
        "checkpoint pair (verbatim below). Candidate, status and run logs are unchanged by this packaging; "
        "no new test, attempt, commit or publication.\n"
    )
    body = header + "".join(lines[idx:])
    if MARKER not in body:
        print("HOLD — end marker missing in recovery packet", file=sys.stderr)
        return 1

    plan_text = open(PLAN).read().rstrip() + "\n"
    governing = extract_governing(open(STEP1_RECEIPT).read())
    insertion = f"""
## Frozen PLAN — step 2 boundary (complete verbatim; sha256 {EXPECTED['plan']})

{plan_text}
## Original governing requirements (verbatim extract: TASK / CAMPAIGN RULES / REPORT BACK)

Source pinned verbatim in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout snapshots of #104/#105 bodies pinned at `.pdca/issue-104-105/rv1/scout-issue-104.md` and `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; §0 of that receipt proves byte identity to API bodies).

{governing}
## Primary attestation (verbatim, as supplied by the driver in this dispatch)

{ATTESTATION}

## Accepted baseline (evidence-only refs, as applicable)

- Step 1 ACCEPTED baseline (basis of Step 2): `.pdca/issue-104-105/rv1/baseline-b1-b4-corrected-n3.md` (sha256 f1a70236…85b3) + verdict `.pdca/issue-104-105/rv1/check-report-step1-accepted.md` + `.pdca/issue-104-105/rv1/check-independence-actual-runs.md`; commit f9232616a2cf2a795f57e41c740aa4852e8f171a. Status `## Baseline record` reconciled to this accepted state.
- Step 2 evidence-only run refs (unchanged logs; original IDs mapped to N=2/r=1/n=1 in the recovery addendum above and in `recovery-transport-step2.md`): logs/run-step2-run-001.log (failed build exit 1, preserved), logs/run-step2-run-002.log (exit 0, 18/18), logs/run-step2-run-003.log (exit 0, 18/18), logs/compat-step2.log (exit 0, backward-compatible PASS).
- Transport mappings: `recovery-transport-step2.md` (missed ACT-boundary N advance, Baseline reconciliation, run-ID→N=2 mapping, product hashes unchanged); preserved prior packet `check-packet-step2-pending-attestation.md` sha256={sha_file(os.path.join(STEP2, 'check-packet-step2-pending-attestation.md'))}.
- Git policy: no commit before independent CHECK acceptance; no push/PR/publication. HEAD at packaging: f9232616a2cf2a795f57e41c740aa4852e8f171a; only `.pdca/status/issue-104-105.md` modified (attested pair sha256 {EXPECTED['status']}).

"""
    out_text = body.replace(MARKER, insertion + MARKER, 1)
    with open(OUT, "w") as fh:
        fh.write(out_text)
    print(f"wrote {OUT} bytes={len(out_text)} sha256={sha_bytes(out_text.encode())}")
    print(f"status_sha256={sha_file(STATUS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
