#!/usr/bin/env python3
"""Assemble Step 34 READY CHECK receipt from the frozen PENDING packet.

Packaging only: verifies the primary-attested freeze pair, frozen packet
and every candidate pin carried in the packet, then re-emits the packet
body (complete check.md + pdca-coder/pdca-dotnet sections + PLAN verbatim,
brief, pins, evidence pointers) under a READY header with the literal
primary attestation. Holds (exit 1, no write) on any mismatch.
Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step34"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step34-pending-attestation.md"
OUT = STEP + "/check-receipt-step34-ready.md"
PAIR_SHA = "d57706caeda7692a22e34e9c0f6b9e9f3ce60e1beba1b90ed28b30af78f0e15f"
PAIR_SIZE = 1504267
PACKET_SHA = "64b93ddc9069055084a058f6dd0eea422caaffe320427f6d6ffe70b5d918343c"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step34-boundary.md"
PLAN_SHA = "0b38a27f2585d267ff9031dbf5bf98fc8c652adb9cc662399fffb875c114b08c"
HEAD = "3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b"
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
ATTESTATION = """PRIMARY ATTESTATION — step-34 freeze checkpoint pair (N=34/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: d57706caeda7692a22e34e9c0f6b9e9f3ce60e1beba1b90ed28b30af78f0e15f (identical on both copies, primary-computed)
- cmp exit 0; sizes 1504267/1504267; mtimes 2026-12-28 01:17:57 +0500 / 01:17:57 +0500.
- Git: ahead 3 (steps 31–33 local commits, not pushed); only status file modified-uncommitted; no step-34 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to d57706ca…af78f0e15f, superseding 39782d51… pair.

Proceed with independent CHECK of the frozen step-34 candidate (actual late callback: after teardown the same CLR Task completed and invoked the previously registered continuation; it was rejected at the retired stage before dereferencing freed state, with no resume and no repeated destroy; executor checks 202/202 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the lifecycle implementation and synchronization protocol); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Only the ordered sequence is exercised: confirmed yield -> teardown on loop-owner A while the same Task is still `WaitingForActivation` -> only then terminal completion of the same Task -> actual invocation of the earlier registered continuation on a CLR pool thread. No simultaneous teardown/callback race, release/destroy race, ABA, forced GC, concurrent completions, timings or mixed synchronous prototype is claimed. The `HOST_LATE_GATE_COMPLETED` print on A may precede or follow the pool continuation's ENTER print in stdout (concurrent prints); the credited causal order is teardown-complete and completing-gate request strictly before continuation ENTER, as checked by indices.
- Destroying the suspended child/parent frames in teardown resumes nothing (bridge extract/release counters unchanged at destroys, observed in traces); cleanup exactly-once and no access to destroyed state are asserted only within this ordered scenario. General concurrent destroy/retired safety is NOT asserted.
- The late outcome is the DO-chosen retired refusal (`result=none_retired`, trampoline `-2147483648`, claim snapshot 0 before/after), distinct from the retained live terminal mappings (success seed+35 kind=0; fault -987654321 kind=2/code=31031; canceled -987654322 kind=3/code=32031) which remain proven by same-library regression runs for still-live operations. No second terminal outcome is produced for the destroyed coroutine.
- Callback-needed data separation: retired refusal reads only the bridge static retired registry (pointer value + claim/result snapshot taken at release) and the managed continuation closure (captured handle/taskId/token values plus the antecedent Task object delivered at invocation), both of which outlive the freed 88-byte token allocation and destroyed frames in this ordered scenario; no new token is created between release and callback (`bridgeTokenCreate=1`), so no address reuse intervenes. The general ABA case (stale pointer aliasing a later live token or racing a later allocation) outside the controlled path is NOT proven. The Task object itself necessarily remains owned by the fixture TCS until the late completion; what teardown releases is the operation frame/token and the adapter `GCHandle`/table root (`liveRoots=0` observed).
- GC behaviour while suspended is not stressed: the Task is rooted by a Normal `GCHandle` until teardown release exactly as in Steps 28-33 (the obtain control's forced GC is not a suspend-GC proof for the late path); arbitrary CLR scheduler behaviour beyond the observed pool delivery is NOT asserted.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main late traces plus pre-/post-lowering IR and the preserved failed dev attempts recorded in the observation.
- One token/handle cycle per process in this prototype; the second token/handle release attempts after the late callback are diagnostic pointer-value no-ops (ret=0), not a delivery mechanism; host waits only observe the actual continuation's retired classification and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29-33.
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
        "Packet kind: Step 34 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",
        "Packet kind: Step 34 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)
    header = """# CHECK receipt — Step 34 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=34/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
