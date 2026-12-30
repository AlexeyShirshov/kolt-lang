#!/usr/bin/env python3
"""Assemble Step 63 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet, PLAN/originals and every candidate pin carried in the packet,
then emits a READY receipt (complete check.md + applicable
pdca-coder/pdca-dotnet sections + frozen PLAN verbatim inline, cycle
brief/pins/evidence pointers from the frozen packet, originals bound
by hash) under a READY header with the literal primary attestation.
Holds (exit 1, no write) on any mismatch other than the two disclosed
bookkeeping scripts below. Two disclosed exceptions, verified live at
packaging and disclosed in LIMITS: freeze_status63.py and
copy_checkpoint_freeze63.py were finalized AFTER the pending packet was
built, so their packet pins are stale; their live hashes are verified
here and their executed outputs are the attested freeze pair / freeze
copy log binding PAIR_SHA. All other 201 packet pins must match live.
Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step63"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step63-pending-attestation.md"
OUT = STEP + "/check-receipt-step63-ready.md"
PAIR_SHA = "ee7019193324e51ed74630a116caf9e99525b2542acadae89143838e8dde9154"
PAIR_SIZE = 3072168
PACKET_SHA = "a2f4ace4d4fc8520e7dcffd7aff1e577f2ad061286628a8af32d74269eb8425b"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step63-boundary.md"
PLAN_SHA = "e85f98d9f1a8fd45cc9a4585d091726cc7d351d79af36d622683629df7f9c955"
HEAD = "eada4cf71e53660bdf91300a3c59b50fdcb9e823"
FREEZELOG_SHA = "f158c3009898a576457321f9bd7f2546387fe5daeb85fb339d776fb6d2b990b9"
FREEZE_SCRIPT_SHA = "44d51520a8e2ff4c050200882fd84283a3571e9d4109b1f7672b96460d17c043"
COPY_SCRIPT_SHA = "f08626f3e730ca945ca72c7b8a1478cd803e53e8d8545a9ce0319cf040ac00e0"
DISCLOSED_STALE_PINS = {
    "freeze_status63.py": ("122fb2994c4eaae3e80df21501cdeba8bbd0dc2fb89a5ffcfa659ccc9c70f07b", FREEZE_SCRIPT_SHA),
    "copy_checkpoint_freeze63.py": ("3a830cb3a66bbca526dd06727002a50805f156c467d0fb8982b20a7ef31c4957", COPY_SCRIPT_SHA),
}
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
ATTESTATION = """PRIMARY ATTESTATION — step-63 freeze checkpoint pair (N=63/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: ee7019193324e51ed74630a116caf9e99525b2542acadae89143838e8dde9154 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3072168/3072168; mtimes 2026-12-28 09:41:31 +0500 / 09:41:34 +0500.
- Git: ahead 32 (steps 31–62 local commits, not pushed); only status file modified-uncommitted; no step-63 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to ee701919…43838e8dde9154, superseding 31f4e743… pair.

Proceed with independent CHECK of the frozen step-63 candidate (inline fault ordering: an initially pending Task became Faulted INSIDE the active registration call; the inline continuation deferred delivery until ack; afterwards the same frame resumed exactly once with the terminal fault; executor checks 183/183 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 63 candidate at N=63/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible inline-fault scenario from the actual Kolt await — an initially pending Task<int> completes with an exception and the real CLR continuation publishes fault inside the still-unreturned registration call; the protocol defers delivery until confirmed yield, then the same coroutine resumes exactly once and passes the original fault to the native caller. Compiler `compiler/kolt_fault_native.py` (sha256 `0f5554bc…1b31a0`) and bridge `bridge/bridge.c` (sha256 `e1834584…ca4f5`) are byte-identical to the accepted Step 31/61/62 artifacts (fault branch before result extraction, single cmpxchg claim with outcome/ack flags and stage4/stage5 deferred traces; pre-lowering IR and library byte-identical to Steps 61/62). New fixture `fixture-faultinline/Reader.cs` (sha256 `bc3f937d…a1342fd`) is derived from the accepted faultdiag fixture only by TCS without RunContinuationsAsynchronously + step63 secondary text + comments; `fixture-faultdiag/Reader.cs` (sha256 `92dd4a60…ac28a`) stays byte-identical for regressions. The product delta is only the host (`host/Program.cs`, sha256 `50d33338…c41fac`) mode `faultinline` on the separate inline host (plus a COMPLETED_FIXTURE guard on the inline gate call).
- INLINE-FAULT-1 evidence (judge from saved traces, no reruns needed): the single is_completed query observes the SAME real Task pending (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, the pending branch — not the completed fast path, where the fastcompleted control shows query completed with bridgeRegister=0/claim=0 and no continuation). Inside the still-active registration call (`BRIDGE_ENTER op=register_continuation`) the gate faults that same Task before ContinueWith (`REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False taskStatusBeforeGate=WaitingForActivation` -> `REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True taskStatusAfterGate=Faulted`, same handle/taskId/token on thread A), and the ExecuteSynchronously CLR continuation then runs inline on the registration thread strictly between gate-done and the `CONTINUATION_REGISTERED` mark (`continuationEnterSoFar=1`, `antecedentCompleted=True`, `CLR_CONTINUATION_ENTER antecedentStatus=Faulted` with osTid equal to thread A's osTid — asserted by the host (`CHECK_PASS inline continuation osTid=… expected same thread A=…`) and bound by the verifier against `THREAD_A_ENTER`/gate/stage4 osTids), calling the native C ABI trampoline with the opaque token and publishing stage1->stage4 (`outcome=1 acked=0 claim=0 resume_count=0 osTid=A`) before `CONTINUATION_REGISTERED` returns and before the genuine suspension returns (`HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 claim=0`, probe_before seq=1 on the same frame). That window plus osTid=A distinguishes inline from the completed fast path, from `before` (gate after ramp return on a pool thread: `HOST_FAULTING_GATE_BEFORE_ACK` markers, yield observed Pending/outcome=0 — both absent/excluded on the inline traces), and from another thread's callback arriving between registration marks (other-thread osTid would differ from A).
- INLINE-FAULT-2 evidence: the outcome is preserved with no claim or resume of the active frame until confirmed yield (`HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True outcome=1 acked=0 claim=0 resume_count=0`, faultExtracts=0/resultExtracts=0/bridgeFaultCode=0/bridgeIsFaulted=0 — no diagnostic extraction before ack, no frame re-entry, probe_after absent before ack). After the actual yield and its acknowledgement (`HOST_YIELD_ACK`->stage11->stage6 single synchronized claim origin=2) the same generated frame resumes exactly once on thread A (`CORO_PROBE_AFTER` same frame/token, afterTid=beforeTid=A=continuation osTid) and the native caller receives exactly one fault belonging to the original Task (`HOST_ACK_RETURN ack_result=-987654321 acked=1 outcome=1 claim=1`, `RESULT=OK mode=faultinline result=-987654321 faultKind=2 faultCode=31061 origin=2 inlineFault=1 inlineAlready=1 continuationResult=-2147483647`, faultExtracts=1, resultExtracts=0/bridgeResult=0 — not success (seed+35), not cancellation, not a secondary diagnostic fault, and no managed unwinding through the ABI). Diagnostic independence is shown, not assumed: the Message getter of the fixture with throwing Message is ACTUALLY read after ack on the resume thread A (exactly one `DIAG_MESSAGE_GETTER_ATTEMPT` printed from inside the getter, managed thread equal to `THREAD_A_ENTER`, ordered after `HOST_YIELD_ACK`/`CORO_PROBE_AFTER` and before `TASK_FAULT_EXTRACT`) and its throw is caught protected on the managed side (`messageDiag=caught-threw`, fallback `<message-getter-threw>`, second exception `System.InvalidOperationException`/`second-exception-from-Message-getter-step63-diag` recorded; code 31061 bound to the original `InteropProbe.BadMessageException` type). This distinguishes a protected executed Message read from an intentional decision not to read it — had the getter not been read, the attempt marker would be absent, no caught-threw claim could be made, and an unexecuted accessor is not credited. The faultbefore (Step 62 before-ordering, pool continuation), faultdiag (after, origin=1, stage5) and plain fault (31031, `messageDiag=ok`, no getter attempt) regressions on the same library show the orderings/branches are distinguishable.
- INLINE-FAULT-3 evidence: Task handle, token and frame remain valid through last use, including the active registration call (same handle/taskId/token carried by the pending query, the inline gate, the inline continuation/trampoline and the resume-segment extraction; the rooted GCHandle is released exactly once by the generated fault segment only after fault extraction — second host probe ret=0/Missing, releaseCount=1 — and diagnostic data is extracted before that release; the frame is not destroyed before the resume completes). The token remains valid through the inline publication inside registration until its release after the exactly-once child/parent destroys on loop owner A (tokenRelease=1/0); a live reprobe is refused (stage9, claim/resume_count stay 1, no second outcome) and retired-token entries are refused without dereference (stage10 x2, INT_MIN, retiredClaim=1 unchanged) — no repeated resume, concurrent destroy or retired-token use in the checked ordering. Full argv/cwd/exit/UTC, dotnet 10.0.401, gcc 11.4.0, pinned user-local LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH and target x86_64-pc-linux-gnu are preserved per run in `logs/`.
- NOT proven and not to be credited: migration on the fault path (the inline publication and ack-path resume on thread A are consequences of the ordering/claim protocol, not migration evidence; A-to-B acceptance remains with the Step 29 after-yield scenario and inline does not extend it); cancellation discrimination on this path; arbitrary diagnostic accessors (`StackTrace`/`ToString`/inner-exception reads — only the `Message` read is protected here); concurrent ABA/token-pointer reuse; new cleanup guarantees under forced GC; races of completion/cancellation/release/destroy; timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (single loop-owner thread A performing registration+gate+continuation+ack, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14, gcc 11.4.0). Executor verification is verify63.py 183/183 PASS exit 0 over saved artifacts (runner first pass exit 0 failures=[]; adapt-script anchor asserts stopped before any candidate write; verifier first pass 181/183 was its own predicate-reject count expectation (18 vs actual 19) plus its own first-pass preservation check, preserved under `logs/first-failed/` and fixed verifier-only by fix_verify63.py count 18->19, candidate traces unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log and stale-pin disclosure (verified explicitly at packaging): the pending packet was built before `freeze_status63.py`/`copy_checkpoint_freeze63.py` were finalized, so their packet pins are stale (packet sha256 `122fb299…c70f07b` and `3a830cb3…4957`); their live hashes (sha256 `__FREEZE_SCRIPT_SHA__` and `__COPY_SCRIPT_SHA__`) were re-verified at packaging by `make_ready63.py` from the live files, and their executed outputs are the attested freeze pair and the freeze log below — these bookkeeping scripts do not affect candidate behavior. The freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step63.log` sha256 `__FREEZELOG_SHA__`, binds `source_sha256=__PAIR_SHA__` with cp/cmp exit 0) and is therefore not a packet pin. All other 201 packet pins were verified live at packaging. This receipt's own builder `make_ready63.py` and its pin-check helper `check_pins63.py` are post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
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
    disclosed = 0
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if rel in DISCLOSED_STALE_PINS:
            stale_sha, live_sha = DISCLOSED_STALE_PINS[rel]
            if expected != stale_sha:
                errs.append(f"disclosed stale-pin packet hash mismatch {rel}")
            elif not os.path.isfile(p) or sha(p) != live_sha:
                errs.append(f"disclosed live pin mismatch {rel}")
            else:
                disclosed += 1
            continue
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    if disclosed != len(DISCLOSED_STALE_PINS):
        errs.append(f"disclosed stale pins verified {disclosed}/{len(DISCLOSED_STALE_PINS)}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step63.log"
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
    old_kind = "- Packet kind: Step 63 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1
    tail = tail.replace(old_kind,
        "- Packet kind: Step 63 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready63.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 63 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; the two disclosed stale bookkeeping-script pins are explained in Ready scope). Counters N=63/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n===== pdca references/check.md =====\n" + check_md
            + "\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[:len(CODER_HEADINGS)])
            + "\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[len(CODER_HEADINGS):])
            + "\n## PLAN Step 63 boundary (complete, verbatim)\n\n" + plan_text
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
    assert DISCLOSED_STALE_PINS["freeze_status63.py"][0] in text
    assert DISCLOSED_STALE_PINS["copy_checkpoint_freeze63.py"][0] in text
    if sha(STATUS) != status_pre:
        print("HOLD: status changed during packaging", file=sys.stderr)
        return 1
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == endm
    assert sha(STATUS) == PAIR_SHA
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)-disclosed} disclosed_stale_pins={disclosed} coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA} status_unchanged=True")
    return 0

if __name__ == "__main__":
    sys.exit(main())
