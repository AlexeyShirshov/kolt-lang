#!/usr/bin/env python3
"""Assemble Step 50 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step50"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step50-pending-attestation.md"
OUT = STEP + "/check-receipt-step50-ready.md"
PAIR_SHA = "9366426b45043af196c69d8d1b3beedbc07386c840384b9c853cd1bf2df59cb6"
PAIR_SIZE = 2380016
PACKET_SHA = "405941822d3caf4ddebbad2ca3688c5ae920172d7b6883bf8e4d2df79c1a61e9"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step50-boundary.md"
PLAN_SHA = "0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86"
HEAD = "21aa14fbe64e5bdd21ba8519b5a327b1c47e5c91"
FREEZELOG_SHA = "4ad29a906b94f46e91a9920687f496b95f2299d295c06a83386dd0ceec1d9c45"
FREEZE_SCRIPT_SHA = "3fdb3013e7753865b218e4ffcb7ceabdfed40d42fcdcfaba3833c8ca51deef65"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
# No MISSING pins in the Step 50 packet (freeze/copy scripts existed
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
ATTESTATION = """PRIMARY ATTESTATION — step-50 freeze checkpoint pair (N=50/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 9366426b45043af196c69d8d1b3beedbc07386c840384b9c853cd1bf2df59cb6 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2380016/2380016; mtimes 2026-12-28 06:23:50 +0500 / 06:23:53 +0500.
- Git: ahead 19 (steps 31–49 local commits, not pushed); only status file modified-uncommitted; no step-50 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 9366426b…cd1bf2df59cb6, superseding d906f600… pair.

Proceed with independent CHECK of the frozen step-50 candidate (ordinary mutableCaller under a held shared borrow refused via guard -21 with no kernel launch and no buffer change; after shared-scope closure the same caller successfully updated the buffer; executor checks 86/86 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 50 candidate at N=50/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one reproducible refusal of the ordinary Kolt-generated mutable caller while a shared borrow is active on the same unmanaged buffer, exercised through the path from the ordinary call to refusal at the acquire boundary — not a repetition of the direct guard probe credited in Step 46. The sample `samples/lendbuf.kolt` is byte-identical to the accepted Step 46 sample (`@lend(mutable) @managed mutableCaller` -> `@native mutableAdd`); successor compiler `compiler/kolt_denied.py` leaves the lend subset, guard checks and deny codes (-11/-12/-21) unchanged and adds only execution traces (`LINK_*` in generated callers, `KERNEL_ENTER` at `mutableAdd` entry via `guard/kernel_trace.c`); `guard/lendguard.c` is byte-identical to Step 46. The handwritten host only owns the buffer and holds the shared scope live (shared token 1 via `probeAcquireShared`); it never calls `probeAcquireMutable` — the conflicting acquire is issued inside the ordinary generated caller. No production ownership syntax/FIR implementation is built or required.
- ACQUIRE-DENIED-1 evidence (judge from sources/IR/IL + saved traces, no reruns needed): capability/IR/generated source show the ordinary `mutableCaller` (`@lend(mutable)` -> `mutableAdd`) acquiring before access; IL shows `LINK_REFUSAL` trace then `ldc.i4.s -21` (IL_00ef) with the kernel-enter trace/call only in the `try` that follows a successful acquire (IL_0104). In both runs (fresh processes, host CHECK 12/12, exit 0), one buffer address appears across all host snapshots and guard/kernel `buf` fields; the trace order is `SHARED_SCOPE_HELD token=1` -> `LINK_ENTER caller=mutableCaller buf=<same> delta=100` -> guard `LEND_DENY_ACQUIRE mode=mutable reason=borrow-active` -> `LINK_ACQUIRE token=0` -> executed `LINK_REFUSAL code=-21 kernelLaunched=false tokenReleased=false` -> `RESULT mutable_caller_denied=-21`. This distinguishes an executed ordinary-caller refusal from a direct probe: host source contains no `probeAcquireMutable(` call, the packet carries exactly one guard deny per run, and it occurs between the ordinary caller's entry and refusal traces on the same buffer/scope.
- ACQUIRE-DENIED-2 evidence: the refusal branch returns -21 before the kernel in generated source and IL; in execution, while the shared scope is held there is no `LINK_KERNEL_ENTER target=mutableAdd`, no `KERNEL_ENTER mutableAdd` (IR emits that trace at `mutableAdd` entry, before the guard write-check) and no mutable token opened, and the owner snapshot after the attempt is byte-identical to init `[10,20,30,40,50,60,70,80]`. Exactly one `LINK_KERNEL_ENTER`/`KERNEL_ENTER mutableAdd` pair occurs in each whole run, after shared closure. The guard call through the ABI (`LEND_DENY_ACQUIRE`) is thus distinguished from kernel entry; -21 alone is not the proof. Outcomes are distinguishable on the exercised values (-21 refusal vs success count 8 vs deny codes -11/-12 in capability/IR).
- ACQUIRE-DENIED-3 evidence: the failed attempt does not terminate/release the held shared borrow — same-token `probeRead` after the denial returns 360 with the snapshot unchanged and no `LEND_CLOSE token=1` before the normal release; the shared scope then closes normally exactly once (`probeRelease` -> 1, `SHARED_SCOPE_CLOSED`). The same ordinary `mutableCaller` then opens mutable token 2, launches `mutableAdd` exactly once, returns 8, releases token 2 exactly once in `finally` (`LINK_RELEASE released=1`), and the owner sees init+100 `[110,...,180]` at the same address (in-place; the kernel returns only the count, not the buffer); `sharedCaller` control rereads 1160 with token 3. Opens/closes are shared1/mutable2/shared3; the unissued token 0 is never released (no `LINK_RELEASE token=0`, no deny-release events, `LINK_REFUSAL tokenReleased=false` executed) — acquired resources released exactly once, never-issued token not released.
- NOT proven and not to be credited: the reverse conflict direction through an ordinary caller (shared caller under a held mutable borrow); sentinel non-collision for `-21` over the full `Int` range (distinguishability shown only against the exercised success/deny outcomes); static ownership/borrow-checker guarantees (tokens are guard-table values; code outside the generated intrinsics is not gated by this scenario); containment of other exceptions; concurrent ABA; cleanup under forced GC; production ownership syntax/FIR implementation; movable CLR storage/GC behavior. Results are limited to the exercised scenario and environment (byte-identical Step 46 sample, one stable unmanaged buffer, held shared->mutable direction, delta=100, synchronous single process/thread, two runs, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify50.py 86/86 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step50.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `4ad29a906b94f46e91a9920687f496b95f2299d295c06a83386dd0ceec1d9c45` and its body binds `sha_src=9366426b45043af196c69d8d1b3beedbc07386c840384b9c853cd1bf2df59cb6` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 50 packet has no MISSING pin: `freeze_status50.py` and `copy_checkpoint_freeze50.py` existed before the packet builder ran and their packet pins (`3fdb3013e7753865b218e4ffcb7ceabdfed40d42fcdcfaba3833c8ca51deef65` for the freeze script) are verified live below as part of all packet pins. This receipt's own builder `make_ready50.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The one preserved failed run is the first verifier invocation (`logs/first-failed/verify1.log`, 73/89 — verifier-only bugs, candidate unchanged; the runner passed on its first attempt); it is pinned in the packet and disclosed in the observation.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step50.log"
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
    old_title = "# CHECK packet — Step 50 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 50 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 50 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=50/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready50.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 50 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=50/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
