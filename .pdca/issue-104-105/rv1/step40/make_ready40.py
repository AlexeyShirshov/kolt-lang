#!/usr/bin/env python3
"""Assemble Step 40 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet body (complete check.md + pdca-coder/pdca-dotnet sections
+ PLAN verbatim, brief, pins, evidence pointers) under a READY
header with the literal primary attestation. Holds (exit 1, no
write) on any mismatch. Does not modify status or candidate files.
No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step40"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step40-pending-attestation.md"
OUT = STEP + "/check-receipt-step40-ready.md"
PAIR_SHA = "10e278df2d58a7ca0ceb16f2da60e996d4f362c28b7918a530a0bbbdc2a2e643"
PAIR_SIZE = 1898061
PACKET_SHA = "724a9887ebf2afe9bb57b48ccee1e9076f1ede6cc2eb905e9c43f0cba960f556"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step40-boundary.md"
PLAN_SHA = "a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca"
HEAD = "df7a33ec421ab4e999a5d5b9a81466f342266e24"
FREEZELOG_SHA = "0dcbad09bfc78f1cabc13551ea23e17602db7e1fc1a1a3ef4d154f58713c8ebd"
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
ATTESTATION = """PRIMARY ATTESTATION — step-40 freeze checkpoint pair (N=40/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 10e278df2d58a7ca0ceb16f2da60e996d4f362c28b7918a530a0bbbdc2a2e643 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1898061/1898061; mtimes 2026-12-28 03:26:14 +0500 / 03:26:16 +0500.
- Git: ahead 9 (steps 31–39 local commits, not pushed); only status file modified-uncommitted; no step-40 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 10e278df…a2e643, superseding 1c60c0e6… pair.

Proceed with independent CHECK of the frozen step-40 candidate (mixed synchronous chain in ONE call through actual Kolt: managed→native→managed→native→managed, generated IL/IR/stubs checked; passed on both seeds — for seed=7 the native→managed callback entered with 7, intermediary value 22, then native continuation and final 49 at the original managed caller; executor checks 113/113 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 40 candidate at N=40/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-MIXED-SYNC-1..3 over the actual Kolt sample `samples/mixedsync.kolt` compiled by the new isolated synchronous compiler, showing generated IL for the managed caller (ordinary P/Invoke EntryPoint=caller, CallConvCdecl, no CallConvSuppressGCTransition in IL or source), generated LLVM IR for the synchronous native kernel/caller, and the generated transition stub/setter carrying the reverse-P/Invoke callback. Runtime chains to judge: seed 7 (callback arg 7, mid 22, native continuation, final 49 at the original managed caller) and seed 1000 (1000, 3001, 6007), each one synchronous call in one fresh process on one OS thread with caller/fixture counts 1 and traceCalls 7. Judge whether the handwritten host/fixture/bridge are environment only (fixture computes only Adjust(x)=3x+1; bridge is logging/correlation only, no kernel arithmetic, no stub definition) and whether the native continuation demonstrably consumes the callback result (IR order transition-return -> stage-2 trace(mid) -> mul -> add).
- Limits preserved: the admissible native region is the sample boundary described in native-region-boundary.md (Int arithmetic, same-program calls, explicit SyncProbe.Adjust via the generated stub); all other managed operations are adapter-only in this sample. This proves the sample boundary, not a general automatic partitioner. No #62 timing comparison with/without forced blocking GC, no lend/lend mutable, no full eligibility checking, no exception-containment claim on failure paths (the stub missing-callback INT_MIN branch exists in IR but was not exercised), no concurrent ABA claim, and no cleanup-safety-under-forced-GC claim is made or should be credited. The host expected value is a post-return test oracle for the documented sample contract, not the execution path.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step40.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `0dcbad09bfc78f1cabc13551ea23e17602db7e1fc1a1a3ef4d154f58713c8ebd` and its body binds `source_sha256=10e278df2d58a7ca0ceb16f2da60e996d4f362c28b7918a530a0bbbdc2a2e643` with `RESULT=PASS` (verified by this packaging script). The freeze/copy scripts `freeze_status40.py` and `copy_checkpoint_freeze40.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready40.py` is likewise post-packet packaging. Portability beyond this host is not established.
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
    if len(pins) < 80:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step40.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "RESULT=PASS" not in fl:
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
    marker = "## Contract: pdca/references/check.md (complete, verbatim)"
    body = packet[packet.index(marker):]
    endm = "<!-- end CHECK handoff -->"
    assert body.rstrip().endswith(endm)
    body = body.rstrip()[: -len(endm)].rstrip() + "\n"
    old_kind = "Packet kind: Step 40 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert body.count(old_kind) == 1
    body = body.replace(
        old_kind,
        "Packet kind: Step 40 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=40, r=1, n=1/3" in body
    assert "verify 113/113 PASS" in body or "113/113 PASS" in body
    header = """# CHECK receipt — Step 40 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=40/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
