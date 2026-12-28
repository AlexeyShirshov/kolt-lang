#!/usr/bin/env python3
"""Assemble Step 55 evidence-round-1 READY recheck receipt from the frozen recheck PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step55"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step55-recheck-pending-attestation.md"
OUT = STEP + "/check-receipt-step55-recheck-ready.md"
PAIR_SHA = "a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb"
PAIR_SIZE = 2629989
PACKET_SHA = "a1952efc18e59db326f8b9dd80d0800b243ee3097fb06aaaedb8147c623ba43a"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step55-boundary.md"
PLAN_SHA = "d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90"
HEAD = "340ee364e5071c4224edfe8a66e776a3b8b6746d"
FREEZELOG_SHA = "209b3bb11257a3ea0d341e5d6c6579c67c33ff61dbfec9f73caa1377f5a62aac"
FREEZE_SCRIPT_SHA = "4fe65e2761bd942088bcc438592e68564ce7b6137cba193b97adb183b79ffe0a"
COPY_SCRIPT_SHA = "09c317bbafadeca90b1ed267e7f94a944f0371d189afb9b01c43ee3981aef28e"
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
ATTESTATION = """PRIMARY ATTESTATION — step-55 evidence-round-1 checkpoint pair (N=55/r=1/n=1/3; candidate unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb (identical on both copies, primary-computed)
- cmp exit 0; sizes 2629989/2629989; mtimes 2026-12-28 07:36:03 +0500 / 07:36:03 +0500.
- Git: ahead 24 (steps 31–54 local commits, not pushed); only status file modified-uncommitted; no step-55 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a140b794…f0d0fecb, superseding 87b9dc9d… pair.

Proceed with recheck of step 55 (evidence round): only before/inline preservation runs were performed on the unchanged candidate — on the new ABI both orderings delivered successful payload 42 with exactly one claim/resume and exactly-once cleanup; the target extreme-value runs were NOT repeated. No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 55 candidate at N=55/r=1/n=1/3 rechecked after evidence-only round 1 (no candidate code/library change in the round; counters unchanged): the round-0 verdict was `not accepted` solely because PLAN preservation of the accepted Step 30 `before`/`inline` handoff variants on the new two-channel async ABI was unverified, while 105-ASYNC-OUTCOME-1..3 were met (`check-report-step55-r1.md`, literal prior CHECK pinned in the packet). Round 1 adds only two targeted preservation runs on the unchanged candidate library via a hash-bound evidence-only harness (accepted Step 30 host adapted solely to the two-channel ABI and the 9-callback registration; ordering logic unchanged); the target extreme-value, fault and missing-callback runs were NOT repeated.
- Preservation evidence to judge: `step55-handoff-before-preservation` (exit 0, payload 42) — yield confirmed pending, gate/CompletePending(35) published BEFORE ack: continuation deferred (RESUME_TRACE stage=4, trampoline_outcome=1 with dummy payload 0, claim=0/resume_count=0, no TASK_RESULT_EXTRACT and no resume before the confirmed yield ack), then the ack path claimed exactly once (origin=2, ack_outcome=0 ack_payload=42), the resume segment extracted 35 from the same rooted handle and computed seed+35=42 (stage=2 result=42, probe_after on loop-owner A = ack-path resume of the same frame), cleanup exactly once (destroys=2, tokenRelease=1/0), retired probes outcome=2 after closure. `step55-handoff-inline-preservation` (exit 0, payload 42) — gate completed inside the still-unreturned registration callback on thread A (REGISTER_INLINE_GATE_BEFORE/DONE, inline fixture without RunContinuationsAsynchronously): the ExecuteSynchronously continuation ran inline during registration, before CONTINUATION_REGISTERED and before coro.suspend, published the outcome and deferred (stage=4 on A, trampoline_outcome=1 dummy), the genuine yield was then observed Completed/outcome=1/acked=0, and the ack claimed exactly once (origin=2) resuming the same frame (extract 35, stage=2 result=42, probe_after seq=1 on A), cleanup exactly once, retired outcome=2. In both orderings the successful 42 is classified only by the separate outcome channel (deferred continuation outcome=1/dummy 0 vs ack-published outcome=0/payload 42); verify_round1_55.py is 54/54 PASS over the saved logs and pins. Claim trace (stage=6) precedes extraction inside the resume segment in these traces — the do-report claim-order sentence was corrected for that point only, with the original preserved in n1-snapshots/.
- NOT proven and not to be credited by this round: any repetition or re-verification of the round-0 extreme payloads (-2147483647/-2147483648, not rerun), fault/cancel/missing-callback paths (unchanged round-0 evidence carries them), other orderings with these payloads, migration in new scenarios, concurrent ABA, cleanup under forced GC, containment of other exceptions, exhaustive Int enumeration, or timing. Results are limited to the exercised before/inline orderings on the unchanged candidate (library sha256 c424b4a9… verified identical before and after the runs; dotnet 10.0.401, pinned user-local LLVM 14 environment recorded in the round-1 logs, target x86_64-pc-linux-gnu). Executor verification: round-1 verify 54/54 PASS exit 0 (two harness build failures preserved under evidence-round1/logs/first-failed/ and first-failed2/ — host probe-log line fixes only, candidate untouched); round-0 verify 141/141 and compat PASS are carried unchanged by pin. #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `evidence-round1/logs/external-checkpoint-copy-round1-step55.log` was written after the recheck pending packet was built in the same dispatch, so it is not among the packet pins; its current sha256 is `209b3bb11257a3ea0d341e5d6c6579c67c33ff61dbfec9f73caa1377f5a62aac` and its body binds `sha_src=a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). `freeze_round1_status55.py` (sha256 `4fe65e2761bd942088bcc438592e68564ce7b6137cba193b97adb183b79ffe0a`) and `evidence-round1/copy_checkpoint_round1_55.py` (sha256 `09c317bbafadeca90b1ed267e7f94a944f0371d189afb9b01c43ee3981aef28e`) were authored alongside the recheck packet builder; the copy script is a packet pin, the freeze script is disclosed here and verified live at packaging. This receipt's own builder `make_ready55_round1.py` is post-packet packaging (derived from `make_ready55.py` by `patch_make_ready_round1.py`). Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging; the literal CHECK r1 report is pinned in the packet and verified live.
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
    freezelog = STEP + "/evidence-round1/logs/external-checkpoint-copy-round1-step55.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
    if sha(STEP + "/freeze_round1_status55.py") != FREEZE_SCRIPT_SHA:
        errs.append("freeze script sha mismatch (disclosed hash stale)")
    if sha(STEP + "/evidence-round1/copy_checkpoint_round1_55.py") != COPY_SCRIPT_SHA:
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
    old_title = "# CHECK packet — Step 55 evidence round 1 (PENDING recheck attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 55 evidence round 1 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the round-1 freeze checkpoint pair by primary.\n"
                  "Ready recheck receipt is issued only after that attestation; do not run recheck CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 55 evidence round 1, READY recheck receipt (freeze pair attested by primary; dispatch independent recheck CHECK from this receipt).", 1)
    assert "N=55/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready55_round1.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 55 evidence round 1 READY (freeze pair attested by primary)
READY for independent recheck CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=55/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
