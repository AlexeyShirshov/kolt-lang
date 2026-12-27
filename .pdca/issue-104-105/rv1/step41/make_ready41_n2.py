#!/usr/bin/env python3
"""Assemble Step 41 READY recheck receipt (n=2) from the frozen PENDING
packet. Packaging only: verifies primary-attested freeze pair, frozen
packet and every candidate pin, then re-emits the packet body (complete
check.md + pdca-coder/pdca-dotnet SKILL texts + PLAN verbatim, brief,
pins, evidence pointers, CHECK r1 + scout round + fix history) under a
READY header with the literal primary attestation. Holds (exit 1, no
write) on any mismatch. Status/candidate/counters/raw evidence unchanged.
No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step41"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step41-n2-pending-attestation.md"
OUT = STEP + "/check-receipt-step41-recheck-n2-ready.md"
PAIR_SHA = "a06c57d93002e964fe8c088cacd48c5732f0a79270d9f9ac19763cdf4fd6b5d3"
PAIR_SIZE = 1963709
PACKET_SHA = "2f719a7a6d284375f67df9847a0821053116af8ede152bd7f8dc64be1a988265"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step41-boundary.md"
PLAN_SHA = "1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3"
HEAD = "e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
FREEZELOG_SHA = "2e03c41622163c14f9ebd94cce9993f32e0f1755f682cfeecccbe300d851d135"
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
ATTESTATION = """PRIMARY ATTESTATION — step-41 corrective-attempt checkpoint pair (N=41/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a06c57d93002e964fe8c088cacd48c5732f0a79270d9f9ac19763cdf4fd6b5d3 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1963709/1963709; mtimes 2026-12-28 03:49:15 +0500 / 03:49:19 +0500.
- Git: ahead 10 (steps 31–40 local commits, not pushed); only status file modified-uncommitted; no step-41 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a06c57d9…cdf4fd6b5d3, superseding 451ae165… pair.

Proceed with recheck of step 41 (attempt n=2/3, report/bindings only): the +5.943 ns/call residual is now described as a path difference with inseparable P/Invoke glue and caller-loop differences — NOT an isolated CLR-transition price; native-allocation boundary and denominators clarified from saved artifacts; no re-measurement performed. No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready recheck scope, fix history and known limits (judge transparently)
- Ready scope is the frozen Step 41 corrective candidate at N=41/r=1/n=2/3 (recheck after CHECK r1 `not accepted`, ses_d4652d135ffe7dQfk0611pVAvL, pinned `check-report-step41-r1.md`): judge the corrected report/bindings only — n=1 timing results and the n=1 report text are labelled history (preserved in `n1-snapshots/`), not the current claim.
- Fix history for recheck: key `step41-baseline-overhead-attribution` first confirmed at CHECK r1 / n=1 (105-SYNC-BASE-2 unmet; no prior CHECK fixes; 105-SYNC-BASE-3 met). Corrective DO at n=2 changes report/summary/verifier bindings only: batch0 +5.943 ns/call is now explicitly the difference of the ordinary P/Invoke-path and native-only-control medians; the residual includes P/Invoke plumbing and caller-loop differences, inseparable in this comparison, and is not presented as isolated CLR transition cost; batches 16/256/4096 remain INCONCLUSIVE. Evidence-only round 1 `step41-kernel-equivalence-allocation` (scout ses_d4650f191ffesVc3DAwTGVrEpt, pinned observation) addresses 105-SYNC-BASE-1 (was `unverified`, not a confirmed defect): exact allocation boundary bound to preserved artifacts — managed current-thread counters zero in measured intervals; native measured interval is only the `batch` call loop; preserved IR/object inspection (`logs/inspection-n2.log`) shows no allocator calls in the `batch` body; no runtime native allocation counter or full native-path observation exists in preserved evidence. Denominator labels clarified (`iters` = calls per repeat 200000/50000/8000/300; n=31 managed reps and 62 native-only rows are repetition counts; `logs/analysis41-corrected-summary.log`; original analysis preserved). Measured kernels/artifacts/timing results/raw logs are hash-pinned unchanged; no re-measurement was performed.
- Limits preserved: no forced-GC comparison series, no native-progress-during-pause claim, no callback/re-entry delay measurement, no batch-crossover claim, no lend/lend mutable, no failure-path exception containment, no remaining-eligibility claim, no concurrent ABA claim, no cleanup-overlapping-forced-GC claim. Absence of forced GC is not presented as absence of ordinary GC outside the measured intervals. No speedup threshold exists in the frozen contract. 105-S2 remains open; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step41-n2.log` was written after the pending n=2 packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `2e03c41622163c14f9ebd94cce9993f32e0f1755f682cfeecccbe300d851d135` and its body binds `sha_src=a06c57d93002e964fe8c088cacd48c5732f0a79270d9f9ac19763cdf4fd6b5d3` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy scripts `freeze_status41_n2.py` and `copy_checkpoint_freeze41_n2.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready41_n2.py` is likewise post-packet packaging. Portability beyond this host is not established.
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
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
    if len(pins) < 20:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step41-n2.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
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
    marker = "===== pdca references/check.md ====="
    assert marker in packet
    preamble, body = packet.split(marker, 1)
    body = marker + body
    endm = "<!-- end CHECK handoff -->"
    assert body.rstrip().endswith(endm)
    body = body.rstrip()[: -len(endm)].rstrip() + "\n"
    old_title = "# CHECK packet — Step 41 corrective n=2 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 41 corrective n=2 READY recheck (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready recheck receipt is issued only after that attestation; do not run recheck CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 41 corrective candidate freeze (n=2), READY recheck receipt (freeze pair attested by primary; dispatch independent recheck CHECK from this receipt).", 1)
    assert "N=41/r=1/n=2/3" in preamble
    header = """# CHECK receipt — Step 41 READY recheck (freeze pair attested by primary)
READY for independent recheck CHECK: the corrective freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=41/r=1/n=2/3 from status. Packaging only: candidate, status, counters and raw timing evidence unchanged, no reruns, no tests, no edits.

## Primary attestation (literal, supplied by driver)

"""
    text = header + ATTESTATION + "\n\n" + preamble.lstrip() + body + LIMITS + "\n<!-- end CHECK handoff -->\n"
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
