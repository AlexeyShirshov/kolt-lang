#!/usr/bin/env python3
"""Assemble Step 46 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S46 = WT + "/.pdca/issue-104-105/rv1/step46"
OUT = S46 + "/check-packet-step46-pending-attestation.md"
DO = S46 + "/do-report-step46.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step46-boundary.md"
assert sha(PLAN) == "a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf"
SES = "ses_d45fb3529ffeSalawUMRsYliVU"

do_report = f"""# DO report — Step 46 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=46/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step46-boundary.md` sha256 `a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf`.
Boundary pair opened against: `dcba639545a59e74708a07012ecc59479b12055de88b441afaacc1728d746882` (primary-attested, cmp exit 0, 2181002/2181002).
Accepted basis: Step 45 closed N=45/r=1/n=1/3 @ `3d3bd3a5c9374cef69a9064e598bd59b0e039f22`; Steps 26–45 artifacts preserved (verify46 pins PLAN/scout originals; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step46.md` sha256 `{sha(S46+'/observation-step46.md')}` — scoped shared/exclusive lend over a stable unmanaged buffer; runtime restrictions proven vs static guarantees explicitly unproven (see §5 of observation).
- `samples/lendbuf.kolt` sha256 `{sha(S46+'/samples/lendbuf.kolt')}`; probes `samples/u-await.kolt`, `u-unannotated.kolt`, `u-managed-local.kolt`, `u-arg-mismatch.kolt`.
- `compiler/kolt_lend.py` sha256 `{sha(S46+'/compiler/kolt_lend.py')}`; `guard/lendguard.c` sha256 `{sha(S46+'/guard/lendguard.c')}`.
- `host/Program.cs` sha256 `{sha(S46+'/host/Program.cs')}`; `host/LendHost.csproj` sha256 `{sha(S46+'/host/LendHost.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S46+'/inspector/Program.cs')}`; `inspector/inspector.csproj` sha256 `{sha(S46+'/inspector/inspector.csproj')}`.
- Generated (by compiler from sample): `build/generated/LendGenerated.cs` sha256 `{sha(S46+'/build/generated/LendGenerated.cs')}`; `build/generated/LendGenerated.csproj`; `build/lendbuf.ll` sha256 `{sha(S46+'/build/lendbuf.ll')}`; `build/lendbuf-capability.json`.
- Drivers/verifier: `run_step46.py` sha256 `{sha(S46+'/run_step46.py')}`; `verify46.py` sha256 `{sha(S46+'/verify46.py')}`; `collect_compat46.py` sha256 `{sha(S46+'/collect_compat46.py')}`; `diag_verify46.py` sha256 `{sha(S46+'/diag_verify46.py')}`; `open_status46.py` sha256 `{sha(S46+'/open_status46.py')}`; `freeze_status46.py` sha256 `{sha(S46+'/freeze_status46.py')}`; `copy_checkpoint_freeze46.py` sha256 `{sha(S46+'/copy_checkpoint_freeze46.py')}`; `build_packet46.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/kernel.o` sha256 `{sha(S46+'/build/kernel.o')}`; `build/liblendbuf.so` sha256 `{sha(S46+'/build/liblendbuf.so')}`; host/generated binaries under `build/*-out` (reproducible sources above).

## Result in numbers (from `runs/run1.log` sha256 `{sha(S46+'/runs/run1.log')}`, `runs/run2.log` sha256 `{sha(S46+'/runs/run2.log')}`)

- Tokens per run: 1=shared (sharedCaller), 2=shared (probe-held), 3=mutable (probe-held), 4=mutable (mutableCaller), 5=shared (sharedCaller again); every OPEN has its CLOSE at the same buffer address.
- Snapshots per run: init `[10,20,30,40,50,60,70,80]` sum 360 → shared_after identical → write_deny_shared identical → stale_shared_after identical → mutable_held_after `[17,27,37,47,57,67,77,87]` sum 416 (in-place +7 at same address) → stale_mutable_after identical → mutable_caller_after `[117,…,187]` sum 1216 (= init+107) → owner_final_before_free elem0=`0xDEADBEEF` (owner reuse) then freed.
- Denials per run: DENY_WRITE shared-token(2)→−12 with buffer unchanged; DENY_WRITE stale(2)→−12; DENY_READ stale(2)→−11; DENY_ACQUIRE mutable during shared→0; DENY_ACQUIRE shared during mutable→0; DENY_ACQUIRE mutable during mutable→0; DENY_WRITE stale(3)→−12. Host CHECK 24/24 PASS, exit 0 both runs. Usage exit 2. Compiler probes 4/4 exit 1 no outputs.
- Verification: `verify46.py` **59/59 PASS exit 0** (`logs/verify-step46.log` sha256 `{sha(S46+'/logs/verify-step46.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`). First-failed preserved: runner1 (missing using), runner2 (write-check order −11 vs −12), verify1 (verifier accounting), runner3-pre-symmetric-probe (superseded successful run) — `logs/first-failed/`, `logs/diag-verify46.log`.

## Non-claims

No static ownership, no full eligibility acceptance, no failure-path exception containment, no concurrent ABA, no cleanup under forced GC, no production ownership syntax, no movable-CLR-storage behavior, no #34 GC-safety/necessity claim, no crossover/full 105-S2. Managed caller acquire-denied return −21 path not exercised by normal callers; second concurrent shared acquire allowed by guard code but not exercised/claimed. 105-S3 beyond this slice and #105 whole remain open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

header = f"""# CHECK packet — Step 46 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 46: {SES},
N=46/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step46-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: dcba639545a59e74708a07012ecc59479b12055de88b441afaacc1728d746882.

## Candidate identity (exact files CHECK must judge)

- observation-step46.md {sha(S46+'/observation-step46.md')}
- do-report-step46.md {sha(DO)}
- samples/lendbuf.kolt {sha(S46+'/samples/lendbuf.kolt')}
- samples/u-await.kolt {sha(S46+'/samples/u-await.kolt')}
- samples/u-unannotated.kolt {sha(S46+'/samples/u-unannotated.kolt')}
- samples/u-managed-local.kolt {sha(S46+'/samples/u-managed-local.kolt')}
- samples/u-arg-mismatch.kolt {sha(S46+'/samples/u-arg-mismatch.kolt')}
- compiler/kolt_lend.py {sha(S46+'/compiler/kolt_lend.py')}
- guard/lendguard.c {sha(S46+'/guard/lendguard.c')}
- host/Program.cs {sha(S46+'/host/Program.cs')}
- host/LendHost.csproj {sha(S46+'/host/LendHost.csproj')}
- inspector/Program.cs {sha(S46+'/inspector/Program.cs')}
- inspector/inspector.csproj {sha(S46+'/inspector/inspector.csproj')}
- build/generated/LendGenerated.cs {sha(S46+'/build/generated/LendGenerated.cs')}
- build/generated/LendGenerated.csproj {sha(S46+'/build/generated/LendGenerated.csproj')}
- build/lendbuf.ll {sha(S46+'/build/lendbuf.ll')}
- build/lendbuf-capability.json {sha(S46+'/build/lendbuf-capability.json')}
- run_step46.py {sha(S46+'/run_step46.py')}
- verify46.py {sha(S46+'/verify46.py')}
- collect_compat46.py {sha(S46+'/collect_compat46.py')}
- diag_verify46.py {sha(S46+'/diag_verify46.py')}
- open_status46.py {sha(S46+'/open_status46.py')}
- freeze_status46.py {sha(S46+'/freeze_status46.py')}
- copy_checkpoint_freeze46.py {sha(S46+'/copy_checkpoint_freeze46.py')}
- build/kernel.o {sha(S46+'/build/kernel.o')}
- build/liblendbuf.so {sha(S46+'/build/liblendbuf.so')}
- runs/run1.log {sha(S46+'/runs/run1.log')}
- runs/run2.log {sha(S46+'/runs/run2.log')}
- runs/run-usage.log {sha(S46+'/runs/run-usage.log')}
- logs/verify-step46.log {sha(S46+'/logs/verify-step46.log')}
- logs/compat-step46.log {sha(S46+'/logs/compat-step46.log')}
- logs/task-start-compat-step46.log {sha(S46+'/logs/task-start-compat-step46.log')}
- logs/inspector-generated.log {sha(S46+'/logs/inspector-generated.log')}
- logs/inspector-host.log {sha(S46+'/logs/inspector-host.log')}
- logs/nm-kernel-undefined.log {sha(S46+'/logs/nm-kernel-undefined.log')}
- logs/diag-verify46.log {sha(S46+'/logs/diag-verify46.log')}

## Evidence index

- runs/run{{1,2}}.log (argv/env/UTC headers; OWNER_ALLOC/SNAPSHOT addr+values, LEND_OPEN/CLOSE/DENY_* guard events with buf/token, RESULT codes, 24 host CHECK PASS each, OWNER_REUSE before OWNER_FREED, RUN_OK exit 0); runs/run-usage.log (exit 2)
- logs/probe-u-{{await,unannotated,managed-local,arg-mismatch}}.log (exit 1 unsupported, probe out dirs empty)
- logs/inspector-generated.log + logs/inspector-host.log (executed metadata: Native_* PInvokeImpl rva=0 ordinary DllImport/Cdecl, suppress-typeref-count=0; wrappers managed)
- logs/il-inspect-generated.log + logs/il-inspect-host.log (acquire/call/release in generated lend scopes)
- logs/generated-source.log (generated C# + capability verbatim); logs/nm-kernel-undefined.log (guard symbols only), logs/nm-liblendbuf-symbols.log, logs/ldd-liblendbuf.log
- logs/env-*.log, logs/build-*.log (argv/env/exit identities, pinned LLVM14 absolute paths + LD_LIBRARY_PATH); logs/first-failed/ (runner1 missing-using build, runner2 write-check-order runs, verify1 accounting, runner3 pre-symmetric-probe run+verify); logs/diag-verify46.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- LEND-1: run logs (sharedCaller token1 open/close, sum 360 from original pattern, snapshot after == init at same addr) + shared-token write probe DENY_WRITE reason=shared-token code −12 with snapshot unchanged (boundary evidence, not mere absence) + mutable acquire during shared denied 0. IR: sharedRead check_read before load, deny −11 block; generated C# scope; inspector ordinary PInvoke.
- LEND-2: mutable-held exclusivity denies (shared-acquire 0 mutable-active, second mutable-acquire 0 borrow-active) + probeWrite(+7) under held mutable token 3 changes owner snapshot at same address to init+7 (kernel returns only count 8, no buffer — distinguishes in-place write from copy/return) + mutableCaller(+100) path to init+107 + sharedCaller re-reads 1216. IR: mutableAdd check_read+check_write before load/store, deny −12.
- LEND-3: stale-token write/read probes after CLOSE (codes −12/−11, reason=not-active-token, snapshots unchanged) executed while buffer still allocated (no freed-memory access needed); then OWNER_REUSE sentinel at same addr, OWNER_FREED last, RUN_OK. Observation §5 separates proven runtime restrictions from unproven static guarantees (no borrow checker, integer token, single-threaded, no ABA claim); ABI carries no managed refs (i64 addr + i32 token), stable unmanaged memory, no pinning/#34 claim.
- Compatibility: verify46.py + collect_compat46.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step46 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
