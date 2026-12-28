#!/usr/bin/env python3
"""Assemble Step 54 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step54"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step54-pending-attestation.md"
OUT = STEP + "/check-receipt-step54-ready.md"
PAIR_SHA = "5e52afe88a7bddb1662971a8e75013c1e3e77e110cb6710ca7256528e9a8ec68"
PAIR_SIZE = 2568814
PACKET_SHA = "be28beb112bc31a22057d6cdf2f2a8c310ed8a4fd3f3b5cb2e426a47edd7919f"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step54-boundary.md"
PLAN_SHA = "d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e"
HEAD = "458fbaa457fb2257262860fae98ac72449fd0be1"
FREEZELOG_SHA = "2d79772a7e383f65c5b66548699b4d6c66c8521a4d129ab3b118668f0dccae5d"
FREEZE_SCRIPT_SHA = "6ee90bce218d412ec3904320fa1e8fe7253c36164729ecae634d3913c4f5bd9c"
COPY_SCRIPT_SHA = "8359ede3af6675feb9c1e575d48b9d9a43e5db3b7ab7e91a46093fd46dfd4fec"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
# No MISSING pins in the Step 54 packet (all listed files existed when the
# packet builder ran; verified at packaging below).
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
ATTESTATION = """PRIMARY ATTESTATION — step-54 freeze checkpoint pair (N=54/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 5e52afe88a7bddb1662971a8e75013c1e3e77e110cb6710ca7256528e9a8ec68 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2568814/2568814; mtimes 2026-12-28 07:14:51 +0500 / 07:14:53 +0500.
- Git: ahead 23 (steps 31–53 local commits, not pushed); only status file modified-uncommitted; no step-54 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 5e52afe8…528e9a8ec68, superseding 48b86195… pair.

Proceed with independent CHECK of the frozen step-54 candidate (from saved results: read/write guard refusals after a successful acquire are distinguishable via the separate outcome channel, and successful -11 and -12 are delivered as data; executor checks 183/183 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 54 candidate at N=54/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one executable lend-ABI result — after a successful acquire an ordinary Kolt-generated caller receives a distinguishable read-guard or write-guard refusal outcome, while successful `Int` values `-11` and `-12` remain data. Successor compiler `compiler/kolt_lend_guard.py` leaves the lend subset, guard checks, kernel-internal deny codes (-11/-12) and LINK/kernel traces of Steps 46/50/51/53 unchanged in function and extends the accepted two-channel outcome principle to the kernel boundary: lend kernels (`sharedRead`, `mutableAdd`, new `sharedWriteAttempt`, `readWrongBuf`) carry a synthetic kernel-outcome channel (`i32* %kernel_outcome` in IR, `out int kernelOutcome` at the generated P/Invoke boundary) storing 0 at entry and 2 (read) / 3 (write) in the guard-deny block before returning the kernel-internal -11/-12; every generated `@lend` caller assigns `out int outcome` (0 success / 1 acquire-denied / 2 read-denied / 3 write-denied) on every path, branching only on the acquire token before kernel entry and only on `kernelOutcome` after kernel return (`outcome = kernelOutcome`, `LINK_GUARD_DENIED`, dummy payload 0). Sample `samples/lendguard.kolt` is the accepted Step 53 sample's successor with all prior declarations unchanged plus the two guard-attempt kernels and two ordinary `@lend(shared)` callers `writeGuardCaller`/`readGuardCaller`; `guard/lendguard.c` is byte-identical to Steps 46/53, `guard/kernel_trace.c` adds two entry traces. The handwritten host owns two stable unmanaged buffers (main and other, fixed roles) and holds each conflicting borrow live via the probes; the guard-refusal tokens come from inside the ordinary callers (host calls sharedCaller 5x, mutableCaller 4x, readGuardCaller/writeGuardCaller 1x each; no host-supplied token enters the guard scenarios — not direct probes). This checks guard-before-forbidden-access with both buffers live across overlapping scopes, not freed-memory access and not a multithreaded race.
- LEND-GUARD-1 evidence (judge from saved runs/IR/generated code, no reruns needed): read refusal executed separately through ordinary `readGuardCaller` — `LINK_ENTER` -> guard `LEND_OPEN mode=shared token=9` on the main buffer (acquire succeeds) -> `LINK_KERNEL_ENTER`/`KERNEL_ENTER readWrongBuf` -> guard `LEND_DENY_READ buf=<other> token=9 reason=buf-mismatch` -> `LINK_KERNEL_RETURN result=-11 kernelOutcome=2` -> `LINK_GUARD_DENIED … outcome=2 payload=0` -> `RESULT read_guard_denied outcome=2 payload=0`, with no acquire/write denial in the interval and token 9 released exactly once in `finally` after the denial. Write refusal executed separately through ordinary `writeGuardCaller` — `LEND_OPEN shared token=10` -> `KERNEL_ENTER sharedWriteAttempt delta=7` -> guard `LEND_DENY_WRITE token=10 reason=shared-token` (generated IR checks write permission before evaluating the value argument, so no read masks it) -> `result=-12 kernelOutcome=3` -> `outcome=3`, token 10 released once, no read/acquire denial in the interval. Direct guard probes, acquire-denied outcomes and substituted final statuses are thus excluded by construction and events: one call links borrow issuance, kernel entry, guard decision and receiver outcome. IR order (`lend_check_read`/`lend_check_write` precede the buffer `inttoptr` computation in both guard-attempt kernels) plus unchanged snapshots show the guard rejects before reading/writing.
- LEND-GUARD-2 evidence: success/read-denied/write-denied/acquire-denied are distinguished independently of the numeric successful `Int` — generated callers branch only on the acquire token (pre-kernel) and on `kernelOutcome` (post-kernel); verifier-checked absence of any `-21` literal and any payload comparison (`result ==`/`!=`) in generated C#/IR (and no `-21` load in the IL `sharedCaller` segment; all four IL lend segments show refusal<kernel-enter<guard-denied with the byref `outcome` parameter) shows no numeric value decides the outcome; capability records both code tables (`lend_outcome_codes` 0/1/2/3, `kernel_outcome_codes` 0/2/3) and the contract. Executed distinguishing pairs share the kernel-internal number but differ only by channel: shared success `result=-11 kernelOutcome=0` -> `RESULT shared_success_m11 outcome=0 payload=-11` (computed sum of pattern [-11,0,...] created in this step, snapshot intact) vs read-denied `result=-11 kernelOutcome=2` -> `outcome=2` dummy; mutable success `result=-12 kernelOutcome=0` -> `RESULT mutable_success_m12 outcome=0 payload=-12` (element 0 after in-place delta=+5 on [-17,0,...], snapshot [-12,5,...] at the same address) vs write-denied `result=-12 kernelOutcome=3` -> `outcome=3` dummy. Acquire-denied (`outcome=1` before kernel entry) and computed `-21` successes on both ordinary callers are preserved from Step 53 in the same runs (tokens 1–6).
- LEND-GUARD-3 evidence: denied accesses not performed — main snapshot A is unchanged across the write denial (element 0 still 10, not 17) and the other-buffer snapshot Other is unchanged across the read denial, with both buffers live throughout (owner reuse/free only at the end, free last, no post-free access). Successful shared calls leave snapshots byte-identical (shared never writes); successful mutable calls update the original buffer in place at the held address (A-31, A+5, M12). Every issued token is released exactly once after last use — ordinary callers in `finally` including both guard-denied calls, held control tokens by single `probeRelease` — with opens/closes mutable1/shared2/shared3/shared4/mutable5/mutable6/shared7/mutable8/shared9/shared10/shared11, exactly four guard denies per run (2 acquire + 1 read buf-mismatch + 1 write shared-token), no deny-release, and unissued token 0 never released (no `LINK_RELEASE token=0`). Commands/versions/target/exit codes are recorded in the per-action log headers and `logs/env-*.log`.
- NOT proven and not to be credited: async retired-token discrimination; containment of other exception types; static ownership/borrow-checker guarantees (tokens are guard-table values); concurrent ABA; cleanup under forced GC; freed-memory access (both buffers remain allocated for the whole scenario — guard-before-access is what is shown); exhaustive `Int` enumeration (independence rests on the representation above plus exercised payloads 360/15/-21/-11/-12 as successes and dummy 0 on refusals, not a sweep); `mutableAdd` element-0 return at `len=0` (scenario is len=8 throughout); a multithreaded race (synchronous single process/thread — overlapping lifetimes and in-scope boundary violations only); movable CLR storage/GC behavior; guard scenarios beyond buf-mismatch read and shared-token write. Results are limited to the exercised scenario and environment (successor sample, two stable unmanaged buffers with fixed roles, both acquire-conflict directions, read/write guard refusals, two runs, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify54.py 183/183 PASS exit 0 over saved artifacts (first verifier 179/183 preserved under `logs/first-failed/verify1.log` — verifier-only pair-counting fix over LINK_GUARD_DENIED lines, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step54.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `2d79772a7e383f65c5b66548699b4d6c66c8521a4d129ab3b118668f0dccae5d` and its body binds `sha_src=5e52afe88a7bddb1662971a8e75013c1e3e77e110cb6710ca7256528e9a8ec68` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 54 packet has no MISSING pin; `freeze_status54.py` (sha256 `6ee90bce218d412ec3904320fa1e8fe7253c36164729ecae634d3913c4f5bd9c`) and `copy_checkpoint_freeze54.py` (sha256 `8359ede3af6675feb9c1e575d48b9d9a43e5db3b7ab7e91a46093fd46dfd4fec`) were authored alongside the packet builder but are not packet pins; their current hashes are verified live at packaging and disclosed here. This receipt's own builder `make_ready54.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The one failed verifier run is preserved under `logs/first-failed/verify1.log`; disclosed in the observation.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step54.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status54.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze54.py") != COPY_SCRIPT_SHA:
        errs.append("copy script sha mismatch (disclosed hash stale)")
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
    old_title = "# CHECK packet — Step 54 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 54 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 54 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=54/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready54.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 54 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=54/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
    assert COPY_SCRIPT_SHA in text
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
