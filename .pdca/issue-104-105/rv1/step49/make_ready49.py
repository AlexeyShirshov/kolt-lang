#!/usr/bin/env python3
"""Assemble Step 49 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step49"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step49-pending-attestation.md"
OUT = STEP + "/check-receipt-step49-ready.md"
PAIR_SHA = "aebd642475477d3a49635c414ed17e55063c51c74c395c17a5b03f658d970e37"
PAIR_SIZE = 2336192
PACKET_SHA = "b71d8485b276ab57863c91c05c23180cd8a494522f0f549446b46c57de12e5fc"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step49-boundary.md"
PLAN_SHA = "add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4"
HEAD = "a872a144efc970e46057519eae1281200d7161d7"
FREEZELOG_SHA = "1e86819116e5662c87a76aca41f5ca7c60d47afe97873695626adf3dd7bdd140"
FREEZE_SCRIPT_SHA = "0250a7a67ac719336cf9d887ff30037b3780220884397f5b5580f9d2f5070396"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
# No MISSING pins in the Step 49 packet (freeze/packet scripts existed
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
ATTESTATION = """PRIMARY ATTESTATION — step-49 freeze checkpoint pair (N=49/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: aebd642475477d3a49635c414ed17e55063c51c74c395c17a5b03f658d970e37 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2336192/2336192; mtimes 2026-12-28 06:10:26 +0500 / 06:10:29 +0500.
- Git: ahead 18 (steps 31–48 local commits, not pushed); only status file modified-uncommitted; no step-49 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to aebd6424…58d970e37, superseding 0849e20d… pair.

Proceed with independent CHECK of the frozen step-49 candidate (generated boundary detects the missing callback BEFORE the call and returns exactly one distinguishable missing-callback refusal; registered and fault-control paths preserved; executor checks 163/163 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 49 candidate at N=49/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one reproducible failure path of the mixed synchronous prototype. The eligible sample `samples/mixedsync.kolt` (byte-identical to the accepted Step 40 sample) compiles under the unchanged eligibility rule 105-S4 (`eligibility-rule-105-S4.md` + successor compiler `compiler/kolt_missing_native.py`): the managed call is allowed only as the explicitly labelled ADAPTER_ROUTE to the exact verified CLR declaration `InteropProbe.SyncProbe.Adjust(int):int` (inspector descriptor, blob 00010808) via the generated transition stub. Step 49 adds executed runtime refusal handling inside that generated route only: the stub loads the registered callback pointer and on null traces stage 14 and returns ABI sentinel `-2147483648` without calling the absent pointer; the kernel traces stage 15 and returns it before any consuming arithmetic; the generated managed caller, after the native call normally returns, throws exactly one `MixedMissingCallbackException`. The Step 47 called-callback fault path is preserved with its distinct sentinel `-2147483647` / `MixedFaultException` (generated adapter catches only the controlled `InvalidOperationException` on seed 13). No general automatic partitioner is built or required.
- MISSING-CALLBACK-1 evidence (judge from sources/IR/IL + saved traces, no reruns needed): capability shows kernel `native-eligible` with one ADAPTER_ROUTE to the bound declaration and `managedCaller` as managed-caller entry; descriptor binds Adjust blob 00010808 from the actual fixture dll. In both missing runs the generated managed caller is entered (LINK1, native stage 1 kernel-enter, stage 10 transition-enter) and the generated stub then executes its missing branch (stage 14 `transition-missing-callback-detected`) — distinguishing an executed runtime refusal from a linking error (the process reaches the kernel/stub), from a test-host guard (the handwritten host in `missing` mode creates no delegate/GCHandle/setter call yet still invokes the generated caller unconditionally; no HANDLE_ACQUIRED/CALLBACK_REGISTERED events occur while LINK1/stages do), and from a merely present IR branch (stage 14/15 actually execute in fresh processes for seeds 7 and 0; IR `missing.cb` contains trace 14 + `ret -2147483648` and no call to `%cb`, while `call.cb` contains the call).
- MISSING-CALLBACK-2 evidence: in missing runs there are no `CALLBACK_ADAPTER_*` or `FIXTURE_*` events (adapter/fixture/Triple invocation counts are all 0), so no callback body executed and — with the IR missing block containing no indirect call — the absent target was not attempted. After normal ABI return (stage 15 in native, then `LINK5_MANAGED_CALLER_MISSING_RETURN ... nativeReturned=true`) the caller produces exactly one refusal: one `MISSING_CALLBACK_OBSERVED` with `MissingGenerated.MixedMissingCallbackException`, code `-2147483648`, `afterNativeReturn=true`. It is distinguishable by code, exception type, LINK5 event name and trace stages from success (registered seed 7 → 49 via stages 11/2/3 and ordinary LINK5 return) and from a called-callback exception (registered seed 13 fault control: fixture throw → adapter catch `abiError=-2147483647` → stages 12/13 → LINK5 error return → exactly one `MixedFaultException`). No successful computation continues on the missing path (no stages 11/12/13/2/3; would-be results 49/7 explicitly not delivered) and nothing crashes (host exit 0, stderr empty, `RESULT=MISSING_CALLBACK_REFUSED`). Registration-check (`CALLBACK_NOT_REGISTERED`), native return (stage 15 / LINK5) and refusal handling (`MISSING_CALLBACK_OBSERVED`) relate to the same call: shared `callId=1`, single pid/osTid and matching seed across those events in each missing run.
- MISSING-CALLBACK-3 evidence: in registered runs the rooted delegate handle is acquired before the call, the native registration is cleared and the handle freed exactly once after the generated caller returns and before exit/final RESULT (observed in both success and fault controls). In missing runs no handle is ever created, so none is released: `handleAcquired=0`, `handleReleased=0`, `callbackCleared=0`, with one `HANDLE_NOT_ACQUIRED ... beforeExit=true` after last use — resources actually acquired before the refusal are released exactly once after last use, and releasing a never-created handle is neither required nor done. The preserved registered success and fault controls show the adapter route was not disabled wholesale. (The runtime thunk function pointer itself lives to process end per Context7 /dotnet/runtime; no broader thunk-release claim is made.)
- NOT proven and not to be credited: ordinary-caller acquire-denied behavior; sentinel non-collision over the full `Int` range (distinguishability is shown only for the exercised outcomes 49/7, `-2147483647`, `-2147483648` on the exercised seeds); containment of other exceptions (the adapter catches only the controlled `InvalidOperationException` type); concurrent ABA; cleanup under forced GC; a general automatic partitioner; production ownership syntax/FIR implementation. Results are limited to the exercised sample/seeds and environment (one bound adapter `Adjust`, whole-`val` shape, synchronous single process/thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Eligibility compile-time rejection is separate evidence (9/9 probes exit 1 with no outputs; `rejected-triple` reaches ELIGIBILITY_REJECT) and is not a substitute for the executed runtime refusal. Executor verification is verify49.py 163/163 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step49.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `1e86819116e5662c87a76aca41f5ca7c60d47afe97873695626adf3dd7bdd140` and its body binds `sha_src=aebd642475477d3a49635c414ed17e55063c51c74c395c17a5b03f658d970e37` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). Unlike Step 48, the Step 49 packet has no MISSING pin: `freeze_status49.py` existed before the packet builder ran and its packet pin (`0250a7a67ac719336cf9d887ff30037b3780220884397f5b5580f9d2f5070396`) is verified live below as part of all packet pins. This receipt's own builder `make_ready49.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. There were no first-failed runs in Step 49 (runner/verifier passed on first attempt), so no first-failed evidence exists to pin.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step49.log"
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
    old_title = "# CHECK packet — Step 49 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 49 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 49 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=49/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready49.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 49 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=49/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
