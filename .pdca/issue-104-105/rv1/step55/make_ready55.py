#!/usr/bin/env python3
"""Assemble Step 55 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step55"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step55-pending-attestation.md"
OUT = STEP + "/check-receipt-step55-ready.md"
PAIR_SHA = "87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e"
PAIR_SIZE = 2621388
PACKET_SHA = "1319d694d6f3b1d61968e0a94d8d236caa106f02bf54f75249ae3b2c04490ea6"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step55-boundary.md"
PLAN_SHA = "d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90"
HEAD = "340ee364e5071c4224edfe8a66e776a3b8b6746d"
FREEZELOG_SHA = "62f09e3e11a93eb14617914829dbc16653536aa09b7b4c072519045f03f75cb9"
FREEZE_SCRIPT_SHA = "4d22f54eb8f98979cc749284f6fb133ea3fe57ccd60c1f83e942709f9e22fb3d"
COPY_SCRIPT_SHA = "d89302afddf5c061711b54a7e66c16b361bafdbaed03585a3b4d95249ecc1558"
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
ATTESTATION = """PRIMARY ATTESTATION — step-55 freeze checkpoint pair (N=55/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e (identical on both copies, primary-computed)
- cmp exit 0; sizes 2621388/2621388; mtimes 2026-12-28 07:29:27 +0500 / 07:29:27 +0500.
- Git: ahead 24 (steps 31–54 local commits, not pushed); only status file modified-uncommitted; no step-55 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 87b9dc9d…57d502e, superseding 402b9935… pair.

Proceed with independent CHECK of the frozen step-55 candidate (two-channel async ABI: successful -2147483647 and -2147483648 delivered as payload through a real pending await, while deferred and retired-refusal remain separate outcomes with no premature resume or result; executor checks 141/141 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 55 candidate at N=55/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one unambiguous async handoff contract — a successful `Int` result, a deferred 'outcome not ready' response, and a retired-token refusal are distinguishable independently of the numeric result, checked on the actual Kolt `await` with completion after a confirmed yield plus a separate sequential retired-refusal control. Successor compiler `compiler/kolt_async_outcome.py` leaves the accepted Step 39 subset, coroutine ramp, claim cmpxchg, resume segments (success/fault/cancel with +72/+76/+80 fields) and fast path unchanged in function and changes only the two exported entrances and the internal claim signature: `@kolt_resume_token`/`@kolt_token_ack_yield` are now `void(i8* handle, i32* payload.out, i32* outcome.out)` C ABI entries assigning both out-channels on every path (entry stores payload=0/outcome=2, which dominates the stale-handle stage=13, ownership-closed stage=12 and retired stage=10 refusals; the claim point stores deferred payload=0/outcome=1 without touching the frame, and finish payload=token-result/outcome=0). `bridge/bridge.c` is byte-identical to the accepted Step 39 bridge (generation-aware resolution, ownership gate, retired registry unchanged); the sample is byte-identical to Step 39 (`readValue(seed)` = ReadAsync + await + seed+value, `caller(seed)` whole-return tail call). The managed host successor uses delegate `void (IntPtr, out int payload, out int outcome)`, classifies the continuation only by outcome (0 done / 1 deferred event / 2 retired event), and accepts an optional after-gate value so seed+value can be the former sentinels as data.
- ASYNC-OUTCOME-1 evidence (judge from saved runs/IR/host code, no reruns needed): on the checked ack/resume entrances the protocol outcome is on a separate channel from the Int payload — generated IR shows both entries `define void` with `i32* %payload.out`/`i32* %outcome.out`, entry-init stores (0/2) before handle resolution, claim deferred stores (0/1), finish stores (result/0), and verifier-checked absence of `-2147483647`/`-2147483648` literals in the claim/entry segments of both pre-IR and lowered IR; the host has no DeferredSentinel/RetiredSentinel names and branches only on `rOutcome`. Deferred does not terminate the operation: in every pending run the ack after the confirmed yield returns outcome=1 with dummy payload 0, acked=1, outcome_ready=0, claim=0 (`RESUME_TRACE stage=5`), loop dispatches while pending still show continuationEnter=0, and the same operation later completes with exactly one claim. Retired refusal publishes no result (outcome=2, dummy payload 0 on both entrances). A successful value is never classified by numeric coincidence: payloads 42, -2147483647, -2147483648 and the fault/cancel terminal payloads all arrive with outcome=0 as data.
- ASYNC-OUTCOME-2 evidence: in the two target runs the Kolt-generated continuation delivers the former sentinels as successful results at the native boundary where they could be mistaken for control responses — run 1: saved frame seed -2147483640, actual Task data extract -7, resume segment computes -2147483647 (`RESUME_TRACE stage=2 result=-2147483647`), native caller receives `trampoline_result=-2147483647 trampoline_outcome=0`, `HOST_RESUME_OBSERVED tokenResult=-2147483647`, `RESULT cont_outcome=0 cont_payload=-2147483647`; run 2 symmetrically seed -2147483648 + gate 0 -> payload -2147483648. Each run confirms yield (`CORO_PROBE_BEFORE` seq=1 on loop-owner A, Task WaitingForActivation, outcome/acked/claim 0/0/0 before ack), direct CLR continuation -> native C ABI trampoline (`CLR_CONTINUATION_ENTER` on a pool thread -> `TASK_RESULT_EXTRACT` of the same rooted handle -> `stage=6 claim=1 resume_count=1 origin=1` -> stage=2), and exactly one resume of the same frame with saved state (probe_after seq=1, afterTid=continuationOsTid distinct from A, tokenChild unchanged, live reprobe in the canonical after run returns outcome=0 with claim/resume_count still 1/1). Runtime events and generated IR link actual Task data (extract=gate), saved local (seed in frame/HOST_COMPLETING_GATE expectedResult), result computation (stage=2, add in resume segment) and receipt by the native caller (trampoline_result/outcome, tokenResult); the numbers are not merely present in a managed fixture.
- ASYNC-OUTCOME-3 evidence: ack of a live yield before outcome publication gives deferred (above) with no premature resume or terminal result; after operation closure (destroys=2, tokenRelease=1/0 exactly once) checking the opaque identity (generation-aware handle presented as-is, e.g. `0x8`, in every run after cleanup — the separate sequential control, no new operation started) gives retired refusal on both entrances with outcome=2 and dummy payload 0, decided by protected identity resolution (`RESUME_TRACE stage=13` twice, before ownership/token-field/frame access, so no freed memory is dereferenced) and with no additional resume, destroy or result: the probe line records continuation/bridge/destroy counters identical before and after (contEnterSum 2/2, bridgeCounters 3/3, destroys 2/2) and the retired claim snapshot unchanged (1/1 pending, 0/0 fastcompleted). Cleanup is exactly once per run (child+parent destroys, first token release 1/second 0, generated handle release once). No address reuse is forced: the handle is the Step 39 generation-encoded value presented unchanged.
- Preservation evidence in the same candidate: fastcompleted exit 0 result=42 claim=0 bridgeRegister=0 with retired outcome=2; canonical after seed7/gate35 payload 42 outcome=0; fault payload -987654321 with outcomeKind=2 and no Task.Result access (bridgeResult=0); cancel payload -987654322 with outcomeKind=3; obtain Task-only exit 0; direct resume without libuv wakeup, waiting, polling or a Kolt scheduler (continuation mechanism and bridge byte-identical to accepted Step 39).
- NOT proven and not to be credited: other orderings with these payloads (only ack-after-yield -> gate -> continuation, fast, fault, cancel, obtain were exercised, and the two sentinel payloads only in the two seeded runs); migration in new scenarios; concurrent ABA or pool-slot reuse races (retired control is the sequential post-closure presentation only); cleanup under forced GC; containment of other exceptions; the superseded single-scalar ack/resume entrances (the checked ABI is the new two-channel one); exhaustive `Int` enumeration (independence rests on the representation above plus exercised payloads, not a sweep); timing/speed (not measured). Results are limited to the exercised scenario and environment (accepted Step 39 prototype chain with the Step 55 compiler/host, pending/completed/cancel fixtures byte-identical to Step 39, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify55.py 141/141 PASS exit 0 over saved artifacts (first host build CS0103 preserved under `logs/first-failed/` — host probe-log line fix only, compiler/bridge unchanged; runner ordering-assertion failure preserved under `logs/first-failed-runner-order/` — runner-only ordering fix ack<continuation<extract, hosts already exit 0 with the target payloads, candidate unchanged by that fix); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step55.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `62f09e3e11a93eb14617914829dbc16653536aa09b7b4c072519045f03f75cb9` and its body binds `sha_src=87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 55 packet has no MISSING pin; `freeze_status55.py` (sha256 `4d22f54eb8f98979cc749284f6fb133ea3fe57ccd60c1f83e942709f9e22fb3d`) and `copy_checkpoint_freeze55.py` (sha256 `d89302afddf5c061711b54a7e66c16b361bafdbaed03585a3b4d95249ecc1558`) were authored alongside the packet builder but are not packet pins; their current hashes are verified live at packaging and disclosed here. This receipt's own builder `make_ready55.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The two failed first attempts are preserved under `logs/first-failed/` and `logs/first-failed-runner-order/`; disclosed in the observation.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step55.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status55.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze55.py") != COPY_SCRIPT_SHA:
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
    old_title = "# CHECK packet — Step 55 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 55 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 55 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=55/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready55.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 55 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=55/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
