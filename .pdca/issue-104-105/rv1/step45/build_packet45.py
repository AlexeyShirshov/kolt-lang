#!/usr/bin/env python3
"""Assemble Step 45 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S45 = WT + "/.pdca/issue-104-105/rv1/step45"
OUT = S45 + "/check-packet-step45-pending-attestation.md"
DO = S45 + "/do-report-step45.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step45-boundary.md"
assert sha(PLAN) == "236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2"
SES = "ses_d460e5d8cffelGdlR1wV4Tp6fq"

do_report = f"""# DO report — Step 45 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=45/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step45-boundary.md` sha256 `236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2`.
Boundary pair opened against: `e4acb13e3fc56f011b1ced8b08dd7795055e7367b33b033e0c5d39fa68558bd2` (primary-attested, cmp exit 0, 2135462/2135462).
Accepted basis: Step 44 closed N=44/r=1/n=1/3 @ `b0e56ada0a60f536feee31d1c1eaeedc534a9bf2`; Steps 26–44 artifacts preserved (verify45 pins step41/step42 kernel bodies + scout originals; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step45.md` sha256 `{sha(S45+'/observation-step45.md')}` — primary-bound crossover NOT established in either mode (batch0 resolved + only; all non-zero sizes inconclusive); forced large-size negative paired/bootstrap sensitivity recorded, not claimed.
- `src/kernel.ll` sha256 `{sha(S45+'/src/kernel.ll')}` (non-comment body == accepted step41); `src/kernel-stamped.ll` sha256 `{sha(S45+'/src/kernel-stamped.ll')}` (body == accepted step42); `src/stamp.c` sha256 `{sha(S45+'/src/stamp.c')}`.
- `timing/Program.cs` sha256 `{sha(S45+'/timing/Program.cs')}`; `timing/timing.csproj` sha256 `{sha(S45+'/timing/timing.csproj')}`.
- `classify/Program.cs` sha256 `{sha(S45+'/classify/Program.cs')}`; `classify/classify.csproj` sha256 `{sha(S45+'/classify/classify.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S45+'/inspector/Program.cs')}`; `calibrator/Program.cs` sha256 `{sha(S45+'/calibrator/Program.cs')}`.
- Drivers/verifier: `run_timing45.py` sha256 `{sha(S45+'/run_timing45.py')}`; `run_classify45.py` sha256 `{sha(S45+'/run_classify45.py')}`; `analyze45_timing.py` sha256 `{sha(S45+'/analyze45_timing.py')}`; `analyze45_classify.py` sha256 `{sha(S45+'/analyze45_classify.py')}`; `bootstrap45.py` sha256 `{sha(S45+'/bootstrap45.py')}`; `verify45.py` sha256 `{sha(S45+'/verify45.py')}`; `collect_compat45.py` sha256 `{sha(S45+'/collect_compat45.py')}`; `diag_classify45.py` sha256 `{sha(S45+'/diag_classify45.py')}`; `open_status45.py` sha256 `{sha(S45+'/open_status45.py')}`; `freeze_status45.py` sha256 `{sha(S45+'/freeze_status45.py')}`; `copy_checkpoint_freeze45.py` sha256 `{sha(S45+'/copy_checkpoint_freeze45.py')}`; `build_packet45.py` (this script, self-hash in packet list below may differ by one run — identity is the frozen file at attestation).
- Build artifacts: `build/kernel.o` sha256 `{sha(S45+'/build/kernel.o')}`; `build/libsyncbase45.so` sha256 `{sha(S45+'/build/libsyncbase45.so')}`; `build/kernel_classify.o` sha256 `{sha(S45+'/build/kernel_classify.o')}`; `build/libgcprog45.so` sha256 `{sha(S45+'/build/libgcprog45.so')}`; host binaries under `build/` (reproducible sources above).

## Result in numbers (from `logs/analysis45-timing.json` sha256 `{sha(S45+'/logs/analysis45-timing.json')}`, `logs/analysis45-classify.json` sha256 `{sha(S45+'/logs/analysis45-classify.json')}`; summaries alongside)

- Series A primary Delta (quartile-difference bound): control b0 **+6.197 [+6.053,+6.300] resolved**, b16 +0.163 [−0.268,+0.615], b256 +1.168 [−6.605,+9.740], b4096 +6.962 [−218.425,+207.932], b16384 +29.451 [−375.072,+385.787], b65536 +128.544 [−1245.898,+1281.760] — all non-zero inconclusive. Forced b0 **+8.010 [+7.698,+8.339] resolved**, b16 −0.343, b256 +0.757, b4096 −132.707, b16384 −513.258, b65536 −4680.120 [−10809.590,+455.412] — all non-zero inconclusive under primary bound. Completed batches/path (both modes): 122000000/30500000/4880000/244000/61000/15250; reps pool 122 (2×61).
- Secondary sensitivity (not claimed): paired intervals resolve + at b0 both modes, + control b16/b256, − forced b65536 [−7875.372,−2437.036]; seeded bootstrap 95% resolves + control b0/b16 and − forced b4096/b16384/b65536 (`logs/bootstrap45.log` sha256 `{sha(S45+'/logs/bootstrap45.log')}`).
- Series B classification: forced confirmed windows/cell 124..520; uncertain=0 in all 60 runs (direct scan `logs/diag-classify45.log`); native stamps strictly inside windows by size 0/0/2/708/11346/60783 (managed 0); overlap durations p50 0.52–0.60 ms; descriptive class Deltas all inconclusive. Stampcost stamped/unstamped ×1.85 (b16) to ×1.05 (≥4096).
- Glue: calibration pair median 21 ns (n=200000), ≤0.168 ns/batch. GC observed: A control gen deltas 0/1464 rows, forced pairs 3298/3306 == forcedCalls; B control confirmed windows in measured spans 0 (2 pairs outside spans on small sizes).
- Verification: `verify45.py` **35/35 PASS exit 0** (`logs/verify-step45.log` sha256 `{sha(S45+'/logs/verify-step45.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`). First-failed: timing build v1 (Clock base), dll naming v2, classify analyzer footer assert — `logs/first-failed/`, measurement data untouched.

## Non-claims

No established crossover or exact crossover point, no winning threshold, no redefinition of transition overhead/native progress/callback delay, no general causal GC effect, no full 105-S2, no lend/lend mutable, no eligibility, no failure-path exception containment, no concurrent ABA, no cleanup safety under GC. No-forced-GC not presented as no-GC. 105-S2 beyond this slice and #105 whole remain open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

header = f"""# CHECK packet — Step 45 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 45: {SES},
N=45/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step45-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: e4acb13e3fc56f011b1ced8b08dd7795055e7367b33b033e0c5d39fa68558bd2.

## Candidate identity (exact files CHECK must judge)

- observation-step45.md {sha(S45+'/observation-step45.md')}
- do-report-step45.md {sha(DO)}
- src/kernel.ll {sha(S45+'/src/kernel.ll')}
- src/kernel-stamped.ll {sha(S45+'/src/kernel-stamped.ll')}
- src/stamp.c {sha(S45+'/src/stamp.c')}
- timing/Program.cs {sha(S45+'/timing/Program.cs')}
- timing/timing.csproj {sha(S45+'/timing/timing.csproj')}
- classify/Program.cs {sha(S45+'/classify/Program.cs')}
- classify/classify.csproj {sha(S45+'/classify/classify.csproj')}
- inspector/Program.cs {sha(S45+'/inspector/Program.cs')}
- calibrator/Program.cs {sha(S45+'/calibrator/Program.cs')}
- run_timing45.py {sha(S45+'/run_timing45.py')}
- run_classify45.py {sha(S45+'/run_classify45.py')}
- analyze45_timing.py {sha(S45+'/analyze45_timing.py')}
- analyze45_classify.py {sha(S45+'/analyze45_classify.py')}
- bootstrap45.py {sha(S45+'/bootstrap45.py')}
- verify45.py {sha(S45+'/verify45.py')}
- collect_compat45.py {sha(S45+'/collect_compat45.py')}
- diag_classify45.py {sha(S45+'/diag_classify45.py')}
- open_status45.py {sha(S45+'/open_status45.py')}
- freeze_status45.py {sha(S45+'/freeze_status45.py')}
- copy_checkpoint_freeze45.py {sha(S45+'/copy_checkpoint_freeze45.py')}
- build/kernel.o {sha(S45+'/build/kernel.o')}
- build/libsyncbase45.so {sha(S45+'/build/libsyncbase45.so')}
- build/kernel_classify.o {sha(S45+'/build/kernel_classify.o')}
- build/libgcprog45.so {sha(S45+'/build/libgcprog45.so')}
- logs/analysis45-timing.json {sha(S45+'/logs/analysis45-timing.json')}
- logs/analysis45-timing-summary.log {sha(S45+'/logs/analysis45-timing-summary.log')}
- logs/analysis45-classify.json {sha(S45+'/logs/analysis45-classify.json')}
- logs/analysis45-classify-summary.log {sha(S45+'/logs/analysis45-classify-summary.log')}
- logs/bootstrap45.json {sha(S45+'/logs/bootstrap45.json')}
- logs/bootstrap45.log {sha(S45+'/logs/bootstrap45.log')}
- logs/verify-step45.log {sha(S45+'/logs/verify-step45.log')}
- logs/compat-step45.log {sha(S45+'/logs/compat-step45.log')}
- logs/task-start-compat-step45.log {sha(S45+'/logs/task-start-compat-step45.log')}
- logs/diag-classify45.log {sha(S45+'/logs/diag-classify45.log')}

## Evidence index

- runsA/{{control,forced}}-run{{1,2}}/run.log (raw rep t0/t1 rows for both paths, alloc/gen/forced deltas, checkpoints; argv/env/UTC headers) + events.csv/anchors.csv/decode.log/raw.nettrace per run (3298/3306 forced suspend pairs == forcedCalls; control 0)
- runsB/r{{1..3}}-{{size}}-{{forced,control}}-{{managed,native}}/ (points.bin per-batch start/end + progress stamps, anchors/clocks/events, run.log gen/forced counters; 60 runs)
- logs/timing-verify-{{1,2}}.log (il == pinvoke == python model, all sizes), logs/classify-verify-{{1,2}}.log (managed == native == native-unstamped == model, marks=stride)
- logs/inspector-timing-host.log + logs/inspector-classify-host.log (executed metadata: NativeBatch ordinary PInvokeImpl rva=0, DllImport only, suppress-typeref-count=0 both; IlKernel NoInlining 0x8)
- logs/il-inspect-timing.log (one IlKernel + one NativeBatch call per loop; selection before loops), logs/il-inspect-classify.log
- logs/calibration45.log (pair median 21ns n=200000); logs/stampcost-{{size}}-{{1,2,3}}.log (stamped vs unstamped per size/impl)
- logs/nm-kernel-undefined.log (empty), logs/nm-kernel-classify-undefined.log (only stamp), logs/nm-kernel-symbols.log, logs/nm-kernel-classify-symbols.log
- logs/env-*.log, logs/build-*.log (argv/env/exit identities, pinned LLVM14 absolute paths + LD_LIBRARY_PATH); logs/first-failed/ (build v1, dll naming v2, analyzer assert note)
- logs/diag-classify45.log (direct scan: 0 band-only batches on checked windows)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- CROSSOVER-1: inspector logs (suppression absent everywhere), IL dump (single call per loop per path, IlKernel NoInlining not inlined), kernel bodies == accepted step41/step42 (verify45), verify equality vs python models in both subseries, checkpoint trajectories identical (timing mismatches 0), storage/setup/warmup outside measured intervals by construction. Recompute model values from verify logs.
- CROSSOVER-2: series A forced traces (pairs==forcedCalls, gen2 per-rep deltas, rep windows classification) + series B per-batch classification (inner/outer windows, batch interval classes, progress stamps strictly inside: native 60783 probes on b65536 vs managed 0; uncertain=0 observed with widths ≤1752ns event / ≤41ns clock; direct-scan diag). Control: A pairs 0, B confirmed-in-span windows 0 (2 pairs outside spans on small sizes recorded, not counted). GC outside a batch never counted for that batch (classification is per batch interval).
- CROSSOVER-3: recompute Delta table from runsA raw rows (verify45 35/35): primary quartile bounds resolve only b0 (+ both modes); all non-zero inconclusive; paired/bootstrap sensitivity (forced ≥4096 negative) is reported in observation/logs as secondary only — DO claims no crossover, no interpolation, no monotonicity. Denominators: 122 reps/path/size/mode and completed batches 122000000/30500000/4880000/244000/61000/15250.
- Compatibility: verify45.py + collect_compat45.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step45 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
