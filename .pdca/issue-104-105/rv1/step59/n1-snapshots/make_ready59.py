#!/usr/bin/env python3
"""Assemble Step 59 READY receipt from the frozen PENDING packet.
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
STEP = WT + "/.pdca/issue-104-105/rv1/step59"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step59-pending-attestation.md"
OUT = STEP + "/check-receipt-step59-ready.md"
PAIR_SHA = "fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34"
PAIR_SIZE = 2847617
PACKET_SHA = "cdf306b54d77465ff1a5a333de7b0ded3f70b895553ad8c273cb777c5435bc8a"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step59-boundary.md"
PLAN_SHA = "00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611"
HEAD = "3213a1e1f9ebca838cc5398a1ec4518bf9353486"
FREEZELOG_SHA = "10b350e232fc767fa7b00c3ca43520fc2cb97a00e875f93f34ff31e9794fc5c4"
FREEZE_SCRIPT_SHA = "a2a4e27c6f46744735a371d0fbb4203738a8e384100cc3761e1b1056b52e7da1"
COPY_SCRIPT_SHA = "a0b3747937d318ac6fe0fd8990d1ec4cdcb86f8929d851cc44ca5160c57601eb"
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
ATTESTATION = """PRIMARY ATTESTATION — step-59 freeze checkpoint pair (N=59/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2847617/2847617; mtimes 2026-12-28 08:36:01 +0500 / 08:36:04 +0500.
- Git: ahead 28 (steps 31–58 local commits, not pushed); only status file modified-uncommitted; no step-59 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to fa4db56d…a853063d34, superseding 56f570b6… pair.

Proceed with independent CHECK of the frozen step-59 candidate (actual forced Gen2 GC by the loop owner strictly INSIDE the callback/teardown overlap with the callback held inside the frame; exactly one resume of the same frame; teardown waited until use ended; cleanup exactly once; executor checks 323/323 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 59 candidate at N=59/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible scenario — forced managed GC during the observable overlap of a real CLR callback and a teardown request for one suspended Kolt coroutine, checking only the variant where the callback obtains the resume right and teardown releases resources after their use ends. Compiler `compiler/kolt_own_native.py` (sha256 `72128018…626c1d`) and bridge `bridge/bridge.c` (sha256 `b855b9cd…57490`) are byte-identical to the accepted Step 36 artifacts (ownership-first trampoline, single cmpxchg claim; canonical IR identical to Step 36); the only product delta is the host (`host/Program.cs`, sha256 `fcbf4afb…2cfe7`) with mode `gc-own-resume` derived from the pristine accepted Step 36 host.
- GC-OVERLAP-1 evidence (judge from saved traces, no reruns needed): after the proven yield (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 Pending loop dispatches) the teardown attempt entered before the gate, the SAME Task completed, and the actual registered CLR continuation acquired bridge ownership OPEN->RESUME_HELD and holds inside the resumed frame (`OWN_RESUME_INSIDE_ENTER ownershipState=1`, gated on `_gcOverlapRelease`) while the teardown close was told RESUME_HELD (ret=2) and entered the bridge wait (`OWNERSHIP_TEARDOWN_WAIT_ENTER` seq=3). Loop-owner A then snapshots `HOST_GCOVERLAP_OBSERVED` (callbackInsideSignaled=True, teardownWaitingSignaled=True, teardownReturned=0, teardownAlive=True, ownershipState=1, continuationEnter=1, continuationAfter=0, sameTaskObject=True, liveRoots=1, rootAllocated=True, claim=1, resumeCount=1, tokenDone=0, frames not done, tokenChildSame=True, bridgeRelease=0, bridgeResult=0, same handle/taskId/token/child/parent/TaskObjectId), allocates 8388608 bytes of unreachable garbage and runs exactly one `GC.Collect(2, GCCollectionMode.Forced, true, true)` + `WaitForPendingFinalizers`: `HOST_GCOVERLAP_COLLECT_RETURNED` shows gen2Delta=1 (0->1 in both seeds, gen0/gen1 deltas recorded, total memory fell) with the identical retention snapshot (ownershipState=1, teardownReturned=0, continuationAfter=0) — the collection ACTUALLY completed inside the interval, strictly between `OWN_RESUME_INSIDE_ENTER`/`OWN_TEARDOWN_CLOSE_RETURNED` and `OWN_RESUME_INSIDE_RELEASED` < `TASK_RESULT_EXTRACT`. This distinguishes it from GC before the callback begins (continuationEnter=0, no inside snapshot), GC after cleanup (roots released, liveRoots=0), and two sequential attempts (attempt intervals overlap; bridge seq acquire1 < held2 < wait_enter3 < release4, wait_returned carries seq 3 with waited=1).
- GC-OVERLAP-2 evidence: only after `HOST_GCOVERLAP_CONFIRMED` does A release the held callback (`OWN_RESUME_INSIDE_RELEASED` observes `gcOverlapCompleted=1 gcGen2Delta=1` on the callback thread); exactly one claimed resume of the same Kolt-generated frame follows (single CLR_CONTINUATION_ENTER/acquire/stage6/CORO_PROBE_AFTER with the same childframe and the identical antecedent Task object, claim=1 resume_count=1 origin=1, `TASK_RESULT_EXTRACT result=35`, tokenResult=seed+35 = 42/35), through the direct path CLR continuation -> native C ABI trampoline -> claim -> resume -> result with no libuv wakeup, polling manual trampoline probes, or waiting on the Task. Teardown destroys nothing and publishes no second outcome (no stage12/teardown-won events); the generated claim release HELD->DONE wakes its bridge wait, and A joins the teardown thread (`HOST_OWN_TEARDOWN_JOINED closeRet=2 ownershipState=3`, mode/gc fields bound to the observed delta) BEFORE any destroy — destruction became permissible only after the resume/release completed and teardown returned.
- GC-OVERLAP-3 evidence: rooted handle, token and frame remain valid through last permitted use (both GC snapshots: liveRoots=1, rootAllocated=True, releaseCount=0, tokenChildSame=True, done flags 0, bridgeRelease/Result=0; the same Task object is RanToCompletion in identity snapshots), and after BOTH attempts end the operation resources are released exactly once on loop owner A (destroys=2, tokenRelease=1/0, retired resume/ack probes refused with -2147483648 and no retired-token access, `HOST_RELEASE_PROBE liveRoots=0 releaseCount=1` observed before process exit). This is cleanup in the checked order, not immediate collection of the Task object itself.
- NOT proven and not to be credited: the second ordering (teardown wins) under forced GC; concurrent ABA/token-pointer reuse; other interthread combinations; simultaneous resume/destroy execution (only overlapping attempt intervals serialized by the bridge mutex are checked); general GC stress/load or immediate collection of the Task object; migration credited from distinct TIDs; concurrent completions of independent operations; general bridge-registry thread safety beyond the tested paths; timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (single thread-of-loop-owner + one pool continuation + one teardown thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify59.py 323/323 PASS exit 0 over saved artifacts (runner first and only pass clean failures=[]; verifier first pass 319/323 was three verifier anchor fragilities plus its own preservation check, preserved under `logs/first-failed/`, verifier-only fixes, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step59.log` and the bookkeeping scripts `freeze_status59.py`/`copy_checkpoint_freeze59.py` were authored/written after the pending packet was built in the same DO dispatch, so they are not among the packet pins; their current sha256 values are `10b350e232fc767fa7b00c3ca43520fc2cb97a00e875f93f34ff31e9794fc5c4` (freeze copy log, binds `source_sha256=fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34` with cp/cmp exit 0), `a2a4e27c6f46744735a371d0fbb4203738a8e384100cc3761e1b1056b52e7da1` (`freeze_status59.py`) and `a0b3747937d318ac6fe0fd8990d1ec4cdcb86f8929d851cc44ca5160c57601eb` (`copy_checkpoint_freeze59.py`), re-verified live at packaging by this script. This receipt's own builder `make_ready59.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step59.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "[cp]" not in fl or "[cmp]" not in fl or "-> exit 0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status59.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze59.py") != COPY_SCRIPT_SHA:
        errs.append("copy script sha mismatch (disclosed hash stale)")
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    plan_text = open(PLAN, encoding="utf-8").read()
    secs = []
    for h in CODER_HEADINGS:
        secs.append(extract(CODER, h))
    for h in DOTNET_HEADINGS:
        secs.append(extract(DOTNET, h))
    # cycle-brief tail from the frozen packet (claims, pins, evidence pointers)
    tmarker = "## Cycle brief"
    assert packet.count(tmarker) == 1
    tail = packet.split(tmarker, 1)[1]
    endm = "<!-- end CHECK handoff -->"
    assert tail.rstrip().endswith(endm)
    tail = tmarker + tail.rstrip()[: -len(endm)].rstrip() + "\n"
    old_kind = "- Packet kind: Step 59 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1
    tail = tail.replace(old_kind,
        "- Packet kind: Step 59 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready59.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 59 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=59/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n===== pdca references/check.md =====\n" + check_md
            + "\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[:len(CODER_HEADINGS)])
            + "\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[len(CODER_HEADINGS):])
            + "\n## PLAN Step 59 boundary (complete, verbatim)\n\n" + plan_text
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
