#!/usr/bin/env python3
"""Assemble Step 51 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step51"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step51-pending-attestation.md"
OUT = STEP + "/check-receipt-step51-ready.md"
PAIR_SHA = "dfdc7cbe3c062600c250f522ee2ab18641bd9228b2092b876e10d55ef356116a"
PAIR_SIZE = 2423712
PACKET_SHA = "2619606b6f85ed1ffd9393a89c653a1d96e08e20eb6f541f210b892061b6ed82"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step51-boundary.md"
PLAN_SHA = "4624be470faecf72d90aa84cbec9a47617ccc373ed3a727fff7167535b20a19f"
HEAD = "1429a104f7991fd45bdd5399cbbeab197043659d"
FREEZELOG_SHA = "182143fa2155a4848662c74afb8bca7dc92a0cacc91cd1855702b40e099ed2ba"
FREEZE_SCRIPT_SHA = "53acb75a6200e0ae1e025059aa3d3104e9e92cd90a81f11dd4d0b4fa32074d83"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
# No MISSING pins in the Step 51 packet (freeze/copy scripts existed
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
ATTESTATION = """PRIMARY ATTESTATION — step-51 freeze checkpoint pair (N=51/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: dfdc7cbe3c062600c250f522ee2ab18641bd9228b2092b876e10d55ef356116a (identical on both copies, primary-computed)
- cmp exit 0; sizes 2423712/2423712; mtimes 2026-12-28 06:34:09 +0500 / 06:34:12 +0500.
- Git: ahead 20 (steps 31–50 local commits, not pushed); only status file modified-uncommitted; no step-51 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to dfdc7cbe…356116a, superseding 2be26da1… pair.

Proceed with independent CHECK of the frozen step-51 candidate (reverse conflict direction: ordinary sharedCaller under an active mutable borrow executed the -21 refusal branch without launching the shared kernel; after mutable-scope closure the same caller successfully read the buffer; executor checks 95/95 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 51 candidate at N=51/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one reproducible reverse conflict — the ordinary Kolt-generated `sharedCaller` is refused on the same unmanaged buffer while an exclusive mutable borrow is active, executing its own acquire-denied branch, after the mutable scope closes lawfully the same caller reads the expected data. The sample `samples/lendbuf.kolt` is byte-identical to the accepted Step 46 sample (`@lend(shared) @managed sharedCaller` -> `@native sharedRead`); successor compiler `compiler/kolt_reverse.py` leaves the lend subset, guard checks and deny codes (-11/-12/-21) unchanged, keeps the Step 50 `LINK_*` caller traces and adds only execution traces at kernel entries (`KERNEL_ENTER` at `sharedRead` entry beside the existing `mutableAdd` trace, via `guard/kernel_trace.c`); `guard/lendguard.c` is byte-identical to Step 46. The handwritten host only owns the buffer and holds the mutable scope live (mutable token 1 via `probeAcquireMutable`); it never calls the shared-acquire probe — the conflicting acquire is issued inside the ordinary generated caller. No production ownership syntax/FIR implementation is built or required. This checks overlapping borrow lifetimes, not a multithreaded race.
- REVERSE-DENIED-1 evidence (judge from sources/IR/IL + saved traces, no reruns needed): capability/IR/generated source show the ordinary `sharedCaller` (`@lend(shared)` -> `sharedRead`) acquiring before access; IL shows `LINK_REFUSAL` trace then `ldc.i4.s -21` (IL_00db) with the kernel-enter trace/call only in the `try` that follows a successful acquire (IL_00f0). In both runs (fresh processes, host CHECK 11/11, exit 0), one buffer address appears across all host snapshots and guard/kernel `buf` fields; the trace order is `MUTABLE_SCOPE_HELD token=1` -> `LINK_ENTER caller=sharedCaller buf=<same> len=8` -> guard `LEND_DENY_ACQUIRE mode=shared reason=mutable-active` -> `LINK_ACQUIRE token=0` -> executed `LINK_REFUSAL code=-21 kernelLaunched=false tokenReleased=false` -> `RESULT shared_caller_denied=-21`. This distinguishes an executed ordinary-caller refusal from a direct probe: host source contains no shared-acquire probe call, the packet carries exactly one guard deny per run, and it occurs between the ordinary caller's entry and refusal traces on the same buffer/scope.
- REVERSE-DENIED-2 evidence: the refusal branch returns -21 before the kernel in generated source and IL; in execution, while the mutable scope is held there is no `LINK_KERNEL_ENTER caller=sharedCaller`, no `KERNEL_ENTER sharedRead` (IR emits that trace at `sharedRead` entry, before the guard read-check) and no shared token opened, and the owner snapshot after the attempt is byte-identical to init `[10,20,30,40,50,60,70,80]`. Exactly one `LINK_KERNEL_ENTER`/`KERNEL_ENTER sharedRead` pair occurs in each whole run, after mutable closure. The guard call through the ABI (`LEND_DENY_ACQUIRE`) is thus distinguished from kernel entry — calling the guard itself does not count as kernel entry, and -21 alone is not the proof. Outcomes are distinguishable on the exercised values (-21 refusal vs success sum 360 vs deny codes -11/-12 in capability/IR).
- REVERSE-DENIED-3 evidence: the refusal does not close the active mutable scope or release its token — same-token zero-delta `probeWrite` after the denial returns 8 with the sole `KERNEL_ENTER mutableAdd token=1 delta=0` in the run (token still active and still mutable-mode; snapshot unchanged; no `LEND_CLOSE token=1` before the normal release); the mutable scope then closes lawfully exactly once (`probeRelease` -> 1, `MUTABLE_SCOPE_CLOSED`). The same ordinary `sharedCaller` then opens shared token 2, launches `sharedRead` exactly once, returns 360, releases token 2 exactly once in `finally` (`LINK_RELEASE released=1`), and the owner snapshot at the same address still shows init (successful read of the expected data). Opens/closes are mutable1/shared2; the unissued token 0 is never released (no `LINK_RELEASE token=0`, no deny-release events, `LINK_REFUSAL tokenReleased=false` executed) — actually acquired resources released exactly once, unissued shared token not released.
- NOT proven and not to be credited: uniqueness of `-21` over the full `Int` range (distinguishability shown only against the exercised success/deny outcomes); general exception containment; static ownership/borrow-checker guarantees (tokens are guard-table values; code outside the generated intrinsics is not gated by this scenario); concurrent ABA; cleanup under forced GC; a multithreaded race (scenario is synchronous single process/thread — overlapping lifetimes only); production ownership syntax/FIR implementation; movable CLR storage/GC behavior. Results are limited to the exercised scenario and environment (byte-identical Step 46 sample, one stable unmanaged buffer, held mutable->shared direction, two runs, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify51.py 95/95 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step51.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `182143fa2155a4848662c74afb8bca7dc92a0cacc91cd1855702b40e099ed2ba` and its body binds `sha_src=dfdc7cbe3c062600c250f522ee2ab18641bd9228b2092b876e10d55ef356116a` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 51 packet has no MISSING pin: `freeze_status51.py` and `copy_checkpoint_freeze51.py` existed before the packet builder ran and their packet pins (`53acb75a6200e0ae1e025059aa3d3104e9e92cd90a81f11dd4d0b4fa32074d83` for the freeze script) are verified live below as part of all packet pins. This receipt's own builder `make_ready51.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. There are no failed runs to preserve in this step (runner and verifier passed on their first attempts); disclosed in the observation.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step51.log"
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
    old_title = "# CHECK packet — Step 51 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 51 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 51 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=51/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready51.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 51 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=51/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
