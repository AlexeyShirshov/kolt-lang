#!/usr/bin/env python3
"""Assemble Step 44 evidence-round-1 READY recheck receipt from the frozen PENDING round-1 packet.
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
PACKET = STEP + "/check-packet-step44-round1-pending-attestation.md"
OUT = STEP + "/check-receipt-step44-recheck-round1-ready.md"
PAIR_SHA = "40c2223dc7ba42410493c5751e41ff673618c5349d014495c29af6c6251e4b4b"
PAIR_SIZE = 2114891
PACKET_SHA = "3ce55d8e829dfec7a71fc337cad387942d361fadbc4e520da6787668eb2aa843"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step44-boundary.md"
PLAN_SHA = "05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839"
HEAD = "2977177ad358008b5e2314969513d8b53ce834cb"
FREEZELOG_SHA = "6e88b50753d939f507efda391866214dfa7bded5a5084147efb171af77cb4be5"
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
ATTESTATION = """PRIMARY ATTESTATION — step-44 evidence-round-1 checkpoint pair (N=44/r=1/n=1/3; candidate and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 40c2223dc7ba42410493c5751e41ff673618c5349d014495c29af6c6251e4b4b (identical on both copies, primary-computed)
- cmp exit 0; sizes 2114891/2114891; mtimes 2026-12-28 04:51:35 +0500 / 04:51:35 +0500.
- Git: ahead 13 (steps 31–43 local commits, not pushed); only status file modified-uncommitted; no step-44 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 40c2223d…e4b4b, superseding d4c91bdf… pair.

Proceed with recheck of step 44 (evidence round): observation bound to the frozen build — path selection happens once per repetition, and per-iteration work outside the call matches across pairs by saved IL/machine-code observations except callee and local pointers; residual caller-loop difference bounded, stub/pinning/call-site kept inside the headline estimate; no re-measurement performed. No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready recheck scope and known limits (judge transparently)
- Ready recheck scope is the frozen Step 44 candidate at N=44/r=1/n=1/3 PLUS evidence round 1 for finding `step44-batch0-caller-loop-attribution` (candidate, counters and raw timing unchanged; evidence-only round, attempt not spent, no timing/product reruns or rebuild). Prior CHECK r1 (pinned verbatim in this receipt's packet pins: check-report-step44-r1.md) was not accepted: 105-TRANSITION-1 met, 105-TRANSITION-2 unverified, 105-TRANSITION-3 met, backward-compatible met; headline arithmetic +8.181 ns/call [+6.250, +10.938] confirmed, but caller-loop work comparability for batch0 was not established by the original verifier. Scout round-1 observation is pinned verbatim (scout-step44-batch0-caller-loop-round1.md). Round-1 executor evidence (step44-batch0-caller-loop-attribution-round1.md, bound to the frozen build by read-only inspection: saved host.dll sha256 b4f7a11c402bca345a37c3f12ffa462a7bc3f69a3d08c1b4e26aa1bae9e858b5 IL via ilspycmd, saved control sha256 bcf028630a2b9f3413e5d82145897aed791ae919e21bb49bdc1a7e2ce54484fe objdump main; 24 packet pins re-verified, denominators 61x2 recomputed) to judge, not to presume: path selection happens once per repetition in both environments (managed IL which brtrue/bne.un before loop heads; native cmp/je before loops) with no per-iteration dispatch; per-iteration work outside the call is identical by opcode sequence/count at IL level for pinvoke vs mempty (3 ldloc args, call, stloc result, counter increment, head compare/branch; only local slots and callee token differ; caller loads only the buffer reference, ManagedEmpty body is ldarg.1/ret) and identical in 6 outside-call machine instructions/registers for nativebatch vs nativeempty (mov edx,r13d; mov rdi,r12 vs lea rdi,[bufE]; add r14d,1; call; mov esi,eax; cmp/jne), differing only in callee and buffer-address materialization. Residual bound as reported: per-rep dispatch amortized over 200000 calls/rep at batch0 (<=0.005 ns/call even at a gross 1000 ns/rep bound); native kernel_term interval [-0.422, +0.293] ns/call bounds native loop+kernel-entry difference; cross-environment empty parity batch0 mempty-nativeempty median -0.018 ns/call, quartile interval [-0.579, +0.328] (supporting only; each empty control is subtracted within its own environment).
- Limits preserved for recheck: managed JIT machine code is NOT preserved (host.dll carries IL only), so identity of generated managed loops is NOT claimed; register allocation/spill/loop-rotation aspects of the JIT realization are unobservable from preserved artifacts. The inseparable P/Invoke stub / blittable-uint[] pinning / argument-result marshaling / ordinary GC-transition / runtime-check / call-site lump remains explicitly named inside the headline estimate (not set to zero, not separately priced); the diagnostic suppress contrast does not by itself prove a pure internal GC-operation price. No universal additive transition constant for kernels with work is claimed (batch16 +0.733 [+0.067, +1.824]; batch256 +1.664 [-6.526, +9.094] INCONCLUSIVE bounds, not zero). No batch-crossover claim, no full 105-S2 claim including forced-GC conditions, no lend/lend mutable claim, no eligibility claim, no failure-path exception-containment claim, no concurrent ABA claim, no cleanup-under-forced-GC claim. No-forced-GC is not presented as no ordinary GC (observed current-thread alloc/gen deltas zero over 1098 measured intervals only). No speedup threshold exists in the frozen contract. 105-S2 remains open beyond this slice; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-round1-step44.log` was written after the round-1 pending packet was built in the same DO dispatch, so it is not among the round-1 packet pins; its current sha256 is `6e88b50753d939f507efda391866214dfa7bded5a5084147efb171af77cb4be5` and its body binds `sha_src=40c2223dc7ba42410493c5751e41ff673618c5349d014495c29af6c6251e4b4b` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The round-1 status/copy/packet scripts (`evidence_round1_status44.py`, `copy_checkpoint_round1_44.py`, `build_packet44_round1.py`) are packaging bookkeeping likewise created around the round-1 packet; this receipt's own builder `make_ready44_round1.py` is likewise post-packet packaging. Portability beyond this host is not established.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-round1-step44.log"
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
    old_title = "# CHECK packet — Step 44 evidence round 1 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 44 evidence round 1 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the round-1 freeze checkpoint pair by primary.\n"
                  "Ready recheck receipt is issued only after that attestation; do not run recheck from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 44 evidence round 1, READY recheck receipt (round-1 freeze pair attested by primary; dispatch independent recheck from this receipt).", 1)
    assert "N=44/r=1/n=1/3" in preamble
    header = """# CHECK receipt — Step 44 evidence round 1 READY (freeze pair attested by primary)
READY for independent recheck: the round-1 freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen round-1 packet hash and every pin carried in the frozen round-1 packet before assembling this receipt (mismatch would hold packaging). Counters N=44/r=1/n=1/3 from status. Packaging only: candidate, status, counters and raw timing unchanged, no reruns, no edits, no tests.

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
