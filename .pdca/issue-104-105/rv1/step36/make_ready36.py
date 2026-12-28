#!/usr/bin/env python3
"""Assemble Step 36 READY CHECK receipt from the frozen PENDING packet.

Packaging only: verifies the primary-attested freeze pair, frozen packet
and every candidate pin carried in the packet, then re-emits the packet
body (complete check.md + pdca-coder/pdca-dotnet sections + PLAN verbatim,
brief, pins, evidence pointers) under a READY header with the literal
primary attestation. Holds (exit 1, no write) on any mismatch.
Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step36"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step36-pending-attestation.md"
OUT = STEP + "/check-receipt-step36-ready.md"
PAIR_SHA = "a059b0b193153b5e0470aeea092ee650ea63993a1f9bb99a2ec25cb79b439711"
PAIR_SIZE = 1623619
PACKET_SHA = "efa8971b3278f1c81bc2814425b82892928ecde758f5b0163d4d2a26eb8bb957"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step36-boundary.md"
PLAN_SHA = "96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891"
HEAD = "1bfac8f95ab788ebdbb5db333193346bb4626e38"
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
ATTESTATION = """PRIMARY ATTESTATION — step-36 freeze checkpoint pair (N=36/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a059b0b193153b5e0470aeea092ee650ea63993a1f9bb99a2ec25cb79b439711 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1623619/1623619; mtimes 2026-12-28 01:49:45 +0500 / 01:49:48 +0500.
- Git: ahead 5 (steps 31–35 local commits, not pushed); only status file modified-uncommitted; no step-36 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a059b0b1…b439711, superseding 3aa671de… pair.

Proceed with independent CHECK of the frozen step-36 candidate (concurrent callback-vs-teardown ownership race after confirmed yield with overlapping attempts: callback-win ordering resumes the frame exactly once; teardown-win ordering safely rejects the continuation before the closed state; no simultaneous resume/destroy execution; executor checks 293/293 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose synchronization and how the order is controlled); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Only the two deterministic scenarios are exercised: own-resume (callback acquires ownership, holds inside the resumed frame while teardown close is told RESUME_HELD, waits on the bridge condition, resumes exactly once with seed+35, teardown joins deferred before any destroy) and own-teardown (actual continuation entered and held before the trampoline while teardown close wins OPEN->TEARDOWN_CLOSED; loop owner then destroys/releases exactly once and only then releases the continuation to a stage-12 refusal before freed-state access). Attempts overlap as intervals with deterministic gates inside the attempts (the accepted Step-33 pattern); the winner decision itself is serialized by the single bridge mutex, which is the protocol under test — simultaneous execution of internal CAS instructions is not claimed, and no resume/destroy simultaneity is claimed or needed for the verdict.
- General thread-safety of the bridge registries/counters beyond the tested callback/teardown paths is not claimed: the ownership mutex guards the live/retired/ownership registries used by the gate, while other bridge counters and token-field getters keep their inherited prototype behavior. ABA/token-pointer reuse is not claimed: token_create resets retired/control records for a reused pointer value, and the scenarios create no token after release; retired-token identity is therefore not proof under reuse.
- The ack entry (@kolt_token_ack_yield) keeps its inherited retired-first form and runs before both attempts in these scenarios; an ack-vs-teardown race is not exercised or claimed. GC overlap, migration (distinct attempt TIDs earn no migration credit), concurrent completions of independent operations, error/timing measurements and a mixed synchronous prototype are not claimed; gc/late traces are regressions only. The link step argv has no -pthread flag (pthread symbols resolved via the observed host libc, link exit 0) and recorded DT_TEXTREL as in Steps 29–35; portability beyond this host is not established.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main own traces plus pre-/post-lowering IR and the preserved verifier first pass recorded in the observation.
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
    if sha(PACKET) != PACKET_SHA:
        errs.append(f"packet sha {sha(PACKET)}")
    packet = open(PACKET, encoding="utf-8").read()
    if packet.splitlines()[-1] != "<!-- end CHECK handoff -->":
        errs.append("packet last line")
    pins = re.findall(r"^  - (.+) sha256=([0-9a-f]{64})$", packet, re.M)
    if len(pins) < 100:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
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
    marker = "## Contract: pdca/references/check.md (complete, verbatim)"
    body = packet[packet.index(marker):]
    endm = "<!-- end CHECK handoff -->"
    assert body.rstrip().endswith(endm)
    body = body.rstrip()[: -len(endm)].rstrip() + "\n"
    body = body.replace(
        "Packet kind: Step 36 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).",
        "Packet kind: Step 36 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).", 1)
    header = """# CHECK receipt — Step 36 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=36/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    text = header + ATTESTATION + "\n\n" + body + LIMITS + "\n<!-- end CHECK handoff -->\n"
    assert text.splitlines()[-1] == endm
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION in text
    for s in secs:
        assert s.rstrip() in text, s.splitlines()[0]
    for rel, expected in pins:
        assert expected in text, rel
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == endm
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
