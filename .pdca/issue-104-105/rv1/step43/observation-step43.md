# Observation — Step 43: задержка входа в managed callback (105-CALLBACK-TIME-1..3)

Кандидат шага 43 (N=43/r=1/n=1/3), заморожен pending primary attestation + независимый CHECK.
Вердикт принадлежит CHECK; ниже — только наблюдавшиеся факты и их границы.

## 1. Идентичность кандидата (точные хэши)

- Замороженный PLAN: `.pdca/issue-104-105/rv1/plan-step43-boundary.md` sha256 `aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7`.
- Kolt-исходник: `step43/samples/mixedsync.kolt` sha256 `cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb` — байт-в-байт принятый образец шага 40 (@native kernel: `Adjust(seed)` затем `mid*2+5`; @managed caller: whole-return `kernel(seed)`).
- Компилятор: `step43/compiler/kolt_callback_native.py` sha256 `e8e4bcaea129aa17fa8dc23ebcf9aede840c45ce0b485a70f69f83fc70e6fc20` — преемник принятого `step40/compiler/kolt_mixed_native2.py` (sha256 `96fd24b2…7fa1fc69`) с двумя измерительными изменениями и без семантических: (а) сгенерированный transition stub снимает штамп попытки `CLOCK_MONOTONIC` непосредственно перед reverse-вызовом в per-thread слот; (б) сгенерированный managed caller тихий (прямой P/Invoke return без Console/gettid/BridgeCallId). Библиотека: `libcallbacksync.so`.
- Сгенерированный LLVM IR: `step43/build/mixedsync.ll` sha256 `27383161967886ffe4d529793b93514ba58e542013354f7e08170eb41935abba` (opt verify exit 0, llc -O0, gcc -O2 -pthread link exit 0; `libcallbacksync.so` sha256 `ee3d4ebcf0180e9f034dec90fd837f506b149779619ae82fac7e51c735d57304`).
- Сгенерированный managed caller: `step43/build/generated/ManagedCaller.cs` sha256 `41cc99cd264d47812246f7221e748723a05eebadb3601cd8505789257d13c8ca` (MixedGenerated; тело — только `return Native_kernel(seed);`).
- Bridge (окружение, не ядро и не linkage): `step43/bridge/bridge.c` sha256 `ff26cd143b6647f7f02d6d678d5ec2d3521d654c600c3470de249889529fe526` — trace в предвыделенный массив без IO, `stamp()` CLOCK_MONOTONIC, lock-free TLS-слоты попыток.
- Fixture-окружение: `step43/fixture/SyncProbe.cs` sha256 `afdbca875df0e1afd3b12cbf3c342cc14262efeba3b40262c6808a45ec817c13` (тихая копия принятой фикстуры шага 40: `Adjust(x)=3x+1`, без Console; привязка тем же inspector-дескриптором, blob `00010808`, `build/metadata-descriptor.json` sha256 `9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574`).
- Хост замера: `step43/host/Program.cs` sha256 `679631bb8f7dc8651cae1bf71bcd2de7f70ef38107bcc8b3c82f4317bec46d2c`; inspector — дословная копия принятого шага 40 (`step43/inspector/Program.cs` sha256 `269729fa8b59cf3e7cd946fba9b4d8b1ee5a5093eaff81bb9bb474d516adc7d9`).

## 2. Цепочка и переходы (105-CALLBACK-TIME-1)

Одна и та же сгенерированная из Kolt цепочка в обеих сериях: `managed (generated caller) → native (generated kernel) → managed (callback → SyncProbe.Adjust) → native (continuation mid*2+5) → managed (generated caller return)`. Нагрузка идентична: seed=7 на каждый вызов, ожидаемый результат 49 во всех сохранённых парах (проверено; seed 1000 → 6007 в verify-режиме).

- Native-вход: ordinary P/Invoke Cdecl без `SuppressGCTransition` — по исполненным метаданным (`logs/metadata-inspector-generated.log` sha256 `97f45683…`: PinvokeImpl, EntryPoint=kernel; `logs/il-inspector-generated.log` sha256 `53b03678…`: CallConvCdecl, `CallConvSuppressGCTransition` отсутствует).
- Callback: реальный reverse P/Invoke — делегат, зарегистрированный рукописным хостом через сгенерированный сеттер `@kolt_mixed_set_adjust_callback` (`Marshal.GetFunctionPointerForDelegate`, rooted static); IL хоста вызывает только сгенерированный caller и `SyncProbe.Adjust`, собственного P/Invoke ядра в хосте нет (`logs/il-inspector-host.log` sha256 `6c4814fe…`, проверено верификатором).
- Стадии трассы на вызов (bridge-массив, verify-режим): `1 kernel-enter, 10 transition-enter, 11 transition-return, 2 continuation, 3 kernel-result` — порядок и значения сверены в `logs/host-verify.log` sha256 `1013796736…` (seed7→49, seed1000→6007, exit 0).
- Отметка попытки: сгенерированный stub исполняет `%att = call i64 @stamp()`, store в per-thread слот и только затем `call %cb` (верификатор независимо подтверждает порядок и единственность call между штампом и вызовом в `build/mixedsync.ll`).
- Отметка входа: первая инструкция managed callback — `Stopwatch.GetTimestamp()` в локальную переменную; затем слот и store, затем тело callback (Adjust). Работа тела и возврат в интервал не входят.
- Отличия от методики #62: здесь измеряется не время ядра и не пропускная способность, а задержка attempt→first-entry на один и тот же сгенерированный callback; native-вход содержит реальный reverse P/Invoke; forced-серия подтверждает попытку внутри окна паузы, а не только прогресс ядра во время паузы (шаг 42); повторы — фазы по времени с worker-пулом, а не фиксированные batch.

