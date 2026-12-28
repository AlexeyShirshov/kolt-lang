#!/usr/bin/env python3
"""Assemble Step 54 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S53 = WT + "/.pdca/issue-104-105/rv1/step54"
OUT = S53 + "/check-packet-step54-pending-attestation.md"
DO = S53 + "/do-report-step54.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step54-boundary.md"
assert sha(PLAN) == "d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e"
SES = os.environ.get("OPENCODE_SESSION_ID", "")

do_report = f"""# DO report — Step 54 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=54/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step54-boundary.md` sha256 `d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e`.
Boundary pair opened against: `48b8619532b9384d8112e929aebcd3d18e1bc2d889abb5101efa956aa4d08117` (primary-attested, cmp exit 0, 2544290/2544290).
Accepted basis: Step 53 closed N=53/r=1/n=1/3 @ `458fbaa457fb2257262860fae98ac72449fd0be1`; accepted lend outcome protocol (separate outcome channel, computed -21 as data on both ordinary callers, acquire-denied before kernel entry) and Step 52 two-channel pattern are the direct basis; Step 46 guard probes showed read/write refusals but not delivery through ordinary callers (guard lendguard.c byte-identical to Steps 46/53, pins in verify54); Steps 26–53 artifacts preserved (verify54 pins step46/step49/step50/step51/step52/step53 observations + step46/step53 samples + step46/step51/step53 compilers; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step54.md` sha256 `{sha(S53+'/observation-step54.md')}` — lend guard refusals delivered through ordinary callers: lend kernels carry a separate kernel-outcome channel (0 success / 2 read-denied / 3 write-denied stored before the kernel-internal -11/-12 return) and every generated @lend caller assigns out outcome 0/1/2/3 on a channel separate from the Int payload (branch on acquire token pre-kernel and on kernelOutcome post-kernel only, no payload comparison/sentinel in generated code/IR); read-guard refusal (buf-mismatch) and write-guard refusal (shared-token) executed after successful acquires through ordinary readGuardCaller/writeGuardCaller with denied accesses not performed; computed -11 (shared sum) and -12 (mutable element 0) delivered as successful data outcome=0 in this step, controls created here; step53 shared/mutable -21 successes and acquire-denied controls preserved; exactly-once release throughout (see observation §0–5).
- `samples/lendguard.kolt` sha256 `{sha(S53+'/samples/lendguard.kolt')}` (successor of accepted Step 53 sample: all prior declarations unchanged; added sharedWriteAttempt/readWrongBuf kernels and writeGuardCaller/readGuardCaller ordinary @lend(shared) callers); probes `samples/u-*.kolt`.
- `compiler/kolt_lend_guard.py` sha256 `{sha(S53+'/compiler/kolt_lend_guard.py')}` (successor of accepted Step 53 kolt_lend_outcome.py: lend subset/guard checks/kernel-internal deny codes -11/-12 unchanged; lend kernels gain the synthetic kernel-outcome out-channel, generated @lend callers gain LINK_GUARD_DENIED branch on kernelOutcome, second Ptr allowed for the accessed buffer); `guard/lendguard.c` sha256 `{sha(S53+'/guard/lendguard.c')}` (byte-identical to Steps 46/53); `guard/kernel_trace.c` sha256 `{sha(S53+'/guard/kernel_trace.c')}` (accepted Step 51 traces unchanged plus two Step 54 entry traces).
- `host/Program.cs` sha256 `{sha(S53+'/host/Program.cs')}` (owner of main+other buffers; holds each conflicting borrow via probe only to keep the scope live, calls sharedCaller 5x / mutableCaller 4x / readGuardCaller 1x / writeGuardCaller 1x; liveness-probes held tokens with the same token); `host/LendGuardHost.csproj` sha256 `{sha(S53+'/host/LendGuardHost.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S53+'/inspector/Program.cs')}`; `inspector/inspector.csproj` sha256 `{sha(S53+'/inspector/inspector.csproj')}`.
- Generated: `build/generated/LendGenerated.cs` sha256 `{sha(S53+'/build/generated/LendGenerated.cs')}` + `build/generated/LendGenerated.csproj` sha256 `{sha(S53+'/build/generated/LendGenerated.csproj')}`; `build/lendbuf.ll` sha256 `{sha(S53+'/build/lendbuf.ll')}`; capability `build/lendbuf-capability.json` sha256 `{sha(S53+'/build/lendbuf-capability.json')}`; canonical `build/kernel.o` sha256 `{sha(S53+'/build/kernel.o')}`; `build/liblendbuf.so` sha256 `{sha(S53+'/build/liblendbuf.so')}`.
- Drivers/verifier: `run_step54.py` sha256 `{sha(S53+'/run_step54.py')}`; `verify54.py` sha256 `{sha(S53+'/verify54.py')}`; `collect_compat54.py` sha256 `{sha(S53+'/collect_compat54.py')}`; `open_status54.py` sha256 `{sha(S53+'/open_status54.py')}`; `transform54.py` sha256 `{sha(S53+'/transform54.py')}`; `build_packet54.py` (this script; identity is the frozen file at attestation); `freeze_status54.py` sha256 `{sha(S53+'/freeze_status54.py')}`; `copy_checkpoint_freeze54.py` sha256 `{sha(S53+'/copy_checkpoint_freeze54.py')}`.
- Build artifacts: `build/liblendbuf.so` + `build/kernel.o` under `build/` (canonical, reproducible from sources above); host/generated binaries under `build/*-out` (reproducible).

## Result in numbers

- Runs 1 and 2 (fresh processes, host CHECK 43/43, exit 0, exactly two buffer addresses — main and other — across all host/guard/kernel events, normalized trajectories identical modulo addresses/timestamps incl. decimal otherBuf): step53 trajectories preserved for tokens 1–6 (acquire-denied outcome=1 before kernel entry on both ordinary callers with held borrows surviving; computed -21 successes outcome=0 on both, snapshots A/A-31/B correct). Successful -11 as data: sharedCaller on [-11,0,...] -> LINK_KERNEL_RETURN result=-11 kernelOutcome=0 -> RESULT outcome=0 payload=-11, snapshot [-11,0,...] (token7). Successful -12 as data: mutableCaller(delta=5) on [-17,0,...] -> result=-12 kernelOutcome=0 -> RESULT outcome=0 payload=-12, snapshot [-12,5,...] in place (token8). Read-guard refusal after successful acquire: ordinary readGuardCaller -> LEND_OPEN shared token9 on main -> LINK_KERNEL_ENTER/KERNEL_ENTER readWrongBuf -> LEND_DENY_READ buf=other token=9 reason=buf-mismatch (before any read) -> LINK_KERNEL_RETURN result=-11 kernelOutcome=2 -> LINK_GUARD_DENIED outcome=2 payload=0 -> RESULT outcome=2 payload=0 dummy; main snapshot A and other snapshot Other unchanged; token9 released exactly once in finally. Write-guard refusal after successful acquire: ordinary writeGuardCaller -> LEND_OPEN shared token10 -> KERNEL_ENTER sharedWriteAttempt token10 delta=7 -> LEND_DENY_WRITE buf=main token=10 reason=shared-token (before value/write) -> result=-12 kernelOutcome=3 -> LINK_GUARD_DENIED outcome=3 -> RESULT outcome=3; snapshot A unchanged (element0 still 10); token10 released once. Post-denial sharedCaller -> outcome=0 payload=360 (token11). Opens/closes mutable1/shared2/shared3/shared4/mutable5/mutable6/shared7/mutable8/shared9/shared10/shared11; exactly four guard denies per run (2 acquire + 1 read + 1 write); unissued token0 never released.
- Generated/IL: all four ordinary @lend callers carry `out int outcome` (0/1/2/3) plus kernelBoundary `out int kernelOutcome` (0/2/3) on Native_* lend kernels; caller assigns outcome=1 + dummy return before try (acquire-denied), outcome=kernelOutcome + LINK_GUARD_DENIED + dummy return on kernelOutcome!=0 (guard-denied), outcome=0 + return result otherwise; no `-21` literal and no payload comparison in generated C#/IR/IL segments (verifier-checked) — branches only on token and kernelOutcome; IL segments show refusal<kernel-enter<guard-denied with byref outcome; release only in finally. Inspector: 7 Native_* PInvokeImpl rva=0 ordinary Cdecl (UnmanagedCallConv, no suppress), host has no own Native_*.
- Verification: `verify54.py` **183/183 PASS exit 0** (`logs/verify-step54.log` sha256 `{sha(S53+'/logs/verify-step54.log')}`; first failed verifier 179/183 preserved under `logs/first-failed/verify1.log` sha256 `{sha(S53+'/logs/first-failed/verify1.log')}` — verifier-only pair-counting fix (LINK_GUARD_DENIED lines repeat result/kernelOutcome), candidate unchanged, runner passed on first attempt); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step54.log` sha256 `{sha(S53+'/logs/compat-step54.log')}`). Context7 (/dotnet/runtime out parameters assigned on all paths; out int P/Invoke marshals as int*) consulted before the outcome/out-API change, codegraph C# semantic search consulted before code (isolated code not indexed; semantics by compiler+inspector+IL+execution). Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the exercised scenario (two buffers with fixed roles, single thread/process, both acquire-conflict directions, read buf-mismatch and write shared-token guard refusals, two runs, len=8; mutableAdd element-0 return exercised at len=8). Independence of success/acquire-denied/read-denied/write-denied from the numeric payload rests on the representation (branches on acquire token and kernelOutcome only in generated source/IR/IL, no payload comparison, no sentinel) plus exercised payloads 360/15/-21/-11/-12 as successes and dummy 0 on refusals, not on Int enumeration. No claim for async retired-token discrimination, containment of other exceptions, static ownership, concurrent ABA, cleanup under forced GC, or freed-memory access (guard-before-access with both buffers live is what is shown). #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S53 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

header = f"""# CHECK packet — Step 54 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 54: {SES},
N=54/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step54-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: 48b8619532b9384d8112e929aebcd3d18e1bc2d889abb5101efa956aa4d08117.

## Candidate identity (exact files CHECK must judge)

- observation-step54.md {J('observation-step54.md')}
- do-report-step54.md {sha(DO)}
- samples/lendguard.kolt {J('samples','lendguard.kolt')}
- samples/u-await.kolt {J('samples','u-await.kolt')}
- samples/u-unannotated.kolt {J('samples','u-unannotated.kolt')}
- samples/u-managed-local.kolt {J('samples','u-managed-local.kolt')}
- samples/u-arg-mismatch.kolt {J('samples','u-arg-mismatch.kolt')}
- compiler/kolt_lend_guard.py {J('compiler','kolt_lend_guard.py')}
- guard/lendguard.c {J('guard','lendguard.c')}
- guard/kernel_trace.c {J('guard','kernel_trace.c')}
- host/Program.cs {J('host','Program.cs')}
- host/LendGuardHost.csproj {J('host','LendGuardHost.csproj')}
- inspector/Program.cs {J('inspector','Program.cs')}
- inspector/inspector.csproj {J('inspector','inspector.csproj')}
- build/generated/LendGenerated.cs {J('build','generated','LendGenerated.cs')}
- build/generated/LendGenerated.csproj {J('build','generated','LendGenerated.csproj')}
- build/lendbuf.ll {J('build','lendbuf.ll')}
- build/lendbuf-capability.json {J('build','lendbuf-capability.json')}
- build/kernel.o {J('build','kernel.o')}
- build/liblendbuf.so {J('build','liblendbuf.so')}
- run_step54.py {J('run_step54.py')}
- verify54.py {J('verify54.py')}
- collect_compat54.py {J('collect_compat54.py')}
- open_status54.py {J('open_status54.py')}
- transform54.py {J('transform54.py')}
- freeze_status54.py {J('freeze_status54.py')}
- copy_checkpoint_freeze54.py {J('copy_checkpoint_freeze54.py')}
- build_packet54.py {J('build_packet54.py')}
- runs/run1.log {J('runs','run1.log')}
- runs/run2.log {J('runs','run2.log')}
- runs/run-usage.log {J('runs','run-usage.log')}
- logs/verify-step54.log {J('logs','verify-step54.log')}
- logs/first-failed/verify1.log {J('logs','first-failed','verify1.log')}
- logs/compat-step54.log {J('logs','compat-step54.log')}
- logs/task-start-compat-step54.log {J('logs','task-start-compat-step54.log')}
- logs/inspector-generated.log {J('logs','inspector-generated.log')}
- logs/inspector-host.log {J('logs','inspector-host.log')}
- logs/il-inspect-generated.log {J('logs','il-inspect-generated.log')}
- logs/il-inspect-host.log {J('logs','il-inspect-host.log')}
- logs/nm-kernel-undefined.log {J('logs','nm-kernel-undefined.log')}

## Evidence index

- runs/run{{1,2}}.log (two buffer addrs main/other across all events; step53 prefix tokens1-6 preserved: held token1 -> sharedCaller outcome=1 refusal before kernel -> liveness write0=10 -> 360 -> -21 success -> held token4 -> mutableCaller outcome=1 refusal -> probeRead -21 -> mutable -21 (A-31) -> 15 (A+5); then token7 shared success -11 outcome=0 (result=-11 kernelOutcome=0, snapshot C11) -> token8 mutable success -12 outcome=0 (result=-12 kernelOutcome=0, snapshot M12 in place) -> token9 readGuardCaller: LEND_OPEN shared9 on main -> KERNEL_ENTER readWrongBuf -> LEND_DENY_READ buf=other token9 buf-mismatch -> LINK_KERNEL_RETURN result=-11 kernelOutcome=2 -> LINK_GUARD_DENIED outcome=2 -> RESULT read_guard_denied outcome=2 payload=0, snapshots A+Other unchanged, release9 once -> token10 writeGuardCaller: LEND_OPEN shared10 -> KERNEL_ENTER sharedWriteAttempt delta=7 -> LEND_DENY_WRITE token10 shared-token -> result=-12 kernelOutcome=3 -> LINK_GUARD_DENIED outcome=3 -> RESULT write_guard_denied outcome=3, snapshot A unchanged, release10 once -> token11 sharedCaller outcome=0 payload=360 -> OWNER_FREED -> OTHER_FREED last; host CHECK 43/43 exit 0; opens/closes 1..11 matched; exactly 4 guard denies (2 acquire+1 read+1 write); no LINK_RELEASE token=0, no deny-release)
- build/generated/LendGenerated.cs + logs/il-inspect-generated.log (four ordinary @lend callers with `out int outcome` 0/1/2/3 and Native_* lend kernels with `out int kernelOutcome` 0/2/3: outcome=1+refusal+dummy before try/kernel; kernelOutcome!=0 -> outcome=kernelOutcome+LINK_GUARD_DENIED+dummy return; outcome=0+return result otherwise; release only in finally; no `-21` literal and no payload comparison in generated C#/IR/IL; branches only on token and kernelOutcome)
- build/lendbuf.ll + build/lendbuf-capability.json (sharedCaller/mutableCaller/writeGuardCaller/readGuardCaller mappings, kernel-internal deny codes -11/-12, lend_outcome_codes 0/1/2/3, kernel_outcome_codes 0/2/3, guard sites read=5/write=2, i32* %kernel_outcome stored 0 at kernel entry and 2/3 before -11/-12 returns in deny blocks, guard check before buffer-address computation in guard-attempt kernels, exactly one kernel-trace call per kernel at entry); guard/lendguard.c byte-identical to Steps 46/53, guard/kernel_trace.c accepted Step 51 traces plus two Step 54 traces
- logs/inspector-generated.log (7 Native_* PInvokeImpl rva=0, UnmanagedCallConv+DllImport, suppress-typeref-count=0) + logs/inspector-host.log (host Main, suppress=0, no own Native_*) + logs/il-inspect-host.log; logs/nm-kernel-undefined.log (5 guard + 4 traces only)
- logs/probe-u-*.log + runs/run-usage.log (4 compiler probes exit 1 no outputs, usage exit 2); logs/generated-source.log; logs/first-failed/verify1.log (first verifier 179/183, verifier-only pair-counting fix, candidate unchanged)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step54.log (183/183 PASS); logs/compat-step54.log + logs/task-start-compat-step54.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- LEND-GUARD-1: read refusal executed separately through ordinary readGuardCaller — LINK_ENTER -> LEND_OPEN shared token9 on main (successful acquire) -> LINK_KERNEL_ENTER/KERNEL_ENTER readWrongBuf -> LEND_DENY_READ buf=other token9 reason=buf-mismatch -> LINK_KERNEL_RETURN result=-11 kernelOutcome=2 -> LINK_GUARD_DENIED outcome=2 -> RESULT outcome=2, with no acquire/write denial in the interval and no host-supplied token (not a direct probe, not acquire-denied, not a substituted final status: the guard event, kernel entry and caller outcome are linked in one call); write refusal symmetrically through ordinary writeGuardCaller — LEND_OPEN shared token10 -> KERNEL_ENTER sharedWriteAttempt -> LEND_DENY_WRITE token10 reason=shared-token (write check precedes value evaluation in IR) -> result=-12 kernelOutcome=3 -> outcome=3. IR order (check before inttoptr in both guard-attempt kernels) plus unchanged snapshots show the guard rejects before reading/writing.
- LEND-GUARD-2: success/read-denied/write-denied/acquire-denied are distinguished independently of the numeric Int — generated callers branch only on acquire token (pre-kernel) and kernelOutcome (post-kernel), never on payload (verifier-checked absence of payload comparisons and of any -21 literal in generated C#/IR/IL; capability records both code tables and the contract); executed pairs share the kernel-internal number but differ by channel: shared success result=-11 kernelOutcome=0 -> outcome=0 payload=-11 (computed sum, snapshot intact) vs read-denied result=-11 kernelOutcome=2 -> outcome=2 dummy; mutable success result=-12 kernelOutcome=0 -> outcome=0 payload=-12 (element 0 after in-place +5, snapshot [-12,5,...]) vs write-denied result=-12 kernelOutcome=3 -> outcome=3 dummy; acquire-denied outcome=1 before kernel entry and -21 successes on both callers preserved from step 53 in the same runs.
- LEND-GUARD-3: denied accesses not performed — main snapshot A unchanged across write denial (element0 still 10) and other snapshot Other unchanged across read denial, both buffers live throughout (no freed-memory access); every issued token 1..11 released exactly once after last use (ordinary callers in finally including both guard-denied calls, held controls by single probeRelease), unissued token0 never released, no deny-release; shared successes do not write, mutable successes update the original buffer in place; commands/versions/target/exit codes recorded in logs/env-* and per-action log headers.
- Compatibility: verify54.py + collect_compat54.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step54 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
