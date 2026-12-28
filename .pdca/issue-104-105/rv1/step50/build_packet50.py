#!/usr/bin/env python3
"""Assemble Step 50 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S50 = WT + "/.pdca/issue-104-105/rv1/step50"
OUT = S50 + "/check-packet-step50-pending-attestation.md"
DO = S50 + "/do-report-step50.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step50-boundary.md"
assert sha(PLAN) == "0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86"
SES = os.environ.get("OPENCODE_SESSION_ID", "ses_d45c4e56affe0zcMG5VpxFBjuM")

do_report = f"""# DO report — Step 50 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=50/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step50-boundary.md` sha256 `0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86`.
Boundary pair opened against: `d906f600d99211b7630f7df24545abe66370f7ec01939995bef4400d28de3069` (primary-attested, cmp exit 0, 2359640/2359640).
Accepted basis: Step 49 closed N=49/r=1/n=1/3 @ `21aa14fbe64e5bdd21ba8519b5a327b1c47e5c91`; accepted Step 46 lend slice is the direct basis (sample+guard byte-identical, pins in verify50); Steps 26–49 artifacts preserved (verify50 pins step46/step49 observation+sample+compiler+guard; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step50.md` sha256 `{sha(S50+'/observation-step50.md')}` — ordinary-caller acquire refusal under a held shared borrow (LINK_ENTER/LINK_ACQUIRE/LINK_REFUSAL -21, no kernel launch, buffer unchanged, shared borrow survives, same caller succeeds after close; see observation §0–5).
- `samples/lendbuf.kolt` sha256 `{sha(S50+'/samples/lendbuf.kolt')}` (byte-identical to accepted Step 46 sample); probes `samples/u-*.kolt`.
- `compiler/kolt_denied.py` sha256 `{sha(S50+'/compiler/kolt_denied.py')}` (successor of Step 46 kolt_lend.py: lend subset/guard/deny codes unchanged, LINK_* caller traces + mutableAdd KERNEL_ENTER trace added); `guard/lendguard.c` sha256 `{sha(S50+'/guard/lendguard.c')}` (byte-identical to Step 46); `guard/kernel_trace.c` sha256 `{sha(S50+'/guard/kernel_trace.c')}`.
- `host/Program.cs` sha256 `{sha(S50+'/host/Program.cs')}` (holds shared token via probeAcquireShared only to keep the scope live, calls ordinary mutableCaller twice, never probeAcquireMutable); `host/DeniedHost.csproj`.
- `inspector/Program.cs` sha256 `{sha(S50+'/inspector/Program.cs')}`; `inspector/inspector.csproj`.
- Generated: `build/generated/LendGenerated.cs` sha256 `{sha(S50+'/build/generated/LendGenerated.cs')}` + `build/generated/LendGenerated.csproj` sha256 `{sha(S50+'/build/generated/LendGenerated.csproj')}`; `build/lendbuf.ll` sha256 `{sha(S50+'/build/lendbuf.ll')}`; capability `build/lendbuf-capability.json` sha256 `{sha(S50+'/build/lendbuf-capability.json')}`; canonical `build/kernel.o` sha256 `{sha(S50+'/build/kernel.o')}`; `build/liblendbuf.so` sha256 `{sha(S50+'/build/liblendbuf.so')}`.
- Drivers/verifier: `run_step50.py` sha256 `{sha(S50+'/run_step50.py')}`; `verify50.py` sha256 `{sha(S50+'/verify50.py')}`; `collect_compat50.py` sha256 `{sha(S50+'/collect_compat50.py')}`; `open_status50.py` sha256 `{sha(S50+'/open_status50.py')}`; `freeze_status50.py` sha256 `{sha(S50+'/freeze_status50.py')}`; `copy_checkpoint_freeze50.py` sha256 `{sha(S50+'/copy_checkpoint_freeze50.py')}`; `build_packet50.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/liblendbuf.so` + `build/kernel.o` under `build/` (canonical, reproducible from sources above); host/generated binaries under `build/*-out` (reproducible).

## Result in numbers

- Runs 1 and 2 (fresh processes, host CHECK 12/12, exit 0, single buffer address in all host/guard/kernel events, normalized trajectories identical): shared token 1 held on the same buffer -> ordinary `mutableCaller(Addr,Len,100)` LINK_ENTER -> guard `LEND_DENY_ACQUIRE mode=mutable reason=borrow-active` -> LINK_ACQUIRE token=0 -> LINK_REFUSAL code=-21 kernelLaunched=false tokenReleased=false -> RESULT denied=-21; no LINK_KERNEL_ENTER/KERNEL_ENTER mutableAdd and no mutable open while shared held; snapshot after attempt == init [10..80]. Same-token probeRead after denial == 360 (shared borrow not terminated/released); shared closes normally (release token1 ==1). Same ordinary mutableCaller after close: open mutable token2 -> LINK_KERNEL_ENTER -> sole KERNEL_ENTER mutableAdd -> LINK_KERNEL_RETURN result=8 -> close token2 once (LINK_RELEASE released=1) -> snapshot init+100 [110..180] same address; sharedCaller control token3 rereads 1160. Opens/closes shared1/mutable2/shared3; exactly one guard deny per run; unissued token0 never released (no LINK_RELEASE token=0, no deny-release).
- Generated/IL: mutableCaller source order LINK_ENTER<acquire<LINK_REFUSAL<return -21<kernel-enter<kernel<release; IL `ldc.i4.s -21` at IL_00ef precedes kernel-enter trace at IL_0104 in try; release only in finally. Inspector: 5 Native_* PInvokeImpl rva=0 ordinary Cdecl (UnmanagedCallConv, no suppress), host has no own Native_*.
- Verification: `verify50.py` **86/86 PASS exit 0** (`logs/verify-step50.log` sha256 `{sha(S50+'/logs/verify-step50.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step50.log` sha256 `{sha(S50+'/logs/compat-step50.log')}`). Preserved failure: first verifier run 73/89 (`logs/first-failed/verify1.log`, verifier-only bugs; candidate unchanged, runner passed first attempt). Context7 (/dotnet/runtime AllocHGlobal/FreeHGlobal, ordinary DllImport Cdecl; no new APIs beyond Step 46 patterns) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the exercised scenario (one sample reused from Step 46, one buffer, single thread/process, held shared->mutable conflict direction, delta=100, two runs). No reverse-direction conflict via ordinary caller, no whole-Int sentinel non-collision for -21, no static ownership, no containment of other exceptions, no concurrent ABA, no cleanup under forced GC, no general automatic ownership. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S50 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

header = f"""# CHECK packet — Step 50 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 50: {SES},
N=50/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step50-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: d906f600d99211b7630f7df24545abe66370f7ec01939995bef4400d28de3069.

## Candidate identity (exact files CHECK must judge)

- observation-step50.md {J('observation-step50.md')}
- do-report-step50.md {sha(DO)}
- samples/lendbuf.kolt {J('samples','lendbuf.kolt')}
- samples/u-await.kolt {J('samples','u-await.kolt')}
- samples/u-unannotated.kolt {J('samples','u-unannotated.kolt')}
- samples/u-managed-local.kolt {J('samples','u-managed-local.kolt')}
- samples/u-arg-mismatch.kolt {J('samples','u-arg-mismatch.kolt')}
- compiler/kolt_denied.py {J('compiler','kolt_denied.py')}
- guard/lendguard.c {J('guard','lendguard.c')}
- guard/kernel_trace.c {J('guard','kernel_trace.c')}
- host/Program.cs {J('host','Program.cs')}
- host/DeniedHost.csproj {J('host','DeniedHost.csproj')}
- inspector/Program.cs {J('inspector','Program.cs')}
- inspector/inspector.csproj {J('inspector','inspector.csproj')}
- build/generated/LendGenerated.cs {J('build','generated','LendGenerated.cs')}
- build/generated/LendGenerated.csproj {J('build','generated','LendGenerated.csproj')}
- build/lendbuf.ll {J('build','lendbuf.ll')}
- build/lendbuf-capability.json {J('build','lendbuf-capability.json')}
- build/kernel.o {J('build','kernel.o')}
- build/liblendbuf.so {J('build','liblendbuf.so')}
- run_step50.py {J('run_step50.py')}
- verify50.py {J('verify50.py')}
- collect_compat50.py {J('collect_compat50.py')}
- open_status50.py {J('open_status50.py')}
- freeze_status50.py {J('freeze_status50.py')}
- copy_checkpoint_freeze50.py {J('copy_checkpoint_freeze50.py')}
- build_packet50.py {J('build_packet50.py')}
- runs/run1.log {J('runs','run1.log')}
- runs/run2.log {J('runs','run2.log')}
- runs/run-usage.log {J('runs','run-usage.log')}
- logs/verify-step50.log {J('logs','verify-step50.log')}
- logs/first-failed/verify1.log {J('logs','first-failed','verify1.log')}
- logs/compat-step50.log {J('logs','compat-step50.log')}
- logs/task-start-compat-step50.log {J('logs','task-start-compat-step50.log')}
- logs/inspector-generated.log {J('logs','inspector-generated.log')}
- logs/inspector-host.log {J('logs','inspector-host.log')}
- logs/il-inspect-generated.log {J('logs','il-inspect-generated.log')}
- logs/il-inspect-host.log {J('logs','il-inspect-host.log')}
- logs/nm-kernel-undefined.log {J('logs','nm-kernel-undefined.log')}

## Evidence index

- runs/run{{1,2}}.log (SHARED_SCOPE_HELD token=1 same addr -> LINK_ENTER caller=mutableCaller delta=100 -> LEND_DENY_ACQUIRE mode=mutable reason=borrow-active -> LINK_ACQUIRE token=0 -> LINK_REFUSAL code=-21 kernelLaunched=false tokenReleased=false -> RESULT mutable_caller_denied=-21 -> snapshot==init -> RESULT shared_read_after_denied=360 same token -> LEND_CLOSE/SHARED_SCOPE_CLOSED token=1 -> LINK_ENTER mutableCaller again -> LEND_OPEN mutable token=2 -> LINK_KERNEL_ENTER -> KERNEL_ENTER mutableAdd (sole) -> LINK_KERNEL_RETURN result=8 -> LEND_CLOSE token=2/LINK_RELEASE released=1 -> RESULT=8 -> snapshot init+100 same addr -> sharedCaller reread 1160 token3 -> OWNER_REUSE/OWNER_FREED; host CHECK 12/12, exit 0; no kernel-enter/mutable-open while shared held, no LINK_RELEASE token=0, exactly one guard deny, opens/closes shared1/mutable2/shared3)
- build/generated/LendGenerated.cs + logs/il-inspect-generated.log (ordinary mutableCaller: enter trace, acquire, refusal trace + `ldc.i4.s -21` IL_00ef before kernel-enter trace IL_0104 in try, kernel call, release only in finally; probeAcquireMutable exists in generated API but host source contains no call to it)
- build/lendbuf.ll + build/lendbuf-capability.json (mutableCaller @lend(mutable)->mutableAdd, deny codes -11/-12/-21, guard sites unchanged from Step 46, exactly one lend_trace_kernel_mutable call at mutableAdd entry before write-check); guard/lendguard.c byte-identical to Step 46, guard/kernel_trace.c adds only KERNEL_ENTER sink
- logs/inspector-generated.log (5 Native_* PInvokeImpl rva=0, UnmanagedCallConv+DllImport, suppress-typeref-count=0) + logs/inspector-host.log (host Main, suppress=0, no own Native_*) + logs/il-inspect-host.log; logs/nm-kernel-undefined.log (5 guard + trace only)
- logs/probe-u-*.log + runs/run-usage.log (4 compiler probes exit 1 no outputs, usage exit 2); logs/generated-source.log
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step50.log (86/86 PASS); logs/first-failed/verify1.log (73/89 verifier-only first run preserved); logs/compat-step50.log + logs/task-start-compat-step50.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- ACQUIRE-DENIED-1: sample lendbuf.kolt (byte-identical Step 46) compiles (exit 0, opt verify 0); host holds shared token 1 on the same buffer address and invokes the ordinary generated mutableCaller (not probeAcquireMutable — host source has no such call; the only deny in each run comes from inside mutableCaller: LINK_ENTER same addr/delta=100 -> guard LEND_DENY_ACQUIRE mode=mutable borrow-active -> LINK_ACQUIRE token=0 -> LINK_REFUSAL executed -> RESULT -21). Buffer identity (single addr across host snapshots and guard/kernel buf fields), live shared scope (token1 open, no close before the attempt), caller entry and refusal are linked in one trace per run (x2).
- ACQUIRE-DENIED-2: refusal branch returns -21 in generated source/IL before any kernel-enter trace (IL_00ef -21 vs IL_0104 kernel-enter in try); in execution there is no LINK_KERNEL_ENTER target=mutableAdd and no KERNEL_ENTER mutableAdd while shared is held, exactly one of each in the whole run after shared close; snapshot unchanged after the denied attempt. The guard acquire call through the ABI (LEND_DENY_ACQUIRE) is distinguished from kernel entry (KERNEL_ENTER at mutableAdd entry in IR and execution) — proving -21 alone is not relied on.
- ACQUIRE-DENIED-3: after denial, same-token probeRead returns 360 (shared borrow not terminated/released by the failed attempt; no LEND_CLOSE token1 before its normal probeRelease), then the identical ordinary mutableCaller acquires token2, launches mutableAdd once, updates the same address in place to init+100 (kernel returns only count 8), and releases token2 exactly once in finally; token0 is never released (no LINK_RELEASE token=0, no LEND_DENY_RELEASE, LINK_REFUSAL tokenReleased=false executed). Shared-scope close is normal (probeRelease==1) and precedes the successful call in trace order.
- Compatibility: verify50.py + collect_compat50.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step50 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
