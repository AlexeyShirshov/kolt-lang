#!/usr/bin/env python3
"""Step 54 ready-packaging successor derivation: from copied make_ready53.py
into make_ready54.py. Block-replaces ATTESTATION and LIMITS (located by
markers, not transcribed old text), then exact-replaces step54 constants and
identities in the remaining code. Asserts counts; no silent drift."""
import re
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P = WT + "/.pdca/issue-104-105/rv1/step54/make_ready54.py"

def load(p):
    return open(p, encoding="utf-8").read()

def save(p, t):
    open(p, "w", encoding="utf-8").write(t)
    print("wrote", p)

def rep(t, old, new, label):
    n = t.count(old)
    assert n >= 1, (label, n, old[:160])
    return t.replace(old, new)

t = load(P)

ATTESTATION = """PRIMARY ATTESTATION — step-54 freeze checkpoint pair (N=54/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 5e52afe88a7bddb1662971a8e75013c1e3e77e110cb6710ca7256528e9a8ec68 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2568814/2568814; mtimes 2026-12-28 07:14:51 +0500 / 07:14:53 +0500.
- Git: ahead 23 (steps 31–53 local commits, not pushed); only status file modified-uncommitted; no step-54 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 5e52afe8…528e9a8ec68, superseding 48b86195… pair.

Proceed with independent CHECK of the frozen step-54 candidate (from saved results: read/write guard refusals after a successful acquire are distinguishable via the separate outcome channel, and successful -11 and -12 are delivered as data; executor checks 183/183 as reported). No commit before acceptance; no push/PR without fresh approval."""

LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 54 candidate at N=54/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one executable lend-ABI result — after a successful acquire an ordinary Kolt-generated caller receives a distinguishable read-guard or write-guard refusal outcome, while successful `Int` values `-11` and `-12` remain data. Successor compiler `compiler/kolt_lend_guard.py` leaves the lend subset, guard checks, kernel-internal deny codes (-11/-12) and LINK/kernel traces of Steps 46/50/51/53 unchanged in function and extends the accepted two-channel outcome principle to the kernel boundary: lend kernels (`sharedRead`, `mutableAdd`, new `sharedWriteAttempt`, `readWrongBuf`) carry a synthetic kernel-outcome channel (`i32* %kernel_outcome` in IR, `out int kernelOutcome` at the generated P/Invoke boundary) storing 0 at entry and 2 (read) / 3 (write) in the guard-deny block before returning the kernel-internal -11/-12; every generated `@lend` caller assigns `out int outcome` (0 success / 1 acquire-denied / 2 read-denied / 3 write-denied) on every path, branching only on the acquire token before kernel entry and only on `kernelOutcome` after kernel return (`outcome = kernelOutcome`, `LINK_GUARD_DENIED`, dummy payload 0). Sample `samples/lendguard.kolt` is the accepted Step 53 sample's successor with all prior declarations unchanged plus the two guard-attempt kernels and two ordinary `@lend(shared)` callers `writeGuardCaller`/`readGuardCaller`; `guard/lendguard.c` is byte-identical to Steps 46/53, `guard/kernel_trace.c` adds two entry traces. The handwritten host owns two stable unmanaged buffers (main and other, fixed roles) and holds each conflicting borrow live via the probes; the guard-refusal tokens come from inside the ordinary callers (host calls sharedCaller 5x, mutableCaller 4x, readGuardCaller/writeGuardCaller 1x each; no host-supplied token enters the guard scenarios — not direct probes). This checks guard-before-forbidden-access with both buffers live across overlapping scopes, not freed-memory access and not a multithreaded race.
- LEND-GUARD-1 evidence (judge from saved runs/IR/generated code, no reruns needed): read refusal executed separately through ordinary `readGuardCaller` — `LINK_ENTER` -> guard `LEND_OPEN mode=shared token=9` on the main buffer (acquire succeeds) -> `LINK_KERNEL_ENTER`/`KERNEL_ENTER readWrongBuf` -> guard `LEND_DENY_READ buf=<other> token=9 reason=buf-mismatch` -> `LINK_KERNEL_RETURN result=-11 kernelOutcome=2` -> `LINK_GUARD_DENIED … outcome=2 payload=0` -> `RESULT read_guard_denied outcome=2 payload=0`, with no acquire/write denial in the interval and token 9 released exactly once in `finally` after the denial. Write refusal executed separately through ordinary `writeGuardCaller` — `LEND_OPEN shared token=10` -> `KERNEL_ENTER sharedWriteAttempt delta=7` -> guard `LEND_DENY_WRITE token=10 reason=shared-token` (generated IR checks write permission before evaluating the value argument, so no read masks it) -> `result=-12 kernelOutcome=3` -> `outcome=3`, token 10 released once, no read/acquire denial in the interval. Direct guard probes, acquire-denied outcomes and substituted final statuses are thus excluded by construction and events: one call links borrow issuance, kernel entry, guard decision and receiver outcome. IR order (`lend_check_read`/`lend_check_write` precede the buffer `inttoptr` computation in both guard-attempt kernels) plus unchanged snapshots show the guard rejects before reading/writing.
- LEND-GUARD-2 evidence: success/read-denied/write-denied/acquire-denied are distinguished independently of the numeric successful `Int` — generated callers branch only on the acquire token (pre-kernel) and on `kernelOutcome` (post-kernel); verifier-checked absence of any `-21` literal and any payload comparison (`result ==`/`!=`) in generated C#/IR (and no `-21` load in the IL `sharedCaller` segment; all four IL lend segments show refusal<kernel-enter<guard-denied with the byref `outcome` parameter) shows no numeric value decides the outcome; capability records both code tables (`lend_outcome_codes` 0/1/2/3, `kernel_outcome_codes` 0/2/3) and the contract. Executed distinguishing pairs share the kernel-internal number but differ only by channel: shared success `result=-11 kernelOutcome=0` -> `RESULT shared_success_m11 outcome=0 payload=-11` (computed sum of pattern [-11,0,...] created in this step, snapshot intact) vs read-denied `result=-11 kernelOutcome=2` -> `outcome=2` dummy; mutable success `result=-12 kernelOutcome=0` -> `RESULT mutable_success_m12 outcome=0 payload=-12` (element 0 after in-place delta=+5 on [-17,0,...], snapshot [-12,5,...] at the same address) vs write-denied `result=-12 kernelOutcome=3` -> `outcome=3` dummy. Acquire-denied (`outcome=1` before kernel entry) and computed `-21` successes on both ordinary callers are preserved from Step 53 in the same runs (tokens 1–6).
- LEND-GUARD-3 evidence: denied accesses not performed — main snapshot A is unchanged across the write denial (element 0 still 10, not 17) and the other-buffer snapshot Other is unchanged across the read denial, with both buffers live throughout (owner reuse/free only at the end, free last, no post-free access). Successful shared calls leave snapshots byte-identical (shared never writes); successful mutable calls update the original buffer in place at the held address (A-31, A+5, M12). Every issued token is released exactly once after last use — ordinary callers in `finally` including both guard-denied calls, held control tokens by single `probeRelease` — with opens/closes mutable1/shared2/shared3/shared4/mutable5/mutable6/shared7/mutable8/shared9/shared10/shared11, exactly four guard denies per run (2 acquire + 1 read buf-mismatch + 1 write shared-token), no deny-release, and unissued token 0 never released (no `LINK_RELEASE token=0`). Commands/versions/target/exit codes are recorded in the per-action log headers and `logs/env-*.log`.
- NOT proven and not to be credited: async retired-token discrimination; containment of other exception types; static ownership/borrow-checker guarantees (tokens are guard-table values); concurrent ABA; cleanup under forced GC; freed-memory access (both buffers remain allocated for the whole scenario — guard-before-access is what is shown); exhaustive `Int` enumeration (independence rests on the representation above plus exercised payloads 360/15/-21/-11/-12 as successes and dummy 0 on refusals, not a sweep); `mutableAdd` element-0 return at `len=0` (scenario is len=8 throughout); a multithreaded race (synchronous single process/thread — overlapping lifetimes and in-scope boundary violations only); movable CLR storage/GC behavior; guard scenarios beyond buf-mismatch read and shared-token write. Results are limited to the exercised scenario and environment (successor sample, two stable unmanaged buffers with fixed roles, both acquire-conflict directions, read/write guard refusals, two runs, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify54.py 183/183 PASS exit 0 over saved artifacts (first verifier 179/183 preserved under `logs/first-failed/verify1.log` — verifier-only pair-counting fix over LINK_GUARD_DENIED lines, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step54.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `2d79772a7e383f65c5b66548699b4d6c66c8521a4d129ab3b118668f0dccae5d` and its body binds `sha_src=5e52afe88a7bddb1662971a8e75013c1e3e77e110cb6710ca7256528e9a8ec68` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 54 packet has no MISSING pin; `freeze_status54.py` (sha256 `6ee90bce218d412ec3904320fa1e8fe7253c36164729ecae634d3913c4f5bd9c`) and `copy_checkpoint_freeze54.py` (sha256 `8359ede3af6675feb9c1e575d48b9d9a43e5db3b7ab7e91a46093fd46dfd4fec`) were authored alongside the packet builder but are not packet pins; their current hashes are verified live at packaging and disclosed here. This receipt's own builder `make_ready54.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The one failed verifier run is preserved under `logs/first-failed/verify1.log`; disclosed in the observation.
"""

# ---- block replacement by markers ----
m = re.search(r'ATTESTATION = """.*?"""\nLIMITS = """', t, re.S)
assert m, "ATTESTATION..LIMITS markers"
t = t[:m.start()] + 'ATTESTATION = """' + ATTESTATION + '"""\nLIMITS = """' + t[m.end():]
m2 = re.search(r'"""\n\n\ndef sha\(', t)
assert m2, "LIMITS end marker"
# LIMITS body currently starts right after LIMITS = """ ; replace up to closing """
seg_start = t.index('LIMITS = """') + len('LIMITS = """')
seg_end = t.index('"""', seg_start)
t = t[:seg_start] + LIMITS + t[seg_end:]

# Protect the new ATTESTATION/LIMITS bodies (they legitimately mention
# Step 53 as provenance) from the global Step 53->54 replacements below,
# which apply to the remaining code only.
assert ATTESTATION in t and LIMITS in t
t = t.replace(ATTESTATION, "@@ATTESTATION@@").replace(LIMITS, "@@LIMITS@@")

# ---- exact replacements in the remaining code ----
for old, new in [
    ("5e4319e027de5b4ea2c5628f5d7301905a70d2252bfe7f53a0812269898b8508", "5e52afe88a7bddb1662971a8e75013c1e3e77e110cb6710ca7256528e9a8ec68"),
    ("2519073", "2568814"),
    ("dbade878b6a9783a7813803bbde353c7a82d67cb23b6f0bd5881f4a3974561e3", "be28beb112bc31a22057d6cdf2f2a8c310ed8a4fd3f3b5cb2e426a47edd7919f"),
    ("237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698", "d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e"),
    ("1b1ce0c765e951dd3af8ae78e82e29e76efbcece", "458fbaa457fb2257262860fae98ac72449fd0be1"),
    ("fb5fafcd711d9096023198d7d89ae963322ee9da84997b74729e65dd8d7cd994", "2d79772a7e383f65c5b66548699b4d6c66c8521a4d129ab3b118668f0dccae5d"),
    ("7a416c080a324f75461cfa9b9cfeb3f588d110ee490806ac113bc86f82685d32", "6ee90bce218d412ec3904320fa1e8fe7253c36164729ecae634d3913c4f5bd9c"),
    ("c0275014abad897fae56dbae88e13f6b36fadec6066ccd199bf59388a53acada", "8359ede3af6675feb9c1e575d48b9d9a43e5db3b7ab7e91a46093fd46dfd4fec"),
    ("make_ready53.py", "make_ready54.py"),
    ("freeze_status53", "freeze_status54"),
    ("freeze53.py", "freeze54.py"),
    ("step53", "step54"),
    ("Step 53", "Step 54"),
    ("N=53", "N=54"),
]:
    t = rep(t, old, new, old)

t = t.replace("@@ATTESTATION@@", ATTESTATION).replace("@@LIMITS@@", LIMITS)

assert 'ATTESTATION = """PRIMARY ATTESTATION — step-54 freeze checkpoint pair' in t
assert "step-54 freeze checkpoint pair (N=54/r=1/n=1/3)" in t
assert "105-LEND-GUARD-1" not in t.split('LIMITS = """')[0]  # attestation block itself has no criteria ids; limits carry them
save(P, t)
print("transform_ready54 OK")
