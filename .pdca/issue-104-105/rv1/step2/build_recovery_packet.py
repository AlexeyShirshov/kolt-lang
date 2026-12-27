#!/usr/bin/env python3
"""Derive the recovery CHECK packet from the preserved Step 2 packet.

The old packet file is read-only input here (never modified). The derived
packet fixes only the Cycle brief counter binding (N=1 -> N=2) and adds a
recovery addendum mapping the original run receipts to the corrected
cycle. Product files and run logs are hashed live, not copied or altered.
Output stays PENDING primary attestation (not a ready receipt).
"""
import hashlib
import os
import sys

STEP2 = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(STEP2, "check-packet-step2-pending-attestation.md")
OUT = os.path.join(STEP2, "check-packet-step2-recovery-pending-attestation.md")
MARKER = "<!-- end CHECK handoff -->"


def sha(rel):
    return hashlib.sha256(open(os.path.join(STEP2, rel), "rb").read()).hexdigest()


def main():
    text = open(OLD).read()
    old_sha = hashlib.sha256(text.encode()).hexdigest()
    needle = "Cycle N=1, Plan revision r=1, Attempt n=1/3, contract rv1."
    if text.count(needle) != 1:
        print(f"ERROR: counter binding occurrence count={text.count(needle)}", file=sys.stderr)
        return 1
    text = text.replace(
        needle,
        "Cycle N=2, Plan revision r=1, Attempt n=1/3, contract rv1 "
        "(recovery-bound: missed ACT-boundary N advance appended by sole writer "
        "before first CHECK; see recovery addendum below).",
        1,
    )
    note = (
        "Recovery supersession: this derived packet supersedes the coordinate "
        "binding of the preserved packet below; product and run logs are "
        "byte-identical (hashes in the addendum and recovery-transport-step2.md). "
        "Still PENDING primary attestation of the recovery checkpoint pair — "
        "not a ready receipt.\n"
    )
    lines = text.splitlines(keepends=True)
    text = "".join(lines[:2]) + note + "".join(lines[2:])
    addendum = f"""
## Recovery addendum (transport only — no product/test/attempt change)

- Preserved original packet: check-packet-step2-pending-attestation.md sha256={old_sha} (unmodified; its Cycle-brief N=1 binding is superseded by this file and by status, which CHECK reads counters from).
- Outgoing numbering (preserved): Step 1 closed cycle N=1/r=1/n=3/3 (ACT completed/accepted; commit f9232616a2cf2a795f57e41c740aa4852e8f171a). `Step` is an identity, not `N` (pdca-incremental §Step and counters: "`N` changes only in ACT; a further PLAN opens the next authorized cycle, not the closed one"); base contract: "Advance in ACT only for a further authorized cycle" / "a further cycle starts `<N>+1`". The Step 1 ACT closure (status Progress log 2026-12-27T09:07:05Z) plus the outgoing-writer boundary bookkeeping (09:11:55Z, Step 2 authorized-not-opened) carried no explicit N-advance event, and the Step 2 opening reused N=1. The sole writer now appends that missed boundary event as dated recovery rows in status (history and dated observations are not rewritten); Step 2's active cycle identity is N=2/r=1/n=1/3.
- Product frozen, unchanged by recovery (live hashes):
  - src/host.cpp sha256={sha('src/host.cpp')}
  - run_host.py sha256={sha('run_host.py')}
  - logs/run-step2-run-001.log sha256={sha('logs/run-step2-run-001.log')}
  - logs/run-step2-run-002.log sha256={sha('logs/run-step2-run-002.log')}
  - logs/run-step2-run-003.log sha256={sha('logs/run-step2-run-003.log')}
  - logs/compat-step2.log sha256={sha('logs/compat-step2.log')}
- Run-receipt mapping (original observed IDs preserved; observed under the erroneous N=1 label, now bound to corrected cycle N=2/r=1/n=1/3; exits/counts unchanged, logs unmodified):
  - step2-run-001 (build, exit 1, failed compile preserved) -> N=2/r=1/n=1
  - step2-run-002 (build+host, exit 0, 18/18) -> N=2/r=1/n=1
  - step2-run-003 (build+host, exit 0, 18/18) -> N=2/r=1/n=1
  - compat-step2 (exit 0, PASS) -> N=2/r=1/n=1
- Baseline record reconciled in status to the ACCEPTED Step 1 (baseline-b1-b4-corrected-n3.md + check-report-step1-accepted.md @f9232616a...); the stale "not accepted" live text now survives only in its dated Progress-log context. Transport detail: recovery-transport-step2.md.
- HOLD CHECK remains until fresh primary attestation of the recovery checkpoint pair. No ready receipt is emitted by this packet.

"""
    if MARKER not in text:
        print("ERROR: end marker missing in source packet", file=sys.stderr)
        return 1
    text = text.replace(MARKER, addendum + MARKER, 1)
    with open(OUT, "w") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} old_sha256={old_sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
