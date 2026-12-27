#!/usr/bin/env python3
"""Assemble Step 39 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet body (complete check.md + pdca-coder/pdca-dotnet sections
+ PLAN verbatim, brief, pins, evidence pointers) under a READY
header with the literal primary attestation. Holds (exit 1, no
write) on any mismatch. Does not modify status or candidate files.
No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step39"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step39-pending-attestation.md"
OUT = STEP + "/check-receipt-step39-ready.md"
PAIR_SHA = "c762f2c3aa3a6db532b642324deddb8683401971ccfc92df5389922bae2f9794"
PAIR_SIZE = 1815930
PACKET_SHA = "f3c537e092dee98062f10b65d6ff0b064e1f8c29d9206957c0703018be2c522d"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step39-boundary.md"
PLAN_SHA = "88f7baaeebbcb723f485c7a5bd228a7f0dc6779886f54784f52925bf59841254"
HEAD = "d6c0b47909e047f61903e8e554a44ae569c56eae"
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
ATTESTATION = """PRIMARY ATTESTATION — step-39 freeze checkpoint pair (N=39/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c762f2c3aa3a6db532b642324deddb8683401971ccfc92df5389922bae2f9794 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1815930/1815930; mtimes 2026-12-28 02:52:06 +0500 / 02:52:19 +0500.
- Git: ahead 8 (steps 31–38 local commits, not pushed); only status file modified-uncommitted; no step-39 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to c762f2c3…bae2f9794, superseding 2ef6c531… pair.

Proceed with independent CHECK of the frozen step-39 candidate (repeated pending cycles in ONE process: 200 completed pending cycles at seed=7 and 140 at seed=1000; live resources return to zero at cycle boundaries; probes with predecessor token identities are rejected during the next live operation with no access to it; executor checks 133/133 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 39 candidate at N=39/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-REPEAT-1..3 over two one-process sequential series (200 cycles seed=7, 140 cycles seed=1000) of genuinely pending await operations from the actual .kolt source with no bridge restart between cycles. The bridge lifecycle fix under judge: fixed 8-slot x88 B token pool round-robin (no per-operation heap token), per-creation generation at struct +84 (88 B layout), live records removed at release, retired snapshots in a bounded 8-entry FIFO ring, ownership records bounded by the 8 pool slots with ACTIVE counted separately from retained slot records, token_release decided by live-record pointer-value lookup (not_live_no_deref, singleton guard removed). Judge the retained-storage accounting against observation §1/§4 (pool 704 B static, live <=8, retired ring 8, ownership retained <=8; end-of-series retiredRing=8/ownershipRetained=8/poolSlots=8, live/active 0) and whether it is a lifecycle fix rather than merely raising the former 128-record limit.
- Limits preserved: successive token pointers are distinct by pool round-robin and the immediately preceding completed token is presented (pointer+generation by value only, never dereferenced in managed code) during the next live operation before its ack — resume/ack INT_MIN stage 10, release 0, close 3 DONE no-op, current operation untouched. The same slot reused after 8 creations is a new live token by pointer-value identity; no concurrent ABA, concurrent token-reuse, GC-overlap, repeated completed-path-cycle, speed/time or mixed-prototype claim is made or should be credited. Canonical fastcompleted on the new bridge is a single control only.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step39.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `725d3043021ad63cf60319b1580897781ce0ddc672d76c6e1ac9c60b15eacc34` and its body binds `source_sha256=c762f2c3aa3a6db532b642324deddb8683401971ccfc92df5389922bae2f9794` with `RESULT=PASS` (verified by this packaging script). The freeze/status scripts `freeze_status39.py` and `copy_checkpoint_freeze39.py` are packaging bookkeeping likewise created after the packet pins. DT_TEXTREL recorded as in accepted steps; portability beyond this host is not established.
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
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step39.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "RESULT=PASS" not in fl:
        errs.append("freeze copy log does not bind attested pair")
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
    old_kind = "Packet kind: Step 39 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert body.count(old_kind) == 1
    body = body.replace(
        old_kind,
        "Packet kind: Step 39 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=39, r=1, n=1/3" in body
    assert "verify 133/133 PASS" in body or "133/133 PASS" in body
    header = """# CHECK receipt — Step 39 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=39/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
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
