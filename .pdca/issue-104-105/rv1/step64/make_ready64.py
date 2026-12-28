#!/usr/bin/env python3
"""Assemble Step 64 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet, PLAN/originals and every candidate pin carried in the packet,
then emits a READY receipt (complete check.md + applicable
pdca-coder/pdca-dotnet sections + frozen PLAN verbatim inline, cycle
brief/pins/evidence pointers from the frozen packet, originals bound
by hash) under a READY header with the literal primary attestation.
Holds (exit 1, no write) on any mismatch other than the two disclosed
bookkeeping scripts below. Two disclosed exceptions, verified live at
packaging and disclosed in LIMITS: freeze_status64.py and
copy_checkpoint_freeze64.py were finalized AFTER the pending packet was
built, so their packet pins are stale; their live hashes are verified
here and their executed outputs are the attested freeze pair / freeze
copy log binding PAIR_SHA. All other packet pins must match live.
Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step64"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step64-pending-attestation.md"
OUT = STEP + "/check-receipt-step64-ready.md"
PAIR_SHA = "c3da97c0e62a4c5c7c7a01c6e953bffac1fd6d8ef21908cbd1d18bbe75e4a627"
PAIR_SIZE = 3129737
PACKET_SHA = "9e8bd8aaf2e27660eb36cc860421f5f442a759ea34bcc9816a81331b693fb14d"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step64-boundary.md"
PLAN_SHA = "f5781a50372afa82428e30e20e4ce61cbcc7acfc91fc3e418bca9611511971d2"
HEAD = "0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816"
FREEZELOG_SHA = "e3045af68297d4483324ee4898e566c8fbda6103ab1784303a1d636156f4eb58"
FREEZE_SCRIPT_SHA = "47d0f95bcaf5cb03372cc3a62fbb96bf6a5a2eae96b8fcdda476e2e0027db09c"
COPY_SCRIPT_SHA = "8c1cfe21ac2c2ed4dee9fb5dd5f85ff154104e3906c27a12706359cf35aec81c"
DISCLOSED_STALE_PINS = {
    "freeze_status64.py": ("44d51520a8e2ff4c050200882fd84283a3571e9d4109b1f7672b96460d17c043", FREEZE_SCRIPT_SHA),
    "copy_checkpoint_freeze64.py": ("f08626f3e730ca945ca72c7b8a1478cd803e53e8d8545a9ce0319cf040ac00e0", COPY_SCRIPT_SHA),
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
ATTESTATION = """PRIMARY ATTESTATION — step-64 freeze checkpoint pair (N=64/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c3da97c0e62a4c5c7c7a01c6e953bffac1fd6d8ef21908cbd1d18bbe75e4a627 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3129737/3129737; mtimes 2026-12-28 09:55:17 +0500 / 09:55:17 +0500.
- Git: ahead 33 (steps 31–63 local commits, not pushed); only status file modified-uncommitted; no step-64 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to c3da97c0…e4a627, superseding 844476e0… pair.

Proceed with independent CHECK of the frozen step-64 candidate (fault-path migration: the same Task became Faulted only after yield confirmation; distinct OS TIDs recorded inside the same coroutine on A and B with A alive; the fault was extracted exactly once on B; executor checks 224/224 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 64 candidate at N=64/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible after scenario — the Kolt-generated coroutine suspends on A on a real pending Task<int> and returns control to the loop; the fixture holds the fault until the native caller confirms the yield, then the same Task transitions to Faulted and the same coroutine resumes on a distinct OS thread B while A remains alive, the native caller receiving exactly one fault. Compiler `compiler/kolt_fault_native.py` (sha256 `0f5554bc…1b31a0`) and bridge `bridge/bridge.c` (sha256 `e1834584…ca4f5`) are byte-identical to the accepted Step 31/61/62/63 artifacts (single synchronized claim with outcome/ack flags, fault branch before result extraction, Step-29 in-coroutine probes; pre-lowering IR and library byte-identical to Steps 31/61/62/63). No new fixture: faultmig reuses the accepted plain-fault fixture surface (`fixture-faultdiag/Reader.cs` sha256 `92dd4a60…ac28a`, TCS with RunContinuationsAsynchronously, `FaultPending()` code 31031) on the existing FaultHost binary. The product delta is only the host (`host/Program.cs`, sha256 `924626a8…16ff5`) mode `faultmig` on the plain-fault ack-first path, plus `_faultExtractOsTid` recorded in the fault-code callback and `faultMig`/`faultExtractOsTid` RESULT fields; the proof delta is `faultmig_predicate64.py` (sha256 `c2160860…863a98`), which — unlike the Step 31–63 predicates — requires distinct in-coroutine TIDs on the fault path.
- FAULT-MIGRATION-1 evidence (judge from saved traces, no reruns needed): the actual Kolt await on A receives a real pending Task<int> (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, the pending branch — not the completed fast path, where the fastcompleted control shows bridgeRegister=0/claim=0 and no probes), suspends and returns control to the loop (parentDone=0 at yield). The native caller then confirms the yield (`HOST_YIELD_ACK` -> stage11 -> stage5 deferred -> `HOST_ACK_RETURN ack_result=-2147483647 acked=1 outcome=0 claim=0`: outcome held, no claim/resume yet, stage4 absent), the loop progresses on A while Pending (3x `LOOP_PROGRESS taskState=Pending tokenDone=0 claim=0`), and only then the fixture faults that SAME Task (`HOST_FAULTING_GATE` -> `HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1 outcome=0 claim=0`, same handle). Source, generated IR (probe_before immediately before `coro.suspend`; single is_completed query) and runtime events link pending Task, suspension, loop progress, acknowledgement and the actual fault, distinguishing this from the completed path (no suspend/outcome-held window), from early publication before/inline (stage4/origin=2, gate markers and same-thread traces are rejected under faultmig), and from a substituted native status (the fault is bound to the Task's stored `System.InvalidOperationException("kolt-step31-fixture-fault")` by the extract marker and RESULT faultType/faultMessage, not asserted by the host alone).
- FAULT-MIGRATION-2 evidence: actual OS TIDs are recorded inside the SAME generated coroutine immediately before the await (`CORO_PROBE_BEFORE … tid=<A> seq=1 match_a=1`, emitted by the bridge probe called from the generated initial segment) and at entry to its resumed continuation on the fault path (`CORO_PROBE_AFTER … tid=<B> seq=1 a_tid=<A> a_alive=1 distinct=1`, emitted by the bridge probe called first in the generated resume segment, before the `kolt_clr_task_is_faulted` query — both placements IR-verified). TIDs differ (example seed7 run1: A=1580390, B=1580407), coroutine identity matches (same token, same tokenChild/childframe across both probes, `CORO_PROBE_AFTER_OBSERVED tokenChildNow` still equal, seqs 1/1), and A is alive during the resume on B by two independent observations bound in the traces: the bridge /proc check at probe_after (`a_alive=1 procPath=/proc/<pid>/task/<A>`) and the managed `Thread.IsAlive` at continuation enter (`THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True aOsTid=<A> continuationOsTid=<B>`). Resume goes directly through the CLR continuation -> native C ABI trampoline with the opaque token (`CLR_CONTINUATION_ENTER antecedentStatus=Faulted` same token on B -> stage1 -> single claim stage6 origin=1 osTid=B -> resume); the managed continuation osTid, stage6 osTid and faultExtractOsTid are bound EQUAL to the in-coroutine probe_after TID by host Expect, predicate and verifier, but they do not substitute for it — a trace whose continuation ran on A, or whose probe_after equals A, is rejected under faultmig (see the `faultmig-on-faultinline`/`faultmig-on-faultbefore` receipts).
- FAULT-MIGRATION-3 evidence: the continuation on B handles the fault of the SAME Task. The resumed segment branches on `kolt_clr_task_is_faulted` before any result extraction and extracts the terminal fault exactly once on B (`TASK_FAULT_EXTRACT status=Faulted innerType=System.InvalidOperationException innerMessage=kolt-step31-fixture-fault faultCode=31031 osTid=<B>`, handle/taskId equal to the continuation's, after `CORO_PROBE_AFTER`); the native caller receives exactly one terminal fault (`RESULT=OK mode=faultmig result=-987654321 faultKind=2 faultCode=31031 origin=1 faultMig=1 faultExtractOsTid=<B>`, continuation trampoline result=-987654321, faultExtracts=1, resultExtracts=0/bridgeResult=0) — no success (not seed+35; the accepted `7 + 35 = 42` after-regression on the same library is preserved separately), no cancellation, and no managed exception unwinding through the C ABI (fault-code callback never throws; an error in the managed host instead of the resume, or a single nonzero exit code, does not satisfy the predicate, which requires the full marker chain through RESULT/signal).
- FAULT-MIGRATION-4 evidence: frame ownership transfer is synchronized — exactly one stage6 claim and one resume (claim/resume_count stay 1 through the live reprobe, which is refused at stage9), no concurrent destroy in the checked ordering; Task handle, token and frame remain valid through last use (handle rooted until the single generated release in the fault branch on B, second host probe ret=0/Missing; token in the bridge live registry from create through ack/claim/reprobe until host release after destroys on A, tokenRelease=1/0; frame destroyed exactly once on A after the done signal, repeats guarded; retired token refused by the bridge registry without dereference, stage10 x2 INT_MIN, retiredClaim=1 unchanged). A-stack references are excluded/protected as recorded in observation §3: values live across suspend (seed, task handle) are spilled into the coro frame by the lowering; on A after suspend return the host holds only opaque handle/token/frame values and does not dereference the frame while B resumes (the ack entry touches only bridge-owned token flags and defers at stage5 without resuming when outcome is unset; A then runs loop work and the fault gate through the rooted handle and blocks on the done event); B accesses the frame only after winning the single seq_cst claim (both-flags store/fence/load + one cmpxchg); A resumes touching token/frame and all loop-affine cleanup (destroys, token release, retired probes) only after the B trampoline return signals done — loop-affine work stays on the loop owner. The direct path has no libuv wakeup, polling, synchronous waiting, dedicated waiting thread or Kolt scheduler (continuation delivery is the CLR async scheduling of the RCA task to the thread pool, then the direct trampoline call).
- NOT proven and not to be credited: migration in `before`/`inline` orderings (the Step 62/63 same-thread fault traces are regressions here and are rejected under faultmig); cancellation on B or its discrimination; other diagnostic accessors (`StackTrace`/`ToString`/inner-exception reads are not exercised as migration evidence — plain fault path reads only the stored exception type/message under protection, messageDiag=ok); concurrent ABA/token-pointer reuse; cleanup under forced GC; races of completion/cancellation/release/destroy beyond the exercised ack->fault ordering; migration at every await (not required); timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop-owner thread A + thread-pool continuation B, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14.0.0, gcc 11.4.0). Executor verification is verify64.py 224/224 PASS exit 0 over saved artifacts (runner first pass exit 0 failures=[]; adapt_runner64 anchor assert stopped before any candidate write, anchor fixed in the adapt script only; verifier first pass 223/224 was solely its own first-pass preservation check, preserved under `logs/first-failed/` via preserve_firstpass64.py, candidate traces/host/fixture/IR unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log and stale-pin disclosure (verified explicitly at packaging): the pending packet was built before `freeze_status64.py`/`copy_checkpoint_freeze64.py` were finalized, so their packet pins are stale (packet sha256 `44d51520…d17c043` and `f08626f3…ac00e0`); their live hashes (sha256 `__FREEZE_SCRIPT_SHA__` and `__COPY_SCRIPT_SHA__`) were re-verified at packaging by `make_ready64.py` from the live files, and their executed outputs are the attested freeze pair and the freeze log below — these bookkeeping scripts do not affect candidate behavior. The freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step64.log` sha256 `__FREEZELOG_SHA__`, binds `source_sha256=__PAIR_SHA__` with cp/cmp exit 0) and is therefore not a packet pin. All other 220 packet pins were verified live at packaging. This receipt's own builder `make_ready64.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step64.log"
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
    old_kind = "- Packet kind: Step 64 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1
    tail = tail.replace(old_kind,
        "- Packet kind: Step 64 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready64.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 64 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; the two disclosed stale bookkeeping-script pins are explained in Ready scope). Counters N=64/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n===== pdca references/check.md =====\n" + check_md
            + "\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[:len(CODER_HEADINGS)])
            + "\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[len(CODER_HEADINGS):])
            + "\n## PLAN Step 64 boundary (complete, verbatim)\n\n" + plan_text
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
    assert DISCLOSED_STALE_PINS["freeze_status64.py"][0] in text
    assert DISCLOSED_STALE_PINS["copy_checkpoint_freeze64.py"][0] in text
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
