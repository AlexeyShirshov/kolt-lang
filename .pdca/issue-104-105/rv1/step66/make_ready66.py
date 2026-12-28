#!/usr/bin/env python3
"""Assemble Step 66 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet, PLAN/originals and every candidate pin carried in the packet,
then emits a READY receipt (complete check.md + applicable
pdca-coder/pdca-dotnet sections + frozen PLAN verbatim inline, cycle
brief/pins/evidence pointers from the frozen packet, originals bound
by hash) under a READY header with the literal primary attestation.
Holds (exit 1, no write) on any mismatch. There are no stale pins:
freeze_status66.py/copy_checkpoint_freeze66.py/verify_packet66.py were
final before the pending packet was rebuilt, so every packet pin must
match live. The freeze copy log was necessarily written after the
packet and is therefore not a packet pin; it is verified here by
hash and binding. Does not modify status or candidate files. No
runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step66"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step66-pending-attestation.md"
OUT = STEP + "/check-receipt-step66-ready.md"
PAIR_SHA = "4d4fe179dce84c07a2a32f02f77a082656edf069e84d549faac16835f2e23d31"
PAIR_SIZE = 3251947
PACKET_SHA = "4083bfacbc0f83ee84ac6729d5755ac189b9f11cdc8e544934cd954ca5f5a9f5"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step66-boundary.md"
PLAN_SHA = "1f7609b53a135a16b475835f666181ff7e9e0fcc8f9e44169ecc3735e8500dfb"
HEAD = "62a382e34a12277bc9cb7db3db72636b308337cc"
FREEZELOG_SHA = "0a6fc1a40d4b79a66918eb3897604a175d5bbba2cc290e89d7e002065e268543"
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
ATTESTATION = """PRIMARY ATTESTATION — step-66 freeze checkpoint pair (N=66/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 4d4fe179dce84c07a2a32f02f77a082656edf069e84d549faac16835f2e23d31 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3251947/3251947; mtimes 2026-12-28 10:25:43 +0500 / 10:25:46 +0500.
- Git: HEAD 62a382e34 (step 65; server branch verified at same SHA via ls-remote earlier); only status file modified-uncommitted; no step-66 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 4d4fe179…f2e23d31, superseding 7197000e… pair.

Proceed with independent CHECK of the frozen step-66 candidate (early cancel ordering: cancellation published after ramp return but before acknowledgement and remained deferred with no resume; after ack the same frame resumed exactly once with the terminal canceled outcome; executor checks 225/225 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 66 candidate at N=66/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible before scenario — the actual Kolt await suspends on a real pending CLR Task; after native ramp return, while acknowledgement has NOT yet been given, cancellation transitions the SAME Task to terminal Canceled; the registered CLR continuation publishes the outcome through the native C ABI trampoline with an opaque operation token BEFORE acknowledgement; before acknowledgement the cancellation remains a deferred outcome conferring no resume right; after acknowledgement the single synchronized claim leads to exactly one resume of the same frame; the native caller receives exactly one canceled outcome distinguishable from fault and success, without managed unwinding through the C ABI. Compiler `compiler/kolt_cancel_native.py` (sha256 `0fafaa4d…f232`) and bridge `bridge/bridge.c` (sha256 `0cca1b9f…0100`) are byte-identical to the accepted Step 32/65 artifacts (single synchronized claim with outcome/ack flags, cancel branch before fault branch and before result extraction, Step-29 in-coroutine probes; pre-lowering IR byte-identical to Step 32). Fixture unchanged: `fixture-cancel/Reader.cs` sha256 `c8514fb5…9deb5` (TCS with RunContinuationsAsynchronously + CancellationTokenSource registered `TrySetCanceled(cts.Token)`; `RequestCancelPending()` returns 1 only on observed `IsCanceled` of the same Task). The product delta is only the host (`host/Program.cs`, sha256 `6a4b3225…a40edc3`) mode `cancelbefore` mirroring the accepted Step 62 `faultbefore` block; the proof delta is `earlycancel_predicate66.py` (sha256 `3f7c2aba…f7e49`), which accepts cancelbefore traces only under cancelbefore (stage4 deferred before ack + origin=2 required) and rejects ack-first cancel/cancelmig traces under it and vice versa. The ack-first gate observation in the host was made race-tolerant only (status captured once; Canceled/Faulted-or-Missing accepted there); the credited cancelbefore block was unchanged by that fix.
- EARLY-CANCEL-1 evidence (judge from saved traces, no reruns needed): the actual Kolt await on A receives a real pending Task<int> (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, single query), registers the continuation once on the opaque token, records `CORO_PROBE_BEFORE tid=<A> seq=1 match_a=1` inside the generated coroutine immediately before `coro.suspend` (IR-verified placement), and genuinely suspends returning control to the loop (ramp return; `HOST_YIELD_OBSERVED … parentDone=0 taskState=Pending outcome=0 acked=0`). BEFORE any acknowledgement the fixture cancels that SAME Task (`HOST_CANCEL_REQUESTING_BEFORE_ACK taskStatusBefore=WaitingForActivation acked=0 outcome=0 claim=0 bridgeReleaseBefore=0` -> terminal `taskStatus=Canceled acked=0`, same handle) and its registered CLR continuation enters with `antecedentStatus=Canceled` (same handle/taskId/token, distinct pool thread B, A alive) and publishes the outcome through the native C ABI trampoline before ack (stage1 -> stage4 `outcome=1 acked=0 claim=0 resume_count=0`). Source, generated IR and runtime events link Task, token and frame with ramp return, terminal Task state, publication and acknowledgement, distinguishing `before` from `after` (stage5 ack-first + origin=1), from inline registration (continuation on pool B after ramp return; TCS `RunContinuationsAsynchronously` never runs continuations inline on the completing thread), and from cancellation of only a continuation or a native wait (terminal `Canceled` is observed on the same awaited Task in the gate, in the continuation antecedent and in `TASK_CANCEL_QUERY`/`TASK_CANCEL_EXTRACT`; the request alone without the observed terminal state is not credited).
- EARLY-CANCEL-2 evidence: before acknowledgement the outcome is deferred with no resume right — at `HOST_DEFERRED_OBSERVED_BEFORE_ACK` (continuation trampoline already returned DEFERRED, `CLR_CONTINUATION_DEFERRED`): `outcome=1 acked=0 claim=0 resume_count=0 continuationResult=-2147483647 cancelExtracts=0 resultExtracts=0 faultExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled`, no `CORO_PROBE_AFTER` yet, frame not re-entered. Only after `HOST_YIELD_ACK` does the single synchronized claim fire (stage11 -> stage6 `origin=2 claim=1 resume_count=1`, same token), resuming the SAME frame exactly once: `CORO_PROBE_AFTER` first in the generated resume segment (same token/childframe, seq=1, tid=A the ack thread, distinct=0 — no migration claimed), then `TASK_CANCEL_QUERY status=Canceled` and `TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031` exactly once on A (`cancelExtractOsTid` == probe_after TID, handle/taskId == continuation), no `Task.Result` access (bridgeResult=0, resultExtracts=0, faultExtracts=0); the native caller receives exactly one terminal canceled (`HOST_ACK_RETURN ack_result=-987654322`, `RESULT=OK mode=cancelbefore result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=2 earlyCancel=1 deferredBeforeAck=1 continuationResult=-2147483647`, loopDispatched=0) — distinguishable from fault (`-987654321`/kind 2/code 31031, preserved as faultreg on the same library) and from success (not seed+35; accepted `7 + 35 = 42` after-regression preserved separately) — with no managed exception unwinding through the C ABI (cancel callbacks read Status/IsCanceled only, never throw; process exit 0 with empty stderr, the terminal outcome carried by token/ABI values). The trace `Canceled -> publication (stage4) -> defer -> acknowledgement (stage11) -> claim (stage6 origin=2) -> resume (probe_after on A) -> native canceled` shows real delivery and distinguishes premature resume (claim/resume_count=0, no probe_after before ack), lost wakeup (the deferred outcome is claimed exactly once after ack) and host-only completion (extraction performed by the generated cancel segment of the same resumed frame).
- EARLY-CANCEL-3 evidence: the early outcome alone releases nothing — `bridgeRelease=0` at the deferred observation and the first (single) `BRIDGE_ENTER op=release` strictly after `TASK_CANCEL_EXTRACT` (index-checked by runner, predicate and verifier); Task handle rooted (`GCHandle`) until the single generated release in the cancel branch (second host probe ret=0/Missing), cancel code extracted before that release; token valid in the bridge live registry through publication (stage4), ack (stage11/stage6) and the refused live reprobe (stage9, claim/resume_count unchanged at 1), released exactly once after destroys on A (tokenRelease=1/0); child/parent frames destroyed exactly once each on loop owner A (repeats guarded); retired token refused by the bridge registry without dereference (stage10 x2 INT_MIN, retiredClaim=1 before/after); no repeated resume, concurrent destroy or retired-token use in the checked scenario; all cleanup observed before process exit (`SUPERVISOR_JOINED`). The bench wait on `_deferredEvent` synchronises observation of the deferred trampoline return only (as in accepted Step 62); delivery is the ack claim, not a wait on the awaited Task. Recipe preserves actual commands, versions, target and exit codes per log.
- NOT proven and not to be credited: inline cancellation; migration in `before`/`inline` (resume on ack thread A is the claim protocol's observable consequence, not migration evidence; A->B acceptance remains with the separately checked `after` scenarios); a new completion/cancellation race; concurrent ABA/token-pointer reuse; cleanup under forced GC; races of release/destroy beyond the exercised ordering; migration at every await (not required); timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop-owner thread A + thread-pool continuation B, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14.0.0, gcc 11.4.0). Executor verification is verify66.py 225/225 PASS exit 0 over saved artifacts (runner first pass exit 1 — credited traces already RESULT=OK/exit 0, failures from helper order lists and ack-first gate-observation races, preserved under `logs/first-failed-runner/`; runner second pass exit 1 — gate messages contained extract substrings counted by helpers, preserved under `logs/first-failed-runner-pass2/`; verifier first pass 224/225 was solely its own first-pass preservation check, preserved under `logs/first-failed/` via preserve_firstpass66.py, candidate traces unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step66.log` sha256 `__FREEZELOG_SHA__`, binds `source_sha256=__PAIR_SHA__` with cp/cmp exit 0) and is therefore not a packet pin. Unlike step 64 there are no stale packet pins: `freeze_status66.py`/`copy_checkpoint_freeze66.py`/`verify_packet66.py` were final before the pending packet was rebuilt, and all packet pins were verified live at packaging (`make_ready66.py` holds on any mismatch). This receipt's own builder `make_ready66.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step66.log"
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
    old_kind = "- Packet kind: Step 66 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1
    tail = tail.replace(old_kind,
        "- Packet kind: Step 66 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready66.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 66 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; there are no stale pins at step 66 — freeze/copy/verify-packet scripts were final before the packet). Counters N=66/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n===== pdca references/check.md =====\n" + check_md
            + "\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[:len(CODER_HEADINGS)])
            + "\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[len(CODER_HEADINGS):])
            + "\n## PLAN Step 66 boundary (complete, verbatim)\n\n" + plan_text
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
