#!/usr/bin/env python3
"""Assemble Step 51 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S51 = WT + "/.pdca/issue-104-105/rv1/step51"
OUT = S51 + "/check-packet-step51-pending-attestation.md"
DO = S51 + "/do-report-step51.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step51-boundary.md"
assert sha(PLAN) == "4624be470faecf72d90aa84cbec9a47617ccc373ed3a727fff7167535b20a19f"
SES = os.environ.get("OPENCODE_SESSION_ID", "ses_d45ba1043ffeUmHqVeEy7Cvsip")

do_report = f"""# DO report — Step 51 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=51/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step51-boundary.md` sha256 `4624be470faecf72d90aa84cbec9a47617ccc373ed3a727fff7167535b20a19f`.
Boundary pair opened against: `2be26da1b40ead58bc806549286a3bec6575d780d3131bc4ad16720927a41062` (primary-attested, cmp exit 0, 2403687/2403687).
Accepted basis: Step 50 closed N=50/r=1/n=1/3 @ `1429a104f7991fd45bdd5399cbbeab197043659d`; accepted Steps 46+50 lend slices are the direct basis (sample+guard byte-identical, pins in verify51); Steps 26–50 artifacts preserved (verify51 pins step46/step49/step50 observation+sample+compiler+guard; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step51.md` sha256 `{sha(S51+'/observation-step51.md')}` — reverse ordinary-caller acquire refusal under a held mutable borrow (LINK_ENTER/LINK_ACQUIRE/LINK_REFUSAL -21, no sharedRead launch, buffer unchanged, mutable borrow survives as still-mutable, same sharedCaller reads 360 after close; see observation §0–5).
- `samples/lendbuf.kolt` sha256 `{sha(S51+'/samples/lendbuf.kolt')}` (byte-identical to accepted Step 46 sample); probes `samples/u-*.kolt`.
- `compiler/kolt_reverse.py` sha256 `{sha(S51+'/compiler/kolt_reverse.py')}` (successor of Step 50 kolt_denied.py: lend subset/guard/deny codes unchanged, LINK_* caller traces unchanged, sharedRead KERNEL_ENTER trace added beside mutableAdd); `guard/lendguard.c` sha256 `{sha(S51+'/guard/lendguard.c')}` (byte-identical to Step 46); `guard/kernel_trace.c` sha256 `{sha(S51+'/guard/kernel_trace.c')}`.
- `host/Program.cs` sha256 `{sha(S51+'/host/Program.cs')}` (holds mutable token via probeAcquireMutable only to keep the scope live, calls ordinary sharedCaller twice, never the shared-acquire probe, liveness-probes held token with zero-delta probeWrite); `host/ReverseDeniedHost.csproj`.
- `inspector/Program.cs` sha256 `{sha(S51+'/inspector/Program.cs')}`; `inspector/inspector.csproj`.
- Generated: `build/generated/LendGenerated.cs` sha256 `{sha(S51+'/build/generated/LendGenerated.cs')}` + `build/generated/LendGenerated.csproj` sha256 `{sha(S51+'/build/generated/LendGenerated.csproj')}`; `build/lendbuf.ll` sha256 `{sha(S51+'/build/lendbuf.ll')}`; capability `build/lendbuf-capability.json` sha256 `{sha(S51+'/build/lendbuf-capability.json')}`; canonical `build/kernel.o` sha256 `{sha(S51+'/build/kernel.o')}`; `build/liblendbuf.so` sha256 `{sha(S51+'/build/liblendbuf.so')}`.
- Drivers/verifier: `run_step51.py` sha256 `{sha(S51+'/run_step51.py')}`; `verify51.py` sha256 `{sha(S51+'/verify51.py')}`; `collect_compat51.py` sha256 `{sha(S51+'/collect_compat51.py')}`; `open_status51.py` sha256 `{sha(S51+'/open_status51.py')}`; `freeze_status51.py` sha256 `{sha(S51+'/freeze_status51.py')}`; `copy_checkpoint_freeze51.py` sha256 `{sha(S51+'/copy_checkpoint_freeze51.py')}`; `build_packet51.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/liblendbuf.so` + `build/kernel.o` under `build/` (canonical, reproducible from sources above); host/generated binaries under `build/*-out` (reproducible).

## Result in numbers

- Runs 1 and 2 (fresh processes, host CHECK 11/11, exit 0, single buffer address in all host/guard/kernel events, normalized trajectories identical): mutable token 1 held on the same buffer -> ordinary `sharedCaller(Addr,Len)` LINK_ENTER -> guard `LEND_DENY_ACQUIRE mode=shared reason=mutable-active` -> LINK_ACQUIRE token=0 -> LINK_REFUSAL code=-21 kernelLaunched=false tokenReleased=false -> RESULT denied=-21; no LINK_KERNEL_ENTER/KERNEL_ENTER sharedRead and no shared open while mutable held; snapshot after attempt == init [10..80]. Same-token zero-delta probeWrite after denial == 8 (sole KERNEL_ENTER mutableAdd token=1 delta=0; mutable borrow not closed/released and still mutable-mode, snapshot unchanged); mutable closes normally (release token1 ==1). Same ordinary sharedCaller after close: open shared token2 -> LINK_KERNEL_ENTER -> sole KERNEL_ENTER sharedRead -> LINK_KERNEL_RETURN result=360 -> close token2 once (LINK_RELEASE released=1) -> snapshot init same address, RESULT 360. Opens/closes mutable1/shared2; exactly one guard deny per run; unissued token0 never released (no LINK_RELEASE token=0, no deny-release).
- Generated/IL: sharedCaller source order LINK_ENTER<acquire<LINK_REFUSAL<return -21<kernel-enter<kernel<release; IL in sharedCaller segment: refusal trace IL_00ac, `ldc.i4.s -21` IL_00db precedes kernel-enter trace IL_00f0 in try; release only in finally. Inspector: 5 Native_* PInvokeImpl rva=0 ordinary Cdecl (UnmanagedCallConv, no suppress), host has no own Native_*.
- Verification: `verify51.py` **95/95 PASS exit 0** (`logs/verify-step51.log` sha256 `{sha(S51+'/logs/verify-step51.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step51.log` sha256 `{sha(S51+'/logs/compat-step51.log')}`). No failed runs to preserve (runner and verifier passed on first attempt). Context7 (/dotnet/runtime AllocHGlobal/FreeHGlobal, ordinary DllImport Cdecl; no new APIs beyond Step 46 patterns) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the exercised scenario (one sample reused from Step 46, one buffer, single thread/process, held mutable->shared conflict direction, two runs). No whole-Int sentinel uniqueness for -21, no general exception containment, no static ownership, no concurrent ABA, no cleanup under forced GC, no multithreaded race claim. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S51 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

header = f"""# CHECK packet — Step 51 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 51: {SES},
N=51/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step51-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: 2be26da1b40ead58bc806549286a3bec6575d780d3131bc4ad16720927a41062.

## Candidate identity (exact files CHECK must judge)

- observation-step51.md {J('observation-step51.md')}
- do-report-step51.md {sha(DO)}
- samples/lendbuf.kolt {J('samples','lendbuf.kolt')}
- samples/u-await.kolt {J('samples','u-await.kolt')}
- samples/u-unannotated.kolt {J('samples','u-unannotated.kolt')}
- samples/u-managed-local.kolt {J('samples','u-managed-local.kolt')}
- samples/u-arg-mismatch.kolt {J('samples','u-arg-mismatch.kolt')}
- compiler/kolt_reverse.py {J('compiler','kolt_reverse.py')}
- guard/lendguard.c {J('guard','lendguard.c')}
- guard/kernel_trace.c {J('guard','kernel_trace.c')}
- host/Program.cs {J('host','Program.cs')}
- host/ReverseDeniedHost.csproj {J('host','ReverseDeniedHost.csproj')}
- inspector/Program.cs {J('inspector','Program.cs')}
- inspector/inspector.csproj {J('inspector','inspector.csproj')}
- build/generated/LendGenerated.cs {J('build','generated','LendGenerated.cs')}
- build/generated/LendGenerated.csproj {J('build','generated','LendGenerated.csproj')}
- build/lendbuf.ll {J('build','lendbuf.ll')}
- build/lendbuf-capability.json {J('build','lendbuf-capability.json')}
- build/kernel.o {J('build','kernel.o')}
- build/liblendbuf.so {J('build','liblendbuf.so')}
- run_step51.py {J('run_step51.py')}
- verify51.py {J('verify51.py')}
- collect_compat51.py {J('collect_compat51.py')}
- open_status51.py {J('open_status51.py')}
- freeze_status51.py {J('freeze_status51.py')}
- copy_checkpoint_freeze51.py {J('copy_checkpoint_freeze51.py')}
- build_packet51.py {J('build_packet51.py')}
- runs/run1.log {J('runs','run1.log')}
- runs/run2.log {J('runs','run2.log')}
- runs/run-usage.log {J('runs','run-usage.log')}
- logs/verify-step51.log {J('logs','verify-step51.log')}
- logs/compat-step51.log {J('logs','compat-step51.log')}
- logs/task-start-compat-step51.log {J('logs','task-start-compat-step51.log')}
- logs/inspector-generated.log {J('logs','inspector-generated.log')}
- logs/inspector-host.log {J('logs','inspector-host.log')}
- logs/il-inspect-generated.log {J('logs','il-inspect-generated.log')}
- logs/il-inspect-host.log {J('logs','il-inspect-host.log')}
- logs/nm-kernel-undefined.log {J('logs','nm-kernel-undefined.log')}

## Evidence index

- runs/run{{1,2}}.log (MUTABLE_SCOPE_HELD token=1 same addr -> LINK_ENTER caller=sharedCaller len=8 -> LEND_DENY_ACQUIRE mode=shared reason=mutable-active -> LINK_ACQUIRE token=0 -> LINK_REFUSAL code=-21 kernelLaunched=false tokenReleased=false -> RESULT shared_caller_denied=-21 -> snapshot==init -> KERNEL_ENTER mutableAdd token=1 delta=0 (liveness probe) RESULT mutable_write0_after_denied=8 -> snapshot==init -> LEND_CLOSE/MUTABLE_SCOPE_CLOSED token=1 -> LINK_ENTER sharedCaller again -> LEND_OPEN shared token=2 -> LINK_KERNEL_ENTER -> KERNEL_ENTER sharedRead (sole) -> LINK_KERNEL_RETURN result=360 -> LEND_CLOSE token=2/LINK_RELEASE released=1 -> RESULT=360 -> snapshot init same addr -> OWNER_REUSE/OWNER_FREED; host CHECK 11/11, exit 0; no sharedRead launch/shared open while mutable held, no LINK_RELEASE token=0, exactly one guard deny, opens/closes mutable1/shared2)
- build/generated/LendGenerated.cs + logs/il-inspect-generated.log (ordinary sharedCaller: enter trace, acquire, refusal trace + `ldc.i4.s -21` IL_00db before kernel-enter trace IL_00f0 in try, kernel call, release only in finally; shared-acquire probe exists in generated API but host source contains no call to it)
- build/lendbuf.ll + build/lendbuf-capability.json (sharedCaller @lend(shared)->sharedRead, mutableCaller @lend(mutable)->mutableAdd, deny codes -11/-12/-21, guard sites unchanged from Step 46, exactly one lend_trace_kernel_shared call at sharedRead entry before read-check and one lend_trace_kernel_mutable at mutableAdd entry); guard/lendguard.c byte-identical to Step 46, guard/kernel_trace.c adds only KERNEL_ENTER sinks
- logs/inspector-generated.log (5 Native_* PInvokeImpl rva=0, UnmanagedCallConv+DllImport, suppress-typeref-count=0) + logs/inspector-host.log (host Main, suppress=0, no own Native_*) + logs/il-inspect-host.log; logs/nm-kernel-undefined.log (5 guard + 2 traces only)
- logs/probe-u-*.log + runs/run-usage.log (4 compiler probes exit 1 no outputs, usage exit 2); logs/generated-source.log
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step51.log (95/95 PASS); logs/compat-step51.log + logs/task-start-compat-step51.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- REVERSE-DENIED-1: sample lendbuf.kolt (byte-identical Step 46) compiles (exit 0, opt verify 0); host holds mutable token 1 on the same buffer address and invokes the ordinary generated sharedCaller (not the shared-acquire probe — host source has no such call; the only deny in each run comes from inside sharedCaller: LINK_ENTER same addr/len=8 -> guard LEND_DENY_ACQUIRE mode=shared mutable-active -> LINK_ACQUIRE token=0 -> LINK_REFUSAL executed -> RESULT -21). Buffer identity (single addr across host snapshots and guard/kernel buf fields), live mutable scope (token1 open, no close before the attempt), caller entry and refusal are linked in one trace per run (x2).
- REVERSE-DENIED-2: refusal branch returns -21 in generated source/IL before any kernel-enter trace (IL_00db -21 vs IL_00f0 kernel-enter in try); in execution there is no LINK_KERNEL_ENTER caller=sharedCaller and no KERNEL_ENTER sharedRead while mutable is held, exactly one of each in the whole run after mutable close; snapshot unchanged after the denied attempt. The guard acquire call through the ABI (LEND_DENY_ACQUIRE) is distinguished from kernel entry (KERNEL_ENTER at sharedRead entry in IR and execution) — proving -21 alone is not relied on.
- REVERSE-DENIED-3: after denial, same-token zero-delta probeWrite returns 8 with the sole KERNEL_ENTER mutableAdd token=1 delta=0 (mutable borrow not closed/released by the failed attempt and still mutable-mode; no LEND_CLOSE token1 before its normal probeRelease; snapshot unchanged), then the identical ordinary sharedCaller acquires token2, launches sharedRead once, reads 360 from the same address, and releases token2 exactly once in finally; token0 is never released (no LINK_RELEASE token=0, no LEND_DENY_RELEASE, LINK_REFUSAL tokenReleased=false executed). Mutable-scope close is lawful (probeRelease==1) and precedes the successful call in trace order.
- Compatibility: verify51.py + collect_compat51.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step51 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
