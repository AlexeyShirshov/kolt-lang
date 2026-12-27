#!/usr/bin/env python3
"""Assemble Step 38 READY recheck receipt from the frozen corrective PENDING packet.

Packaging only: verifies the primary-attested freeze pair, frozen packet
and every candidate pin carried in the packet, then re-emits the packet
body (complete check.md + pdca-coder/pdca-dotnet sections + PLAN verbatim,
brief, pins, evidence pointers) under a READY header with the literal
primary attestation. Holds (exit 1, no write) on any mismatch.
Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step38"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step38-pending-attestation.md"
OUT = STEP + "/check-receipt-step38-recheck-ready.md"
PAIR_SHA = "cc9170fa849906f70f3d8cb3f5b1e02c8a248874fa696f6025dda428e4cc35c8"
PAIR_SIZE = 1751655
PACKET_SHA = "302abcce70070747c9596fa96b8186e5fd167b2eb128959856ac11684bec55b4"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step38-boundary.md"
PLAN_SHA = "f51a308e373e05c5d76349c88692f614ee458ffb561a72aa56c13ed6d685c66f"
HEAD = "3d3f70aeffffb5a791ba7bd175c7a718d532781f"
BASE = "/home/alex/.agents/skills/pdca"
CODER = "/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET = "/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
CODER_HEADINGS = [
    "## Existing-test compatibility",
    "### Code evidence requirements",
    "### Semantic probes",
    "### Coverage evidence lifecycle",
    "### Build and test command forms",
    "### Test run safety (every phase — DO and CHECK)",
    "### Security boundaries",
]
DOTNET_HEADINGS = [
    "## .NET toolchain and commands",
    "### Semantic tooling for C# symbols",
    "### Tests are judged on the applicable complete scope",
    "### Coverage comparison and report reuse",
    "### Freeze order and line endings",
    "### Integration lane",
    "### Test host safety (DO and CHECK)",
]
ATTESTATION = """PRIMARY ATTESTATION — step-38 corrective-attempt checkpoint pair (N=38/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: cc9170fa849906f70f3d8cb3f5b1e02c8a248874fa696f6025dda428e4cc35c8 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1751655/1751655; mtimes 2026-12-28 02:30:19 +0500 / 02:30:22 +0500.
- Git: ahead 7 (steps 31–37 local commits, not pushed); only status file modified-uncommitted; no step-38 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to cc9170fa…cc35c8, superseding 5a6bb238… pair.

Proceed with recheck of step 38 (attempt n=2/3): feasibility/applicability + remaining-work conclusion added from the already-saved measurements (200 processes/series; no reruns): the +248 B difference is NOT attributed to separate continuation allocations, and the completed path's median zero does NOT mean zero pending callback allocations. No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Recheck scope and known limits (judge transparently)
- Recheck scope is exactly the first CHECK defect `step38-e3-feasibility-and-remaining-work` (check-report-step38-r1.md pinned in the packet; first occurrence at n=1, no prior fix): the corrective candidate at n=2 adds ONLY the mandatory 105-E3 feasibility / remaining-work conclusion (observation §9 + do-report Corrective n=2 section) and necessary bindings to the already-saved 800-process measurements and canonical traces. Source, IR, bridge, hosts, fixtures and raw measurements are unchanged from the n=1 frozen candidate (n=1 report snapshots preserved as *-n1.md); no new product runs were made for the correction. Judge whether §9 now satisfies the plan-required conclusion (plan-step38-boundary.md:17, plan-r1.md:70) without crediting anything beyond the preserved measurements. Packaging note: the packet pin for `logs/external-checkpoint-copy-freeze-step38.log` is the n=1 freeze log as of packet-build time (preserved verbatim at `logs/first-failed/external-checkpoint-copy-freeze-step38-n1.log`); the file currently at that path is the corrective freeze log whose body binds `source_sha256=cc9170fa…cc35c8` (the attested pair), written by the freeze copy after the packet — packaging verified both hashes explicitly.
- Limits preserved verbatim in substance from the first CHECK: the +248 B pending difference (medians 392 vs 144) is a process-median difference, NOT an isolated continuation or resume-callback measurement, and its internal sub-split remains unobserved (not zero); the completed median difference of 0 B (120 vs 120) does NOT prove zero allocations of individual callbacks on the pending path (no segment-isolated callback measurement exists). Native figures remain requested malloc/calloc bytes (token 88 + frames 40 + 32 = 160/op in await modes, 0 in obtain); allocator rounding and runtime native allocations remain unobserved, not zero. No speedup/time claim, no ABA, GC-overlap, migration-as-property, mixed-prototype, early/inline-completion or concurrent-operation claim is introduced by the correction.
- Measurement construction limit unchanged (accepted envelope, logs/first-failed-loop/): one measured operation per fresh process (200/series) after token-free warmup, because the accepted bridge supports one token cycle per process (single `g_released_token` guard; 128-record registries). The quiet host excludes the canonical printing host's per-callback Console allocations by construction (unobserved there, not zero); bridge printf+fflush is native instrumentation with unmeasured time cost. Idle precise-snapshot deltas: 0 in 778/800, 80..4200 in 22. The quiet host does not print the continuation OS TID; off-loop coverage rests on callback thread-class deltas (3 on loop-owner A, 4 on pool, 200/200) plus the canonical same-library after trace. DT_TEXTREL recorded as in accepted Steps 29–37; portability beyond this host is not established.
"""


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def extract(path, heading):
    lines = open(path, encoding="utf-8").read().splitlines()
    lvl = len(heading) - len(heading.lstrip("#"))
    start = None
    for i, ln in enumerate(lines):
        if ln.rstrip() == heading:
            start = i
            break
    if start is None:
        raise AssertionError(f"heading not found {heading} in {path}")
    out = [lines[start]]
    for ln in lines[start + 1:]:
        if ln.startswith("#"):
            if len(ln) - len(ln.lstrip("#")) <= lvl:
                break
        out.append(ln)
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"

def main():
    errs = []
    for p in (STATUS, EXT):
        if sha(p) != PAIR_SHA:
            errs.append(f"pair sha {p} {sha(p)}")
        if os.path.getsize(p) != PAIR_SIZE:
            errs.append(f"pair size {p} {os.path.getsize(p)}")
    c = subprocess.run(["cmp", STATUS, EXT], capture_output=True, text=True)
    if c.returncode != 0:
        errs.append(f"cmp exit {c.returncode}")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
    br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
    if head != HEAD:
        errs.append(f"HEAD {head}")
    if br != "experiment/104-105-native-async":
        errs.append(f"branch {br}")
    if top != WT:
        errs.append(f"top {top}")
    if sha(PLAN) != PLAN_SHA:
        errs.append("plan sha")
    if sha(PACKET) != PACKET_SHA:
        errs.append(f"packet sha {sha(PACKET)}")
    packet = open(PACKET, encoding="utf-8").read()
    if packet.splitlines()[-1] != "<!-- end CHECK handoff -->":
        errs.append("packet last line")
    pins = re.findall(r"^  - (.+) sha256=([0-9a-f]{64})$", packet, re.M)
    if len(pins) < 100:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            # The freeze-copy log at this path was the n=1 log when the
            # corrective packet was built (pinned), then the corrective
            # freeze copy overwrote the same path. Accept only if the
            # preserved n=1 copy matches the pin AND the current file is
            # the corrective freeze log bound to the attested pair.
            preserved = os.path.join(STEP, "logs/first-failed/external-checkpoint-copy-freeze-step38-n1.log")
            if (rel == "logs/external-checkpoint-copy-freeze-step38.log"
                    and os.path.isfile(preserved) and sha(preserved) == expected
                    and f"source_sha256={PAIR_SHA}" in open(p, encoding="utf-8").read()):
                print(f"note: pin {rel} is the preserved n=1 freeze log; current file is the corrective freeze log bound to pair {PAIR_SHA}")
            else:
                errs.append(f"pin mismatch {rel}")
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    plan_text = open(PLAN, encoding="utf-8").read()
    if check_md.rstrip() not in packet:
        errs.append("check.md not verbatim in packet")
    if plan_text.rstrip() not in packet:
        errs.append("plan not verbatim in packet")
    secs = []
    for h in CODER_HEADINGS:
        secs.append(extract(CODER, h))
    for h in DOTNET_HEADINGS:
        secs.append(extract(DOTNET, h))
    for s in secs:
        if s.rstrip() not in packet:
            errs.append(f"section not verbatim: {s.splitlines()[0]}")
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    marker = "## Contract: pdca/references/check.md (complete, verbatim)"
    body = packet[packet.index(marker):]
    endm = "<!-- end CHECK handoff -->"
    assert body.rstrip().endswith(endm)
    body = body.rstrip()[: -len(endm)].rstrip() + "\n"
    body = body.replace(
        "Packet kind: Step 38 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",
        "Packet kind: Step 38 candidate freeze, READY recheck receipt (corrective freeze pair attested by primary; dispatch recheck CHECK from this receipt).", 1)
    # Transport repair (blocker ses_d4699acb6ffeKV3uBieiqQOv9K, pinned in
    # check-blocker-recheck38-transport.md): separate n=1 history from the
    # current n=2 attempt in the packet-derived brief/evidence text.
    blocker_path = STEP + "/check-blocker-recheck38-transport.md"
    blocker_sha = sha(blocker_path) if os.path.isfile(blocker_path) else "MISSING"
    body = body.replace(
        "Counters (from status): N=38, r=1, n=1/3; contract rv1.",
        "Counters (from status): N=38, r=1, n=2/3 (current corrective attempt; n=1/3 was the first attempt, preserved historically in the n=1 snapshots and in check-report-step38-r1.md); contract rv1.", 1)
    body = body.replace(
        "final verify 71/71 PASS (logs/verify-step38.log sha256 cadc9527d37307441998207207ad80db94d97dc4aee5abae7c3015dd3daf7194)",
        "final verify for the CURRENT corrective attempt 78/78 PASS (logs/verify-step38.log sha256 5579c926fdbe3c8924f67705b1e67506dcb5a68178bf249dd0019c284eedb5cf); historical n=1 result 71/71 separately preserved (logs/first-failed/verify-step38-n1.log, sha256 cadc9527d37307441998207207ad80db94d97dc4aee5abae7c3015dd3daf7194)", 1)
    body = body.replace(
        "logs/verify-step38.log + logs/verify-step38-stdout.log — 71/71 PASS;",
        "logs/verify-step38.log + logs/verify-step38-stdout.log — 78/78 PASS (current corrective attempt n=2; historical n=1 result 71/71 preserved separately in logs/first-failed/verify-step38-n1.log);", 1)
    assert "Counters (from status): N=38, r=1, n=2/3 (current corrective attempt" in body
    assert "final verify for the CURRENT corrective attempt 78/78 PASS" in body
    assert "historical n=1 result 71/71" in body
    header = """# CHECK receipt — Step 38 READY recheck (corrective freeze pair attested by primary)
READY for independent recheck CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=38/r=1/n=2/3 from status (current corrective attempt; n=1/3 / 71/71 references in the packet-derived body are historical and labelled separately, current verifier result is 78/78); prior CHECK r1 (not accepted, key step38-e3-feasibility-and-remaining-work) pinned in the packet body; transport blocker (ses_d4699acb6ffeKV3uBieiqQOv9K, no verdict) pinned verbatim at step38/check-blocker-recheck38-transport.md sha256 BLOCKERSHA. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    header = header.replace("BLOCKERSHA", blocker_sha)
    assert blocker_sha in header and "BLOCKERSHA" not in header
    text = header + ATTESTATION + "\n\n" + body + LIMITS + "\n<!-- end CHECK handoff -->\n"
    assert text.splitlines()[-1] == endm
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION in text
    for s in secs:
        assert s.rstrip() in text, s.splitlines()[0]
    for rel, expected in pins:
        assert expected in text, rel
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == endm
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
