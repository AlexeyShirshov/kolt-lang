#!/usr/bin/env python3
"""Assemble Step 46 READY receipt from the frozen PENDING packet.
Packaging only: verifies the primary-attested freeze pair, frozen
packet and every candidate pin carried in the packet, then re-emits
the packet (complete check.md + pdca-coder/pdca-dotnet SKILL texts +
PLAN verbatim, brief, pins, evidence pointers) under a READY header
with the literal primary attestation. Holds (exit 1, no write) on any
mismatch. Does not modify status or candidate files. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step46"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step46-pending-attestation.md"
OUT = STEP + "/check-receipt-step46-ready.md"
PAIR_SHA = "2a61af33ff0cf226cbb2548e8737e60606045228b2b8a0f742b6bc3a9af6c12a"
PAIR_SIZE = 2203790
PACKET_SHA = "9f8fce8f89e37b0c01cb4671874b7ced69615ef150974bfb469cedcdd35850b7"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step46-boundary.md"
PLAN_SHA = "a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf"
HEAD = "3d3bd3a5c9374cef69a9064e598bd59b0e039f22"
FREEZELOG_SHA = "4bebdc46ab5410966d356e3a04e482d189ef3982977cbc90f8711f8726dc6c08"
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
ATTESTATION = """PRIMARY ATTESTATION — step-46 freeze checkpoint pair (N=46/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2a61af33ff0cf226cbb2548e8737e60606045228b2b8a0f742b6bc3a9af6c12a (identical on both copies, primary-computed)
- cmp exit 0; sizes 2203790/2203790; mtimes 2026-12-28 05:25:36 +0500 / 05:25:36 +0500.
- Git: ahead 15 (steps 31–45 local commits, not pushed); only status file modified-uncommitted; no step-46 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2a61af33…a9af6c12a, superseding dcba6395… pair.

Proceed with independent CHECK of the frozen step-46 candidate (scoped lend semantics: shared access reads the source buffer without writing; mutable access changes the same buffer in place; a stale token after scope closure is rejected without access to freed memory; executor checks 59/59 as reported). No commit before acceptance; no push/PR without fresh approval."""
LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 46 candidate at N=46/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one executable 105-S3 slice in the isolated mixed Kolt prototype — scoped shared `lend` for reading and exclusive `lend mutable` for in-place writing over a stable unmanaged (AllocHGlobal) uint32 buffer. Kolt sample `samples/lendbuf.kolt` with `@lend(shared|mutable)` on `@managed` callers and `@native sharedRead/mutableAdd` accessing the buffer only via `readU32/writeU32` intrinsics; experimental compiler `compiler/kolt_lend.py` emits LLVM IR (guard check before every access, deny blocks ret -11 read / -12 write without dereferencing; writeU32 checks write permission before evaluating its RMW value) and generated managed `LendGenerated` callers (acquire → try → finally release; acquire denial token 0 → return -21 without access). Guard support `guard/lendguard.c`: one buffer's token table; shared acquire denied while mutable active (mutable-active), mutable acquire denied while any borrow active (borrow-active); check_write admits only an active mutable token of the same buffer (shared-token / not-active-token denials); check_read admits an active token of the same buffer. Tokens issued sequentially, never reused in-process; single-threaded scenario. Generated P/Invoke is ordinary (DllImport Cdecl + CallConvCdecl only; executed metadata: Native_* PInvokeImpl rva=0, suppress-typeref-count=0 in generated and host assemblies; wrappers managed). Handwritten host is loader/owner only (alloc/fill/snapshot/reuse/free plus calls into generated wrappers/probes); kernels and callers derive from the Kolt sample.
- Executor-reported runtime trajectories (runs/run1.log and runs/run2.log, fresh processes, identical value/event trajectories, one buffer address within each run across all owner snapshots and guard events, host CHECK 24/24 PASS, RUN_OK exit 0): pattern [10,20,30,40,50,60,70,80] sum 360 → sharedCaller (token 1) sum=360, snapshot unchanged → probe-held shared token 2: probeWrite denied (LEND_DENY_WRITE reason=shared-token, -12, snapshot unchanged — access-boundary evidence, not mere absence of a conflicting access), probeRead allowed (360), probeAcquireMutable denied 0 (borrow-active) → probe-held mutable token 3: probeAcquireShared denied 0 (mutable-active), second probeAcquireMutable denied 0 (borrow-active), probeWrite(+7) returns 8 and the owner observes init+7 [17,27,37,47,57,67,77,87] at the SAME address (kernel returns only the iteration count, no buffer — in-place write distinguished from modifying a copy or returning a computed result) → mutableCaller(+100) (token 4) snapshot init+107 [117,…,187] → sharedCaller (token 5) re-reads 1216. After token closes: stale probeWrite → -12 and stale probeRead → -11 (reason=not-active-token, snapshots unchanged), all while the buffer is still allocated, so after-scope denial never requires accessing freed memory; then owner reuse (sentinel 0xDEADBEEF written and read back at the same address) and only then FreeHGlobal, with no access after free. Per run: opens/closes tokens 1..5 = shared,shared,mutable,mutable,shared; DENY_WRITE 3, DENY_READ 1, DENY_ACQUIRE 3. Compiler probes 4/4 exit 1 unsupported with no outputs; host usage negative exit 2. Executor verification: verify46.py 59/59 PASS exit 0 over saved artifacts (pins, IR guard sites/deny codes, generated provenance, executed metadata/IL, nm symbols, both run trajectories, git compat).
- Proven runtime restrictions vs unproven static guarantees are separated explicitly in observation §5 and must be judged as such: proven are the guard behaviors above on the generated path (shared token cannot write; mutable token writes only its own buffer in place; incompatible acquires denied; closed token gets no read/write before any load/store; owner reuses/frees after scope). NOT proven and not to be credited: any static ownership/borrow-checker guarantee (token is an integer in a guard table; native code outside the generated intrinsics is not stopped by the guard), forged-token resistance, concurrent-thread exclusivity/ABA (single-threaded scenario, tokens never reused in-process but races unexercised), failure-path exception containment, full eligibility acceptance, a second concurrent shared acquire (guard code permits it; scenario does not exercise or claim it), the generated callers' acquire-denied -21 path (normal callers are only invoked with a free buffer; acquire denial itself is exercised via probe wrappers), cleanup under forced GC, movable CLR storage behavior, or any GC-safety/necessity claim from #34. No managed references cross the ABI (i64 address + i32 token/len/delta values only), so the rooted-handle clause is vacuous here; stable unmanaged memory needs no pinning and none is claimed. Experimental prototype contracts only — not production ownership syntax, not a production FIR ownership implementation. Results limited to this host/runtime/build (x86_64-pc-linux-gnu, dotnet 10.0.401, pinned LLVM 14). 105-S3 beyond this slice and #105 whole remain open. Compatibility: backward-compatible, isolated experiment only under .pdca/ (per frozen PLAN; baseline make verify-frontend exit 0, 32 passed at task start, not a full gate).
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step46.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `4bebdc46ab5410966d356e3a04e482d189ef3982977cbc90f8711f8726dc6c08` and its body binds `sha_src=2a61af33ff0cf226cbb2548e8737e60606045228b2b8a0f742b6bc3a9af6c12a` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy/packet-builder scripts `freeze_status46.py`, `copy_checkpoint_freeze46.py`, `build_packet46.py` are listed as candidate pins in the packet where they existed at packet build; this receipt's own builder `make_ready46.py` is likewise post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. Portability beyond this host is not established.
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
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
    if len(pins) < 12:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step46.log"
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
    old_title = "# CHECK packet — Step 46 (PENDING primary attestation; NOT a ready receipt)"
    assert preamble.count(old_title) == 1
    preamble = preamble.replace(old_title, "# CHECK receipt — Step 46 READY (freeze pair attested by primary)", 1)
    old_status = ("Status: PENDING attestation of the final freeze checkpoint pair by primary.\n"
                  "Ready CHECK receipt is issued only after that attestation; do not run CHECK from\n"
                  "this pending packet.")
    assert preamble.count(old_status) == 1
    preamble = preamble.replace(old_status,
        "Packet kind: Step 46 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)
    assert "N=46/r=1/n=1/3" in preamble
    orig_block = ("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready46.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    header = """# CHECK receipt — Step 46 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=46/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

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
