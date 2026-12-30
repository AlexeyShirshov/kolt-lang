#!/usr/bin/env python3
"""Build READY recheck receipt for Step 2 from the ready receipt.

Packaging only: status/candidate/logs untouched. Holds (exit 1) if any
source hash differs from the attested/expected value. Inserts, before the
end marker: prior CHECK (complete verbatim), round-1 observations
(complete verbatim), and the primary attestation (verbatim as supplied).
"""
import hashlib
import os
import sys

STEP2 = os.path.dirname(os.path.abspath(__file__))
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
OLD = os.path.join(STEP2, "check-receipt-step2-ready.md")
OUT = os.path.join(STEP2, "check-receipt-step2-recheck-ready.md")
STATUS = os.path.join(WT, ".pdca/status/issue-104-105.md")
CHECK_R1 = os.path.join(STEP2, "check-report-step2-r1.md")
OBS = os.path.join(STEP2, "step2-observations-round1.md")
MARKER = "<!-- end CHECK handoff -->"

EXPECTED = {
    "status": "eaa75b03473b97e0df0e405bf995f499dbae339ece77ff9c3c027daa61d5a2da",
    "old_ready": "9650fca5f8e6c2786481d83f7b3be4b48fd503314a974cd4d0de7ff956054e34",
    "host": "7dfd5f29e3d05969305494de0452846ad125a93f60e5d5b24ed30203e64785db",
    "check_r1": "579d253e8a2eb60eb0ef405c3bc447171956ec5a7b2d3ceb3097edfecf6c32c9",
    "observations": "084bfb176124ec7944d1a0fbf3930aeaaf363586fcc12a2375d332f06e002331",
}


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


ATTESTATION = """PRIMARY ATTESTATIONS — step 2 evidence round 1 (N=2/r=1/n=1/3), independent live reads this session:

== Checkpoint pair ==
- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: eaa75b03473b97e0df0e405bf995f499dbae339ece77ff9c3c027daa61d5a2da; cmp exit 0; sizes 49493/49493; mtimes 2026-12-27 14:22:36 +0500 / 14:22:42 +0500. Matches executor log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round1-step2.log`.
- Git: HEAD f9232616a; only status file modified (uncommitted) — no step-2 commit yet.

== Actual run models (host DB `~/.local/share/opencode/opencode.db`, session_v2+session_message type=assistant, read-only) ==
As of this attestation:
- Executor step2 ses_d4939255bffeY07WjzVanuIA4W ("Implement isolated libuv host"): 92 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK step2 ses_d49344c6affejAKnJrbm9D4UJ9 ("Verify isolated libuv candidate"): 7 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- Scout ses_d493307deffek9iOewSAGo1i7K ("Observe host ownership and input bounds"): 13 assistant records, ALL agent=pdca-scout providerID=openai modelID=gpt-6-luna variant=default; 0 errors.
DO vs CHECK: different models on actuals, no failover/alternate variants in records so far.

CAVEAT/binding: these sessions may add records during the recheck. Before ACT/acceptance reliance, if either producer session's record set grows, refresh this attestation (I will re-read and confirm the enlarged set is still single-model per role) — do not treat today's counts as covering later rounds."""


def main():
    paths = {
        "status": STATUS,
        "old_ready": OLD,
        "host": os.path.join(STEP2, "src/host.cpp"),
        "check_r1": CHECK_R1,
        "observations": OBS,
    }
    problems = []
    for name, path in paths.items():
        actual = sha_file(path)
        if actual != EXPECTED[name]:
            problems.append(f"{name} sha256={actual} != expected {EXPECTED[name]}")
    if problems:
        print("HOLD — source differs: " + "; ".join(problems), file=sys.stderr)
        return 1

    text = open(OLD).read()
    lines = text.splitlines(keepends=True)
    idx = next(i for i, l in enumerate(lines) if l.startswith("## Contract: pdca/references/check.md"))
    header = (
        "# CHECK receipt (ready, recheck) — Step 2 libuv host candidate, evidence round 1 (N=2/r=1/n=1/3)\n"
        "Status of this receipt: READY for independent recheck routing. Packaging only, derived from "
        "`check-receipt-step2-ready.md` after fresh primary attestation (verbatim below). Candidate, "
        "status and run logs are unchanged; no rerun, attempt, commit or publication. Counters (N/r/n) "
        "are read by CHECK from status, not restated here.\n"
    )
    body = header + "".join(lines[idx:])
    old_kind = "- Receipt kind: Step 2 candidate freeze (pending attestation; not ready)."
    if body.count(old_kind) != 1:
        print(f"HOLD — receipt-kind line count={body.count(old_kind)}", file=sys.stderr)
        return 1
    body = body.replace(
        old_kind,
        "- Receipt kind: recheck after evidence-only round 1 (prior CHECK not accepted: 104-HOST-3 and §Security boundaries unverified; two proving actions gathered; candidate/counters unchanged).",
        1,
    )
    if MARKER not in body:
        print("HOLD — end marker missing", file=sys.stderr)
        return 1
    check_r1 = open(CHECK_R1).read().rstrip() + "\n"
    obs = open(OBS).read().rstrip() + "\n"
    insertion = f"""
## Prior CHECK — round 1 (complete verbatim; sha256 {EXPECTED['check_r1']})

{check_r1}
## Observations — round 1, both proving actions (complete verbatim; sha256 {EXPECTED['observations']})

{obs}
## Primary attestations — round 1 (verbatim, as supplied by the driver in this dispatch)

{ATTESTATION}

"""
    out_text = body.replace(MARKER, insertion + MARKER, 1)
    with open(OUT, "w") as fh:
        fh.write(out_text)
    print(f"wrote {OUT} bytes={len(out_text)} sha256={hashlib.sha256(out_text.encode()).hexdigest()}")
    print(f"status_sha256={sha_file(STATUS)} candidate_sha256={sha_file(paths['host'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
