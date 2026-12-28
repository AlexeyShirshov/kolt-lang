#!/usr/bin/env python3
"""Assemble Step 30 READY CHECK receipt from the frozen PENDING packet.

Packaging only: verifies the primary-attested freeze pair, frozen packet
and every candidate pin carried in the packet, then re-emits the packet
body (complete check.md + pdca-coder/pdca-dotnet sections + PLAN verbatim,
brief, pins, evidence pointers) under a READY header with the literal
primary attestation. Holds (exit 1, no write) on any mismatch.
Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step30"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step30-pending-attestation.md"
OUT = STEP + "/check-receipt-step30-ready.md"
PAIR_SHA = "4b1851ef56c62ec3af6435882b971e3686b86b88fea80ceedfd7514b7853b90c"
PAIR_SIZE = 1275409
PACKET_SHA = "a51a26366897067dbf42cadc5eddbfef2d771b71a0f4162daad6b21d62678781"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step30-boundary.md"
PLAN_SHA = "3dad7c2635c2e9ca72344926016d53e7fe35ffe480908d19f94f0aace5bb00ab"
HEAD = "23821e10b73408c46caf888862addb9f81aade60"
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
ATTESTATION = """PRIMARY ATTESTATION — step-30 freeze checkpoint pair (N=30/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 4b1851ef56c62ec3af6435882b971e3686b86b88fea80ceedfd7514b7853b90c (identical on both copies, primary-computed)
- cmp exit 0; sizes 1275409/1275409; mtimes 2026-12-28 00:14:44 +0500 / 00:14:53 +0500.
- Git: ahead 2 (steps 28–29 local commits, not pushed); only status file modified-uncommitted; no step-30 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 4b1851ef…53b90c, superseding 47d51734… pair.

Proceed with independent CHECK of the frozen step-30 candidate (CLR handoff orderings — outcome published after yield, before yield, and inline completion during continuation registration — in each ordering the frame resumed exactly once after yield confirmation via the single synchronized claim point; executor checks 241/241 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the route and the handoff boundary); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Exactly three controlled publication orderings are exercised (after ack, before ack with a deferred claim attempt observed before the ack, and inline inside the still-unreturned registration call with the gate completed by the host from within that registration callback on the registering thread). General completion/cancellation/release/destroy races outside these orders, failure and cancellation paths, GC stress/concurrency, arbitrary CLR scheduler behaviour, and measurements are NOT asserted; the claim synchronization argument (seq_cst store/fence/load plus a single seq_cst cmpxchg) is made only for this controlled path.
- Migration is NOT claimed for the early/inline paths (in before/inline runs the ack-path claim resumes on the acknowledging thread; a TID comparison there is not migration evidence). Migration proof remains the accepted Step 29 slice, which this step does not reopen or transfer.
- Retired-token refusal is by bridge pointer-value registry: a retired pointer value is refused without dereference, and a newly created live token removes a reused address from the retired registry. The general ABA case (stale pointer aliasing a later live token) outside the controlled path (no token is allocated between release and the probes) is NOT proven.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `after` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main pending traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the live reprobe after done is a diagnostic claim-guard probe, not a delivery mechanism; host event waits only observe outcomes after gate/ack and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Step 29.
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
        "Packet kind: Step 30 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",
        "Packet kind: Step 30 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)
    header = """# CHECK receipt — Step 30 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=30/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