## 3. Серии и хранение пар

- Один build, 5 reps × {control, forced}; фаза 1000 мс, 32 worker-потока, прогрев 256 вызовов/поток вне фаз (JIT/thunk/callback), одинаковые seed/границы в обоих режимах; GC-поток с той же heap/пейсингом в обоих режимах (forced добавляет только `GC.Collect(2, Forced, blocking:true, compacting:true)` с периодом Sleep(2мс) — та же обвязка, что у шага 42).
- Хранение пар worker'ом: пара сохраняется, если worker-local задержка (entry−attempt, некалиброванная) > 2000 нс, либо систематически каждый 997-й вызов; каждый вызов считается (знаменатель totalCalls; в анализе assertion `fixtureDelta==totalCalls` и `callbackEntries==totalCalls`, `resultFails==0`). Паузные задержки (сотни мкс–сотни мс) целиком выше порога хранения; baseline-распределение — сохранённая систематическая выборка, что явно помечено в статистике.
- Трассировка: dotnet-trace EventPipe (GC + GC-Probe-Clock anchors), 32 anchor-скобки и калибровочные скобки часов до/после фазы — методология шага 42. Команды/argv/env/exit каждого действия — в `logs/` и per-run `run.log`/`decode.log` (все 10 прогонов exit 0).

## 4. Подтверждение blocking и классификация попыток (105-CALLBACK-TIME-2)

- Forced: 881 пара `GC/SuspendEEStop→GC/RestartEEStart` за 5 прогонов; per-run forcedCalls = [172, 183, 183, 176, 167] и gen-дельты в каждом forced-прогоне равны им точно ([172,172,172], [183,183,183], [183,183,183], [176,176,176], [167,167,167]) — фактические blocking collections подтверждены трассами и счётчиками, а не временем вызова GC.Collect (оно окном не считается).
- Окна: гарантированное inner `[begin+ehi, restart+elo]`, outer `[begin+elo, restart+ehi]` по 32 anchor-скобкам (методология шага 42). Attempt засчитывается подтверждённым внутри паузы, только если весь калибровочный интервал попытки `[att+clo, att+chi]` строго внутри inner-окна; попытки, пересекающие outer-окно, но не строго внутри inner («edge-uncertain»), не засчитываются и приводятся отдельно.
- Итог forced: **229 подтверждённых попыток в 153 различных окнах** (per-run: r1 32/22 окон, r2 54/38, r3 27/22, r4 76/41, r5 40/30); **edge-uncertain: 16** (r1 2, r2 5, r3 3, r4 3, r5 3) — исключены из подтверждённого множества. Для каждой подтверждённой пары попытка и вход связаны одним worker-слотом/callback и окном на общей шкале (сырые пары в analysis43.json per_call).
- Control: 0 suspend-пар, 0 подтверждённых и 0 edge попыток; gen-дельты [0,0,0] во всех 5 прогонах — только наблюдаемое отсутствие сборок в записанных спанах, **не** утверждение «GC не было».

## 5. Задержки в нс на callback с подтверждённым входом (105-CALLBACK-TIME-3)

Все сохранённые пары имеют подтверждённый вход (entry≠0; anomalies с отрицательной задержкой: 0 в обеих сериях). Интервал — от отметки непосредственно перед reverse P/Invoke до первой наблюдаемой отметки в callback; ширина интервала неопределённости часов ≤40 нс (см. §6).

- **Forced, подтверждённые внутри паузы (n=229)**: min 198 164, **p50 16 847 124**, p99 185 009 571, max 250 105 515, mean 34 051 749 нс.
- Forced, edge-uncertain (n=16, отдельно, не в подтверждённом множестве): min 3 322 496, p50 8 816 089, max 99 921 318.
- **Control, baseline-выборка (n=58 735 сохранённых из 58 648 617; систематическая 1/997 + порог хранения)**: min 19, **p50 128**, p99 449, max 1662, mean 142 нс. Forced baseline-выборка вне подтверждённых окон: p50 120 (n=47 261).
- Сохранённые пары с задержкой >2000 нс вне окон в контроле (14003 пары; p99 всех сохранённых control 16 013 842 нс) — планировочные простои под нагрузкой 32 потоков на 8 ядрах, а не паузы (окон 0); приводятся как есть в `delay_outside_stored_ns`, не скрыты.
- Честный предел forced-задержки: вход после внутреннего конца окна (`entry_minus_innerR`) имеет p50 16 214 317 нс (min 166 067) — т.е. доминирует не остаток паузы на момент штампа, а время до фактического входа после рестарта под нагрузкой пула; задержка не приравнивается к остатку паузы и не интерпретируется как чистая цена перехода. Порога задержки/ускорения нет; неразличимость с часовой шириной (≤40 нс) для baseline-медиан (~120–128 нс) не заявляется: медианы выборок стабильны, индивидуальные интервалы ±20 нс.

