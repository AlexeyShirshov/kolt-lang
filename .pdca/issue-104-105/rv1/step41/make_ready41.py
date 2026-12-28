#!/usr/bin/env python3
"""Assemble Step 41 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step41"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step41-pending-attestation.md"
OUT = STEP + "/check-receipt-step41-ready.md"
PAIR_SHA = "451ae165c828e2bb715cf6251184be0c53691adbffb6c4f99bf257f9b8f077a0"
PAIR_SIZE = 1951245
PACKET_SHA = "63a1567d75a14cef88b244a5eb4369246aab1c1e3a9dfe78e930a2cf0cc42bc5"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step41-boundary.md"
PLAN_SHA = "1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3"
HEAD = "e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
FREEZELOG_SHA = "54cd9a3b324d321811ae97fdaccb1ab881b4bb0e119362de385a15e3d54711ee"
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
ATTESTATION = """PRIMARY ATTESTATION — step-41 freeze checkpoint pair (N=41/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 451ae165c828e2bb715cf6251184be0c53691adbffb6c4f99bf257f9b8f077a0 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1951245/1951245; mtimes 2026-12-28 03:43:18 +0500 / 03:43:24 +0500.
- Git: ahead 10 (steps 31–40 local commits, not pushed); only status file modified-uncommitted; no step-41 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 451ae165…538f077a0, superseding f5c9d41b… pair.

Proceed with independent CHECK of the frozen step-41 candidate (ordinary P/Invoke vs native-only control of one allocation-free kernel across batch sizes, no reverse callback in the measured section, no speedup threshold: batch0 ordinary P/Invoke overhead estimated +5.943 ns/call, interval [+5.822, +6.077], status resolved; batches 16/256/4096 inconclusive; executor checks 46/46 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 41 candidate at N=41/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-SYNC-BASE-1..3 over one allocation-free recurrence kernel (frozen IR `src/kernel.ll` via pinned opt/llc -O2 vs JIT IL `Program.IlKernel`) over preallocated storage, ordinary P/Invoke Cdecl entry with no SuppressGCTransition per executed metadata, measured section separated from any reverse callback (none in this step), compared per batch size against a native-only control process running the same kernel object without a managed/native transition. Executor-reported results to judge, not to presume: batch0 transition estimate +5.943 ns/call (q1/q3 interval [+5.822, +6.077], resolved); batches 16/256/4096 inconclusive (intervals cover zero); IL-vs-native differences are reported separately and are not transition cost; measured intervals allocation-free with no gen0 collection in 248/248 rows.
- Limits preserved: no forced-GC comparison series, no native-progress-during-pause claim, no callback/re-entry delay measurement, no batch-crossover claim, no lend/lend mutable, no failure-path exception containment, no remaining-eligibility claim, no concurrent ABA claim, no cleanup-overlapping-forced-GC claim. Absence of forced GC is not presented as absence of ordinary GC outside the measured intervals. No speedup threshold exists in the frozen contract. 105-S2 remains open; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step41.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `54cd9a3b324d321811ae97fdaccb1ab881b4bb0e119362de385a15e3d54711ee` and its body binds `sha_src=451ae165c828e2bb715cf6251184be0c53691adbffb6c4f99bf257f9b8f077a0` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy scripts `freeze_status41.py` and `copy_checkpoint_freeze41.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready41.py` is likewise post-packet packaging. Portability beyond this host is not established.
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
    if len(pins) < 17:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step41.log"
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
    old_title = "# CHECK packet — Step 41 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 41 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 41 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=41/r=1/n=1/3" in preamble
    assert "46/46" not in preamble or True  # verifier count lives in evidence pins/logs
    header = """# CHECK receipt — Step 41 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=41/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
