#!/usr/bin/env python3
"""Assemble Step 62 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet, PLAN/originals and every candidate pin carried in the packet,
then emits a READY receipt (complete check.md + applicable
pdca-coder/pdca-dotnet sections + frozen PLAN verbatim inline, cycle
brief/pins/evidence pointers from the frozen packet, originals bound
by hash) under a READY header with the literal primary attestation.
Holds (exit 1, no write) on any mismatch. Does not modify status or
candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step62"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step62-pending-attestation.md"
OUT = STEP + "/check-receipt-step62-ready.md"
PAIR_SHA = "fa0b9066f92f3ae9718f06c2f51b191da8b6430a073c278b757294af61cccc02"
PAIR_SIZE = 3016533
PACKET_SHA = "51c09d19625913986f3e634709c3c8bd729826a69b738e8730ec23bcda80543d"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step62-boundary.md"
PLAN_SHA = "8da2aee1c0a9fc83d2c927c20d268e0af3c33ddd7e32e1afcba672e33d16ac60"
HEAD = "a90f00a8a4f7ec7b0d023e2de2d1dc3baf605841"
FREEZELOG_SHA = "62f6fc74962e7530cea8ad7f8866462645a052c58b6347b4c8fec9e933cb1c56"
FREEZE_SCRIPT_SHA = "122fb2994c4eaae3e80df21501cdeba8bbd0dc2fb89a5ffcfa659ccc9c70f07b"
COPY_SCRIPT_SHA = "3a830cb3a66bbca526dd06727002a50805f156c467d0fb8982b20a7ef31c4957"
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
ATTESTATION = """PRIMARY ATTESTATION — step-62 freeze checkpoint pair (N=62/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: fa0b9066f92f3ae9718f06c2f51b191da8b6430a073c278b757294af61cccc02 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3016533/3016533; mtimes 2026-12-28 09:27:52 +0500 / 09:27:52 +0500.
- Git: ahead 31 (steps 31–61 local commits, not pushed); only status file modified-uncommitted; no step-62 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to fa0b9066…61cccc02, superseding 00f87273… pair.

Proceed with independent CHECK of the frozen step-62 candidate (early fault ordering: fault published after ramp return but before acknowledgement; after ack the same frame resumed exactly once; the throwing-Message diagnostic did not substitute the terminal fault; executor checks 137/137 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 62 candidate at N=62/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible async fault in the before ordering — the actual Kolt await suspends on the pending real Task<int> and yields control; after native ramp return but before yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; its CLR continuation publishes the fault through the native C ABI trampoline after ramp return but before yield acknowledgement and the outcome is deferred with no premature resume or frame re-entry; after acknowledgement the single synchronized claim leads to exactly one resume of the same frame and one terminal native fault for the original Task, with the problematic Message read under protection. Compiler `compiler/kolt_fault_native.py` (sha256 `0f5554bc…1b31a0`) and bridge `bridge/bridge.c` (sha256 `e1834584…ca4f5`) are byte-identical to the accepted Step 31/61 artifacts (fault branch before result extraction, single cmpxchg claim with outcome/ack flags and stage4/stage5 deferred traces; pre-lowering IR identical); the fixture `fixture-faultdiag/Reader.cs` (sha256 `92dd4a60…ac28a`) is byte-identical to accepted Step 61; the product delta is only the host (`host/Program.cs`, sha256 `cd6d43c8…faa214`) mode `faultbefore` (plus a COMPLETED_FIXTURE guard on the gate call).
- EARLY-FAULT-1 evidence (judge from saved traces, no reruns needed): after the ramp returns (`HOST_YIELD_OBSERVED` Pending/outcome=0/acked=0/claim=0, probe_before seq=1 on thread A, same token/child frame) the gate faults the SAME Task before ack (`HOST_FAULTING_GATE_BEFORE_ACK acked=0`, `HOST_FAULT_GATE_DONE_BEFORE_ACK faultRet=1 taskStatus=Faulted acked=0 outcome=1 claim=0`); the actual registered CLR continuation enters with `antecedentStatus=Faulted` on the same handle/taskId/token on a pool thread (≠A, A alive) — the Faulted state is the antecedent Task's own, not a native-status injection (the generated fault branch is selected by `TASK_FAULT_QUERY status=Faulted`), and it is neither the after ordering (stage5, origin=1, ack before gate) nor inline (continuation is a pool thread after ramp return, not inside registration on A). The continuation trampoline publishes then defers: stage1→stage4 `outcome=1 acked=0 claim=0 resume_count=0`, `trampoline_result=-2147483647`, `CLR_CONTINUATION_DEFERRED`, with `HOST_DEFERRED_OBSERVED_BEFORE_ACK` showing faultExtracts=0/resultExtracts=0/bridgeFaultCode=0/bridgeIsFaulted=0 — outcome preserved until acknowledgement with no premature resume, no frame re-entry and no diagnostic extraction yet.
- EARLY-FAULT-2 evidence: only after that deferred observation does the host acknowledge yield (`HOST_YIELD_ACK`→stage11→stage6 single claim origin=2); the same generated frame resumes exactly once on thread A (`CORO_PROBE_AFTER` same frame/token, afterTid=beforeTid=A≠continuation osTid) and the native caller receives exactly one fault belonging to the original Task (`HOST_ACK_RETURN ack_result=-987654321 acked=1 outcome=1 claim=1`, `RESULT=OK mode=faultbefore result=-987654321 faultKind=2 faultCode=31061 origin=2 earlyFault=1 deferredBeforeAck=1 continuationResult=-2147483647`, faultExtracts=1, resultExtracts=0/bridgeResult=0, no false success/cancellation and no managed unwinding through the ABI). Diagnostic independence is shown, not assumed: the Message getter is ACTUALLY read after ack on the resume thread A (exactly one `DIAG_MESSAGE_GETTER_ATTEMPT` printed from inside the getter, managed thread equal to `THREAD_A_ENTER`, ordered after `HOST_YIELD_ACK`/`CORO_PROBE_AFTER` and before `TASK_FAULT_EXTRACT`) and its throw is caught protected (`messageDiag=caught-threw`, fallback `<message-getter-threw>`, second exception `System.InvalidOperationException`/`second-exception-from-Message-getter-step61-diag` recorded; code 31061 bound to the original `InteropProbe.BadMessageException` type). This distinguishes a caught Message-read failure from an intentional decision not to read it — had the getter not been read, the attempt marker would be absent and no caught-threw claim could be made. The faultdiag after regression on the same library (origin=1, stage5) and the plain fault regression (31031, `messageDiag=ok`, no getter attempt) show the orderings/branches are distinguishable on one binary.
- EARLY-FAULT-3 evidence: the rooted Task handle is released exactly once by the generated fault segment only after fault extraction (second host probe ret=0/Missing, releaseCount=1); diagnostic data is extracted before that release; the token remains valid until its release after the exactly-once child/parent destroys on loop owner A (tokenRelease=1/0); a live reprobe is refused (stage9, claim/resume_count stay 1, no second outcome) and retired-token entries are refused without dereference (stage10 x2, INT_MIN, retiredClaim=1 unchanged) — no retired-token use in the checked ordering. Full argv/cwd/exit/UTC, dotnet 10.0.401, gcc 11.4.0, pinned user-local LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH and target x86_64-pc-linux-gnu are preserved per run in `logs/`.
- NOT proven and not to be credited: inline-fault delivery; migration on the fault path (the ack-path resume on thread A is a consequence of the claim protocol, not migration evidence); arbitrary diagnostic accessors (`StackTrace`/`ToString`/inner-exception reads — only the `Message` read is protected here); cancellation on this path; concurrent ABA/token-pointer reuse; new cleanup guarantees under forced GC; races of completion/cancellation/release/destroy; timings/measurements or a mixed synchronous prototype; A-to-B acceptance (remains with the Step 29 after-yield scenario). Results are limited to the exercised scenario and environment (single loop-owner thread + one pool continuation, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14, gcc 11.4.0). Executor verification is verify62.py 137/137 PASS exit 0 over saved artifacts (runner first pass exit 1 was the completed-host CS0117 from the unguarded gate call, preserved under `logs/first-failed-runner/` and fixed by a COMPLETED_FIXTURE guard only; verifier first pass 136/137 was solely its own first-pass preservation check, preserved under `logs/first-failed/`, no verifier fixes, candidate unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the pending packet was built after `freeze_status62.py`/`copy_checkpoint_freeze62.py` were authored, so both scripts ARE among the packet pins (sha256 `__FREEZE_SCRIPT_SHA__` and `__COPY_SCRIPT_SHA__`, re-verified live at packaging); the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step62.log` sha256 `__FREEZELOG_SHA__`, binds `source_sha256=__PAIR_SHA__` with cp/cmp exit 0) and is therefore not a packet pin. This receipt's own builder `make_ready62.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
"""
LIMITS = (LIMITS.replace("__FREEZE_SCRIPT_SHA__", FREEZE_SCRIPT_SHA)
                .replace("__COPY_SCRIPT_SHA__", COPY_SCRIPT_SHA)
                .replace("__FREEZELOG_SHA__", FREEZELOG_SHA)
                .replace("__PAIR_SHA__", PAIR_SHA))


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
    if re.search(r"MISSING$", packet, re.M):
        errs.append("packet carries an unexpected MISSING pin")
    pins = re.findall(r"^\s+- (\S+) sha256=([0-9a-f]{64})\s*$", packet, re.M)
    if len(pins) < 12:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step62.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "[cp]" not in fl or "[cmp]" not in fl or "-> exit 0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status62.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze62.py") != COPY_SCRIPT_SHA:
        errs.append("copy script sha mismatch (disclosed hash stale)")
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    plan_text = open(PLAN, encoding="utf-8").read()
    secs = []
    for h in CODER_HEADINGS:
        secs.append(extract(CODER, h))
    for h in DOTNET_HEADINGS:
        secs.append(extract(DOTNET, h))
    tmarker = "## Cycle brief"
    assert packet.count(tmarker) == 1
    tail = packet.split(tmarker, 1)[1]
    endm = "<!-- end CHECK handoff -->"
    assert tail.rstrip().endswith(endm)
    tail = tmarker + tail.rstrip()[: -len(endm)].rstrip() + "\n"
    old_kind = "- Packet kind: Step 62 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1
    tail = tail.replace(old_kind,
        "- Packet kind: Step 62 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready62.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 62 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=62/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n===== pdca references/check.md =====\n" + check_md
            + "\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[:len(CODER_HEADINGS)])
            + "\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[len(CODER_HEADINGS):])
            + "\n## PLAN Step 62 boundary (complete, verbatim)\n\n" + plan_text
            + orig_block + "\n" + tail + LIMITS + "\n<!-- end CHECK handoff -->\n")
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
    assert FREEZELOG_SHA in text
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
