#!/usr/bin/env python3
"""Assemble Step 57 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet sections +
frozen PLAN verbatim, brief, pins, evidence pointers, originals bound
by hash) under a READY header with the literal primary attestation.
Holds (exit 1, no write) on any mismatch. Does not modify status or
candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step57"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step57-pending-attestation.md"
OUT = STEP + "/check-receipt-step57-ready.md"
PAIR_SHA = "7ad7ae99346d8858fe8c56976ae0f154bc59f5b8e3c5fa4c3c94256b91a9dc0c"
PAIR_SIZE = 2726892
PACKET_SHA = "4d6ba175613f4f828a5b0ce0328ccb4f84262a9e60ca450c9114da79db1422a7"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step57-boundary.md"
PLAN_SHA = "b1e3d33bfe5a8a57a6fe60469799d9d2a34ab7a06c17bb3aa9981766b95daddf"
HEAD = "19d408acc6d628d0db354660b4fe0c69cb4f0bb3"
FREEZELOG_SHA = "57c134ba4283e90c58cd7e29e9f94e6598b457d31d6140e4ac701c2abb1add17"
FREEZE_SCRIPT_SHA = "af77a0d83671ae65d4a6ad07004430b7eb492f38767020f432306ba98bb98951"
COPY_SCRIPT_SHA = "b09af13ef442bf1596a7344ca5cdd1d671467e773ca9e4365c6d8e31c4344079"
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
ATTESTATION = """PRIMARY ATTESTATION — step-57 freeze checkpoint pair (N=57/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 7ad7ae99346d8858fe8c56976ae0f154bc59f5b8e3c5fa4c3c94256b91a9dc0c (identical on both copies, primary-computed)
- cmp exit 0; sizes 2726892/2726892; mtimes 2026-12-28 08:01:08 +0500 / 08:01:11 +0500.
- Git: ahead 26 (steps 31–56 local commits, not pushed); only status file modified-uncommitted; no step-57 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 7ad7ae99…be9f2f6b1, superseding d2a472dd… pair.

Proceed with independent CHECK of the frozen step-57 candidate (other-exception containment: the actually-invoked callback at seed 29 threw a FormatException — outside the step-47 type; the adapter converted it to a fault outcome before returning through the C ABI; native executed no success branch; handle released exactly once; executor checks 168/168 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 57 candidate at N=57/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): successor of the accepted Step 52 separate outcome/data channel (outcome codes 0/1/2 and payload out-parameters on both boundaries, never compared), with one real other-exception fault in the synchronous mixed Kolt chain. The Kolt sample (`samples/otherfaultsync.kolt`, sha256 `8acf1741…dea7d21`) and bridge are byte-identical to accepted Step 52; the compiler is the Step 57 successor confined to the containment catch/scope plus step57/otherfault renames (predecessor compiler/observation pinned unchanged in verify57).
- OTHER-FAULT-1 evidence (judge from saved target trace/sources/IR, no reruns needed): generated native region (stage 1 kernel-enter, stage 10 transition-enter) actually enters the registered managed callback through reverse P/Invoke — `CALLBACK_ADAPTER_ENTER invocation=1 arg=29` then `FIXTURE_ADJUST_ENTER invocation=1 arg=29` on the same pid/osTid, with the rooted handle acquired and the callback pointer registered before LINK1 (host IL: `GCHandle.Alloc`/`GetFunctionPointerForDelegate`, no kernel P/Invoke in host). The fixture body then throws `System.FormatException` (`FIXTURE_ADJUST_THROW exceptionType=System.FormatException exceptionMessage=controlled-other-fault-step57`) — an ordinary application exception outside the `InvalidOperationException` type checked in Step 47; the target stdout contains no `InvalidOperationException` anywhere (verify57 checks this literally), adapter/fixture invocations are 1 (not the missing path), and no status is substituted by the host (host has no catch of the fixture type).
- OTHER-FAULT-2 evidence: the generated adapter (`CallbackAdapter.ContainedAdjust`, generated source + IL catch region) catches ONLY `FormatException` on the managed side and converts it to fault outcome `1` with dummy payload `0` BEFORE returning through the C ABI (`CALLBACK_ADAPTER_CATCH` same invocation/type/message, `outcome=1 payload=0`); capability `outcomeAbi.containedException`/`containmentScope`/`previousCheckedException` and the generated scope comment state the rule and its limits (previous Step 47/52 type neither thrown nor caught by Step 57; other types outside scope, not exercised — the uncontained path was deliberately not run). Native handles the refusal by code only (stage 12 `transition-fault-detected`, stage 13 `kernel-fault-return`, stored code 1/dummy payload; no stages 11/2/3, would-be success 88 `notDelivered=true`), and the managed caller receives exactly one error outcome after the native return (`LINK5_MANAGED_CALLER_ERROR_RETURN outcome=1 nativeReturned=true`, exactly one `OtherFaultGenerated.MixedFaultException`, `afterNativeReturn=true`). Trace order throw→catch→native stages→LINK5 with no `CHECK_FAIL`/`Unhandled exception`, host exit 0 `RESULT=FAULT_CONTAINED`, proves no unwinding through the C ABI and no process crash (not a nonzero exit code alone).
- OTHER-FAULT-3 evidence: the opaque rooted delegate handle is acquired before the synchronous call and the native registration is cleared then the handle freed exactly once after LINK5 and before the final RESULT/process exit (`HANDLE_ACQUIRED count=1` → `CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1 beforeExit=true`), in the target and in both success runs. Successful path preserved on the same binary/protocol: seed 7 → payload 22 outcome=0 and seed -2147483648 → payload -2147483647 outcome=0 at both boundaries (traceCalls=5). Missing control seed 7 → outcome=2 via stub stage 14 before any call (no adapter/fixture body, `HANDLE_NOT_ACQUIRED`), distinct on the separate channel from fault outcome=1.
- NOT proven and not to be credited: containment of all CLR exceptions (narrow catch of `FormatException` only; every other type is outside the stated scope and was not exercised — do not credit the Step 47 `InvalidOperationException` path as rerun Step 57 evidence, it is preserved only as pinned accepted artifacts); async failure paths; concurrent ABA; cleanup under forced-GC overlap; static ownership/borrow guarantees; exhaustive Int enumeration (channel separation rests on the Step 52 representation in contract/IR/IL plus the exercised runs). Results are limited to the exercised scenario and environment (Step 52 identity-kernel successor chain, single thread/process, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify57.py 168/168 PASS exit 0 over saved artifacts (first and only verify run at packaging; no verify first-failure exists); first-pass runner naming (`outcome.ll/.o` → `otherfault.ll/.o`, build-artifact filename only, `libotherfault.so` hash `dad67d10…` identical before/after) preserved under `logs/first-pass/` with a clean rerun; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step57.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `57c134ba4283e90c58cd7e29e9f94e6598b457d31d6140e4ac701c2abb1add17` and its body binds `sha_src=7ad7ae99346d8858fe8c56976ae0f154bc59f5b8e3c5fa4c3c94256b91a9dc0c` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). `freeze_status57.py` (sha256 `af77a0d83671ae65d4a6ad07004430b7eb492f38767020f432306ba98bb98951`) and `copy_checkpoint_freeze57.py` (sha256 `b09af13ef442bf1596a7344ca5cdd1d671467e773ca9e4365c6d8e31c4344079`) ARE packet pins (authored before the packet builder ran) and their hashes are re-verified live at packaging via the pin loop. This receipt's own builder `make_ready57.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step57.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status57.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze57.py") != COPY_SCRIPT_SHA:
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
    old_title = "# CHECK packet — Step 57 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 57 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 57 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=57/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready57.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 57 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=57/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
