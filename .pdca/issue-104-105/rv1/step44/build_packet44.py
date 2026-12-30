#!/usr/bin/env python3
"""Assemble Step 44 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S44=WT+"/.pdca/issue-104-105/rv1/step44"
OUT=S44+"/check-packet-step44-pending-attestation.md"
DO=S44+"/do-report-step44.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def rd(p): return open(p,encoding="utf-8").read()
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step44-boundary.md"
assert sha(PLAN)=="05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839"
SES="ses_d461e7536ffeOKdhfr61lILsX2"

do_report=f"""# DO report — Step 44 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=44/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step44-boundary.md` sha256 `05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839`.
Boundary pair opened against: `d0a79c604048eaf90b7ca502313ccc121d9b56b0ac7fe2abeac51d69bc35619e` (primary-attested, cmp exit 0, 2086812/2086812).
Accepted basis: Step 43 closed N=43/r=1/n=1/3 @ `2977177ad358008b5e2314969513d8b53ce834cb`; Steps 26–43 artifacts preserved (verify44 pins step41 kernel body + scout originals; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step44.md` sha256 `{sha(S44+'/observation-step44.md')}` — headline batch0 +8.181 нс/вызов [6.250, 10.938] resolved; batch16 +0.733 [0.067, 1.824]; batch256 INCONCLUSIVE [−6.526, +9.094].
- `src/kernel.ll` sha256 `{sha(S44+'/src/kernel.ll')}` (не-комментарное тело байт-в-байт step41); `src/empty.c` sha256 `{sha(S44+'/src/empty.c')}`; `src/control.c` sha256 `{sha(S44+'/src/control.c')}`; `src/calibrate.c` sha256 `{sha(S44+'/src/calibrate.c')}`.
- `host/Program.cs` sha256 `{sha(S44+'/host/Program.cs')}`; `host/host.csproj` sha256 `{sha(S44+'/host/host.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S44+'/inspector/Program.cs')}` (step41 inspector + печать MethodImplementationFlags); `calibrator/Program.cs` sha256 `{sha(S44+'/calibrator/Program.cs')}`.
- Drivers/verifier: `run_step44.py` sha256 `{sha(S44+'/run_step44.py')}`; `run_calibration44.py` sha256 `{sha(S44+'/run_calibration44.py')}`; `run_inspector44_v2.py` sha256 `{sha(S44+'/run_inspector44_v2.py')}`; `analyze44.py` sha256 `{sha(S44+'/analyze44.py')}`; `verify44.py` sha256 `{sha(S44+'/verify44.py')}`; `collect_compat44.py` sha256 `{sha(S44+'/collect_compat44.py')}`; `diag44.py` sha256 `{sha(S44+'/diag44.py')}`.
- Build artifacts: `build/kernel.o` sha256 `{sha(S44+'/build/kernel.o')}`; `build/libsyncbase44.so` sha256 `{sha(S44+'/build/libsyncbase44.so')}`; timing host/control binaries in `build/` (reproducible sources above).

## Result in numbers (from `logs/analysis44.json` sha256 `{sha(S44+'/logs/analysis44.json')}`; summary `logs/analysis44-summary.log` sha256 `{sha(S44+'/logs/analysis44-summary.log')}`)

- HEADLINE batch0: **+8.181 нс/вызов, квартильный интервал [+6.250, +10.938], предел различимости 2.344 нс**; kernel_term −0.005 [−0.422, +0.293]; gc_component_diag 5.645 [3.347, 8.301]; stub_component 2.536 [1.436, 4.104]; per-run headline [7.067, 8.730]; crossings 24 400 000.
- Batch16: headline +0.733 [+0.067, +1.824] resolved (граница близка к нулю), kernel_term 18.876; batch256: headline +1.664 [−6.526, +9.094] INCONCLUSIVE — границы, не ноль.
- Caller loops: mempty 1.533/1.278/1.269 нс/вызов (batch0/16/256), natempty 1.551/1.513/1.504 — вычитаются в своих окружениях.
- Glue: v2 пары таймеров managed 20 нс / native 29 нс (n=200000 каждая); ≤0.0025 нс на вызов (batch256 managed) — сокращается внутри часового окружения и ограничен явно. Flawed v1 (4655 нс, печать в цикле) сохранена в `logs/first-failed/`, исключена.
- GC/alloc наблюдено: 1098 managed-интервалов, alloc delta 0 и gen0/1/2 delta 0 во всех (только наблюдаемое; native-сторона — IR без call + `nm -u kernel.o` пуст).
- Verification: `verify44.py` **34/34 PASS exit 0** (`logs/verify-step44.log` sha256 `{sha(S44+'/logs/verify-step44.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (только `.pdca/`). First-failed: analyze44/diag44 exit 1 на заголовке CSV (данные не тронуты), калибровка v1 — сохранены/описаны в observation.

## Non-claims

No batch crossover, no full 105-S2 incl. forced-GC conditions, no lend/lend mutable, no eligibility, no failure-path exception containment, no concurrent ABA, no cleanup under forced GC. No-forced-GC not presented as no-GC. No universal additive transition constant for kernels with work (dense-loop batch16/256 bounds). 105-S2 beyond this slice and #105 whole remain open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO,"w",encoding="utf-8").write(do_report)
assert open(DO,encoding="utf-8").read()==do_report

header=f"""# CHECK packet — Step 44 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 44: {SES},
N=44/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step44-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: d0a79c604048eaf90b7ca502313ccc121d9b56b0ac7fe2abeac51d69bc35619e.

## Candidate identity (exact files CHECK must judge)

- observation-step44.md {sha(S44+'/observation-step44.md')}
- do-report-step44.md {sha(DO)}
- src/kernel.ll {sha(S44+'/src/kernel.ll')}
- src/empty.c {sha(S44+'/src/empty.c')}
- src/control.c {sha(S44+'/src/control.c')}
- src/calibrate.c {sha(S44+'/src/calibrate.c')}
- host/Program.cs {sha(S44+'/host/Program.cs')}
- host/host.csproj {sha(S44+'/host/host.csproj')}
- inspector/Program.cs {sha(S44+'/inspector/Program.cs')}
- calibrator/Program.cs {sha(S44+'/calibrator/Program.cs')}
- run_step44.py {sha(S44+'/run_step44.py')}
- run_calibration44.py {sha(S44+'/run_calibration44.py')}
- run_inspector44_v2.py {sha(S44+'/run_inspector44_v2.py')}
- analyze44.py {sha(S44+'/analyze44.py')}
- verify44.py {sha(S44+'/verify44.py')}
- collect_compat44.py {sha(S44+'/collect_compat44.py')}
- diag44.py {sha(S44+'/diag44.py')}
- build/kernel.o {sha(S44+'/build/kernel.o')}
- build/libsyncbase44.so {sha(S44+'/build/libsyncbase44.so')}
- logs/analysis44.json {sha(S44+'/logs/analysis44.json')}
- logs/analysis44-summary.log {sha(S44+'/logs/analysis44-summary.log')}
- logs/verify-step44.log {sha(S44+'/logs/verify-step44.log')}
- logs/compat-step44.log {sha(S44+'/logs/compat-step44.log')}
- logs/task-start-compat-step44.log {sha(S44+'/logs/task-start-compat-step44.log')}

## Evidence index

- logs/host-timing-{{1,2}}.log + logs/control-timing-{{1,2}}.log (raw t0/t1 intervals, iters denominators, checkpoints, alloc/GC deltas; argv/env/UTC headers; 61 reps x 3 batches per run)
- logs/host-verify.log + logs/control-verify.log (pinvoke/pinvsupp/nativebatch == python model; empty x unchanged)
- logs/inspector-host.log + logs/inspector-host-v2.log (executed metadata: NativeBatch ordinary PInvokeImpl, no Suppress attr; diagnostic NativeBatchSuppress carries it; ManagedEmpty NoInlining 0x8)
- logs/host-calibration-v2.log + logs/control-calibration-v2.log (pair medians 20ns/29ns, n=200000); logs/first-failed/host-calibration-flawed-print-in-loop.log + control copy (excluded v1)
- logs/nm-kernel-undefined.log (empty: no allocator undefined symbols), logs/nm-kernel-symbols.log, logs/nm-empty-symbols.log; ldd-control.log
- logs/env-*.log, logs/build-*.log (argv/env/exit identities, pinned LLVM14 absolute paths + LD_LIBRARY_PATH)
- diag44.py output recorded in observation (per-run batch0 medians/drift)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- TRANSITION-1: inspector-host-v2 shows NativeBatch ordinary P/Invoke (PinvokeImpl, rva=0, DllImport, no SuppressGCTransition attr; the single Suppress typeref belongs only to diagnostic NativeBatchSuppress); same kernel.o feeds libsyncbase44.so and native control (kernel.ll non-comment body == accepted step41, verify44); storage/setup/callback outside measured sections by construction (no callback anywhere); kernel allocates nothing in-section (IR has no calls, nm -u empty). Recompute verify equality vs python model from host/control-verify logs.
- TRANSITION-2: algebra in observation §Paths: headline = pinvoke − mempty − (nativebatch − nativeempty) per batch with conservative quartile intervals; recompute medians/quartiles/components from raw timing logs (verify44 34/34); inseparable stub/pinning/GC-transition lump named explicitly, with diagnostic gc/stub split via pinvsupp; full-duration difference pinvoke−nativebatch is NOT presented as the estimate. Headline batch0 +8.181 [+6.250, +10.938] ns/completed round-trip call.
- TRANSITION-3: raw intervals, crossings (24.4M/6.1M/976k), denominators (122 reps/path/batch), spread (IQRs in analysis44.json), resolvability limits (2.344/0.879/7.810 ns) and per-run drift recorded; batch256 marked INCONCLUSIVE with bounds, never zero; GC observed deltas all zero over 1098 current-thread intervals, explicitly not a no-GC claim.
- Compatibility: verify44.py + collect_compat44.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts=[header,
"===== pdca references/check.md =====\n"+rd("/home/alex/.agents/skills/pdca/references/check.md"),
"===== pdca-coder SKILL.md =====\n"+rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
"===== pdca-dotnet SKILL.md =====\n"+rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
"===== frozen PLAN step44 boundary (verbatim) =====\n"+rd(PLAN),
"<!-- end CHECK handoff -->"]
text="".join(p if p.endswith("\n") else p+"\n" for p in parts)
open(OUT,"w",encoding="utf-8").write(text)
disk=open(OUT,encoding="utf-8").read()
assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
