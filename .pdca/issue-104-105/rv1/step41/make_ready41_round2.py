#!/usr/bin/env python3
"""Assemble Step 41 READY recheck receipt (evidence round 2) from the
frozen PENDING packet. Packaging only: verifies primary-attested freeze
pair, frozen packet and every candidate pin, then re-emits the packet
body (complete check.md + pdca-coder/pdca-dotnet SKILL texts + PLAN
verbatim, brief, pins, evidence pointers, prior CHECK verdicts, scout
round-1 observation, executor round-2 IlKernel-body evidence bound to
the same measured host.dll) under a READY header with the literal
primary attestation. Holds (exit 1, no write) on any mismatch.
Status/candidate/counters/raw timing unchanged. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step41"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step41-n2r2-pending-attestation.md"
OUT = STEP + "/check-receipt-step41-recheck-round2-ready.md"
PAIR_SHA = "63c388fd76d1f1f3140d8edecb1bb5de4f7b488241a386a5e946203b6cd63f30"
PAIR_SIZE = 1969231
PACKET_SHA = "a373c5db6403980f28849626f32c40e4eb634a037a47aa6c84b57ad0697bb66a"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step41-boundary.md"
PLAN_SHA = "1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3"
HEAD = "e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
FREEZELOG_SHA = "affe1606cba7d1078bf74b2be9fb9e1db07de8a68aa945c0520ffcc4cf03d47a"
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
ATTESTATION = """PRIMARY ATTESTATION — step-41 evidence-round-2 checkpoint pair (still N=41/r=1/n=2/3; candidate, counters and timing unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 63c388fd76d1f1f3140d8edecb1bb5de4f7b488241a386a5e946203b6cd63f30 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1969231/1969231; mtimes 2026-12-28 03:52:24 +0500 / 03:52:29 +0500.
- Git: ahead 10 (steps 31–40 local commits, not pushed); only status file modified-uncommitted; no step-41 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 63c388fd…d63f30, superseding a06c57d9… pair.

Proceed with recheck of step 41 (evidence round 2): IlKernel body read in the SAME saved measured host.dll — loop operations and buffer update match the native IR; checks 40/40 as reported; no timing reruns. No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready recheck scope, verdict history and known limits (judge transparently)
- Ready scope is the frozen Step 41 candidate at N=41/r=1/n=2/3 plus evidence-only round 2 (candidate, counters and timing unchanged; the round consumes no attempt and performs no timing/product rerun and no rebuild). Judge whether round-2 evidence closes the remaining 105-SYNC-BASE-1 gap without altering the frozen candidate.
- Verdict history: CHECK r1 `not accepted` at n=1 (105-SYNC-BASE-2 unmet on key `step41-baseline-overhead-attribution`, first confirmed, no prior fix; BASE-1 unverified; BASE-3 met) → corrective DO at n=2 (report/bindings only) → recheck CHECK `not accepted` at n=2 (BASE-2 met, BASE-3 met, BASE-1 still unverified because the IlKernel body in the measured host.dll had not been observed; scout round 1 had compared native IR to C# source) → evidence-only round 2: the actual IlKernel body read in the SAME saved measured `build/host-out/host.dll` (sha256 `144bfd096350a9566ff836edeea02940aef7834a43c2cdc0af7d3df6f02ede17`, 8192 bytes; the DLL that the preserved timing/verify runs executed) with existing ilspycmd 9.1.0.7988 (`-il`, roll-forward; `logs/il-inspect-round2.log`): RVA 0x2050 loop head i<n (batch0 returns x unchanged), j=i&4095, ldelem.u4 load, xor, mul 1664525, add 1013904223, stelem.i4 store, i++, ret x — loop operations, buffer update and batch/pass semantics matching the already verified native IR; C# source not substituted for the assembled body (pinned `step41-kernel-equivalence-allocation-round2-observation.md`; verifier round 2 reported 40/40).
- Limits preserved: the IL listing observes the assembled body, not JIT compilation (execution remains covered by preserved verify/checkpoint/Python-model evidence); the allocation boundary remains exactly as stated in round 1 (managed current-thread counters zero in measured intervals; native interval only the batch call loop; no runtime native allocation counter/full native-path observation in preserved evidence). No forced-GC comparison series, no native-progress-during-pause claim, no callback/re-entry delay measurement, no batch-crossover claim, no lend/lend mutable, no failure-path exception containment, no remaining-eligibility claim, no concurrent ABA claim, no cleanup-overlapping-forced-GC claim. Absence of forced GC is not presented as absence of ordinary GC outside the measured intervals. No speedup threshold exists in the frozen contract. 105-S2 remains open; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step41-round2.log` was written after the pending round-2 packet was built in the same dispatch, so it is not among the packet pins; its current sha256 is `affe1606cba7d1078bf74b2be9fb9e1db07de8a68aa945c0520ffcc4cf03d47a` and its body binds `sha_src=63c388fd76d1f1f3140d8edecb1bb5de4f7b488241a386a5e946203b6cd63f30` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The status-binding/copy scripts `update_status41_round2.py` and `copy_checkpoint_freeze41_round2.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready41_round2.py` is likewise post-packet packaging. Portability beyond this host is not established.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step41-round2.log"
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
    old_title = "# CHECK packet — Step 41 evidence round 2 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 41 evidence round 2 READY recheck (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready recheck receipt is issued only after that attestation; do not run recheck CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 41 candidate (n=2) + evidence-only round 2, READY recheck receipt (freeze pair attested by primary; dispatch independent recheck CHECK from this receipt).", 1)
    assert "N=41/r=1/n=2/3" in preamble
    header = """# CHECK receipt — Step 41 READY recheck (evidence round 2; freeze pair attested by primary)
READY for independent recheck CHECK: the evidence-round-2 freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=41/r=1/n=2/3 from status. Packaging only: candidate, status, counters and raw timing evidence unchanged, no reruns, no tests, no edits.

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
