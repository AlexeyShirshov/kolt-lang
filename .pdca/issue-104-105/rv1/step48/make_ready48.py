#!/usr/bin/env python3
"""Assemble Step 48 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step48"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step48-pending-attestation.md"
OUT = STEP + "/check-receipt-step48-ready.md"
PAIR_SHA = "13baead64713e863b153376d5728a7e453add8be521edc655fb346c2808017f1"
PAIR_SIZE = 2290824
PACKET_SHA = "4b36f565955a5a9b7d6ed24d30aefdb82d0bff820ecb029dfa1b5cae2c8081fd"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step48-boundary.md"
PLAN_SHA = "1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e"
HEAD = "0a037f52365105c1b3b04a0af43b33bde6cb8e41"
FREEZELOG_SHA = "be9893f4d4bd11d00ef3e3ae0de1be01628e0b6cfa576c3fb6d7fb088a22ca75"
FREEZE_SCRIPT_SHA = "aff92fba64f32d55c04116c16d72f1c0cdc2f29a86b0669c450d3b8157dd8ea9"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
# Packaging disclosure (see LIMITS): at pending-packet build time the
# freeze script had not been written yet, so its packet pin reads
# "freeze_status48.py MISSING". The packet is frozen (its hash is in
# the attested status); the actual final freeze script (which wrote
# the attested status) is bound here by its live hash instead of
# editing the candidate packet.
MISSING_PINS = {"freeze_status48.py": STEP + "/freeze_status48.py"}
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
ATTESTATION = """PRIMARY ATTESTATION — step-48 freeze checkpoint pair (N=48/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 13baead64713e863b153376d5728a7e453add8be521edc655fb346c2808017f1 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2290824/2290824; mtimes 2026-12-28 05:56:36 +0500 / 05:56:38 +0500.
- Git: ahead 17 (steps 31–47 local commits, not pushed); only status file modified-uncommitted; no step-48 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 13baead6…2808017f1, superseding 6c65852c… pair.

Proceed with independent CHECK of the frozen step-48 candidate (eligibility rule applied to the original sample and a semantic variant: the permitted call goes through the exact adapter; the unsupported operation is rejected at the eligibility boundary with no native outputs; executor checks 182/182 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 48 candidate at N=48/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one minimal documented compiler-applied eligibility rule 105-S4 for the isolated synchronous Kolt prototype (`eligibility-rule-105-S4.md` + `compiler/kolt_eligibility_native.py`), applied to factual Kolt inputs. R1: only `Int` parameters/locals/result are native-eligible. R2: native execution is Int arithmetic (`+ - *`, unary `-`, parentheses), `val` locals, final return, and calls to other `@native` functions in the same program. R3: a managed call from a native region is allowed only as the explicitly labelled ADAPTER_ROUTE `val x = SyncProbe.Adjust(<Int expr>)`, bound to the exact verified CLR declaration `InteropProbe.SyncProbe.Adjust(int):int` (inspector descriptor, blob 00010808) and lowered to the generated transition stub `@kolt_mixed_adjust_transition` plus generated `EligibilityGenerated.CallbackAdapter`; the operation itself is never presented as native-eligible. R4: native→managed only via R3, `@managed` is exactly one whole-return forwarding call generated as ordinary Cdecl P/Invoke, every function must declare `@native`/`@managed`. The parser accepts qualified calls and arbitrary type names as syntax so classification happens in `check_eligibility()` before metadata binding/emission; on any rejection nothing is written (no IR, capability report or generated managed source), hence no executable native path bypasses the rule.
- ELIGIBILITY-1 evidence (judge from rule doc + compiler + capability/IR + saved traces, no reruns needed): the original sample `samples/mixedsync.kolt` (byte-identical to the accepted Step 40 sample) and the semantic variant `samples/variant.kolt` (different native names `variantKernel`/`scaleHelper`, adapter argument expression `seed + 2`, added pure `@native` helper, different arithmetic `scaleHelper(mid) - 7`) receive the same NATIVE+ADAPTER_ROUTE partition (capability ruleId 105-S4, kernel decision native-eligible with one ADAPTER_ROUTE to the bound declaration via the generated stub; variant IR shows `add i32 %p0, 2` before the transition call, helper `mul 4`/`add 1`, kernel `sub 7`), which distinguishes a rule for the subset from recognition of one file or an unchanged template. Region marking alone authorizes nothing: see the rejected variant below.
- ELIGIBILITY-2 evidence: permitted calls execute only through the generated stub/adapter — traces show LINK1 → native stage 1 → transition stage 10 → generated adapter ENTER (arg = seed for original, seed+2 for variant) → fixture `SyncProbe.Adjust` ENTER/RETURN (mid) → adapter RETURN → transition stage 11 → kernel continuation stage 2 carrying exactly that mid → consuming native arithmetic → stage 3/LINK5 result (original seeds 7→49, 0→7, traceCalls=5; variant seeds 5→82, 10→142, traceCalls=7 including helper stages). Generated IL shows ordinary P/Invoke (DllImport Cdecl + CallConvCdecl only, no suppress-GC callconv) and the adapter calling its registered Body; host IL has no kernel P/Invoke. Tampered/missing metadata descriptors are refused before emission (probes exit 1, no outputs). The rooted delegate handle is acquired before the call and cleared/freed exactly once after last use before exit in all four runs (observed preserved behavior; no broader thunk-release claim).
- ELIGIBILITY-3 evidence: `samples/rejected-triple.kolt` marks its kernel `@native` but calls `SyncProbe.Triple(seed)` — a real CLR declaration present in the same fixture metadata (inspector log shows both Adjust and Triple, blob 00010808) that has no authorized adapter. Compilation exits 1 with `ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter function=kernel boundDeclaration=InteropProbe.SyncProbe.Adjust(int):int`, contains no `unsupported syntax` (the variant reaches the eligibility check; parser failure and runtime missing-callback do not substitute), and produces zero outputs (no IR, capability or generated managed source). Supplementary probes (9/9 exit 1, no outputs): String parameter type, unannotated function, adapter call inside `@managed`, adapter call nested in return — all ELIGIBILITY_REJECT with named reasons; unknown callee and await rejected as unsupported. Fixture Triple invocations are 0 in every accepted run.
- NOT proven and not to be credited: a general automatic partitioner (explicitly not required and not built); generalization of Step 47 containment to other exceptions (Step 47 fault branches/sentinel are not reused in this compiler); sentinel non-collision over all `Int`; missing-callback or acquire-denied execution; static ownership/borrow checking; concurrent ABA; cleanup under forced GC; production ownership syntax/FIR implementation. Results are limited to the exercised subset and environment (one bound adapter `Adjust`, whole-`val` shape, synchronous single process/thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify48.py 182/182 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log and pin disclosures (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step48.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `be9893f4d4bd11d00ef3e3ae0de1be01628e0b6cfa576c3fb6d7fb088a22ca75` and its body binds `sha_src=13baead64713e863b153376d5728a7e453add8be521edc655fb346c2808017f1` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). One packet pin is unresolved at packet time: the frozen packet carries `freeze_status48.py MISSING` because that script was written after the packet builder ran; the packet is frozen (its hash is recorded in the attested status), so this receipt resolves it at packaging — the actual final `freeze_status48.py` (the script that wrote the attested freeze status) has sha256 `aff92fba64f32d55c04116c16d72f1c0cdc2f29a86b0669c450d3b8157dd8ea9`, verified live by this script — rather than editing the candidate. The freeze/copy/packet-builder scripts are otherwise candidate pins in the packet; this receipt's own builder `make_ready48.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. First-failed evidence is preserved in the candidate (runner1 variant traceCalls/helper-stage expectations; verify1 181/182 markdown-substring accounting) and pinned in the packet.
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
    # disclosed MISSING pin: exactly the freeze script, resolved live
    for rel, path in MISSING_PINS.items():
        if f"- {rel} MISSING" not in packet:
            errs.append(f"disclosed missing pin absent from packet: {rel}")
        if not os.path.isfile(path) or sha(path) != FREEZE_SCRIPT_SHA:
            errs.append(f"freeze script live hash mismatch {rel}")
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
    if len(pins) < 12:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step48.log"
    fl = open(freezelog, encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog) != FREEZELOG_SHA:
        errs.append("freeze log sha mismatch")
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
    old_title = "# CHECK packet — Step 48 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 48 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 48 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=48/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready48.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 48 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=48/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
