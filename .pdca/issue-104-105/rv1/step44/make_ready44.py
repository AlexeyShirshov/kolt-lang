#!/usr/bin/env python3
"""Assemble Step 44 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step44"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step44-pending-attestation.md"
OUT = STEP + "/check-receipt-step44-ready.md"
PAIR_SHA = "d4c91bdf09703f3bf582c90708b95d88e104e9152c24823630c2fd220e6257fc"
PAIR_SIZE = 2108257
PACKET_SHA = "a766e39b85696162f475ec670eea4445815f1bcd8c852138d6179297f1ccbfd7"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step44-boundary.md"
PLAN_SHA = "05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839"
HEAD = "2977177ad358008b5e2314969513d8b53ce834cb"
FREEZELOG_SHA = "de9b1581e244eeec6d872dcdbca5c7c0ab53793c9a78358cf5342621ad43e2f7"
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
ATTESTATION = """PRIMARY ATTESTATION — step-44 freeze checkpoint pair (N=44/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: d4c91bdf09703f3bf582c90708b95d88e104e9152c24823630c2fd220e6257fc (identical on both copies, primary-computed)
- cmp exit 0; sizes 2108257/2108257; mtimes 2026-12-28 04:45:53 +0500 / 04:45:53 +0500.
- Git: ahead 13 (steps 31–43 local commits, not pushed); only status file modified-uncommitted; no step-44 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to d4c91bdf…0e6257fc, superseding d0a79c60… pair.

Proceed with independent CHECK of the frozen step-44 candidate (separate transition overhead: algebraically separated round-trip estimate for batch0 +8.181 ns/call, interval [+6.250, +10.938], status resolved; batch16 +0.733; batch256 remains inconclusive; same-kernel no-transition control with kernel/caller-loop/glue contributions separated; executor checks 34/34 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 44 candidate at N=44/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-TRANSITION-1..3 over one reproducible estimate of the added cost of an ordinary managed -> native -> managed round-trip transition without forced GC, separated from kernel work, caller loop and measurement glue. Measured call: ordinary P/Invoke (Cdecl, no SuppressGCTransition, normal return) to the LLVM kernel `batch` (non-comment IR body byte-identical to accepted Step 41); control: same kernel.o in a native-only process with no managed/native transition; setup/storage allocation and any reverse callback outside the measured section (no callback exists anywhere in this step); kernel allocates nothing in-section (IR body has no calls, `nm -u kernel.o` empty). Executor-reported results to judge, not to presume (algebra headline = pinvoke - mempty - (nativebatch - nativeempty), conservative quartile intervals): batch0 headline +8.181 ns/completed round-trip call, interval [+6.250, +10.938], resolvability limit 2.344 ns, resolved; kernel_term -0.005 [-0.422, +0.293]; diagnostic gc_component 5.645 [3.347, 8.301]; diagnostic stub_component 2.536 [1.436, 4.104]; per-run headline [7.067, 8.730]; pinvoke crossings 24400000. Batch16 headline +0.733 [+0.067, +1.824] (resolved, lower bound near zero), kernel_term 18.876, crossings 6100000. Batch256 headline +1.664 [-6.526, +9.094] INCONCLUSIVE (bounds, not zero), crossings 976000. Denominators 122 reps per path/batch (2 runs x 61), 1098 managed intervals; caller loops separated in their own environments (mempty 1.533 / nativeempty 1.551 ns/call at batch0); glue calibrated v2 (managed pair median 20 ns, native pair 29 ns, n=200000 each; <=0.0025 ns/call, cancelling within each clock); flawed v1 calibration (print inside pair loop, 4655 ns) preserved under logs/first-failed/ and excluded.
- Limits preserved: the inseparable stub/pinning/GC-transition/call-site lump in headline is named explicitly (diagnostic suppress path splits it only as an estimate with its own intervals); no universal additive transition constant for kernels with work is claimed (dense-loop batch16/256 points are small/inconclusive relative to batch0); no batch-crossover claim, no full 105-S2 claim including forced-GC conditions, no lend/lend mutable claim, no eligibility claim, no failure-path exception-containment claim, no concurrent ABA claim, no cleanup-under-forced-GC claim. No-forced-GC is not presented as no ordinary GC: observed current-thread alloc and gen0/1/2 deltas are zero over the 1098 measured intervals only (native allocations outside the kernel body are not observable by that counter). No speedup threshold exists in the frozen contract. Results limited to this host/runtime/build and the dense back-to-back loop conditions. 105-S2 remains open beyond this slice; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step44.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `de9b1581e244eeec6d872dcdbca5c7c0ab53793c9a78358cf5342621ad43e2f7` and its body binds `sha_src=d4c91bdf09703f3bf582c90708b95d88e104e9152c24823630c2fd220e6257fc` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy scripts `freeze_status44.py` and `copy_checkpoint_freeze44.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready44.py` is likewise post-packet packaging. Portability beyond this host is not established.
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
    if len(pins) < 12:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step44.log"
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
    old_title = "# CHECK packet — Step 44 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 44 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 44 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=44/r=1/n=1/3" in preamble
    header = """# CHECK receipt — Step 44 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=44/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
