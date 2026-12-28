#!/usr/bin/env python3
"""Assemble Step 45 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step45"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step45-pending-attestation.md"
OUT = STEP + "/check-receipt-step45-ready.md"
PAIR_SHA = "adfa6574f6ac2be747c9cd5d99c75ec0a4cee6c10dd22f688bff5cfe6d027d12"
PAIR_SIZE = 2159554
PACKET_SHA = "48dd9e716f9cc0b5fb83d7f4ca68a356214276f6f787ec6331dd19f316a244f4"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step45-boundary.md"
PLAN_SHA = "236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2"
HEAD = "b0e56ada0a60f536feee31d1c1eaeedc534a9bf2"
FREEZELOG_SHA = "7b7cd6e7f441fbb68e0691cf7e6b33081e7a5b5193d8678a221a9f7ca1fee0d7"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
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
ATTESTATION = """PRIMARY ATTESTATION — step-45 freeze checkpoint pair (N=45/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: adfa6574f6ac2be747c9cd5d99c75ec0a4cee6c10dd22f688bff5cfe6d027d12 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2159554/2159554; mtimes 2026-12-28 05:10:12 +0500 / 05:10:14 +0500.
- Git: ahead 14 (steps 31–44 local commits, not pushed); only status file modified-uncommitted; no step-45 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to adfa6574…cfe6d027d12, superseding e4acb13e… pair.

Proceed with independent CHECK of the frozen step-45 candidate (batch crossover: resolved difference only for batch0 — +6.197 ns/batch without forced GC and +8.010 with forced GC; all non-zero batch sizes inconclusive, so NO crossover is established in either mode and none must be interpolated; executor checks 35/35 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 45 candidate at N=45/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-CROSSOVER-1..3 over one paired 105-S2 series comparing equivalent allocation-free managed/IL and native-via-ordinary-P/Invoke work across batch sizes 0/16/256/4096/16384/65536, separately with forced blocking GC and without it. Series A (headline): unstamped kernels in one process, IL NoInlining vs ordinary P/Invoke (no SuppressGCTransition anywhere, suppress-typeref-count=0 in both hosts by executed metadata), identical inputs/workload/boundaries (rep start to return, calls/rep 1000000/250000/40000/2000/500/125), 61 reps x 2 runs per path/size/mode (completed verified batches per path 122000000/30500000/4880000/244000/61000/15250), verify IL==PInvoke==Python model (x=1939088510, fnv=17200345779834422467), checkpoint mismatches 0. Executor-reported Delta (native via P/Invoke minus managed/IL, ns per completed verified batch, conservative quartile-difference primary bound): control b0 +6.197 [+6.053,+6.300] resolved+, b16 +0.163 [-0.268,+0.615], b256 +1.168 [-6.605,+9.740], b4096 +6.962 [-218.425,+207.932] (per-run sign flip), b16384 +29.451 [-375.072,+385.787], b65536 +128.544 [-1245.898,+1281.760] (per-run flip) — all non-zero inconclusive; forced b0 +8.010 [+7.698,+8.339] resolved+, b16 -0.343 [-2.756,+1.569], b256 +0.757 [-24.986,+18.286], b4096 -132.707 [-443.737,+217.514], b16384 -513.258 [-1923.622,+688.572], b65536 -4680.120 [-10809.590,+455.412] — all non-zero inconclusive under the primary bound. Secondary sensitivity is reported, not claimed: paired intervals resolve + at b0 both modes, + control b16/b256, - forced b65536 [-7875.372,-2437.036]; seeded bootstrap 95% resolves + control b0/b16 and - forced b4096/b16384/b65536. Zero batch is a call control, not a per-iteration measurement.
- Series B (classification, stamped step42-body kernels, 60 traced runs): actual pauses confirmed (series A forced suspend pairs 3298/3306 == forcedCalls, gen2 deltas in 1450/1464 reps; series B confirmed windows per cell 124..520); per-batch classification overlap/no-overlap by batch interval vs inner/outer windows with progress stamps (native stamps strictly inside windows: 0/0/2/708/11346/60783 probes for batches 0/16/256/4096/16384/65536; managed 0 everywhere); uncertain observed 0 in all runs at event widths <=1752 ns and native-clock widths <=41 ns (direct scan in logs/diag-classify45.log); a GC outside a measured batch is never counted for that batch; control confirmed windows inside measured spans 0 (2 suspend pairs outside spans on small control sizes, recorded). Overlap batch durations (p50 0.52-0.60 ms) are pause-remainder dominated and descriptive class Deltas are inconclusive; series B stamped durations are not the headline Delta (stampcost stamped/unstamped x1.85 at batch16 to x1.05 at >=4096, both paths). Glue series A: Stopwatch pair median 21 ns (n=200000), <=0.168 ns/batch, cancelling within Delta.
- Limits preserved: NO crossover is established in either mode under the primary bound and none must be interpolated (no exact point, no monotonicity assumption, no comparison of incomparable series); no winning threshold exists; this step does not redefine transition overhead (step 44), native progress (step 42) or callback delay (step 43), and establishes no general causal GC effect. No-forced-GC is not presented as no ordinary GC: observed deltas inside measured intervals only (series A control alloc/gen deltas zero over 1464 rep intervals observed; series B control gen deltas zero in measured spans). No full 105-S2 claim, no lend/lend mutable, no eligibility, no failure-path exception containment, no concurrent ABA, no cleanup-safety-under-GC claim. Results limited to this host/runtime/build. 105-S2 remains open beyond this slice; #105 whole is not accepted by this step. Compatibility: backward-compatible, isolated experiment only under .pdca/ (per frozen PLAN; baseline make verify-frontend exit 0, 32 passed at task start, not a full gate).
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step45.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `7b7cd6e7f441fbb68e0691cf7e6b33081e7a5b5193d8678a221a9f7ca1fee0d7` and its body binds `sha_src=adfa6574f6ac2be747c9cd5d99c75ec0a4cee6c10dd22f688bff5cfe6d027d12` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy/packet-builder scripts `freeze_status45.py`, `copy_checkpoint_freeze45.py`, `build_packet45.py` are packaging bookkeeping created after the packet pins were frozen in the packet list itself where listed; this receipt's own builder `make_ready45.py` is likewise post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. Portability beyond this host is not established.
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
    status_pre = sha(STATUS)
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
    for p, want in ORIGINALS:
        if not os.path.isfile(p) or sha(p) != want:
            errs.append(f"original pin mismatch {p}")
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step45.log"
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
    old_title = "# CHECK packet — Step 45 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 45 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 45 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=45/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready45.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 45 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=45/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = header + ATTESTATION + "\n\n" + preamble.lstrip() + orig_block + body + LIMITS + "\n<!-- end CHECK handoff -->\n"
    assert text.splitlines()[-1] == endm
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION in text
    for s in secs:
        assert s.rstrip() in text, s.splitlines()[0]
    for rel, expected in pins:
        assert expected in text, rel
    for p, want in ORIGINALS:
        assert want in text, p
    if sha(STATUS) != status_pre:
        print("HOLD: status changed during packaging", file=sys.stderr)
        return 1
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == endm
    assert sha(STATUS) == PAIR_SHA
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA} status_unchanged=True")
    return 0

if __name__ == "__main__":
    sys.exit(main())
