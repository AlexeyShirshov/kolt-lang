#!/usr/bin/env python3
"""Assemble Step 53 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S53 = WT + "/.pdca/issue-104-105/rv1/step53"
OUT = S53 + "/check-packet-step53-pending-attestation.md"
DO = S53 + "/do-report-step53.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step53-boundary.md"
assert sha(PLAN) == "237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698"
SES = os.environ.get("OPENCODE_SESSION_ID", "")

do_report = f"""# DO report — Step 53 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=53/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step53-boundary.md` sha256 `237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698`.
Boundary pair opened against: `18639d19320d3dc8191af7e2194592f8431f56536a06845b67f90a396ea9b233` (primary-attested, cmp exit 0, 2497088/2497088).
Accepted basis: Step 52 closed N=52/r=1/n=1/3 @ `1b1ce0c765e951dd3af8ae78e82e29e76efbcece`; accepted Steps 50+51 lend acquire-denied slices and Step 52 two-channel outcome pattern are the direct basis (guard byte-identical to Step 46, pins in verify53); Steps 26–52 artifacts preserved (verify53 pins step46/step49/step50/step51/step52 observations + step46 sample/compiler + step51 compiler; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step53.md` sha256 `{sha(S53+'/observation-step53.md')}` — one unambiguous lend return contract: ordinary sharedCaller/mutableCaller carry outcome on a separate out channel (0 success / 1 acquire-denied, dummy payload 0 on refusal, branch on token only, no -21 sentinel or payload comparison in generated code/IR); computed -21 delivered as success with outcome=0 on both callers in this step; same callers deliver outcome=1 before kernel entry under incompatible borrows; scoped access and exactly-once release preserved (see observation §0–5).
- `samples/lendoutcome.kolt` sha256 `{sha(S53+'/samples/lendoutcome.kolt')}` (successor of accepted Step 46 sample: only mutableAdd return changed from loop count to element 0 after in-place update, so a computed payload -21 is reachable; sharedRead sum unchanged); probes `samples/u-*.kolt`.
- `compiler/kolt_lend_outcome.py` sha256 `{sha(S53+'/compiler/kolt_lend_outcome.py')}` (successor of accepted Step 51 kolt_reverse.py: lend subset/guard/kernel deny codes -11/-12 and LINK/kernel traces unchanged; generated @lend callers gain the separate out outcome channel, former -21 payload-sentinel branch removed); `guard/lendguard.c` sha256 `{sha(S53+'/guard/lendguard.c')}` (byte-identical to Step 46); `guard/kernel_trace.c` sha256 `{sha(S53+'/guard/kernel_trace.c')}` (accepted Step 51 trace, unchanged).
- `host/Program.cs` sha256 `{sha(S53+'/host/Program.cs')}` (owner of one buffer; holds each conflicting borrow via probe only to keep the scope live, calls each ordinary caller 3x: denied / ordinary success / computed -21 success; liveness-probes held tokens with the same token); `host/LendOutcomeHost.csproj` sha256 `{sha(S53+'/host/LendOutcomeHost.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S53+'/inspector/Program.cs')}`; `inspector/inspector.csproj` sha256 `{sha(S53+'/inspector/inspector.csproj')}`.
- Generated: `build/generated/LendGenerated.cs` sha256 `{sha(S53+'/build/generated/LendGenerated.cs')}` + `build/generated/LendGenerated.csproj` sha256 `{sha(S53+'/build/generated/LendGenerated.csproj')}`; `build/lendbuf.ll` sha256 `{sha(S53+'/build/lendbuf.ll')}`; capability `build/lendbuf-capability.json` sha256 `{sha(S53+'/build/lendbuf-capability.json')}`; canonical `build/kernel.o` sha256 `{sha(S53+'/build/kernel.o')}`; `build/liblendbuf.so` sha256 `{sha(S53+'/build/liblendbuf.so')}`.
- Drivers/verifier: `run_step53.py` sha256 `{sha(S53+'/run_step53.py')}`; `verify53.py` sha256 `{sha(S53+'/verify53.py')}`; `collect_compat53.py` sha256 `{sha(S53+'/collect_compat53.py')}`; `open_status53.py` sha256 `{sha(S53+'/open_status53.py')}`; `transform53.py` sha256 `{sha(S53+'/transform53.py')}`; `build_packet53.py` (this script; identity is the frozen file at attestation); `diag_traj53.py` sha256 `{sha(S53+'/diag_traj53.py')}`.
- Build artifacts: `build/liblendbuf.so` + `build/kernel.o` under `build/` (canonical, reproducible from sources above); host/generated binaries under `build/*-out` (reproducible).

## Result in numbers

- Runs 1 and 2 (fresh processes, host CHECK 27/27, exit 0, single buffer address in all host/guard/kernel events, normalized trajectories identical modulo addresses/timestamps): held mutable token 1 -> ordinary sharedCaller LINK_ENTER -> guard LEND_DENY_ACQUIRE mode=shared reason=mutable-active -> LINK_ACQUIRE token=0 -> outcome=1 LINK_REFUSAL payload=0 kernelLaunched=false -> RESULT outcome=1 payload=0 dummy; no LINK_KERNEL_ENTER/KERNEL_ENTER sharedRead and no shared token issued while mutable held; snapshot == A. Same-token zero-delta probeWrite == 10 after denial (mutable borrow survives), release token1 ==1. Same ordinary sharedCaller: outcome=0 payload=360 (snapshot A, shared does not write); on pattern B ([-21,0,...]): outcome=0 payload=-21 delivered as data (LINK_KERNEL_RETURN result=-21 outcome=0), snapshot B. Held shared token 4 -> ordinary mutableCaller(delta=100): guard LEND_DENY_ACQUIRE mode=mutable reason=borrow-active -> outcome=1 refusal before kernel entry, no mutable issue/launch, snapshot B; held shared still reads -21, released once. mutableCaller(delta=-31) on A: outcome=0 payload=-21 (element 0 after update), snapshot A-31 in place at same address; mutableCaller(delta=5): outcome=0 payload=15, snapshot A+5. Opens/closes mutable1/shared2/shared3/shared4/mutable5/mutable6; exactly two guard denies per run; unissued tokens never released (no LINK_RELEASE token=0).
- Generated/IL: both ordinary callers `out int outcome`, assign outcome=1 before refusal trace + dummy return 0 before try, outcome=0 before return result after kernel; no `-21` literal and no payload comparison in generated C#/IR/IL segments (verifier-checked); IL segments show refusal<kernel-enter with byref outcome param; release only in finally. Inspector: 5 Native_* PInvokeImpl rva=0 ordinary Cdecl (UnmanagedCallConv, no suppress), host has no own Native_*.
- Verification: `verify53.py` **116/116 PASS exit 0** (`logs/verify-step53.log` sha256 `{sha(S53+'/logs/verify-step53.log')}`; first failed verifier 113/116 preserved under `logs/first-failed/verify1.log` sha256 `{sha(S53+'/logs/first-failed/verify1.log')}` — verifier-only order/exclusion fixes, candidate unchanged, runner passed on first attempt); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step53.log` sha256 `{sha(S53+'/logs/compat-step53.log')}`). Context7 (/dotnet/runtime C# out-parameter Try pattern: out assigned on all paths) consulted before the outcome/out-API change, codegraph C# semantic search consulted before code (isolated code not indexed; semantics by compiler+inspector+IL+execution). Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the exercised scenario (one buffer, single thread/process, both conflict directions, two runs, len=8; mutableAdd element-0 return exercised at len=8). Independence of the success/acquire-denied decision from the numeric payload rests on the representation (branch on token/outcome only in generated source/IL, no payload comparison, no sentinel) plus exercised payloads 360/15/10/-21, not on Int enumeration. No discrimination claim for other lend guard codes (-11/-12, kernel-internal), no async outcome/retired-token claim, no containment of other exceptions, no static ownership, no concurrent ABA, no cleanup under forced GC. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S53 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

header = f"""# CHECK packet — Step 53 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 53: {SES},
N=53/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step53-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: 18639d19320d3dc8191af7e2194592f8431f56536a06845b67f90a396ea9b233.

## Candidate identity (exact files CHECK must judge)

- observation-step53.md {J('observation-step53.md')}
- do-report-step53.md {sha(DO)}
- samples/lendoutcome.kolt {J('samples','lendoutcome.kolt')}
- samples/u-await.kolt {J('samples','u-await.kolt')}
- samples/u-unannotated.kolt {J('samples','u-unannotated.kolt')}
- samples/u-managed-local.kolt {J('samples','u-managed-local.kolt')}
- samples/u-arg-mismatch.kolt {J('samples','u-arg-mismatch.kolt')}
- compiler/kolt_lend_outcome.py {J('compiler','kolt_lend_outcome.py')}
- guard/lendguard.c {J('guard','lendguard.c')}
- guard/kernel_trace.c {J('guard','kernel_trace.c')}
- host/Program.cs {J('host','Program.cs')}
- host/LendOutcomeHost.csproj {J('host','LendOutcomeHost.csproj')}
- inspector/Program.cs {J('inspector','Program.cs')}
- inspector/inspector.csproj {J('inspector','inspector.csproj')}
- build/generated/LendGenerated.cs {J('build','generated','LendGenerated.cs')}
- build/generated/LendGenerated.csproj {J('build','generated','LendGenerated.csproj')}
- build/lendbuf.ll {J('build','lendbuf.ll')}
- build/lendbuf-capability.json {J('build','lendbuf-capability.json')}
- build/kernel.o {J('build','kernel.o')}
- build/liblendbuf.so {J('build','liblendbuf.so')}
- run_step53.py {J('run_step53.py')}
- verify53.py {J('verify53.py')}
- collect_compat53.py {J('collect_compat53.py')}
- open_status53.py {J('open_status53.py')}
- transform53.py {J('transform53.py')}
- diag_traj53.py {J('diag_traj53.py')}
- build_packet53.py {J('build_packet53.py')}
- runs/run1.log {J('runs','run1.log')}
- runs/run2.log {J('runs','run2.log')}
- runs/run-usage.log {J('runs','run-usage.log')}
- logs/verify-step53.log {J('logs','verify-step53.log')}
- logs/first-failed/verify1.log {J('logs','first-failed','verify1.log')}
- logs/compat-step53.log {J('logs','compat-step53.log')}
- logs/task-start-compat-step53.log {J('logs','task-start-compat-step53.log')}
- logs/inspector-generated.log {J('logs','inspector-generated.log')}
- logs/inspector-host.log {J('logs','inspector-host.log')}
- logs/il-inspect-generated.log {J('logs','il-inspect-generated.log')}
- logs/il-inspect-host.log {J('logs','il-inspect-host.log')}
- logs/nm-kernel-undefined.log {J('logs','nm-kernel-undefined.log')}

## Evidence index

- runs/run{{1,2}}.log (one buffer addr across all events; held mutable token1 -> LINK_ENTER sharedCaller -> LEND_DENY_ACQUIRE mode=shared mutable-active -> LINK_ACQUIRE token=0 -> outcome=1 LINK_REFUSAL payload=0 kernelLaunched=false -> RESULT outcome=1 payload=0 -> snapshot A -> KERNEL_ENTER mutableAdd token=1 delta=0 liveness RESULT=10 -> release token1 -> sharedCaller outcome=0 payload=360 -> refill B -> sharedCaller outcome=0 payload=-21 (LINK_KERNEL_RETURN result=-21 outcome=0) snapshot B -> held shared token4 -> mutableCaller delta=100 LEND_DENY_ACQUIRE mode=mutable borrow-active -> outcome=1 refusal, no mutable kernel/issue, snapshot B -> probeRead -21 -> release token4 -> mutableCaller delta=-31 outcome=0 payload=-21 snapshot A-31 same addr -> mutableCaller delta=5 outcome=0 payload=15 snapshot A+5 -> OWNER_FREED; host CHECK 27/27 exit 0; opens/closes mutable1/shared2/shared3/shared4/mutable5/mutable6; exactly two guard denies; no LINK_RELEASE token=0)
- build/generated/LendGenerated.cs + logs/il-inspect-generated.log (ordinary callers with `out int outcome`: outcome=1 + refusal trace + dummy return 0 before try/kernel; outcome=0 + return result after kernel; release only in finally; no `-21` literal and no payload comparison in generated C#/IR/IL segments; branch basis token only)
- build/lendbuf.ll + build/lendbuf-capability.json (sharedCaller @lend(shared)->sharedRead, mutableCaller @lend(mutable)->mutableAdd, kernel deny codes -11/-12 only, lend_outcome_codes success=0/acquire-denied=1, guard sites unchanged from Step 46 except read=3 for the mutableAdd element-0 return, exactly one kernel-trace call per kernel at entry); guard/lendguard.c byte-identical to Step 46, guard/kernel_trace.c accepted Step 51 trace unchanged
- logs/inspector-generated.log (5 Native_* PInvokeImpl rva=0, UnmanagedCallConv+DllImport, suppress-typeref-count=0) + logs/inspector-host.log (host Main, suppress=0, no own Native_*) + logs/il-inspect-host.log; logs/nm-kernel-undefined.log (5 guard + 2 traces only)
- logs/probe-u-*.log + runs/run-usage.log (4 compiler probes exit 1 no outputs, usage exit 2); logs/generated-source.log; logs/first-failed/verify1.log (first verifier 113/116, verifier-only fixes, candidate unchanged)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step53.log (116/116 PASS); logs/compat-step53.log + logs/task-start-compat-step53.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- LEND-OUTCOME-1: generated ordinary callers (build/generated/LendGenerated.cs + IL segments) branch only on the acquire token and assign outcome=1 (refusal, dummy payload 0) / outcome=0 (success, kernel payload) on separate paths; capability records lend_outcome_codes and the no-payload-comparison contract; verifier-checked absence of any `-21` literal or payload comparison (`result ==`/`!=`) in generated C#/IR shows -21 is permitted data, not a renamed sentinel; executed payloads 360/15/10/-21 all succeed with outcome=0 while refusals carry outcome=1.
- LEND-OUTCOME-2: in each run the same ordinary callers deliver computed -21 as SUCCESS with a valid borrow in this step (shared: sum of pattern B, LINK_KERNEL_RETURN result=-21 outcome=0, RESULT outcome=0 payload=-21; mutable: element 0 after delta=-31 on pattern A, snapshot A-31 at the same address) and deliver acquire-denied (outcome=1, dummy payload 0, LINK_REFUSAL kernelLaunched=false) BEFORE any LINK_KERNEL_ENTER/KERNEL_ENTER of the target kernel under an incompatible held borrow (mutable token1 held for shared; shared token4 held for mutable), with no token issued in either denied interval.
- LEND-OUTCOME-3: successful shared calls leave snapshots byte-identical (no write); successful mutable calls rewrite the original buffer in place at the held address (A-31, A+5); refusals neither close nor release the other party's held borrow (first LEND_CLOSE follows the liveness probes; held tokens still operate after each refusal: zero-delta mutable write ==10, shared read ==-21) and issue no new borrow; every actually acquired token is released exactly once (LINK_RELEASE in finally per successful ordinary call; held tokens by single probeRelease), unissued token 0 never released; commands/versions/target/exit codes recorded in logs/env-* and per-action log headers.
- Compatibility: verify53.py + collect_compat53.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step53 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
