#!/usr/bin/env python3
"""Assemble Step 39 READY recheck receipt from the frozen PENDING packet
plus verbatim prior CHECK r1, scout and round-1 evidence report.
Packaging only: verifies the primary-attested round-1 freeze pair,
frozen packet and every candidate pin carried in the packet, plus
the round-1 evidence pins, then re-emits the packet body (complete
check.md + pdca-coder/pdca-dotnet sections + PLAN verbatim, brief,
pins, evidence pointers) under a READY header with the literal
primary attestation and the verbatim round-1 sources. Holds (exit 1,
no write) on any mismatch. Does not modify status/candidate/library.
No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step39"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step39-pending-attestation.md"
OUT = STEP + "/check-receipt-step39-recheck-ready.md"
PAIR_SHA = "af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78"
PAIR_SIZE = 1827674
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
ATTESTATION = """PRIMARY ATTESTATION — step-39 evidence-round-1 checkpoint pair (N=39/r=1/n=1/3; candidate library and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1827674/1827674; mtimes 2026-12-28 02:59:32 +0500 / 02:59:39 +0500.
- Git: ahead 8 (steps 31–38 local commits, not pushed); only status file modified-uncommitted; no step-39 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to af3fb6a3…658ffce78, superseding c762f2c3… pair.

Proceed with recheck of step 39 (evidence round on the open 105-REPEAT-3 point): targeted natural-slot-reuse evidence on the unchanged library — query distinguishes generations 1 vs 9, but the state-changing ABI accepts only an IntPtr without generation; isolated probes on live cycle 9 mutated its state (isolated from the frozen traces). Whether this satisfies or bounds the requirement is for CHECK to determine. No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Recheck scope and known limits (judge transparently)
- Recheck scope is the sole open point from CHECK r1: `105-REPEAT-3` unverified (105-REPEAT-1/2 met at n=1; criteria/evidence for those are in the frozen packet body above). Evidence round 1 (`repeat-stale-token-natural-reuse-round1.md`, verbatim above) was collected on the unchanged frozen library `build/librepeat.so` sha256 `e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3` by a separate probe harness (`round1-probehost/Program.cs` sha256 `53fb57a460c632f3d7f5bcd6d730ecd1da0f794ed2f0bb27fa8b3e5ba082f3ff`); candidate bridge/compiler/hosts and counters N=39/r=1/n=1/3 are unchanged, and no other candidate runs were repeated. Judge whether the round-1 factual evidence satisfies or bounds the former-identity requirement for the sequential natural-reuse sequence; DO offers no verdict.
- Factual round-1 outcomes to judge (from the verbatim report and logs/round1/): in six isolated processes the saved cycle-1 pointer (generation 1) was naturally the same pool-slot pointer as live cycle 9 (generation 9, samePointerAsSaved=True). Query entries returned current-slot facts (generation 9 != saved 1, isRetired=0, retiredClaim=-1, ownership OPEN) and left cycle 9 untouched to normal completion (result 50). Isolated state-changing presentations of the saved pointer value mutated the live cycle-9 operation: resume set outcome_ready before Task completion and the ensuing ack-claim resumed the frame while pending (TASK_RESULT_WHILE_PENDING, result INT_MIN+seed, origin 2); ack set acked before the gate (then normal completion 50); token_release returned 1 and removed the live cycle-9 record (continuation refused stage 10, frames not done); ownership close returned 1 OPEN->TEARDOWN_CLOSED (continuation refused stage 12, frames not done). The exact blocker recorded by DO: the supported state-changing C ABI entries accept only IntPtr with no generation parameter, so a saved generation-aware completed identity cannot be presented to them; distinction exists only as a host-side comparison of the generation query (9) against the saved generation (1) before any state-changing presentation, which the frozen sequential host does not perform for the reused slot.
- Limits preserved: the round-1 evidence covers only the sequential natural-reuse sequence (slot 0, cycle 1 -> cycle 9; query also at seed 1000, state-changing probes only seed 7, each in its own process) and makes no concurrent-ABA claim in either direction; no forced address coincidence (existing round-robin pool) and no freed-memory access (pool slot is retained static storage; managed code never dereferences the IntPtr itself). First probe-harness attempt preserved in logs/first-failed-round1/ (harness expectations only; candidate unchanged). No repeated completed-path cycles, GC-overlap, speed/time or mixed-prototype claim is introduced.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-round1-step39.log` was written after the pending packet was built, so it is not among the packet pins; its body binds `source_sha256=af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78` with `RESULT=PASS` (verified by this packaging script). Round-1 files (check-report/scout/evidence report/probe harness/logs) are pinned in the verbatim sections above by their stated sha256 values, all verified at packaging.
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
    ROUND_PINS = {
        "check-report-step39-r1.md": "bd4b1eae34f8f5fd08ff4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b",
        "scout-step39-repeat-stale-token.md": "802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d",
        "repeat-stale-token-natural-reuse-round1.md": "7dccab7417aa3e7c27b85182516811749944156f52d7ea1b39385afdaa339437",
        "logs/round1/round1-summary.log": "f48efebd87337c2152fee6aade854376a9eb3adec5768809e221a48d6e801dac",
        "round1-probehost/Program.cs": "53fb57a460c632f3d7f5bcd6d730ecd1da0f794ed2f0bb27fa8b3e5ba082f3ff",
        "build/librepeat.so": "e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3",
    }
    for rel, expected in ROUND_PINS.items():
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p) or sha(p) != expected:
            errs.append(f"round1 pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-round1-step39.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "RESULT=PASS" not in fl:
        errs.append("round1 freeze copy log does not bind attested pair")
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
    check_text = open(STEP + "/check-report-step39-r1.md", encoding="utf-8").read()
    scout_text = open(STEP + "/scout-step39-repeat-stale-token.md", encoding="utf-8").read()
    ev_text = open(STEP + "/repeat-stale-token-natural-reuse-round1.md", encoding="utf-8").read()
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
        "Packet kind: Step 39 candidate freeze, READY recheck receipt (evidence-round-1 freeze pair attested by primary; dispatch recheck CHECK from this receipt).", 1)
    assert "N=39, r=1, n=1/3" in body
    header = """# CHECK receipt — Step 39 READY recheck (evidence-round-1 freeze pair attested by primary)
READY for independent recheck CHECK: the round-1 freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash, every candidate pin carried in the frozen packet, and the round-1 evidence pins before assembling this receipt (mismatch would hold packaging). Counters N=39/r=1/n=1/3 unchanged (evidence-only round 1 spends no attempt); candidate library unchanged. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    round_pins_text = "\n".join(f"  - {rel} sha256={expected}" for rel, expected in ROUND_PINS.items())
    text = (header + ATTESTATION + "\n\n" + body
            + "\n## Round-1 evidence pins (verified at packaging)\n\n" + round_pins_text + "\n"
            + "\n## Prior CHECK r1 (verbatim)\n\n" + check_text.rstrip() + "\n"
            + "\n## Scout natural-reuse report (verbatim)\n\n" + scout_text.rstrip() + "\n"
            + "\n## Evidence round 1 report (verbatim)\n\n" + ev_text.rstrip() + "\n"
            + LIMITS + "\n<!-- end CHECK handoff -->\n")
    assert text.splitlines()[-1] == endm
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION in text
    assert check_text.rstrip() in text
    assert scout_text.rstrip() in text
    assert ev_text.rstrip() in text
    for s in secs:
        assert s.rstrip() in text, s.splitlines()[0]
    for rel, expected in pins:
        assert expected in text, rel
    for rel, expected in ROUND_PINS.items():
        assert expected in text, rel
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == endm
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} round_pins={len(ROUND_PINS)} coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
