#!/usr/bin/env python3
"""Assemble Step 61 READY receipt from the frozen PENDING packet.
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
STEP = WT + "/.pdca/issue-104-105/rv1/step61"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step61-pending-attestation.md"
OUT = STEP + "/check-receipt-step61-ready.md"
PAIR_SHA = "144912bcfa95efa37aa7e18d632c04c0fa8fcacb6a960bcf015a3e7c60ee7f2d"
PAIR_SIZE = 2965301
PACKET_SHA = "900138852e12c369330178df1078377edd0750d33324a81ea71d9c043cdf2840"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step61-boundary.md"
PLAN_SHA = "455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214"
HEAD = "0581d61c0bc48ada74bfc9733b536a8ae54c5013"
FREEZELOG_SHA = "b8b15739e2420788da988df4c3c9a0cf121970e4fb3d3611ee68ace8590b3c14"
FREEZE_SCRIPT_SHA = "e19b2125353e8e7eb412dfe6a8d6815ddbdf4eae262640622f8a4ea9932d36bc"
COPY_SCRIPT_SHA = "937929f05347831cb7a3f46eeff436b700e8a01960293bd46598ea3e35f11435"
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
ATTESTATION = """PRIMARY ATTESTATION — step-61 freeze checkpoint pair (N=61/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 144912bcfa95efa37aa7e18d632c04c0fa8fcacb6a960bcf015a3e7c60ee7f2d (identical on both copies, primary-computed)
- cmp exit 0; sizes 2965301/2965301; mtimes 2026-12-28 09:13:03 +0500 / 09:13:06 +0500.
- Git: ahead 30 (steps 31–60 local commits, not pushed); only status file modified-uncommitted; no step-61 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 144912bc…60ee7f2d, superseding 75ab051b… pair.

Proceed with independent CHECK of the frozen step-61 candidate (after confirmed yield the same Task transitioned to Faulted with a throwing Message; the protected diagnostic read did not substitute the outcome — native received exactly one fault after one claim/resume, cleanup exactly once; executor checks 99/99 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 61 candidate at N=61/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible async fault after a confirmed yield — the actual Kolt await suspends on the pending real Task<int>; after the proven yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; diagnostic extraction is protected and does not depend on the problematic accessor, so the diagnostic failure neither substitutes the original Task outcome nor disrupts its delivery through the native ABI. Compiler `compiler/kolt_fault_native.py` (sha256 `0f5554bc…1b31a0`) and bridge `bridge/bridge.c` (sha256 `e1834584…ca4f5`) are byte-identical to the accepted Step 31 artifacts (fault branch before result extraction, single cmpxchg claim; pre-lowering IR identical); the product delta is the fixture (`fixture-faultdiag/Reader.cs`, sha256 `92dd4a60…ac28a`) and the host (`host/Program.cs`, sha256 `76fe3328…3fed93d`) with mode `faultdiag` and a protected Message read.
- ASYNC-DIAG-1 evidence (judge from saved traces, no reruns needed): after the proven yield (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 Pending loop dispatches, `HOST_FAULTING_GATE taskStatusBefore=WaitingForActivation acked=1`) the gate faults the SAME Task (`HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1`); the actual registered CLR continuation enters with `antecedentStatus=Faulted` on the same handle/taskId/token — the Faulted state is the antecedent Task's own, not a native-status injection (the generated fault branch is selected by `TASK_FAULT_QUERY status=Faulted`). Fixture presence alone is not credited: the traces bind source, generated IR (fault branch, no result access), fixture and runtime events to the same Task/frame/yield.
- ASYNC-DIAG-2 evidence: the real managed continuation directly calls the native C ABI trampoline with the opaque token; after the single synchronized claim (origin=1, exactly one stage6) the same generated frame resumes exactly once, and the native caller receives exactly one fault belonging to the original Task (`RESULT=OK mode=faultdiag result=-987654321 faultKind=2 faultCode=31061`, faultExtracts=1, resultExtracts=0/bridgeResult=0, no false success/cancellation and no managed unwinding through the ABI — `CLR_CONTINUATION_AFTER_TRAMPOLINE` returns normally). Diagnostic independence is shown, not assumed: the Message getter is ACTUALLY read on the async path (exactly one `DIAG_MESSAGE_GETTER_ATTEMPT` printed from inside the getter, on the continuation thread, ordered after `CORO_PROBE_AFTER` and before `TASK_FAULT_EXTRACT`) and its throw is caught protected (`messageDiag=caught-threw`, fallback `<message-getter-threw>`, second exception `System.InvalidOperationException`/`second-exception-from-Message-getter-step61-diag` recorded; code 31061 bound to the original `InteropProbe.BadMessageException` type). This distinguishes a caught Message-read failure from an intentional decision not to read it — had the getter not been read, the attempt marker would be absent and no caught-threw claim could be made. The plain fault regression on the same library (31031, `messageDiag=ok`, no getter attempt) shows the diagnostic branch is distinguishable on one binary.
- ASYNC-DIAG-3 evidence: the rooted Task handle is released exactly once by the generated fault segment only after fault extraction (second host probe ret=0/Missing, releaseCount=1); diagnostic data is extracted before that release; the token remains valid until its release after the exactly-once child/parent destroys on loop owner A (tokenRelease=1/0); a live reprobe is refused (stage9, claim/resume_count stay 1, no second outcome) and retired-token entries are refused without dereference (stage10 x2, INT_MIN, retiredClaim=1 unchanged) — no repeated resume or retired-token access in this ordering. Full argv/cwd/exit/UTC, dotnet 10.0.401, gcc 11.4.0, pinned user-local LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH and target x86_64-pc-linux-gnu are preserved per run in `logs/`.
- NOT proven and not to be credited: other async orderings (`before`/`inline` fault delivery); migration on the fault path (the continuation thread difference is a consequence of the Step 31 claim protocol, not migration evidence); arbitrary diagnostic accessors (`StackTrace`/`ToString`/inner-exception reads — only the `Message` read is protected here); cancellation on this path; concurrent ABA/token-pointer reuse; general cleanup safety under forced GC; races of completion/cancellation/release/destroy; timings/measurements or a mixed synchronous prototype; A-to-B acceptance (remains with the Step 29 after-yield scenario). Results are limited to the exercised scenario and environment (single loop-owner thread + one pool continuation, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14, gcc 11.4.0). Executor verification is verify61.py 99/99 PASS exit 0 over saved artifacts (runner first and only pass clean failures=[]; verifier first pass 98/99 was solely its own first-pass preservation check, preserved under `logs/first-failed/`, no verifier fixes, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the pending packet was built after `freeze_status61.py`/`copy_checkpoint_freeze61.py` were authored, so both scripts ARE among the packet pins (sha256 `e19b2125353e8e7eb412dfe6a8d6815ddbdf4eae262640622f8a4ea9932d36bc` and `937929f05347831cb7a3f46eeff436b700e8a01960293bd46598ea3e35f11435`, re-verified live at packaging); the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step61.log` sha256 `b8b15739e2420788da988df4c3c9a0cf121970e4fb3d3611ee68ace8590b3c14`, binds `source_sha256=144912bcfa95efa37aa7e18d632c04c0fa8fcacb6a960bcf015a3e7c60ee7f2d` with cp/cmp exit 0). This receipt's own builder `make_ready61.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.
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
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step61.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "[cp]" not in fl or "[cmp]" not in fl or "-> exit 0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status61.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze61.py") != COPY_SCRIPT_SHA:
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
    old_kind = "- Packet kind: Step 61 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert tail.count(old_kind) == 1
    tail = tail.replace(old_kind,
        "- Packet kind: Step 61 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready61.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 61 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=61/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n===== pdca references/check.md =====\n" + check_md
            + "\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[:len(CODER_HEADINGS)])
            + "\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n" + "\n".join(secs[len(CODER_HEADINGS):])
            + "\n## PLAN Step 61 boundary (complete, verbatim)\n\n" + plan_text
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
