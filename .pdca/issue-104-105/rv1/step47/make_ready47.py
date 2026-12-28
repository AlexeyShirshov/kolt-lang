#!/usr/bin/env python3
"""Assemble Step 47 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step47"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step47-pending-attestation.md"
OUT = STEP + "/check-receipt-step47-ready.md"
PAIR_SHA = "123a0acb84346554a9aad3dd5ac6d47bc3a4b2283fb7ff48ca7e583be9f2f6b1"
PAIR_SIZE = 2246329
PACKET_SHA = "383b472592075536ef6e7b22dc1c0a47c8e4c4423c0f1f02b2a1b5b8f9e8459e"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step47-boundary.md"
PLAN_SHA = "8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4"
HEAD = "00642baf0b5dedd0f98350fd99bdc1575273cd77"
FREEZELOG_SHA = "991c0c56edc4cb4f7a9d42c44a6c18be4ea6db24f7470ada523274389f831f3c"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
# Packet pin label typo disclosed in LIMITS: the frozen packet labels one pin
# "logs/inspector-generated.log" but its hash is that of the actual file
# logs/metadata-inspector-generated.log (verified at packaging). The packet
# itself is frozen (its hash is recorded in the attested status), so the
# alias is resolved here at packaging instead of editing the candidate.
PIN_ALIASES = {"logs/inspector-generated.log": "logs/metadata-inspector-generated.log"}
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
ATTESTATION = """PRIMARY ATTESTATION — step-47 freeze checkpoint pair (N=47/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 123a0acb84346554a9aad3dd5ac6d47bc3a4b2283fb7ff48ca7e583be9f2f6b1 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2246329/2246329; mtimes 2026-12-28 05:41:42 +0500 / 05:41:44 +0500.
- Git: ahead 16 (steps 31–46 local commits, not pushed); only status file modified-uncommitted; no step-47 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 123a0acb…583be9f2f6b1, superseding 28005ad8… pair.

Proceed with independent CHECK of the frozen step-47 candidate (from the saved fault trace, no product reruns: the controlled callback exception was caught on the managed side; native received an explicit ABI outcome with no success branch (no unwinding through the C ABI); the original caller saw exactly one failure; the handle was released exactly once before exit; executor checks 67/67 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 47 candidate at N=47/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one reproducible failure path of the isolated mixed synchronous Kolt prototype, on the accepted Step 40 success path (sample `samples/faultsync.kolt` byte-identical to the accepted Step 40 sample) and preserving accepted Step 46 lend artifacts untouched. Successor compiler `compiler/kolt_fault_native.py` generates both sides from the Kolt sample: LLVM IR native kernel (`build/faultsync.ll`, opt verify exit 0, target x86_64-pc-linux-gnu) plus generated `FaultGenerated` managed caller/adapter. The native kernel calls `SyncProbe.Adjust` only through the generated transition stub to a registered reverse-P/Invoke callback; the metadata binding to the exact `InteropProbe.SyncProbe.Adjust(int):int` declaration (blob 00010808) is inspector-derived, and tampered/no-descriptor sources are rejected (7 compiler probes exit 1 with no outputs, including Adjust nested in a return expression).
- Designed fault mechanism (judge from IR + generated source + saved trace, no reruns needed): fixture `SyncProbe.Adjust(13)` actually throws a controlled `InvalidOperationException("controlled-fault-step47")`; generated `FaultGenerated.CallbackAdapter.ContainedAdjust` catches only `InvalidOperationException` on the managed side of the reverse boundary and returns ABI sentinel -2147483647 (distinct from the stub's missing-callback sentinel -2147483648, which is not exercised or claimed); the generated stub branches on the sentinel (stage 12, no stage 11) and the generated kernel branches on it before any consuming arithmetic (stage 13, returns the sentinel, no stages 2/3, no `mid*2+5`); the generated managed caller, after the P/Invoke has returned, prints LINK5_MANAGED_CALLER_ERROR_RETURN (nativeReturned=true) and throws exactly one `FaultGenerated.MixedFaultException` carrying code -2147483647. The saved fault trace (runs/run-fault-seed13.log, exit 0, stderr empty) links one invocation end-to-end on one pid/osTid: adapter ENTER → fixture ENTER/THROW (invocation=1, arg=13, same exception type+message) → adapter CATCH (abiError=-2147483647) → native stage 12 → stage 13 → LINK5 error → exactly one CALLER_FAILURE_OBSERVED → LOADER_FAULT_RETURN (would-be success 85 explicitly notDelivered). Post-catch native traces before LINK5, plus absence of fixture/adapter returns, stages 11/2/3 and success LINK5/LOADER_RETURN, are the evidence for no success branch, no managed unwinding through the C ABI, and no crash — for this one controlled exception only.
- Cleanup (exactly once): the loader host roots the generated delegate in a `GCHandle` acquired before the call; after the last native use its `finally` first clears the native registration through the same generated setter (`SetAdjustCallback(IntPtr.Zero)`, CALLBACK_CLEARED count=1), then frees the handle (HANDLE_RELEASED releaseCount=1, beforeExit=true), all before the final RESULT line in the fault run and in both success runs. Disclosure: the runtime-created function-pointer thunk for a delegate has process lifetime per /dotnet/runtime docs; the released resource claimed here is the host's GCHandle root plus the cleared native registration, freed in that order — no broader thunk-release claim is made. Scoped lend is not used in this slice; Step 46 lend artifacts/behavior are preserved and hash-pinned, not re-exercised. Generated P/Invoke is ordinary (DllImport Cdecl + CallConvCdecl only; executed metadata: Native_kernel PInvokeImpl RVA 0; host IL has GetFunctionPointerForDelegate/GCHandle.Alloc/Free/generated managedCaller and no kernel P/Invoke). Success path preserved in the same candidate: seeds 7→49 and 1000→6007 with stages 1,10,11,2,3, RESULT=OK. Executor verification: verify47.py 67/67 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate).
- NOT proven and not to be credited: containment for all exceptions (the generated catch is narrow — InvalidOperationException only — and other exception types are not contained by this slice), missing-callback or acquire-denied paths, full eligibility acceptance, static ownership/borrow checking, concurrent ABA, cleanup under forced GC, production ownership syntax or a production FIR ownership implementation, movable CLR storage / #34 GC claims, crossover or full 105-S2. Results are limited to this host/runtime/build (x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0), one machine, one OS thread, two identical success seeds and one fault seed per fresh process. 105-SYNC-FAULT beyond this single controlled path and #105 whole remain open.
- Freeze-log and pin-label disclosures (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step47.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `991c0c56edc4cb4f7a9d42c44a6c18be4ea6db24f7470ada523274389f831f3c` and its body binds `sha_src=123a0acb84346554a9aad3dd5ac6d47bc3a4b2283fb7ff48ca7e583be9f2f6b1` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). One packet pin is label-aliased: the frozen packet labels a pin `logs/inspector-generated.log` whose hash `6be285ad62d0af69ac4a5286b2ca06e72b3d0586b3e44aca1f7a283933ef2207` is that of the actual file `logs/metadata-inspector-generated.log`; the packet is frozen (its hash is recorded in the attested status), so this receipt resolves the alias at packaging and verifies the hash against the actual file rather than editing the candidate. The freeze/copy/packet-builder scripts are candidate pins in the packet; this receipt's own builder `make_ready47.py` is likewise post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. First-failed evidence is preserved in the candidate (runner1 host-out copy failure; verify1 66/67 verifier-accounting) and pinned in the packet.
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
        actual_rel = PIN_ALIASES.get(rel, rel)
        p = os.path.join(STEP, actual_rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel} (aliased {actual_rel})")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel} (aliased {actual_rel})")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step47.log"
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
    old_title = "# CHECK packet — Step 47 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 47 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 47 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=47/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready47.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 47 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=47/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
