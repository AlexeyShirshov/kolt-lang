#!/usr/bin/env python3
"""Assemble Step 60 READY receipt from the frozen PENDING packet.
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
STEP = WT + "/.pdca/issue-104-105/rv1/step60"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step60-pending-attestation.md"
OUT = STEP + "/check-receipt-step60-ready.md"
PAIR_SHA = "6ebfcfb8b3f0fee5cc30e93550ff1619fa4438b8ca5447dcdacf88c8adcc3c9b"
PAIR_SIZE = 2915870
PACKET_SHA = "2b31f75a14497cbfcba459c835a5e1ca9e993ec6ec0eb3d0daf052acc8f41d72"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step60-boundary.md"
PLAN_SHA = "d0af36339a13e01ef2be718cd2705b7292e0ad390bc961fef120cd5cdb7cbcfb"
HEAD = "4d27e92b15f1a932bd9c0fc2305a406193eaf0d5"
FREEZELOG_SHA = "884d4c9c6830342e0c6969691586539bdea0f07619e8c5fb72dd14ed6cc04176"
FREEZE_SCRIPT_SHA = "2e0ade189bd3909fcf88e0cf505239def8c7adf09426b28a0606b53e7b46ec2f"
COPY_SCRIPT_SHA = "d75724df61ebcd337e09ccdc0997df46a6e0c727a3b3119196c1ccc48519344b"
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
ATTESTATION = """PRIMARY ATTESTATION — step-60 freeze checkpoint pair (N=60/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 6ebfcfb8b3f0fee5cc30e93550ff1619fa4438b8ca5447dcdacf88c8adcc3c9b (identical on both copies, primary-computed)
- cmp exit 0; sizes 2915870/2915870; mtimes 2026-12-28 09:00:01 +0500 / 09:00:05 +0500.
- Git: ahead 29 (steps 31–59 local commits, not pushed); only status file modified-uncommitted; no step-60 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 6ebfcfb8…adcc3c9b, superseding 19521acf… pair.

Proceed with independent CHECK of the frozen step-60 candidate (teardown-wins ordering under forced GC: teardown closed the resume right first, forced GC completed inside the overlap, and the delivered callback was rejected without resume and without a second outcome; executor checks 352/352 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 60 candidate at N=60/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible scenario after confirmed yield — the real CLR continuation and teardown of one Kolt operation overlap, a forced managed GC actually completes inside this interval, and teardown first closes the resume right; the callback is safely rejected and the closed coroutine does not resume. Compiler `compiler/kolt_own_native.py` (sha256 `72128018…626c1d`) and bridge `bridge/bridge.c` (sha256 `b855b9cd…57490`) are byte-identical to the accepted Step 36/59 artifacts (ownership-first trampoline, single cmpxchg claim; canonical IR identical); the only product delta is the host (`host/Program.cs`, sha256 `b3d64666…4831`) with mode `gc-own-teardown` derived from the accepted Step 59 (n=2) host.
- GC-TEARDOWN-WINS-1 evidence (judge from saved traces, no reruns needed): after the proven yield (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 Pending loop dispatches) the teardown attempt entered before the gate, the SAME Task completed, and the actual registered CLR continuation entered and holds BEFORE the trampoline (`OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True`); the teardown close then WINS the bridge gate (`OWNERSHIP_TEARDOWN_WON` seq=1 OPEN->TEARDOWN_CLOSED ret=1, `OWN_TEARDOWN_CLOSE_RETURNED callbackEnteredSignaled=True ownershipState=2`). Loop-owner A then snapshots `HOST_GCTEARDOWN_OBSERVED` (teardownWonSignaled=True, closeRet=1, teardownReturned=0, teardownAlive=True, ownershipState=2, continuationEnter=1, continuationAfter=0, sameTaskObject=True, liveRoots=1, rootAllocated=True, claim=0, resumeCount=0, tokenDone=0, frames not done, tokenChildSame=True, bridgeRelease=0, bridgeResult=0, same handle/taskId/token/child/parent/TaskObjectId, pairwise distinct OS tids), allocates 8388608 bytes of unreachable garbage and runs exactly one `GC.Collect(2, GCCollectionMode.Forced, true, true)` + `WaitForPendingFinalizers`: `HOST_GCTEARDOWN_COLLECT_RETURNED` shows gen2Delta=1 (0->1 in both seeds, gen0/gen1 deltas recorded, total memory fell) with the identical retention snapshot (ownershipState=2, teardownReturned=0, continuationAfter=0, claim=0) — the collection ACTUALLY completed inside the interval, strictly after the close win (seq=1) and before destroys and before the callback delivery/refusal (seq=2). This distinguishes it from GC-then-callback (collection after callback-enter and close-win, strictly before callback delivery), teardown-completed-then-callback (teardownReturned=0 and the teardown thread alive/waiting during both snapshots; its ATTEMPT_RETURN and join occur only after destroys), GC before the callback entered (continuationEnter=0, no close win yet), and two sequential attempts (attempt intervals overlap; bridge seq won1 < refused2).
- GC-TEARDOWN-WINS-2 evidence: only after `HOST_GCTEARDOWN_CONFIRMED` and the exactly-once destroys/releases below does A release the held callback; the delivery is observed on the callback thread (`OWN_CALLBACK_ATTEMPT_RELEASED teardownCompleteSignaled=True` -> `OWN_CALLBACK_GC_OBSERVED gcCompleted=1 gcGen2Delta=<bound delta> beforeTrampoline=True`) and then refused by the ownership gate before any access to the closed state (`OWNERSHIP_RESUME_REFUSED_CLOSED` seq=2 > won seq=1, `RESUME_TRACE stage=12 ownership=teardown_closed`, trampoline result -2147483648) — actual delivery is distinguished from an absent callback, a timeout (all waits signaled True), and retired-state access. The generated resume segment never ran: no stage1/6/9 traces, no `CORO_PROBE_AFTER`, no result/fault/cancel extraction, bridge result/release/fault/cancel counts 0, claim/resume_count never granted, retiredClaim=0 before and after refusal. Exactly one documented closure outcome is published (`RESULT=OK mode=gc-own-teardown result=none_closed ownershipState=2`); the refused callback repeats no destroy and publishes no second outcome (`tokenReleaseSecond=0 handleReleaseSecond=0`).
- GC-TEARDOWN-WINS-3 evidence: per-resource last uses are recorded separately, not inferred from the single teardown-complete signal. Frame child/parent: last dereferences are the GC retention snapshots (tokenChildSame=True, childDone=parentDone=0) before exactly-once destroys on loop owner A after `HOST_GCTEARDOWN_CONFIRMED`. Token allocation: last dereferences are the GC snapshots (claim=0, resumeCount=0, tokenDone=0) and the retire-snapshot inside tokenRelease; after `HOST_OWN_TOKEN_RELEASE` only pointer-value bridge queries (ownershipState/retiredClaim) remain. The data needed to reject the callback — the bridge TEARDOWN_CLOSED control record and retired registry (static bridge arrays with process lifetime) — persists separately from the freed token allocation and destroyed frames (state=2 observed after token release at teardown-complete, after refusal, and in RESULT). Rooted handle: last table uses are the GC snapshots (liveRoots=1, rootAllocated=True); released exactly once by A after the GC and before callback release, a point at which the refusal path needs no handle callbacks (generated resume segment never ran; release/result/cancel callback counts 0), while the managed Task object remains separately rooted by host statics for identity checks. The release order here is the teardown winner's own (destroys -> token -> handle on A after the GC, before callback release), NOT transferred from the Step 59 callback-wins deferred order (the predicate requires deferred/immediate generated-release markers absent in gc-teardown traces). Both attempt endings and cleanup are observed before exit (teardown ATTEMPT_RETURN + joined=True, continuationAfter=1, `HOST_GCTEARDOWN_OUTCOME` binding both endings and the GC delta, RESULT, liveRoots=0).
- NOT proven and not to be credited: concurrent ABA/token-pointer reuse; general bridge-registry thread safety beyond the tested paths; arbitrary GC orderings (only the checked order close-win -> forced GC -> destroys -> callback refusal is credited); GC-before-close-win placement in this slice; simultaneous resume/destroy execution (only overlapping attempt intervals serialized by the bridge mutex are checked); general GC stress/load or immediate collection of the Task object; migration credited from distinct TIDs; concurrent completions of independent operations; timings/measurements or a mixed synchronous prototype; A-to-B acceptance (remains with the Step 29 after-yield scenario). Results are limited to the exercised scenario and environment (single loop-owner thread + one pool continuation + one teardown thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify60.py 352/352 PASS exit 0 over saved artifacts (runner first and only pass clean failures=[]; verifier first pass 351/352 was solely its own first-pass preservation check, preserved under `logs/first-failed/`, no verifier fixes, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the pending packet was rebuilt after `freeze_status60.py`/`copy_checkpoint_freeze60.py` were authored, so both scripts ARE among the packet pins (sha256 `2e0ade189bd3909fcf88e0cf505239def8c7adf09426b28a0606b53e7b46ec2f` and `d75724df61ebcd337e09ccdc0997df46a6e0c727a3b3119196c1ccc48519344b`, re-verified live at packaging); the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step60.log` sha256 `884d4c9c6830342e0c6969691586539bdea0f07619e8c5fb72dd14ed6cc04176`, binds `source_sha256=6ebfcfb8b3f0fee5cc30e93550ff1619fa4438b8ca5447dcdacf88c8adcc3c9b` with cp/cmp exit 0). This receipt's own builder `make_ready60.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step60.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "[cp]" not in fl or "[cmp]" not in fl or "-> exit 0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status60.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze60.py") != COPY_SCRIPT_SHA:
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
    old_kind = "- Packet kind: Step 60 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1
    tail = tail.replace(old_kind,
        "- Packet kind: Step 60 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready60.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 60 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=60/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n===== pdca references/check.md =====\n" + check_md
            + "\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[:len(CODER_HEADINGS)])
            + "\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[len(CODER_HEADINGS):])
            + "\n## PLAN Step 60 boundary (complete, verbatim)\n\n" + plan_text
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
