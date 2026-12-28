#!/usr/bin/env python3
"""Assemble Step 53 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step53"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step53-pending-attestation.md"
OUT = STEP + "/check-receipt-step53-ready.md"
PAIR_SHA = "5e4319e027de5b4ea2c5628f5d7301905a70d2252bfe7f53a0812269898b8508"
PAIR_SIZE = 2519073
PACKET_SHA = "dbade878b6a9783a7813803bbde353c7a82d67cb23b6f0bd5881f4a3974561e3"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step53-boundary.md"
PLAN_SHA = "237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698"
HEAD = "1b1ce0c765e951dd3af8ae78e82e29e76efbcece"
FREEZELOG_SHA = "fb5fafcd711d9096023198d7d89ae963322ee9da84997b74729e65dd8d7cd994"
FREEZE_SCRIPT_SHA = "7a416c080a324f75461cfa9b9cfeb3f588d110ee490806ac113bc86f82685d32"
COPY_SCRIPT_SHA = "c0275014abad897fae56dbae88e13f6b36fadec6066ccd199bf59388a53acada"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
# No MISSING pins in the Step 53 packet (all listed files existed when the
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
ATTESTATION = """PRIMARY ATTESTATION — step-53 freeze checkpoint pair (N=53/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 5e4319e027de5b4ea2c5628f5d7301905a70d2252bfe7f53a0812269898b8508 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2519073/2519073; mtimes 2026-12-28 06:59:56 +0500 / 06:59:59 +0500.
- Git: ahead 22 (steps 31–52 local commits, not pushed); only status file modified-uncommitted; no step-53 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 5e4319e0…9898b8508, superseding 18639d19… pair.

Proceed with independent CHECK of the frozen step-53 candidate (separate outcome channel for lend: success vs acquire-denied distinguished independently of payload — computed -21 delivered as success by BOTH ordinary callers, refusals occur before the kernel under incompatible borrows; executor checks 116/116 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 53 candidate at N=53/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one unambiguous return contract for the ordinary Kolt-generated `sharedCaller`/`mutableCaller` — acquire refusal is distinguishable from a successful `Int` even when the successful computation yields `-21`, because the generated managed boundary carries the outcome on a separate `out int outcome` channel (0=success, 1=acquire-denied, assigned on every path; payload meaningful only on success, dummy 0 on refusal) and the caller branches only on the acquire token. Successor compiler `compiler/kolt_lend_outcome.py` leaves the lend subset, guard checks, kernel deny codes (-11/-12) and LINK/kernel traces of Steps 46/50/51 unchanged and removes the former `-21` payload-sentinel branch entirely; sample `samples/lendoutcome.kolt` is the accepted Step 46 sample's successor with one change — `mutableAdd` returns element 0 after the in-place update instead of the loop count, so a computed payload `-21` is reachable (the former count return could never yield it); `sharedRead` (sum) is unchanged; `guard/lendguard.c` is byte-identical to Step 46. The handwritten host only owns one stable unmanaged buffer and holds each conflicting borrow live via the probes; each conflicting acquire is issued inside the ordinary generated caller (host calls each ordinary caller exactly 3x: denied / ordinary success / computed -21 success). No production ownership syntax/FIR implementation is built or required. This checks overlapping borrow lifetimes, not a multithreaded race.
- LEND-OUTCOME-1 evidence (judge from sources/IR/IL + capability, no reruns needed): generated C# signatures are `sharedCaller(long buf, int len, out int outcome)` and `mutableCaller(long buf, int len, int delta, out int outcome)`; in both bodies the refusal path assigns `outcome = 1;`, emits `LINK_REFUSAL … outcome=1 payload=0 kernelLaunched=false tokenReleased=false` and returns the dummy `0` before the `try`/kernel, while the success path assigns `outcome = 0;` after the kernel call and returns the kernel payload unchanged. Capability records `lend_outcome_codes {success:0, acquire_denied:1}`, kernel deny codes `-11`/`-12` only (no managed payload sentinel), and the no-payload-comparison contract. Verifier-checked absence of any `-21` literal and of `result ==`/`result !=` payload comparisons in generated C#/IR (and no `-21` load in the IL `sharedCaller` segment; both IL segments show refusal<kernel-enter with the byref `outcome` parameter) shows `-21` is permitted data, not a renamed sentinel: the decision follows from the representation over the whole `Int` range, corroborated by exercised successes with payloads 360/15/10/-21 at outcome=0 and refusals at outcome=1.
- LEND-OUTCOME-2 evidence: in both runs (fresh processes, host CHECK 27/27, exit 0, one buffer address across all host/guard/kernel events) the computed `-21` is delivered as SUCCESS with a valid borrow in this step on BOTH ordinary callers — shared: sum of owner pattern B `[-21,0,0,0,0,0,0,0]` via `LINK_KERNEL_RETURN result=-21 outcome=0`, `RESULT shared_success_m21 outcome=0 payload=-21`; mutable: element 0 after `delta=-31` on pattern A via `LINK_KERNEL_RETURN result=-21 outcome=0`, `RESULT mutable_success_m21 outcome=0 payload=-21`, snapshot `[-21,-11,-1,9,19,29,39,49]` in place at the same address. The same ordinary callers deliver acquire-denied BEFORE kernel entry under incompatible borrows: held mutable token 1 -> shared `LINK_ENTER` -> guard `LEND_DENY_ACQUIRE mode=shared reason=mutable-active` -> `LINK_ACQUIRE token=0` -> `outcome=1` refusal -> `RESULT shared_caller_denied outcome=1 payload=0`, with no `LINK_KERNEL_ENTER`/`KERNEL_ENTER sharedRead` and no shared token issued in the held interval; held shared token 4 -> mutable(`delta=100`) symmetrically (`mode=mutable reason=borrow-active`, no mutable kernel/issue, snapshot unchanged). The receiver discriminating pair is explicit in RESULT lines: `outcome=0 payload=-21` (success data) vs `outcome=1 payload=0` dummy (refusal).
- LEND-OUTCOME-3 evidence: successful shared calls leave owner snapshots byte-identical (shared never writes: A after 360, B after -21); successful mutable calls update the original buffer in place at the same address (A-31 after delta=-31, A+5 after delta=5; kernel returns no buffer). Refusals neither close/release the other party's active borrow nor issue a new one: after the shared refusal the same held mutable token still performs a zero-delta probe write returning 10 (sole `KERNEL_ENTER mutableAdd token=1 delta=0`, snapshot unchanged, no `LEND_CLOSE` before its lawful single `probeRelease`); after the mutable refusal the same held shared token still reads -21 (pattern B sum, snapshot unchanged), then closes lawfully exactly once. Opens/closes are mutable1/shared2/shared3/shared4/mutable5/mutable6; each successful ordinary caller releases its acquired token exactly once in `finally` (`LINK_RELEASE released=1`), held tokens by single probeRelease, and unissued token 0 is never released (no `LINK_RELEASE token=0`, no deny-release events; refusal traces carry `tokenReleased=false`). Commands/versions/target/exit codes are recorded in the per-action log headers and `logs/env-*.log`.
- NOT proven and not to be credited: discrimination of the other lend guard deny codes (`-11`/`-12` are kernel-internal after entry; the outcome contract does not change or claim them); async outcome/retired-token discrimination; containment of other exception types; static ownership/borrow-checker guarantees (tokens are guard-table values); concurrent ABA; cleanup under forced GC; exhaustive `Int` enumeration (independence rests on the representation above plus exercised payloads, not a sweep); `mutableAdd` element-0 return at `len=0` (scenario is len=8 throughout); a multithreaded race (synchronous single process/thread — overlapping lifetimes only); movable CLR storage/GC behavior. Results are limited to the exercised scenario and environment (successor sample, one stable unmanaged buffer, both conflict directions, two runs, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify53.py 116/116 PASS exit 0 over saved artifacts (first verifier 113/116 preserved under `logs/first-failed/verify1.log` — verifier-only order/trajectory-exclusion fixes, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step53.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `fb5fafcd711d9096023198d7d89ae963322ee9da84997b74729e65dd8d7cd994` and its body binds `sha_src=5e4319e027de5b4ea2c5628f5d7301905a70d2252bfe7f53a0812269898b8508` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 53 packet has no MISSING pin; `freeze_status53.py` (sha256 `7a416c080a324f75461cfa9b9cfeb3f588d110ee490806ac113bc86f82685d32`) and `copy_checkpoint_freeze53.py` (sha256 `c0275014abad897fae56dbae88e13f6b36fadec6066ccd199bf59388a53acada`) were authored alongside the packet builder but are not packet pins; their current hashes are verified live at packaging and disclosed here. This receipt's own builder `make_ready53.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The one failed verifier run is preserved under `logs/first-failed/verify1.log`; disclosed in the observation.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step53.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status53.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze53.py") != COPY_SCRIPT_SHA:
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
    old_title = "# CHECK packet — Step 53 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 53 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 53 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=53/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready53.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 53 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=53/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
