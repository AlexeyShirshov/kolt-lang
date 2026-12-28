# DO report — Step 44 (candidate FROZEN pending primary attestation)

Sole writer: ses_d461e7536ffeOKdhfr61lILsX2, N=44/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step44-boundary.md` sha256 `05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839`.
Boundary pair opened against: `d0a79c604048eaf90b7ca502313ccc121d9b56b0ac7fe2abeac51d69bc35619e` (primary-attested, cmp exit 0, 2086812/2086812).
Accepted basis: Step 43 closed N=43/r=1/n=1/3 @ `2977177ad358008b5e2314969513d8b53ce834cb`; Steps 26–43 artifacts preserved (verify44 pins step41 kernel body + scout originals; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step44.md` sha256 `7055b7a943ff743a5087fbdcdf00ef23a56868b17d150c8cbf9ea71308771d2d` — headline batch0 +8.181 нс/вызов [6.250, 10.938] resolved; batch16 +0.733 [0.067, 1.824]; batch256 INCONCLUSIVE [−6.526, +9.094].
- `src/kernel.ll` sha256 `37cf1aa15ec6243f66b0a46eb7733d5bdd009f094f01ffff7991ba1c9af037b9` (не-комментарное тело байт-в-байт step41); `src/empty.c` sha256 `58f2d2977abb226fb61611afda513b13285c1b54a6e1459a05b0183341690d8d`; `src/control.c` sha256 `7117eddb062a1af819dae8956d9208f541de6ceb1c4bbf933e1d2b445210932d`; `src/calibrate.c` sha256 `256e1743cac20680c68ab7846867ef37565d82e1e968ad0156a0e0e78e6885e5`.
- `host/Program.cs` sha256 `028c234b4626610a3409bad45ed52ed480d3a71534c9e08569ad7b555bece735`; `host/host.csproj` sha256 `5b9cda797c553088e12d6174cee1bc2a61785956677ec4f74320b7287a5daac9`.
- `inspector/Program.cs` sha256 `843bbca24ad7b8f621b311e8505fe8aa8d0d997a027a77afc5389b0d656f8e62` (step41 inspector + печать MethodImplementationFlags); `calibrator/Program.cs` sha256 `5f9d5d46681c6d10b57483216194ef69db89d1254007e1103ba51a440be4c8df`.
- Drivers/verifier: `run_step44.py` sha256 `6ce05cdd41067548caad3eb65985822580c32ae088f0c7ff8db9aed0f358b407`; `run_calibration44.py` sha256 `fc9b166ba37e6329427b644f21a1496a6f6b48ef1e4c19a667f1f56379a2c4fd`; `run_inspector44_v2.py` sha256 `fe40fbaa6aab55baca6ebb79344ea430e9dfb36b455c51f3c12ad4fb53ac2dde`; `analyze44.py` sha256 `f34c550ca1a87c1809aa28f7d2b68234782f3b74df94385db397d2180038b518`; `verify44.py` sha256 `72c81d2478e58a85447819c0cf7b2c0fd35a9cc77779e701269ed03b5932b329`; `collect_compat44.py` sha256 `ebe11354e7c42ca41eec44229bdcc1709d580d8c3562a4f670e37ef6a675949b`; `diag44.py` sha256 `ed69d4c5d1fbce4c366a89d49c565492bcd783c370266b22620fa720da5b33a1`.
- Build artifacts: `build/kernel.o` sha256 `fe02a819b9399fd50be497c885da5afaf7676bc45f5e46ce6dfc3a343533ca92`; `build/libsyncbase44.so` sha256 `d649a1a2a0ea6e2f14cfc50a77d0631d2f2f676ad47a1ff3eecd0aa085e26e3d`; timing host/control binaries in `build/` (reproducible sources above).

## Result in numbers (from `logs/analysis44.json` sha256 `f516de2d3025c094899c1fa324077fdf496c6e64cc42efbfc8ec64219eefcf09`; summary `logs/analysis44-summary.log` sha256 `db4dc832e208bc6d33358bcb5604be40ea7289522a3133ec11c0dabc663ac345`)

- HEADLINE batch0: **+8.181 нс/вызов, квартильный интервал [+6.250, +10.938], предел различимости 2.344 нс**; kernel_term −0.005 [−0.422, +0.293]; gc_component_diag 5.645 [3.347, 8.301]; stub_component 2.536 [1.436, 4.104]; per-run headline [7.067, 8.730]; crossings 24 400 000.
- Batch16: headline +0.733 [+0.067, +1.824] resolved (граница близка к нулю), kernel_term 18.876; batch256: headline +1.664 [−6.526, +9.094] INCONCLUSIVE — границы, не ноль.
- Caller loops: mempty 1.533/1.278/1.269 нс/вызов (batch0/16/256), natempty 1.551/1.513/1.504 — вычитаются в своих окружениях.
- Glue: v2 пары таймеров managed 20 нс / native 29 нс (n=200000 каждая); ≤0.0025 нс на вызов (batch256 managed) — сокращается внутри часового окружения и ограничен явно. Flawed v1 (4655 нс, печать в цикле) сохранена в `logs/first-failed/`, исключена.
- GC/alloc наблюдено: 1098 managed-интервалов, alloc delta 0 и gen0/1/2 delta 0 во всех (только наблюдаемое; native-сторона — IR без call + `nm -u kernel.o` пуст).
- Verification: `verify44.py` **34/34 PASS exit 0** (`logs/verify-step44.log` sha256 `d7857cb6e21fff4538c558256eefd78a4261978245a2670569085780d01fd037`); compat per-step + cumulative vs `a35bd10c…` PASS (только `.pdca/`). First-failed: analyze44/diag44 exit 1 на заголовке CSV (данные не тронуты), калибровка v1 — сохранены/описаны в observation.

## Non-claims

No batch crossover, no full 105-S2 incl. forced-GC conditions, no lend/lend mutable, no eligibility, no failure-path exception containment, no concurrent ABA, no cleanup under forced GC. No-forced-GC not presented as no-GC. No universal additive transition constant for kernels with work (dense-loop batch16/256 bounds). 105-S2 beyond this slice and #105 whole remain open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
