#!/usr/bin/env python3
"""Assemble Step 42 corrective n=2 READY recheck receipt from the frozen
PENDING n=2 packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step42"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step42-n2-pending-attestation.md"
OUT = STEP + "/check-receipt-step42-recheck-n2-ready.md"
PAIR_SHA = "affc35771ac13e2e539ba2694e85eaf00b1bf6bee68d272e27989592a646a6d7"
PAIR_SIZE = 2022141
PACKET_SHA = "891ef7b32ea68adcdf3345f84d9fa0f367d2d0528b22bcf70d3295f3868f931a"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step42-boundary.md"
PLAN_SHA = "928d3f0ca77eaf76c87c7d5062d837918dab96d7af1abfd397d14b7a9ac3ff74"
HEAD = "8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd"
FREEZELOG_SHA = "c1920125dc85c1b425dde511034d4fbc17ae9a9e2ef31d1bf7bbf953535cae5c"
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
ATTESTATION = """PRIMARY ATTESTATION — step-42 corrective-attempt checkpoint pair (N=42/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: affc35771ac13e2e539ba2694e85eaf00b1bf6bee68d272e27989592a646a6d7 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2022141/2022141; mtimes 2026-12-28 04:15:06 +0500 / 04:15:06 +0500.
- Git: ahead 11 (steps 31–41 local commits, not pushed); only status file modified-uncommitted; no step-42 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to affc3577…92a646a6d7, superseding 4da599ad… pair.

Proceed with recheck of step 42 (attempt n=2/3): all affected windows enumerated from saved traces; median strict lower bound corrected to 27,392 (previous 27,393 withdrawn), mark-less windows classified only within the proven scope; numeric inconsistencies in the report fixed; no re-measurement performed. No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen CORRECTIVE Step 42 candidate at N=42/r=1/n=2/3 for RECHECK (first CHECK at n=1 was `not accepted`: 105-GC-PROGRESS-1/2 met, 105-GC-PROGRESS-3 unmet; pinned `check-report-step42-r1.md`). Corrective fixes applied at n=2 (fix 1 for each key, no recurrence recorded yet, recheck pending): (a) `step42-no-mark-classification` (confirmed at n=1) — all 19 native-forced windows without strictly counted marks enumerated in `logs/endpoint-proof-step42.csv` with rigorous upper bound 0 iterations inside the guaranteed inner window (previous-batch final mark before L, next batch start >= R); the n=1 blanket absence wording is withdrawn outside that scoped proof and mapping-width slivers outside inner windows are not established either way. (b) `step42-iteration-bound-endpoints` (unverified at n=1; evidence action round 1, scout observation pinned) — rigorous bound recomputed from saved traces with stamp-gap/final-mark semantics: median corrected 27393 -> **27392** (with-progress 30209 -> 30208), labelled median of per-window rigorous bounds; the single one-mark window has rigorous LB 0 (counted-mark evidence only). n=1 values 27393/30209 appear in this receipt only as labelled withdrawn history. (c) `step42-report-numeric-consistency` (confirmed at n=1) — managed-forced inner quantiles corrected to machine values (p50 472158 ns; n=1 table's 474960 was the outer quantile), per-cell clock maxima corrected (overall event width <=1455 ns, native-forced <=1449 ns), stampcost per-mark units corrected per kernel (native +17.054 ns/mark, managed +15.585 ns/mark). No re-measurement was performed; kernels/timing artifacts/raw traces unchanged by hash; n=1 candidate preserved in `n1-snapshots/`.
- Executor-reported corrected results to judge, not to presume: native forced 425/444 confirmed guaranteed-inner windows with strictly-inside marks (51206 marks, inner duration p50 493454 ns, rigorous iterations-per-pause lower bound median 27392); managed forced negative control 449 windows / 0 marks; no-forced-GC control 0 confirmed windows with Gen0/1/2 deltas 0 over measured loops (observed only) and comparable D=493454 ns intervals at p50 1458 native / 1446 managed marks.
- Limits preserved: no separate transition-overhead claim, no callback/re-entry delay measurement, no batch-crossover claim, no lend/lend mutable, no failure-path claim, no concurrent teardown-safety-under-GC claim, no ABA claim. No-forced-GC control is not presented as no-GC-occurred. No speedup threshold exists in the frozen contract. Results are limited to batch 65536, this host/runtime, and stamped kernels. 105-S2 remains open beyond this series; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step42-n2.log` was written after the pending n=2 packet was built in the same corrective dispatch, so it is not among the packet pins; its current sha256 is `c1920125dc85c1b425dde511034d4fbc17ae9a9e2ef31d1bf7bbf953535cae5c` and its body binds `sha_src=affc35771ac13e2e539ba2694e85eaf00b1bf6bee68d272e27989592a646a6d7` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy scripts `freeze_status42_n2.py` and `copy_checkpoint_freeze42_n2.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready42_n2.py` is likewise post-packet packaging. Portability beyond this host is not established.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step42-n2.log"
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
    old_title = "# CHECK packet — Step 42 corrective n=2 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 42 recheck READY (corrective freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the corrective freeze checkpoint pair by primary.\n"
                  "Ready recheck receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 42 corrective candidate freeze, READY recheck receipt (corrective freeze pair attested by primary; dispatch independent recheck from this receipt).", 1)
    assert "N=42/r=1/n=2/3" in preamble
    header = """# CHECK receipt — Step 42 recheck READY (corrective freeze pair attested by primary)
READY for independent RECHECK: the corrective freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=42/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
