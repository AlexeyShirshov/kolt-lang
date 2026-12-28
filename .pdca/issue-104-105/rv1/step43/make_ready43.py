#!/usr/bin/env python3
"""Assemble Step 43 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step43"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step43-pending-attestation.md"
OUT = STEP + "/check-receipt-step43-ready.md"
PAIR_SHA = "2e05842bd081bf341cd71083aa9b2450dc0aaf62ee7797814587bcca042b4d52"
PAIR_SIZE = 2065284
PACKET_SHA = "452855ffa8d31448e600af2470b532b7a28a80f030cb3c55b73fe55ca404bd76"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step43-boundary.md"
PLAN_SHA = "aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7"
HEAD = "e1cf6e623dc50ece767aa1bbcdbf2d21eb3cf46a"
FREEZELOG_SHA = "63b20fd21a1b010947a707e360b6b72d8536d6cea5bb4101e58d19bebbcff2c4"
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
ATTESTATION = """PRIMARY ATTESTATION — step-43 freeze checkpoint pair (N=43/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2e05842bd081bf341cd71083aa9b2450dc0aaf62ee7797814587bcca042b4d52 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2065284/2065284; mtimes 2026-12-28 04:31:48 +0500 / 04:31:48 +0500.
- Git: ahead 12 (steps 31–42 local commits, not pushed); only status file modified-uncommitted; no step-43 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2e05842b…cca042b4d52, superseding ac952d08… pair.

Proceed with independent CHECK of the frozen step-43 candidate (reverse-callback entry delay from regenerated analysis of saved traces, no re-measurement: in the forced series 229 attempts confirmed inside guaranteed windows across 153 pauses, median callback-entry delay 16,847,124 ns; baseline control sample median 128 ns; executor checks 54/54 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 43 candidate at N=43/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-CALLBACK-TIME-1..3 over one paired 105-S2 series measuring delay from the native reverse-P/Invoke attempt to first observable entry into the managed callback, forced blocking GC vs no-forced-GC control, on the same Kolt-generated managed->native->managed->native->managed chain (sample byte-identical to accepted Step 40; successor compiler emits generated caller + kernel + transition stub stamping the attempt immediately before the reverse call; ordinary P/Invoke Cdecl without SuppressGCTransition per executed metadata; callback a real reverse P/Invoke). Executor-reported results to judge, not to presume: forced blocking confirmed by 881 SuspendEEStop->RestartEEStart pairs and gen deltas == forcedCalls per run ([172,183,183,176,167]); 229 attempts strictly inside guaranteed inner windows across 153 pauses (edge-uncertain 16 counted separately, never as overlap), confirmed-in-pause entry delay p50 16847124 ns (min 198164, p99 185009571, max 250105515); control baseline sample p50 128 ns (n=58735 stored of 58648617 calls, storage rule disclosed, denominator asserted); entry-after-inner-end p50 16214317 ns reported honestly (dominated by post-restart entry under 32-thread load, not equated to remaining pause). Clock-matching width <=40ns; event anchor width <=1577ns; stampcost stamp() p50 23.646815 ns/op.
- Limits preserved: no isolated transition-overhead price claimed, no batch-crossover claim, no lend/lend mutable claim, no eligibility claim, no failure-path exception-containment claim, no concurrent-cleanup-safety-under-GC claim, no ABA claim. No-forced-GC control observed gen deltas [0,0,0] over recorded spans only, not presented as no-GC-occurred. No delay/speedup threshold exists in the frozen contract. Results limited to this host/runtime, 32-worker phases, and the disclosed pair-storage sampling rule. 105-S2 remains open beyond this series; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step43.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `63b20fd21a1b010947a707e360b6b72d8536d6cea5bb4101e58d19bebbcff2c4` and its body binds `sha_src=2e05842bd081bf341cd71083aa9b2450dc0aaf62ee7797814587bcca042b4d52` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy scripts `freeze_status43.py` and `copy_checkpoint_freeze43.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready43.py` is likewise post-packet packaging. Portability beyond this host is not established.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step43.log"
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
    old_title = "# CHECK packet — Step 43 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 43 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 43 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=43/r=1/n=1/3" in preamble
    header = """# CHECK receipt — Step 43 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=43/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
