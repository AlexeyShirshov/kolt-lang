#!/usr/bin/env python3
"""Assemble Step 38 READY CHECK receipt from the frozen PENDING packet.

Packaging only: verifies the primary-attested freeze pair, frozen packet
and every candidate pin carried in the packet, then re-emits the packet
body (complete check.md + pdca-coder/pdca-dotnet sections + PLAN verbatim,
brief, pins, evidence pointers) under a READY header with the literal
primary attestation. Holds (exit 1, no write) on any mismatch.
Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step38"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step38-pending-attestation.md"
OUT = STEP + "/check-receipt-step38-ready.md"
PAIR_SHA = "5a6bb238261c9f7fd3ca83d3c34c82ccb2395674db72de4489f2f71e15838c4b"
PAIR_SIZE = 1745151
PACKET_SHA = "3ad0ee8aaee05b13ca6450069e1afcad22e2704b9af99ffc0b1caa153ed5fbb1"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step38-boundary.md"
PLAN_SHA = "f51a308e373e05c5d76349c88692f614ee458ffb561a72aa56c13ed6d685c66f"
HEAD = "3d3f70aeffffb5a791ba7bd175c7a718d532781f"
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
ATTESTATION = """PRIMARY ATTESTATION — step-38 freeze checkpoint pair (N=38/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 5a6bb238261c9f7fd3ca83d3c34c82ccb2395674db72de4489f2f71e15838c4b (identical on both copies, primary-computed)
- cmp exit 0; sizes 1745151/1745151; mtimes 2026-12-28 02:26:17 +0500 / 02:26:19 +0500.
- Git: ahead 7 (steps 31–37 local commits, not pushed); only status file modified-uncommitted; no step-38 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 5a6bb238…15838c4b, superseding 9357d9bf… pair.

Proceed with independent CHECK of the frozen step-38 candidate (await-cost comparison on the already-accepted completed vs pending paths — allocations, rooted handles and ABI calls per operation, identical computation and result, no speedup threshold imposed; measurements over 200 processes per series, no reruns during packaging, as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly leaves the means of accounting to DO and proof to CHECK); compiler, bridge and canonical host are byte-identical to the accepted Step 37 candidate and the built library hash is identical to the accepted Step 37 library; only the quiet measurement host (`costhost/Program.cs`) and its two projects are new. The documented subset admits one await per function and one propagated tail-call parent; `task.await()`/`OpaqueTask` and the token layout are prototype syntax, not a language claim.
- Measurement construction limit (accepted envelope, preserved first failure in logs/first-failed-loop/): the accepted bridge supports one token cycle per process (single `g_released_token` guard; live/retired/ownership registries capped at 128 pointer records). A first in-process repeated-loop attempt therefore failed on the harness envelope, not on the measured path (completed exactly 500/1000 token releases per batch; pending OWNERSHIP_RESUME_UNKNOWN after the registry cap). The frozen measurements consequently use exactly one measured operation per fresh process (200 processes per series) after token-free warmup (30 obtains + direct callback calls + dummy ContinueWith + null-token trampoline probe). Judge whether this construction adequately separates operation allocations from warmup/startup; do not credit it as evidence about repeated operations within one process, ABA/token-address reuse, or concurrent operations.
- Added-cost attribution limits: the pending added contribution (median 248 bytes vs the comparable obtain-pending baseline on the same fixture/host/library/boundary) is observed as a whole segment (registration + resume); its internal sub-split between continuation machinery and resume callbacks is explicitly unobserved, not zero (the report's attribution of callback allocation-freeness is inference from the completed series adding 0 over obtain, where the same query/result/release callbacks run). Native figures are requested malloc/calloc bytes (token 88 + frames 40 + 32 = 160/op in await modes, 0 in obtain); allocator rounding/usable size, runtime native allocations (JIT workspace, threadpool) and the stdio buffer size (allocated during warmup, before the snapshot) are unobserved, not zero.
- Instrumentation limits: the quiet host removes the canonical host's per-callback Console string allocations by construction, so reported managed allocations characterize this quiet adapter plus the fixture Task creation, not the printing canonical host (whose added allocations are unobserved, not zero). The accepted bridge still printf+fflushes per entry/exit (native stdio, no managed allocation); its time cost is unmeasured because the criteria concern allocations/handles/crossings, not wall time, and no speedup threshold exists. Idle precise-snapshot deltas were 0 in 778/800 processes and 80..4200 bytes in 22 (runtime background between snapshots); isolated distribution outliers (obtain to 472/560, pending to 608) are reported as recorded, with medians as the robust primary figures.
- Thread-coverage limit: the quiet host does not print the continuation OS TID; off-loop execution of the pending resume segment rests on per-process callback thread-class deltas (3 on loop-owner A, 4 on a pool thread, 200/200) plus the canonical same-library after trace (afterTid != aTid, aAliveAtAfter=1). Distinct pool TIDs earn no migration credit; no ABA, GC-overlap, migration-as-property, mixed-prototype, early/inline-completion or concurrent-operation claim is made. The link step records DT_TEXTREL as in accepted Steps 29–37; portability beyond this host is not established.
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
        "Packet kind: Step 38 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",
        "Packet kind: Step 38 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)
    header = """# CHECK receipt — Step 38 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=38/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
