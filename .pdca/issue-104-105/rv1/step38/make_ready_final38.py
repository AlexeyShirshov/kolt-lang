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
OUT = STEP + "/check-receipt-step38-final-recheck-ready.md"
PAIR_SHA = "0753132c0f151edb3b8a2890097edb11584a74186d9813aa74d55a07ff49c3e5"
PAIR_SIZE = 1762111
PACKET_SHA = "f4d63290074a1d2e9316e28d43330d16f64eb7182651b2201d8bb2ee0f476262"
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
ATTESTATION = """PRIMARY ATTESTATION — step-38 final corrective-attempt checkpoint pair (N=38/r=1/n=3/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0753132c0f151edb3b8a2890097edb11584a74186d9813aa74d55a07ff49c3e5 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1762111/1762111; mtimes 2026-12-28 02:35:30 +0500 / 02:35:30 +0500.
- Git: ahead 7 (steps 31–37 local commits, not pushed); only status file modified-uncommitted; no step-38 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0753132c…ff49c3e5, superseding cc9170fa… pair.

Proceed with final recheck of step 38 (attempt n=3/3): report correction withdraws the zero attribution of pending resume-callbacks (measurements, sources and the previously CHECK-accepted feasibility conclusion unchanged; verifier over saved artifacts 83/83 PASS as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Final recheck scope and known limits (judge transparently)
- Final recheck scope is the second CHECK defect `step38-await-cost-2/pending-callback-zero-attribution` (check-report-step38-r2.md pinned verbatim in the packet; first occurrence at n=2, not a recurrence; the first key `step38-e3-feasibility-and-remaining-work` was closed by that recheck with 105-E3 met, check-report-step38-r1.md likewise pinned). The corrective candidate at n=3 changes ONLY the §3 attribution text in the final comparative report (plus do-report/verifier bindings): the withdrawn n=2 wording attributed zero allocations to pending resume callbacks from the completed series; the corrected text states from the preserved trace that pending `is_completed` runs before yield and the post-resume group is `is_canceled`/`is_faulted`/`result`/`release`, that the process-wide precise counter does not isolate that group's allocations, and that its unobserved contribution must not be recorded as zero nor inferred from the completed median 0. §9 feasibility conclusion (CHECK-accepted at n=2), all raw 800-process measurements/logs, canonical traces, source/IR/bridge/hosts/fixtures and candidate behavior are unchanged; no new product/measurement runs were made (verifier rerun only against saved artifacts, current result 83/83; historical n=1 71/71 and n=2 78/78 are labelled history only). Judge whether the §3 correction now satisfies 105-AWAIT-COST-2 without crediting anything beyond the preserved measurements.
- Limits preserved: the +248 B pending difference (medians 392 vs 144) remains a process-median difference over the obtain-pending baseline, NOT an isolated continuation or resume-callback measurement, and its internal sub-split remains unobserved (not zero); the completed median 0 does NOT prove zero allocations of individual callbacks on either path. Native figures remain requested malloc/calloc bytes (token 88 + frames 40 + 32 = 160/op in await modes, 0 in obtain); allocator rounding and runtime native allocations remain unobserved, not zero. No speedup/time claim, no ABA, GC-overlap, migration-as-property, mixed-prototype, early/inline-completion or concurrent-operation claim is introduced by the correction.
- Measurement/instrumentation limits unchanged: one measured operation per fresh process (200/series) after token-free warmup because the accepted bridge supports one token cycle per process (single `g_released_token` guard; 128-record registries; preserved first failure in logs/first-failed-loop/); the quiet host excludes the canonical printing host's per-callback Console allocations by construction (unobserved there, not zero); bridge printf+fflush is native instrumentation with unmeasured time cost; idle precise-snapshot deltas 0 in 778/800, 80..4200 in 22; the quiet host does not print the continuation OS TID (off-loop coverage rests on callback thread-class deltas 3 on loop-owner A + 4 on pool, 200/200, plus the canonical same-library after trace). DT_TEXTREL recorded as in accepted Steps 29–37; portability beyond this host is not established.
- Freeze-log pin disclosure (verified explicitly at packaging): the packet pin for `logs/external-checkpoint-copy-freeze-step38.log` is the n=2 freeze log as of packet-build time, sha256 `f16a65dfd2c35d98156601fa0fe5e9a8be9f2d6ce88bc9497e1395e14ebb9fa3`, preserved verbatim at `logs/first-failed/external-checkpoint-copy-freeze-step38-n2.log` (same hash); the file currently at that path is the n=3 corrective freeze log, sha256 `f3209fd2114ecdd839172ed6e878404b3a0e0c72cb46e26f7a438ebd01ac0c02`, whose body binds `source_sha256=0753132c…ff49c3e5` (the attested pair) and `RESULT=PASS` — it is not presented as the pinned version; both hashes and the snapshot path are stated here and were verified by packaging.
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
            preserved = os.path.join(STEP, "logs/first-failed/external-checkpoint-copy-freeze-step38-n2.log")
            if (rel == "logs/external-checkpoint-copy-freeze-step38.log"
                    and os.path.isfile(preserved) and sha(preserved) == expected
                    and f"source_sha256={PAIR_SHA}" in open(p, encoding="utf-8").read()):
                print(f"note: pin {rel} is the preserved n=2 freeze log; current file is the n=3 corrective freeze log bound to pair {PAIR_SHA}")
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
        "Packet kind: Step 38 candidate freeze, READY final recheck receipt (final corrective freeze pair attested by primary; dispatch final recheck CHECK from this receipt).", 1)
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
    assert "N=38, r=1, n=3/3 (current corrective round 2" in body
    assert "final verify for the CURRENT attempt (n=3) 83/83 PASS" in body
    assert "historical n=1 71/71 and n=2 78/78 preserved separately" in body
    header = """# CHECK receipt — Step 38 READY final recheck (final corrective freeze pair attested by primary)
READY for independent final recheck CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=38/r=1/n=3/3 from status (current final corrective attempt; n=1/3 / 71/71 and n=2/3 / 78/78 references in the packet-derived body are historical and labelled separately, current verifier result is 83/83); prior CHECK reports r1+r2 pinned verbatim in the packet body with both keys' histories (step38-e3-feasibility-and-remaining-work closed at n=2 recheck; step38-await-cost-2/pending-callback-zero-attribution first occurrence at n=2, not a recurrence, corrected report-only at n=3). Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    header = header.replace("BLOCKERSHA", blocker_sha)
    assert "BLOCKERSHA" not in header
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
