#!/usr/bin/env python3
"""Assemble Step 59 corrective (n=2) READY recheck receipt from the frozen
n=2 PENDING packet. Packaging only: verifies the primary-attested
corrective freeze pair, frozen packet, PLAN/originals, pinned prior CHECK
r1 and every candidate pin carried in the packet, then emits a READY
recheck receipt (complete check.md + applicable pdca-coder/pdca-dotnet
sections + frozen PLAN verbatim inline, cycle brief/pins/evidence pointers
from the frozen packet, originals and prior CHECK bound by hash) under a
READY header with the literal primary attestation. Holds (exit 1, no
write) on any mismatch. Does not modify status or candidate files. No
runs/tests. n=1 results appear only as labelled history/baseline."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step59"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step59-n2-pending-attestation.md"
OUT = STEP + "/check-receipt-step59-corrective-recheck-ready.md"
PAIR_SHA = "1b515fc0e2afbe5cc5af910c0e0df2c87fe247f301e959478752493209106272"
PAIR_SIZE = 2856997
PACKET_SHA = "3cb765b60a2013fd39eb5a856840f922ebd2d16bb150db055b4f0ed8ffdc47ab"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step59-boundary.md"
PLAN_SHA = "00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611"
HEAD = "3213a1e1f9ebca838cc5398a1ec4518bf9353486"
FREEZELOG_SHA = "b92a2cc2cfac95fadb309de5ba2a6724d3ed22e132d73700d03f23b494bad653"
FREEZE_SCRIPT_SHA = "5d03e435648a4a29937fab2ed3f989e2d44e7c9c33a15992e83f527197e82e26"
COPY_SCRIPT_SHA = "7742457957042a4b3d91432508c8a748250345a49e84493eb4fef64229f72378"
CHECK_R1 = STEP + "/check-report-step59-r1.md"
CHECK_R1_SHA = "030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1"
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
ATTESTATION = """PRIMARY ATTESTATION — step-59 corrective-attempt checkpoint pair (N=59/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 1b515fc0e2afbe5cc5af910c0e0df2c87fe247f301e959478752493209106272 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2856997/2856997; mtimes 2026-12-28 08:42:40 +0500 / 08:42:42 +0500.
- Git: ahead 28 (steps 31–58 local commits, not pushed); only status file modified-uncommitted; no step-59 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 1b515fc0…3493209106272, superseding fa4db56d… pair.

Proceed with recheck of step 59 (attempt n=2/3): rooted handle now released exactly once only after trampoline return and teardown join; forced-GC overlap and single resume preserved; executor checks 327/327 as reported. No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready recheck scope, prior CHECK history and known limits (judge transparently)
- Ready scope is the frozen CORRECTIVE Step 59 candidate at N=59/r=1/n=2/3. Prior CHECK r1 (ses_d4546c03bffeGv8B8bQcI2nn0R, pinned verbatim `check-report-step59-r1.md` sha256 `030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1`) judged the n=1 candidate at N=59/r=1/n=1/3: 105-GC-OVERLAP-1 met, 105-GC-OVERLAP-2 met, 105-GC-OVERLAP-3 unmet on the confirmed defect `105-GC-OVERLAP-3/root-release-before-both-attempts-end` (first occurrence at n=1/3, no prior fix; route CHECK -> DO corrective, not an evidence re-gather on the unchanged candidate). Fix history for that key: fix 1 applied at n=2/3 (host-only deferred rooted-handle release in gc-own-resume mode; compiler/bridge/IR/lib byte-identical to n=1), pending this recheck; no recurrence or additional fix is claimed by DO. n=1 results and traces in this receipt are labelled history/baseline only — the candidate to judge is the corrected n=2 build.
- N=1 NEGATIVE BASELINE (preserved, labelled history; do not credit): in both n=1 gc-own traces (`n1-snapshots/logs/run-gc-own-resume-seed{7,0}.log`, manifest sha256 `95eb7bdc6cd01aca9798064c1a32951a2520efce52716b9113e546455bcc675d`) the generated resume segment's release callback freed the rooted handle BEFORE both attempts ended: `TASK_RELEASE_CALLBACK liveRoots=0 releaseCount=1` preceded `OWNERSHIP_RESUME_RELEASED`, the trampoline return, and the teardown wait return; the later `HOST_RELEASE_PROBE` proved only the final count. The n=1 verifier 323/323 PASS did not refute that event order (CHECK r1). Frame/token cleanup after join and retired-token refusals were already correct at n=1 and are retained.
- CORRECTED ORDER (judge from saved n=2 traces, no reruns needed): after the proven yield, teardown attempt entry, same-Task completion, and the actual CLR continuation acquiring OPEN->RESUME_HELD and holding inside the resumed frame, teardown close is told RESUME_HELD (ret=2) and waits (WAIT_ENTER seq=3); loop-owner A snapshots both live attempts, allocates unreachable garbage, and the single forced blocking compacting gen2 `GC.Collect` ACTUALLY completes inside the overlap (CollectionCount(2) 0->1 in both seeds, retention snapshots identical: ownershipState=1, continuationAfter=0, teardownReturned=0, liveRoots=1, claim=1, frames not done) BEFORE `OWN_RESUME_INSIDE_RELEASED`. The single direct resume then extracts 35 and delivers seed+35 (42/35); the generated release callback is recorded as `TASK_RELEASE_CALLBACK_DEFERRED ... liveRoots=1 releaseCount=0` (rooted handle stays alive, zero immediate `TASK_RELEASE_CALLBACK` in gc-own traces); stage2/stage3 resume completion, `OWNERSHIP_RESUME_RELEASED` HELD->DONE, the trampoline return (`CLR_CONTINUATION_AFTER_TRAMPOLINE`), and the teardown wait return/join all precede the single actual release `HOST_GCOVERLAP_HANDLE_RELEASE first=1 ... continuationAfter=1 joined=True liveRoots=0 releaseCount=1`, which in turn precedes frame destroys and the token release exactly once (retired probes refused, `HOST_RELEASE_PROBE second_ret=0` before exit). Teardown publishes no second outcome; the direct CLR continuation -> native C ABI trampoline -> claim -> resume -> result path is preserved with no libuv wakeup, polling manual probes, or waiting on the Task.
- CONTROLS earn no gc-overlap credit: retained own-resume/own-teardown (Step 36), gc (Step 35), late (Step 34), sequential cancel (Step 32), fault (Step 31), after success, race (Step 33) regressions on the same library — immediate release-callback behaviour outside gc-own-resume is retained from n=1 and is outside this step's criterion; fastcompleted claim=0; obtain Task-only. Predicate: corrected gc-own traces accepted only under `gc-own-resume` with deferred/handle-release checks and causal order DEFERRED < OWNERSHIP_RELEASED < WAIT_RETURNED < JOINED < HANDLE_RELEASE < DESTROY; cross-mode traces rejected (15 accept / 27 reject). Executor verification is verify59.py 327/327 PASS exit 0 over saved artifacts (n=2 runner attempt 1 failed only predicate receipts on the `deferred=true` literal expectation, preserved under `logs/first-failed/runner-n2-attempt1/`, predicate-only fix then full rerun exit 0; n=2 verifier first pass 325/327 on the same literal in the new check, preserved under `logs/first-failed/`, verifier-only fix; candidate host unchanged by those two fixes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate).
- NOT proven and not to be credited: the second ordering (teardown wins) under forced GC; concurrent ABA/token-pointer reuse; other interthread combinations; simultaneous resume/destroy execution (only overlapping attempt intervals serialized by the bridge mutex are checked); general GC stress/load or immediate collection of the Task object; migration credited from distinct TIDs; concurrent completions of independent operations; general bridge-registry thread safety beyond the tested paths; release ordering in non-gc modes; timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop owner + one pool continuation + one teardown thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step59-n2.log` and the bookkeeping scripts `freeze_status59_n2.py`/`copy_checkpoint_freeze59_n2.py` were authored/written after the n=2 pending packet was built in the same corrective DO dispatch, so they are not among the packet pins; their current sha256 values are `b92a2cc2cfac95fadb309de5ba2a6724d3ed22e132d73700d03f23b494bad653` (freeze copy log, binds `source_sha256=1b515fc0e2afbe5cc5af910c0e0df2c87fe247f301e959478752493209106272` with cp/cmp exit 0), `5d03e435648a4a29937fab2ed3f989e2d44e7c9c33a15992e83f527197e82e26` (`freeze_status59_n2.py`) and `7742457957042a4b3d91432508c8a748250345a49e84493eb4fef64229f72378` (`copy_checkpoint_freeze59_n2.py`), re-verified live at packaging by this script. This receipt's own builder `make_ready59_n2.py` is post-packet packaging. The n=1 freeze pair (fa4db56d…) and n=1 packet/receipt are history bound in n1-snapshots/ and superseded for recheck reliance by the attested corrective pair above. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) and prior CHECK r1 were verified unchanged at packaging.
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
    if not os.path.isfile(CHECK_R1) or sha(CHECK_R1) != CHECK_R1_SHA:
        errs.append("prior CHECK r1 sha mismatch")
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step59-n2.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "[cp]" not in fl or "[cmp]" not in fl or "-> exit 0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status59_n2.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze59_n2.py") != COPY_SCRIPT_SHA:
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
    old_kind = "- Packet kind: Step 59 corrective candidate freeze (n=2), PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1, tail.count(old_kind)
    tail = tail.replace(old_kind,
        "- Packet kind: Step 59 corrective candidate freeze (n=2), READY recheck receipt (corrective freeze pair attested by primary; dispatch independent recheck CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready59_n2.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA
                  + "; prior CHECK r1 (n=1/3, not accepted) check-report-step59-r1.md sha256 " + CHECK_R1_SHA + ".\n")
    header = """# CHECK receipt — Step 59 corrective (n=2) READY recheck (freeze pair attested by primary)
READY for independent recheck CHECK: the corrective freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/prior-CHECK/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=59/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests. n=1 results appear only as labelled history/baseline.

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
    assert CHECK_R1_SHA in text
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