## 6. Часы и вклад обвязки

- Часы: attempt — native `stamp()` CLOCK_MONOTONIC; entry — managed `Stopwatch.GetTimestamp()` (на Linux тот же монотонный источник; frequency==10^9 проверена в каждом прогоне). Сопоставление: скобки `lo/stamp/hi` до и после фазы (128 образцов/прогон); пересечение офсетов шириной ≤40 нс во всех 10 прогонах (per-run 38–40 нс). Событийная привязка anchors: ширина ≤1577 нс (forced max), ≤1527 нс (control max).
- Stampcost (3 процесса × 5 reps × 2 млн, `logs/stampcost-{1,2,3}.log`): empty p50 0.243712 нс/оп, `Stopwatch.GetTimestamp` p50 23.160129 нс/оп, native `stamp()` p50 23.646815 нс/оп. Интервал attempt→entry включает хвост выполнения stamp до call и время взятия entry-метки; их масштаб — десятки нс, на три порядка меньше медианы подтверждённой forced-задержки и сравним с baseline-медианами, что указано без вычитания непроверенных поправок.
- Аллокации измеряющего пути: пары пишутся в предвыделенные структуры воркеров, CSV — после фазы; `resultFails=0`, все сохранённые результаты =49, seq монотонны по слотам.

## 7. Среда и команды (точно)

- dotnet SDK 10.0.401 (`logs/env-dotnet-info.log`), gcc 11.4.0, dotnet-trace (`logs/env-trace-version.log`), pinned user-local LLVM 14 абсолютными путями с `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu` для opt/llc; target `x86_64-pc-linux-gnu`; хост: AMD Ryzen 7 5800HS, nproc=8, WSL2 (ядро 6.18.58.1). Provisioning/downloads/sudo не использовались; code-graph-mcp CLI отсутствует на PATH (записано в `logs/env-tool-identity.log`), production C# не затрагивался, факты о прототипе установлены семантическим inspector'ом.
- Ключевые команды (полные argv/env/exit — в логах runner'а `logs/*`): компиляция `python3 compiler/kolt_callback_native.py samples/mixedsync.kolt build/mixedsync.ll --metadata build/metadata-descriptor.json --capability-report build/mixedsync-capability.json --managed-out build/generated` exit 0; probes ×8 exit 1 без выходов; `opt -passes=verify` exit 0; `llc -O0`; `gcc -O2 -pthread -shared` exit 0; dotnet build fixture/generated/host/inspector exit 0; host verify exit 0; stampcost×3 exit 0; traced runs (dotnet-trace collect … `dotnet CallbackHost.dll run <mode> 1000 <dir>`) 10× exit 0 + decode exit 0; `analyze43.py` exit 0; `verify43.py` 54/54 PASS exit 0 (`logs/verify-step43.log` sha256 `9d1555f2…`); compat PASS (`logs/compat-step43.log`, `logs/task-start-compat-step43.log` vs `a35bd10c25993937e578e981adc92c2c908fc7a4`, только `.pdca/`).

## 8. Сохранённые неудачные попытки (не переписывать)

- `logs/first-failed-v1/`: одно-поточная конструкция, count=2000 — за прогон ~2 forced-сборки, подтверждённых попыток 0 (фаза слишком коротка).
- `logs/first-failed-v2/`: одно-поточная, count=100000 — блокирующиеся попытки штампуются за 5–12 мкс **до** `SuspendEEStop` (диагностика `diag43.py`): одиночный поток не может проштамповать попытку строго внутри паузы, т.к. блокируется в текущем вызове. Подтверждённых 0.
- `logs/first-failed-v3/`: 16 воркеров + mutex-резолвер слота в стабе — сериализация внутри измеряемого интервала (baseline p50 325 нс), подтверждён только 1 из 1135 окон. V4 убирает мьютекс (TLS-слот, резолюция слота до штампа) и берёт 32 воркера.

## 9. Что НЕ заявляется

Отдельная цена CLR-перехода (transition overhead) не выделяется: интервал включает остаток паузы, возобновление потоков и планировочные эффекты под нагрузкой. Не заявляются: batch crossover, `lend`/`lend mutable`, eligibility-проверки, containment исключений на отказных путях, безопасность конкурентного cleanup под GC, ABA. Отсутствие forced GC в контроле не выдаётся за отсутствие обычной GC. 105-S2 за пределами этой серии и #105 целиком остаются открыты. Вердикт принадлежит CHECK.
