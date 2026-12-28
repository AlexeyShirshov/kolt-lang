#!/usr/bin/env python3
"""Assemble Step 58 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet sections +
frozen PLAN verbatim, brief, pins, evidence pointers, originals bound
by hash) under a READY header with the literal primary attestation.
Holds (exit 1, no write) on any mismatch. Does not modify status or
candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step58"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step58-pending-attestation.md"
OUT = STEP + "/check-receipt-step58-ready.md"
PAIR_SHA = "e7a9f8ecb800181240c12a482febfe0d88ffc80d3f0053e5657e26923f7eb183"
PAIR_SIZE = 2777772
PACKET_SHA = "b24e34d67c9b645c5a935ddb150544ee6f089fe12b1f1f39f3cbc8fab7170523"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step58-boundary.md"
PLAN_SHA = "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281"
HEAD = "6fe6470f5170045f29fd5507e88dc31d06967f9d"
FREEZELOG_SHA = "5273f2e3fa73e8a466d412b606f19b5e85a57e0c74235960417bd75bc51f6920"
FREEZE_SCRIPT_SHA = "c3dd007e9af44ba26dae7fb150109af100cce00119a3d3bbc0b7c9ae9a73ea2e"
COPY_SCRIPT_SHA = "e341bf3cb2355a75e937c85b637ee41d3e6c1ef9e9ba530a308c7ab6221aa7b5"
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
ATTESTATION = """PRIMARY ATTESTATION — step-58 freeze checkpoint pair (N=58/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: e7a9f8ecb800181240c12a482febfe0d88ffc80d3f0053e5657e26923f7eb183 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2777772/2777772; mtimes 2026-12-28 08:13:24 +0500 / 08:13:24 +0500.
- Git: ahead 27 (steps 31–57 local commits, not pushed); only status file modified-uncommitted; no step-58 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to e7a9f8ec…23f7eb183, superseding 6ac48acf… pair.

Proceed with independent CHECK of the frozen step-58 candidate (unified containment on ONE build: a common catch converts both FormatException and InvalidOperationException into a fault outcome before returning through the C ABI; handle released exactly once; executor checks 196/196 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 58 candidate at N=58/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): successor of the accepted Step 52 separate outcome/data channel (outcome codes 0/1/2 and payload out-parameters on both boundaries, never compared), with unified synchronous-callback containment in the mixed Kolt chain. The Kolt sample (`samples/unifiedfaultsync.kolt`, sha256 `8acf1741…dea7d21`) and bridge are byte-identical to accepted Steps 52/57; the compiler is the Step 58 successor confined to the unified containment handler/scope plus step58/unifiedfault renames (predecessor compiler/observation pinned unchanged in verify58).
- SYNC-CONTAIN-1 evidence (judge from saved target traces/sources/IR, no reruns needed): generated native region (stage 1 kernel-enter, stage 10 transition-enter) actually enters the registered managed callback through reverse P/Invoke — `CALLBACK_ADAPTER_ENTER invocation=1 arg=<seed>` then `FIXTURE_ADJUST_ENTER invocation=1 arg=<seed>` on the same pid/osTid, with the rooted handle acquired and the callback pointer registered before LINK1 (host IL: `GCHandle.Alloc`/`GetFunctionPointerForDelegate`, no kernel P/Invoke in host). On ONE build (single compile log; summary `same_build_single_compile=true` with lib/compiler/generated/fixture/ll/host-exe hashes re-verified by verify58 against current artifacts; both run argv lines name the same host exe with identical LD_LIBRARY_PATH) seed 29 fixture body throws `System.FormatException` (`controlled-unified-fault-step58-format`, would-be 88) and seed 30 throws `System.InvalidOperationException` (`controlled-unified-fault-step58-invalidoperation`, would-be 91); each target stdout contains neither the other type nor the other message (verify58 checks literally), adapter/fixture invocations are 1 (not the missing path), and no status is substituted by the host (host has no catch of either fixture type).
- SYNC-CONTAIN-2 evidence: the generated adapter (`CallbackAdapter.ContainedAdjust`, generated source + IL catch region) has ONE common handler `catch (Exception ex)` on the managed side converting any ordinary catchable escape from the supported callback body to fault outcome `1` with dummy payload `0` BEFORE returning through the C ABI — and it names no concrete exception type: generated `ManagedCaller.cs` contains zero `FormatException`/`InvalidOperationException` occurrences (verify58 checks), so the conversion cannot depend on matching the two fixture type names; two runs alone do not prove generality, judge the rule representation (compiler/generated/capability/IR). Capability `outcomeAbi.containmentRule`/`exceptionTypesExercisedOnThisBuild`/`containmentScope` states the rule and its limits (supported synchronous callback body ordinary catchable exceptions only; fatal process failures, other ABI paths and general CLR exception lowering outside scope, not exercised). Native handles the refusal by code only (stage 12 `transition-fault-detected`, stage 13 `kernel-fault-return`, stored code 1/dummy payload; no stages 11/2/3, would-be successes 88/91 `notDelivered=true`), and the managed caller receives exactly one error outcome after the native return in each case (`LINK5_MANAGED_CALLER_ERROR_RETURN outcome=1 nativeReturned=true`, exactly one `UnifiedFaultGenerated.MixedFaultException`, `afterNativeReturn=true`). Trace order throw→catch→native stages→LINK5 with no `CHECK_FAIL`/`Unhandled exception`, host exit 0 `RESULT=FAULT_CONTAINED`, proves no unwinding through the C ABI and no process crash (not a nonzero exit code alone).
- SYNC-CONTAIN-3 evidence: the opaque rooted delegate handle is acquired before each synchronous call and the native registration is cleared then the handle freed exactly once after LINK5 and before the final RESULT/process exit (`HANDLE_ACQUIRED count=1` → `CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1 beforeExit=true`), in both targets and both success runs. Successful path preserved on the same binary/protocol: seed 7 → payload 22 outcome=0 and seed -2147483648 → payload -2147483647 outcome=0 at both boundaries (traceCalls=5). Missing control seed 7 → outcome=2 via stub stage 14 before any call (no adapter/fixture body, `HANDLE_NOT_ACQUIRED`), distinct on the separate channel from fault outcome=1.
- NOT proven and not to be credited: fatal process failures (outside stated scope); other ABI paths or general CLR exception lowering; async failure paths; concurrent release/ABA; cleanup under forced-GC overlap; static ownership/borrow guarantees; exhaustive Int enumeration or exhaustive CLR exception-type enumeration (common-rule generality rests on the handler representation in compiler/generated/capability plus the two exercised types on one build; channel separation rests on the Step 52 representation in contract/IR/IL plus the exercised runs). Results are limited to the exercised scenario and environment (Step 52 identity-kernel successor chain, single thread/process, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify58.py 196/196 PASS exit 0 over saved artifacts (runner first run clean failures=[]; verify first run 195/196 was a verifier phrase-vs-docstring-line-wrap bug only, candidate unchanged, preserved under `logs/first-pass/`; verifier whitespace-normalization fix only, rerun clean); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step58.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `5273f2e3fa73e8a466d412b606f19b5e85a57e0c74235960417bd75bc51f6920` and its body binds `sha_src=e7a9f8ecb800181240c12a482febfe0d88ffc80d3f0053e5657e26923f7eb183` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). `freeze_status58.py` (sha256 `c3dd007e9af44ba26dae7fb150109af100cce00119a3d3bbc0b7c9ae9a73ea2e`) and `copy_checkpoint_freeze58.py` (sha256 `e341bf3cb2355a75e937c85b637ee41d3e6c1ef9e9ba530a308c7ab6221aa7b5`) ARE packet pins (authored before the packet builder ran) and their hashes are re-verified live at packaging via the pin loop. This receipt's own builder `make_ready58.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step58.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status58.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze58.py") != COPY_SCRIPT_SHA:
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
    old_title = "# CHECK packet — Step 58 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 58 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 58 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=58/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready58.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 58 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=58/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
