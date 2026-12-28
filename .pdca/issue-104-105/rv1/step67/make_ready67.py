#!/usr/bin/env python3
"""Assemble Step 67 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet, PLAN/originals and every candidate pin carried in the packet,
then emits a READY receipt (complete check.md + applicable
pdca-coder/pdca-dotnet sections + frozen PLAN verbatim inline, cycle
brief/pins/evidence pointers from the frozen packet, originals bound
by hash) under a READY header with the literal primary attestation.
Holds (exit 1, no write) on any mismatch. There are no stale pins:
freeze_status67.py/copy_checkpoint_freeze67.py/verify_packet67.py were
final before the pending packet was rebuilt, so every packet pin must
match live. The freeze copy log was necessarily written after the
packet and is therefore not a packet pin; it is verified here by
hash and binding. Does not modify status or candidate files. No
runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step67"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step67-pending-attestation.md"
OUT = STEP + "/check-receipt-step67-ready.md"
PAIR_SHA = "2d62c97bbd50430d2cff1d09ede4fdddc62c02ef3040c43902c92c5537b61dad"
PAIR_SIZE = 3315576
PACKET_SHA = "321b679ee7204779555897a5c06d60b94028732f9511c9a965c187b91a9be3de"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step67-boundary.md"
PLAN_SHA = "e797c37079a9b81188922d3354e7d0883feff06a75d19da8b531fb80ec77f93c"
HEAD = "fe57954d0e035feb68ee924eb078132fcbfe22a4"
FREEZELOG_SHA = "315ba57fbbe15d3940d5507c20467cd34e93c16df335a3d886c066c2c95ea258"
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
ATTESTATION = """PRIMARY ATTESTATION — step-67 freeze checkpoint pair (N=67/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2d62c97bbd50430d2cff1d09ede4fdddc62c02ef3040c43902c92c5537b61dad (identical on both copies, primary-computed)
- cmp exit 0; sizes 3315576/3315576; mtimes 2026-12-28 10:40:44 +0500 / 10:40:47 +0500.
- Git: ahead 1 (step-66 local commit fe57954d0, not pushed); only status file modified-uncommitted; no step-67 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2d62c97b…7b61dad, superseding 2e35b5ac… pair.

Proceed with independent CHECK of the frozen step-67 candidate (inline cancellation ordering: an initially pending Task became Canceled INSIDE the active registration call; the inline continuation deferred delivery until ack; afterwards the same frame resumed exactly once with the terminal canceled outcome; executor checks 271/271 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 67 candidate at N=67/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible inline-cancellation scenario — the actual Kolt await observes a real Task<int> pending at await-path selection; inside the still-unreturned registration call the SAME Task transitions to Canceled; its real CLR continuation nested on the registration thread calls the native C ABI trampoline with an opaque operation token before registration returns; the inline publication is deferred (no claim, resume or terminal delivery before acknowledgement); after actual yield and acknowledgement exactly one synchronized claim resumes the same generated frame exactly once; the native caller receives exactly one canceled, not fault or success, with no re-entry, lost outcome or managed unwinding through the C ABI. Compiler `compiler/kolt_cancel_native.py` (sha256 `0fafaa4d…f232`) and bridge `bridge/bridge.c` (sha256 `0cca1b9f…0100`) are byte-identical to the accepted Step 32/65/66 artifacts (single synchronized claim with outcome/ack flags, cancel branch before fault branch and before result extraction, Step-29 in-coroutine probes; pre-lowering IR byte-identical to Step 32). New fixture `fixture-cancelinline/Reader.cs` (sha256 `b25f04a3…880f`) is derived from the accepted cancel fixture with the TCS created WITHOUT `RunContinuationsAsynchronously` (CancellationTokenSource registered `TrySetCanceled(cts.Token)`; `RequestCancelPending()` returns 1 only on observed `IsCanceled` of the same Task); the accepted RCA fixture is retained byte-identical for before/ack-first regressions. The host delta is only mode `cancelinline` on the separate `host-cancelinline` host (`host/Program.cs`, sha256 `21f900df…cdf30`) mirroring the accepted Step 63 `faultinline` gate/order on the cancel path; the proof delta is `inlinecancel_predicate67.py` (sha256 `81c3dd51…04c1`), which accepts cancelinline traces only under cancelinline (inline gate inside the unreturned registration + nested continuation on thread A + stage4 deferred + origin=2 required) and rejects before/ack-first traces under it and vice versa.
- INLINE-CANCEL-1 evidence (judge from saved traces, no reruns needed): the actual Kolt await on A receives a real pending Task<int> (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, single query), enters `register_continuation` once on the opaque token, and inside that still-unreturned call on thread A the gate cancels the SAME Task (`REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False taskStatusBeforeGate=WaitingForActivation` -> `RequestCancelPending()` -> `REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True taskStatusAfterGate=Canceled`, same handle/taskId/token, osTid=A); its registered CLR continuation then runs nested inline on A during `ContinueWith` (`CLR_CONTINUATION_ENTER antecedentStatus=Canceled`, osTid=A, A alive) and publishes the outcome through the native C ABI trampoline (stage1 -> stage4 `outcome=1 acked=0 claim=0 resume_count=0` osTid=A) strictly before `CONTINUATION_REGISTERED antecedentCompleted=True continuationEnterSoFar=1` and `BRIDGE_EXIT op=register_continuation`; only then `CORO_PROBE_BEFORE tid=<A> seq=1 match_a=1`, genuine suspension and ramp return (`HOST_YIELD_OBSERVED … parentDone=0 taskState=Completed outcome=1 acked=0`). Runtime-recorded Task state, registration boundaries, OS TID (host asserts `CHECK_PASS inline continuation osTid=<A>`) and the nested call distinguish this from an already-cancelled Task (query would be completed=True and gate-before would not be False), from another thread's callback between registration marks (osTid != A), and from `before` after ramp return (there `HOST_YIELD_OBSERVED` is Pending/0/0, the continuation is a pool thread after ramp return and the before-ack markers are present; here they are absent and the continuation is nested on A inside registration). Terminal `Canceled` is observed on the same awaited Task in the gate, in the continuation antecedent and in `TASK_CANCEL_QUERY`/`TASK_CANCEL_EXTRACT`; the request alone without the observed terminal state is not credited.
- INLINE-CANCEL-2 evidence: the inline publication is deferred with no resume right — at `HOST_DEFERRED_OBSERVED_INLINE` (continuation trampoline already returned DEFERRED, `CLR_CONTINUATION_DEFERRED`): `inlineAlready=True inlineGateRet=1 outcome=1 acked=0 claim=0 resume_count=0 continuationEnter=1 continuationAfter=1 continuationResult=-2147483647 continuationOsTid=<A> cancelExtracts=0 resultExtracts=0 faultExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled`, no `CORO_PROBE_AFTER` yet, frame not re-entered. Only after `HOST_YIELD_ACK` does the single synchronized claim fire (stage11 -> stage6 `origin=2 claim=1 resume_count=1`, same token), resuming the SAME frame exactly once: `CORO_PROBE_AFTER` first in the generated resume segment (same token/childframe, seq=1, tid=A, distinct=0), then `TASK_CANCEL_QUERY status=Canceled` and `TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031` exactly once on A (`cancelExtractOsTid` == probe_after TID == continuation osTid, handle/taskId == continuation), no `Task.Result` access (bridgeResult=0, resultExtracts=0, faultExtracts=0); the native caller receives exactly one terminal canceled (`HOST_ACK_RETURN ack_result=-987654322`, `RESULT=OK mode=cancelinline result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=2 inlineCancel=1 inlineAlready=1 inlineGateRet=1 earlyCancel=0 continuationResult=-2147483647`, loopDispatched=0) — distinguishable from fault (`-987654321`/kind 2/code 31031, preserved as faultreg on the same library) and from success (not seed+35; accepted `7 + 35 = 42` after-regression preserved separately) — with no managed exception unwinding through the C ABI (cancel callbacks read Status/IsCanceled only, never throw; process exit 0 with empty stderr, the terminal outcome carried by token/ABI values). The trace `Canceled -> inline publication (stage4) -> defer -> yield/ack (stage11) -> claim (stage6 origin=2) -> resume (probe_after on A) -> native canceled`, linked to the same Task/token/frame, shows real delivery and distinguishes premature resume (claim/resume_count=0, no probe_after before ack), lost wakeup (the inline-deferred outcome is claimed exactly once after ack) and host-only completion (extraction performed by the generated cancel segment of the same resumed frame).
- INLINE-CANCEL-3 evidence: handle, token and frame remain valid through last use including the active registration call (gate, inline continuation and trampoline carry the same handle/taskId/token; frame's `probe_before` after the inline publication is the same child frame, `tokenChildNow` equals the yield child); the inline outcome alone releases nothing — `bridgeRelease=0` at the deferred observation and the first (single) `BRIDGE_ENTER op=release` strictly after `TASK_CANCEL_EXTRACT` (index-checked by runner, predicate and verifier); Task handle rooted (`GCHandle`) until the single generated release in the cancel branch (second host probe ret=0/Missing), cancel code extracted before that release; token valid in the bridge live registry through publication (stage4), ack (stage11/stage6) and the refused live reprobe (stage9, claim/resume_count unchanged at 1), released exactly once after destroys on A (tokenRelease=1/0); child/parent frames destroyed exactly once each on loop owner A (repeats guarded); retired token refused by the bridge registry without dereference (stage10 x2 INT_MIN, retiredClaim=1 before/after); no repeated resume, concurrent destroy or retired-token use in the checked scenario; all cleanup observed before process exit (`SUPERVISOR_JOINED`). Delivery is the ack claim, not a wait on the awaited Task. Recipe preserves actual commands, versions, target and exit codes per log.
- NOT proven and not to be credited: migration in `before` or `inline` (inline TID proves registration ordering, not coroutine transfer; resume on thread A is the claim protocol's observable consequence, not migration evidence; A->B acceptance remains with the separately checked `after` scenarios); loop progress in `before`; a completion/cancellation race; concurrent ABA/token-pointer reuse; cleanup under forced GC; races of release/destroy beyond the exercised ordering; migration at every await (not required); timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop-owner thread A, inline continuation on A, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14.0.0, gcc 11.4.0). Executor verification is verify67.py 271/271 PASS exit 0 over saved artifacts (runner first pass exit 1 — NameError STEP66 before any build/run, preserved under `logs/first-failed-runner/`; scaffold/adapt anchor stops and one runner summary-note regex corruption were fixed before any candidate run; verifier first pass 270/271 was solely its own first-pass preservation check, preserved under `logs/first-failed/` via preserve_firstpass67.py, candidate traces unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step67.log` sha256 `__FREEZELOG_SHA__`, binds `source_sha256=__PAIR_SHA__` with cp/cmp exit 0) and is therefore not a packet pin. There are no stale packet pins: `freeze_status67.py`/`copy_checkpoint_freeze67.py`/`verify_packet67.py` were final before the pending packet was rebuilt, and all packet pins were verified live at packaging (`make_ready67.py` holds on any mismatch). This receipt's own builder `make_ready67.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
"""
LIMITS = (LIMITS.replace("__FREEZELOG_SHA__", FREEZELOG_SHA)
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step67.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "[cp]" not in fl or "[cmp]" not in fl or "-> exit 0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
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
    old_kind = "- Packet kind: Step 67 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1
    tail = tail.replace(old_kind,
        "- Packet kind: Step 67 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready67.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 67 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; there are no stale pins at step 67 — freeze/copy/verify-packet scripts were final before the packet). Counters N=67/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n===== pdca references/check.md =====\n" + check_md
            + "\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[:len(CODER_HEADINGS)])
            + "\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[len(CODER_HEADINGS):])
            + "\n## PLAN Step 67 boundary (complete, verbatim)\n\n" + plan_text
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
    assert FREEZELOG_SHA in text
    assert PAIR_SHA in text
    if sha(STATUS) != status_pre:
        print("HOLD: status changed during packaging", file=sys.stderr)
        return 1
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == endm
    assert sha(STATUS) == PAIR_SHA
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} disclosed_stale_pins=0 coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA} status_unchanged=True")
    return 0

if __name__ == "__main__":
    sys.exit(main())
