#!/usr/bin/env python3
"""Assemble Step 52 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step52"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step52-pending-attestation.md"
OUT = STEP + "/check-receipt-step52-ready.md"
PAIR_SHA = "4a6a988ee54c2cd1c239e7bcd9ffdd2f2788d52d497e0eba5e9647d3805ae1b7"
PAIR_SIZE = 2470292
PACKET_SHA = "b768a7f6ece9498b9ad3a5357ce7cb9f011ef7abe783351d0f0139085918c930"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step52-boundary.md"
PLAN_SHA = "0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16"
HEAD = "6cadaabeaa2047fdda4be02d4378d018bb59565a"
FREEZELOG_SHA = "a0592e1b1b433a578dd43886149bef02e752e8508ad3be76d0947a1d205e451c"
FREEZE_SCRIPT_SHA = "51763351c428bdd9cffc8faa281527ba03cab33021a79fab15bbbf5fec1ef15e"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
# No MISSING pins in the Step 52 packet (freeze/copy scripts existed
# before the packet was built; verified at packaging below).
MISSING_PINS = {}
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
ATTESTATION = """PRIMARY ATTESTATION — step-52 freeze checkpoint pair (N=52/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 4a6a988ee54c2cd1c239e7bcd9ffdd2f2788d52d497e0eba5e9647d3805ae1b7 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2470292/2470292; mtimes 2026-12-28 06:48:04 +0500 / 06:48:04 +0500.
- Git: ahead 21 (steps 31–51 local commits, not pushed); only status file modified-uncommitted; no step-52 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 4a6a988e…805ae1b7, superseding ab6a0655… pair.

Proceed with independent CHECK of the frozen step-52 candidate (two-channel outcome ABI: successful -2147483647 and -2147483648 pass as payload data on BOTH boundaries, while fault and missing-callback on the same protocol yield distinguishable refusals without unwinding; executor checks 174/174 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 52 candidate at N=52/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one unambiguous outcome boundary for the mixed synchronous Kolt call — success with an arbitrary Int payload is distinguishable from callback-fault and missing-callback independently of the successful numeric value, on both checked boundaries (reverse callback into native, final native return into the managed caller). The sample `samples/outcomesync.kolt` is the identity-kernel variant of the accepted Step 40/49 sample (`@native kernel { val mid = SyncProbe.Adjust(seed); return mid }`, `@managed managedCaller { return kernel(seed) }`); the adapter-route shape, eligibility rule 105-S4, parser and metadata binding are unchanged from Step 49 in successor compiler `compiler/kolt_outcome_native.py`. Step 52 scope is the reverse callback and final return only; the lend -21 ABI is not redefined in this slice.
- ABI-OUTCOME-1 evidence (judge from contract/IR/generated source/IL + saved traces): outcome code (0=success/1=callback-fault/2=missing-callback) and Int payload travel in SEPARATE channels on both boundaries — the callback delegate returns the code and writes payload via `out int`, the generated stub returns code 2 itself before any call on a null pointer, the kernel is `void(seed, code_out*, payload_out*)` storing code+payload, and the generated caller branches only on `outcomeCode`. IR shows the stub branching on `code == 0`, the kernel comparing its code with 2 (missing) then 0 (success) and storing 2/propagated/0, and the generated caller checking missing before fault before success; neither IR nor generated C# contains -2147483647/-2147483648 literals, and no comparison applies to the payload — so every Int in the full range is a permitted successful payload and former sentinel values are not excluded to hide ambiguity. Discrimination follows from this representation, not from exercised values; exhaustive Int enumeration is not claimed or required.
- ABI-OUTCOME-2 evidence: in fresh-process real runs of this candidate, successful -2147483647 (seed -2147483648, fixture `*3+1` wrap) and successful -2147483648 (seed -715827883) each pass as data at BOTH boundaries with full same-call linkage — `FIXTURE_ADJUST_RETURN` payload -> `CALLBACK_ADAPTER_RETURN outcome=0 payload` -> stub stage 11 value -> kernel stages 2/3 -> `LINK5_MANAGED_CALLER_RETURN outcome=0 payload` -> `LOADER_RETURN payload` (single pid/osTid, invocation=1) — distinguishing delivered success payloads from false refusals and from any host-canned value (the value is computed by the fixture body and traced independently at adapter, stub, kernel, generated caller and loader; ordinary seed 7 -> 22 shows the chain computes rather than echoing the seed). Prior step seeds are not relied on.
- ABI-OUTCOME-3 evidence: on the same outcome protocol, registered seed 13 executes a real controlled `InvalidOperationException` from the fixture body, caught only inside the generated adapter on the managed side (outcome 1, dummy payload 0, stub/kernel stages 12/13, exactly one `MixedFaultException` thrown by the generated caller after the native call normally returned, would-be 40 not delivered, no success stages) and the unregistered-callback control (host creates no delegate/handle and calls no setter yet still invokes the generated caller; stub stage 14 before any call, outcome 2, exactly one `MixedMissingCallbackException`, adapter/fixture invocations 0, would-be 22 and -2147483648 not delivered) produce the two corresponding refusals, not a successful Int. The discriminating pair — the same would-be -2147483648 delivered with outcome 0 when registered and refused with outcome 2 when missing — shows discrimination is by code channel, not value. There is no managed unwinding through the C ABI (the exception never leaves the managed adapter; only the i32 code and out-payload cross, and both refusals are thrown after `nativeReturned=true` in trace order); actually acquired resources are released exactly once (registered handle acquired before the call, registration cleared then freed once after LINK5 before RESULT; missing mode acquires nothing and releases nothing).
- NOT proven and not to be credited: lend `-21` discrimination (outside this slice; Step 51 did not establish whole-Int -21 uniqueness); containment of exception types other than the controlled `InvalidOperationException` (narrow catch only); async retired-token paths; concurrent ABA; cleanup under forced GC; static ownership guarantees; exhaustive enumeration of every Int (representation property is shown in contract/IR/IL, runs exercise the former conflicting values). Results are limited to the exercised scenario and environment (identity-kernel sample, one bound adapter, synchronous single process/thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify52.py 174/174 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step52.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `a0592e1b1b433a578dd43886149bef02e752e8508ad3be76d0947a1d205e451c` and its body binds `sha_src=4a6a988ee54c2cd1c239e7bcd9ffdd2f2788d52d497e0eba5e9647d3805ae1b7` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 52 packet has no MISSING pin: `freeze_status52.py` and `copy_checkpoint_freeze52.py` existed before the packet builder ran and their packet pins are verified live below as part of all packet pins. This receipt's own builder `make_ready52.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. Failed runs preserved: runner1 (inspector csproj name in runner), runner2 (LLVM typed-pointer in emitted IR), verify1 (173/174, verifier-only global-search bug) — all under `logs/first-failed/`, disclosed in the observation.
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
    if re.search(r"^- \S+ MISSING$", packet, re.M):
        errs.append("packet carries an unexpected MISSING pin")
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
    if len(pins) < 12:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step52.log"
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
    old_title = "# CHECK packet — Step 52 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 52 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 52 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=52/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready52.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 52 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=52/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
    assert FREEZE_SCRIPT_SHA in text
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
