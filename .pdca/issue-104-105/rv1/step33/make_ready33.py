#!/usr/bin/env python3
"""Assemble Step 33 READY CHECK receipt from the frozen PENDING packet.

Packaging only: verifies the primary-attested freeze pair, frozen packet
and every candidate pin carried in the packet, then re-emits the packet
body (complete check.md + pdca-coder/pdca-dotnet sections + PLAN verbatim,
brief, pins, evidence pointers) under a READY header with the literal
primary attestation. Holds (exit 1, no write) on any mismatch.
Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step33"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step33-pending-attestation.md"
OUT = STEP + "/check-receipt-step33-ready.md"
PAIR_SHA = "b80d96a1e829d3fe9f2c4960450f1b99b651cb84c16f93b4d03683a00f04ea4e"
PAIR_SIZE = 1443915
PACKET_SHA = "6e36509b9d3ce0fc6aa4df03d64610e027e34974f34715db140bd2c598467d5c"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step33-boundary.md"
PLAN_SHA = "11531d6798c16f67d257a0dcb8424b8a60d3e9835a75f013ea4bacdc3799d4ba"
HEAD = "fd42fd405389a8f172eee8d33a83ee6b0423d242"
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
ATTESTATION = """PRIMARY ATTESTATION — step-33 freeze checkpoint pair (N=33/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: b80d96a1e829d3fe9f2c4960450f1b99b651cb84c16f93b4d03683a00f04ea4e (identical on both copies, primary-computed)
- cmp exit 0; sizes 1443915/1443915; mtimes 2026-12-28 01:01:10 +0500 / 01:01:23 +0500.
- Git: ahead 2 (steps 31–32 local commits, not pushed); only status file modified-uncommitted; no step-33 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to b80d96a1…00f04ea4e, superseding d7084fb4… pair.

Proceed with independent CHECK of the frozen step-33 candidate (success/cancellation race after confirmed yield in separate runs with genuinely overlapping attempts on different OS threads: in one run success wins, in another cancellation wins; each run exactly one claim/resume and one terminal outcome; executor checks 167/167 as reported; a simultaneous CAS inside TaskCompletionSource is explicitly NOT claimed). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose how the competition is managed and the ABI outcome representation); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Controlled overlap is exercised in exactly two race regimes (success-intended and cancel-intended, two seeds each) after the proven yield acknowledgement. Overlap is established for the attempts' intervals: the losing attempt had ENTERED on its own OS thread and was active (blocked at a fixture gate inside `Cancel()`'s callback in race-success, or inside `RaceCompletePending` in race-cancel) while the winner's terminal TrySet transition returned, proven by Interlocked seq numbers (both ENTER seqs < winner TRY_RETURN seq < loser TRY_RETURN seq). Simultaneous execution of both CAS instructions inside TaskCompletionSource is explicitly NOT claimed (no hook exists there); TrySet* first-wins semantics give exactly one winner. A sequential second call beginning after termination is excluded by that seq predicate, not merely asserted.
- The terminal representations are the DO-chosen ABI mappings retained from Step 32 (success seed+35 kind=0/code=0/flag=0 with exactly one result extraction; canceled result=-987654322 kind=3 (+72), code=32031 (+76), cancel_flag=1 (+80) only for Status=Canceled with IsCanceled observed on the same task; fault result=-987654321 kind=2 code=31031). They are distinguished by tested runs on the same canonical library/binary (race wins in both directions, sequential cancel regression, fault regression, after success regression).
- Cleanup exactly-once and no concurrent destroy/retired access are asserted only within the tested scenarios: both race threads join before the host's cleanup sequence on loop owner A, the single handle release occurs in the generated winner segment strictly after the winner extract, and retired probes run only after token release. General registry race safety under concurrent release/destroy/teardown is NOT asserted.
- Retired-token refusal is by bridge pointer-value registry: a retired pointer value is refused without dereference, and a newly created live token removes a reused address from the retired registry. The general ABA case (stale pointer aliasing a later live token or racing a later allocation) outside the controlled path is NOT proven.
- Distinct participant TIDs do not prove coroutine migration (continuation-thread execution is an observed consequence of the accepted Step 30 claim protocol; migration proof remains the accepted Step 29 success-completion slice). Cancel at other orderings (before ack, inline), races of callback with release/destroy, late teardown callbacks, GC stress, arbitrary CLR scheduler behaviour, timings and mixed sync prototype are NOT asserted.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main race traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the live reprobe after the terminal outcome is a diagnostic claim-guard probe, not a delivery mechanism; host event waits only observe outcomes after ack/gate and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29-32.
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
        "Packet kind: Step 33 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",
        "Packet kind: Step 33 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)
    header = """# CHECK receipt — Step 33 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=33/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
