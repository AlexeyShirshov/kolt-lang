# DO report — Step 43 (candidate FROZEN pending primary attestation)

Sole writer: ses_d462f9d77ffeoZ7pZMCW7OhLrW, N=43/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step43-boundary.md` sha256 `aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7`.
Boundary pair opened against: `ac952d08cd96c1a08131d425b37c953f54b37dad4f7d5172cb61f4714dd62aeb` (primary-attested, cmp exit 0).
Accepted basis: Step 42 closed N=42/r=1/n=2/3 @ `e1cf6e623dc50ece767aa1bbcdbf2d21eb3cf46a`; Steps 26–42 artifacts preserved (verify43 pins step40 observation + scout originals; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step43.md` — парная серия 105-S2 с классификацией, знаменателями и пределами (см. §5 observation).
- `samples/mixedsync.kolt` sha256 `cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb` (байт-в-байт образец шага 40).
- `compiler/kolt_callback_native.py` sha256 `e8e4bcaea129aa17fa8dc23ebcf9aede840c45ce0b485a70f69f83fc70e6fc20` (successor шага 40: штамп попытки в сгенерированном стабе, тихий generated caller).
- `bridge/bridge.c` sha256 `ff26cd143b6647f7f02d6d678d5ec2d3521d654c600c3470de249889529fe526`; `fixture/SyncProbe.cs` sha256 `afdbca875df0e1afd3b12cbf3c342cc14262efeba3b40262c6808a45ec817c13`.
- `host/Program.cs` sha256 `679631bb8f7dc8651cae1bf71bcd2de7f70ef38107bcc8b3c82f4317bec46d2c`; `host/CallbackHost.csproj` sha256 `18356ae5f910311b7d39cf3b98138f7fcd87f6b6d0639ca4687ea60f66a4d9ea`.
- `inspector/Program.cs` sha256 `269729fa8b59cf3e7cd946fba9b4d8b1ee5a5093eaff81bb9bb474d516adc7d9` (дословная копия inspector'а шага 40).
- `build/mixedsync.ll` sha256 `27383161967886ffe4d529793b93514ba58e542013354f7e08170eb41935abba`; `build/libcallbacksync.so` sha256 `ee3d4ebcf0180e9f034dec90fd837f506b149779619ae82fac7e51c735d57304`; `build/generated/ManagedCaller.cs` sha256 `41cc99cd264d47812246f7221e748723a05eebadb3601cd8505789257d13c8ca`.
- Drivers/verifier: `run_step43.py` sha256 `dcf4cea78f30d61fdad62c719f7cfc4ada752e679ddb3703835f449bd85a31d5`; `analyze43.py` sha256 `4fbb291d95d7ccc2f85ef882aa3426fe24b05ae1ed81acb43157f760ab95fc32` (+ extract/diag); `verify43.py` — независимый пересчёт по сохранённым трассам.

## Result in numbers (from regenerated `logs/analysis43.json` sha256 `10ee4682dcbc04cda4dd9c67855ec878eccd686c97283e876c31855d86695407`; summary `logs/analysis43-summary.log` sha256 `48b1d9edc80b8c92103fb023ec1cd1e64e02a1994bf156235627b8a27a5ad1ce`)

- Forced: totalCalls=47 204 592, stored=61 425; blocking confirmed (881 suspend pairs; gen deltas == forcedCalls [172,183,183,176,167] per run); **confirmed attempts strictly inside guaranteed inner windows: 229 in 153 windows**; edge-uncertain: 16 (counted separately, never as overlap).
- Delay confirmed-in-pause (ns/callback with confirmed entry): min 198 164, p50 16 847 124, p99 185 009 571, max 250 105 515 (n=229). Entry-after-inner-end p50 16 214 317 нс — доминирует ожидание фактического входа после рестарта под нагрузкой; остатком паузы не называется.
- Control: totalCalls=58 648 617, stored=72 738; 0 suspend pairs, gen deltas observed [0,0,0]×5 (только наблюдаемое отсутствие в спанах); baseline sample delay p50=128 нс (n=58 735), forced baseline sample p50=120 нс (n=47 261).
- Clocks: native↔managed width ≤40 нс; event anchor width ≤1577 нс; stampcost: stamp() p50 23.646815 нс/оп, Stopwatch p50 23.160129 нс/оп.
- Verification: `verify43.py` **54/54 PASS exit 0** (`logs/verify-step43.log` sha256 `9d1555f2937980add173d511375e79a2ee4bc60bb3ee7f2b25dff3226db995c9`); compat per-step + cumulative vs `a35bd10c…` PASS (только `.pdca/`); 8 expected-negative compiler probes exit 1 no-output; host verify seeds 7→49 / 1000→6007 + stage order PASS. First-pass verify output preserved in `logs/first-failed/verify43-firstpass.log`; measurement first-attempts preserved in `logs/first-failed-v1|v2|v3/` with causes (single-thread cannot stamp inside pause; mutex polluted v3).

## Non-claims

No isolated transition-overhead price, no batch crossover, no `lend`/`lend mutable`, no eligibility, no failure-path exception containment, no concurrent cleanup safety under GC, no ABA. Control not declared GC-free. 105-S2 beyond this series and #105 whole remain open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
