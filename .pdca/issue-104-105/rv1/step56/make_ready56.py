#!/usr/bin/env python3
"""Assemble Step 56 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet sections +
frozen PLAN verbatim, brief, pins, evidence pointers, originals bound
by hash) under a READY header with the literal primary attestation.
Holds (exit 1, no write) on any mismatch. Does not modify status or
candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step56"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step56-pending-attestation.md"
OUT = STEP + "/check-receipt-step56-ready.md"
PAIR_SHA = "2d2bebba4e01712329361f66db4262a4c567fe7d7d906c40f6db43ad5661152a"
PAIR_SIZE = 2678914
PACKET_SHA = "bdf250e3c03b182fd406a7d42c04ead299f69997e6c674cc1bcc2e4ce0e906c3"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step56-boundary.md"
PLAN_SHA = "af9b28f3738f6e2977394e96e03bd198f5953f8134674acf7e1900844fcbce4a"
HEAD = "ffeb25ab1bf4f48fa2e885c033b6979a33c86ba8"
FREEZELOG_SHA = "662deca62ac62093c4f29f9f656d2de62fdfe0157b5af47cf3e7857ea40f0f71"
FREEZE_SCRIPT_SHA = "3fc24c648335c021cb18f0875bce2191898dc9345771c208ff98ca3bcb269f99"
COPY_SCRIPT_SHA = "29eb01b93bbbca1deb2f706cd139a747b409788a6401051ca6f01d4791135b56"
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
ATTESTATION = """PRIMARY ATTESTATION — step-56 freeze checkpoint pair (N=56/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2d2bebba4e01712329361f66db4262a4c567fe7d7d906c40f6db43ad5661152a (identical on both copies, primary-computed)
- cmp exit 0; sizes 2678914/2678914; mtimes 2026-12-28 07:48:33 +0500 / 07:48:36 +0500.
- Git: ahead 25 (steps 31–55 local commits, not pushed); only status file modified-uncommitted; no step-56 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2d2bebba…5661152a, superseding 399442f5… pair.

Proceed with independent CHECK of the frozen step-56 candidate (all four combinations before/inline × -2147483647/-2147483648 delivered as successful payload after exactly one claim/resume following confirmed yield; executor checks 206/206 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 56 candidate at N=56/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one verification series of four combinations — `before` and `inline` × successful `-2147483647` and `-2147483648` — where in all cases the actual Kolt `await` delivers the value as data, not as a deferred or retired response. The candidate library is rebuilt in `build/` from compiler/bridge/sample sources byte-identical to accepted Step 55, and the rebuilt `libasyncoutcome.so` is byte-identical to the accepted Step 55 library (sha256 `c424b4a9…6199a`); pre-IR is identical, lowered IR differs only in the ModuleID path comment line. Only the managed handoff harness changes: `host-handoff/Program.cs` is derived from the accepted Step 55 round-1 host solely by parameterising the gate (`<seed> <gate>`, expected `seed+gate`, `gateValue` logged at registration/publication boundaries and in RESULT, plus explicit continuation-thread identity expects); ordering logic is unchanged. Seed/gate pairs are the accepted Step 55 after pairs: `-2147483647` = seed `-2147483640` + gate `-7`, `-2147483648` = seed `-2147483648` + gate `0`.
- EARLY-PAYLOAD-1 evidence (judge from saved runs/host/IR, no reruns needed): `before` — generated code registers the continuation while the Task is pending (`CONTINUATION_REGISTERED antecedentCompleted=False continuationEnterSoFar=0`), confirmed yield is observed `Pending/outcome=0/acked=0/claim=0`, the gate then completes on owner A before ack (`HOST_GATE_COMPLETED_BEFORE_ACK gateValue=<gate> completeRet=1 taskState=Completed acked=0`), and the real CLR continuation on a pool thread (`osTid` != A, same handle/taskId/token) publishes through the direct native trampoline as `RESUME_TRACE stage=4 outcome=1 acked=0 claim=0 resume_count=0` — the outcome is accepted without resuming the active frame, no extract occurs before ack, and `HOST_DEFERRED_OBSERVED` precedes the ack call. `inline` — the generated code first observes the same Task pending (`TASK_QUERY_COMPLETED completed=False`, the pending branch, not the completed fast path), the gate completes inside the still-unreturned registration callback on A (`REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False` -> `REGISTER_INLINE_GATE_DONE gateRet=1`), and the `ExecuteSynchronously` continuation enters on A strictly between gate-done and the `CONTINUATION_REGISTERED` mark (`continuationEnterSoFar=1`, host same-thread CHECK_PASS), publishing `stage=4 outcome=1 acked=0` before `CONTINUATION_REGISTERED` returns and before `HOST_YIELD_OBSERVED` prints the genuine suspension return (`Completed/outcome=1/acked=0`, `HOST_DEFERRED_OBSERVED inlineAlready=True`). That window plus `osTid`=A distinguishes inline from the ordinary completed fast path (fast control: `bridgeRegister=0 claim=0`, no continuation, query completed) and from another thread's callback accidentally arriving between registration marks.
- EARLY-PAYLOAD-2 evidence: in each of the four runs, after the confirmed yield a single synchronized claim (`RESUME_TRACE stage=6 claim=1 origin=2 resume_count=1`) leads to exactly one resume of the same generated frame (probe_before/probe_after seq=1/1, `tokenChildNow` equals the child captured at yield); the resume segment uses the frame-saved seed and the actual Task result (`TASK_RESULT_EXTRACT result=<gate>` exactly once, same rooted handle, `completed_before_extract=True`) and the native caller receives the expected extreme with success at the native-result boundary (`stage=2 result=<payload>`, `HOST_ACK_RETURN ack_outcome=0 ack_payload=<payload>`, `HOST_RESUME_OBSERVED tokenResult=<payload>`, `RESULT result=<payload> cont_outcome=1 cont_payload=0` — the early continuation trampoline itself returned deferred dummy, the ack claim delivered the payload). No lost wakeup or repeated delivery: deferred/already-deferred is observed before ack in every run, the live reprobe returns `second_outcome=0` with claim/resume still 1/1, and there is no `stage=5` deferred-ack trace in the four early runs (single claim origin=2 on ack).
- EARLY-PAYLOAD-3 evidence: rooted handle (`allocRoots=1`, single release after resume), token and child frame remain the same identities from probe_before through extract to probe_after and remain valid through last use; cleanup is exactly once (child+parent destroys=2 with guarded repeats refused in trace, tokenRelease first=1/second=0 bridgeTokenRelease=1, second handle release refused); after closure the opaque identity presented as-is gives retired refusal on both entrances (`HOST_RETIRED_PROBE resume_outcome=2 ack_result=2` dummy payloads 0, `RESUME_TRACE stage=13` x2 before state access, retired claim unchanged 1/1) with no additional resume/destroy/result. Events in each checked run are strictly sequential in the trace (no concurrent resume/destroy, no retired-token access beyond the refused probes).
- Preservation evidence in the same candidate/library: `after` seed7/gate35 exit 0 payload 42 outcome=0 origin=1 with deferred ack stage=5; fastcompleted exit 0 result=42 claim=0 bridgeRegister=0 with retired outcome=2; obtain Task-only exit 0; direct CLR continuation -> native C ABI path without waiting, polling, libuv wakeup or a Kolt scheduler in all runs. Fault/cancel controls were NOT rerun in Step 56; they are preserved only by byte-identity of compiler/bridge/library to accepted Step 55 (where fault `-987654321`/outcomeKind=2 and cancel `-987654322`/outcomeKind=3 were accepted) and are not credited as new Step 56 evidence.
- NOT proven and not to be credited: transfer of A→B migration acceptance to `before` or `inline` (explicitly excluded by the PLAN; probe_after on the ack caller in early orderings is not migration evidence); concurrent ABA or pool-slot reuse races (retired control is sequential post-closure presentation only); cleanup under forced GC; containment of other exceptions; other payload pairs/orderings or exhaustive Int enumeration (independence rests on the separate outcome channel plus the four exercised extreme deliveries); timing/speed (not measured). Results are limited to the exercised scenarios and environment (Step 55 two-channel prototype chain, pending/inline/completed fixtures with equal resolved Task<int> identity, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify56.py 206/206 PASS exit 0 over saved artifacts (first runner failure preserved under `logs/first-failed-runner/` — hosts already exit 0 with target payloads, runner-only taskId/pin fix in `fix_runner56.py`; first verifier failure preserved under `logs/first-failed-verify/` at 204/206 — verifier-only newline-anchored `CONTINUATION_REGISTERED` search fix in `fix_verify56.py`, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step56.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `662deca62ac62093c4f29f9f656d2de62fdfe0157b5af47cf3e7857ea40f0f71` and its body binds `sha_src=2d2bebba4e01712329361f66db4262a4c567fe7d7d906c40f6db43ad5661152a` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 56 packet has no MISSING pin; `freeze_status56.py` (sha256 `3fc24c648335c021cb18f0875bce2191898dc9345771c208ff98ca3bcb269f99`) and `copy_checkpoint_freeze56.py` (sha256 `29eb01b93bbbca1deb2f706cd139a747b409788a6401051ca6f01d4791135b56`) were authored alongside the packet builder but are not packet pins; their current hashes are verified live at packaging and disclosed here. This receipt's own builder `make_ready56.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The two failed first attempts are preserved under `logs/first-failed-runner/` and `logs/first-failed-verify/`; disclosed in the observation.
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
    if re.search(r"^- \S+ MISSING$", packet, re.M):
        errs.append("packet carries an unexpected MISSING pin")
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
    if len(pins) < 12:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step56.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_status56.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/copy_checkpoint_freeze56.py") != COPY_SCRIPT_SHA:
        errs.append("copy script sha mismatch (disclosed hash stale)")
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
    old_title = "# CHECK packet — Step 56 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 56 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 56 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=56/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready56.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 56 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=56/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
    assert FREEZE_SCRIPT_SHA in text
    assert COPY_SCRIPT_SHA in text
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
