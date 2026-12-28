# Шаг 41 — observation: baseline ordinary P/Invoke без forced GC (105-SYNC-BASE-1..3)

Кандидат DO (не вердикт; вердикт принадлежит CHECK). Критерии — дословно в frozen PLAN
`.pdca/issue-104-105/rv1/plan-step41-boundary.md` (sha256 `1f61e7f7…551fc3`), шаг открыт
`N=41/r=1/n=1/3` свежим sole writer против primary-attested boundary-пара
`f5c9d41b…021c4eaa`. Один сопоставимый контроль для `105-S2`: оценка добавки обычного
managed→native вызова без `SuppressGCTransition` и без forced GC, измеряемый участок отделён
от любого reverse callback (в шаге 41 callback отсутствует полностью: ни регистрации, ни вызовов).

## Нагрузка (workload) — одинаковая для IL, P/Invoke и native-only

Recurrence из `#62 kernel.c` без внутриядерных progress stamps (см. «Отличия от #62» ниже):

```
for i in [0,n): j=i&4095; x=(x^a[j])*1664525u+1013904223u; a[j]=x   (uint32, mod 2^32)
```

- storage: заранее выделенный `uint32[4096]` ring (один на путь), заполнение setup-шагом
  `a[i]=((i+1)*2654435761u)^0x9E3779B9u`, начальный `x=0x12345678`; сброс состояния после
  прогрева — storage preparation вне измеряемых интервалов.
- batch (итераций на вызов): `0, 16, 256, 4096`. Знаменатель — завершённые вызовы
  (`completed verified calls`): при batch 0 результат относится к вызову, не к итерации.
- вызовов на rep: batch0 `200000`, batch16 `50000`, batch256 `8000`, batch4096 `300`;
  reps после прогрева: `31` на путь/batch; порядок IL/PInvoke внутри rep чередуется по чётности rep.
- прогрев (вне интервалов, состояние отбрасывается сбросом): batch0 `20000`, batch16 `10000`,
  batch256 `2000`, batch4096 `200` вызовов на реализацию.
- Маркировка знаменателей (уточнено corrective n=2): `iters` в сырых строках означает вызовы kernel на один повтор — 200000/50000/8000/300 для batches 0/16/256/4096. Числа `n=31` (IL/P/Invoke) и `62` (объединённый native-only = 2 запуска × 31) в `ns_per_call` исходного `analysis41.json` — количества повторов (repetitions), а поле `completed_verified_calls_per_rep` там содержит именно их, что является ошибкой маркировки сводки (не расчёта; сырые логи дают верные знаменатели). Исправленная сводка с явными метками: `logs/analysis41-corrected-summary.log`; исходный JSON сохранён без изменений.
- native-only контроль: отдельный C-процесс (`src/control.c`), то же ядро-`batch` из того же
  `kernel.o` (отдельная TU сборки: вызов не inlined), те же batch/вызовы/reps, запуск дважды
  (два процесса × 31 rep на batch); таймер `clock_gettime(CLOCK_MONOTONIC)` вокруг цикла вызовов.
- managed-хост: `Stopwatch.GetTimestamp()` вокруг цикла вызовов; сырые `t0/t1` (тики), `iters`,
  финальный `x` и progress points `a[0], a[2048], a[4095]` записаны в каждой строке после
  остановки таймера; заголовок лога: `Stopwatch.Frequency=1000000000 IsHighResolution=True`
  (1 тик = 1 нс; минимальный положительный интервал в серии 288765 тиков).
- Tiered compilation отключена окружением запуска хоста `DOTNET_TieredCompilation=0`
  (записано в argv/env логов `run_step41.py`); GC-конфигурация рантайма не форсилась.
- компиляция, startup, прогрев, подготовка storage и сверка результатов — вне измеряемых интервалов.

## Реализации

- IL kernel: `Program.IlKernel(uint[],uint,int)` в `host/Program.cs` — та же recurrence,
  JIT-компилируется в хосте; инспектор: managed method (без PInvokeImpl), rva≠0.
- LLVM/native kernel: рукописный LLVM IR `src/kernel.ll` (`define i32 @batch(i32*,i32,i32)`,
  typed pointers — дефолт pinned LLVM 14) → pinned `opt -O2` → `llc -O2 -relocation-model=pic`
  → `kernel.o` → `libsyncbase.so` (P/Invoke) и тот же `kernel.o` + `control.c` (native-only).
  Внутриядерных stamps/callback нет; `nounwind`.
- ordinary P/Invoke без suppress (по исполненным метаданным, `logs/inspector-host.log`):
  исходник `[DllImport("syncbase", EntryPoint="batch", CallingConvention=Cdecl)]`;
  reflection реконструирует `DllImportAttribute` (+ авто `PreserveSigAttribute`), бит
  PInvokeImpl (`0x2000`) установлен при `attrs=0x2091`, rva=0; ссылок на типы с `Suppress`
  в host.dll нет (`suppress-typeref-count=0`). Ограничение пробы: `System.Reflection.Metadata`
  не экспонирует таблицу ImplMap — привязка показана reflection-реконструкцией + исполнением
  (verify-путь P/Invoke реально вызывает `.so`, результаты совпали).
- allocation-free граница: в каждом интервале `GC.GetAllocatedBytesForCurrentThread()`
  до/после и `GC.CollectionCount(0)` до/после; дополнительно P/Invoke blittable `uint[]`
  не копируется marshaler'ом по построению замера (дельта проверяется по факту, см. ниже).
  Аллокации setup/warmup/отчётности существуют и в интервалы не входят; граница вывода —
  измеряемые циклы на этом потоке.

## Отличия от методики #62 (явно)

1. Цель: #62 — прогресс native-цикла во время подтверждённых пауз forced blocking GC
   (окна `GC/SuspendEEStop→GC/RestartEEStart`, EventPipe); шаг 41 — стоимость обычного
   перехода без forced GC и без пауз; окон/трасс нет.
2. GC: у #62 forced-режим `GC.Collect(2, Forced, blocking, compacting)` + второй managed-поток
   с `Thread.Sleep(2)` в control и forced; шаг 41 — один рабочий поток, forced GC нет,
   второго потока нет; отсутствие forced GC не выдаётся за отсутствие обычной GC
   (в интервалах gen0-дельта 0 зафиксирована по факту: 248/248 строк, см. ниже).
3. Ядро: #62 `kernel.c` пишет progress stamp каждые 256 итераций в заранее выделенное storage
   и финальную отметку перед `ret`; шаг 41 ядро без stamps (иначе stamp-записи внутри
   измеряемого участка искажали бы вызов); progress points шага 41 — checkpoint-значения
   буфера, читаемые после остановки таймера rep'а.
4. Замер: #62 — интервалы между progress probes, throughput, re-entry задержка, 60 процессов
   (3 повтора × комбинации), batch `0/256/4096/65536/1048576`, tiered off + workstation GC
   в csproj, GCC-сборка C-ядра; шаг 41 — start/end timestamps вокруг всего rep-цикла вызовов,
   batch `0/16/256/4096`, 31 rep в процессе с чередованием путей + native-only контроль двумя
   процессами, tiered off окружением, LLVM IR→opt/llc ядро (та же recurrence).
5. Стоимость перехода: #62 — пустой batch (разность медиан native−managed, от −10 до 0 нс) и
   re-entry проба; шаг 41 — `P/Invoke − native-only` для того же `.o`-ядра на каждый batch;
   разница IL−native отдельно не считается стоимостью перехода и приведена только для контекста.
6. Сверка: #62 — checksum состояния ядра и всего буфера; шаг 41 — checkpoints по rep'ам у всех
   трёх путей (одинаковая последовательность вызовов ⇒ идентичная траектория состояния),
   FNV-1a64 всего буфера в verify-режиме и независимый пересчёт Python-моделью.

## Результаты (logs/analysis41-summary.log + logs/analysis41.json)

Verify-равенство: IL ≡ P/Invoke ≡ native-only ≡ Python-модель:
`x=2732787679, a0=3243855681, amid=1429692586, alast=2732787679, fnv=6618627841944099107`
(последовательность 17 вызовов на каждый batch в порядке 0/16/256/4096 от общего сброса).
Checkpoint-траектории по rep'ам совпали во всех 124 сравнениях (batch×rep×путь).

Медианы нс/вызов (q1–q3 в analysis41.json), разность медиан P/Invoke-пути и native-only контроля (остаток включает обвязку P/Invoke и различия вызывающих циклов; не изолированная стоимость CLR-перехода):

| batch | вызовов на повтор | IL med | P/Invoke med | native-only med | разность медиан P/Invoke−native-only, нс/вызов | интервал q1/q3, нс/вызов | вывод |
|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 200000 | 1.453 | 7.413 | 1.470 | **+5.943** | [+5.822, +6.077] | resolved |
| 16 | 50000 | 19.497 | 19.475 | 19.518 | −0.044 | [−0.473, +0.308] | **INCONCLUSIVE** |
| 256 | 8000 | 312.832 | 312.677 | 312.000 | +0.677 | [−2.718, +4.394] | **INCONCLUSIVE** |
| 4096 | 300 | 5043.427 | 5023.093 | 4997.467 | +25.627 | [−56.249, +116.472] | **INCONCLUSIVE** |

- Разброс (IQR, нс/вызов): batch0 IL 0.009 / PInvoke 0.183 / native 0.072;
  batch16 0.313 / 0.295 / 0.485; batch256 2.612 / 3.685 / 3.427; batch4096 93.837 / 62.703 / 110.017.
- Граница аллокаций (уточнено corrective n=2, evidence-only раунд 1 `step41-kernel-equivalence-allocation`): managed-наблюдение ограничено текущим потоком — счётчики аллокаций и Gen0 читаются до/после таймера и равны нулю во всех 248 managed-измеряемых интервалах; managed-счётчик native-аллокации не видит. Native-измеряемый интервал охватывает только цикл вызовов `batch` между двумя `clock_gettime` в control-программе; сохранённые IR (`src/kernel.ll`, тело `batch` без инструкций `call`) и объектный файл `kernel.o` (инспекция `logs/inspection-n2.log`: неопределённые символы аллокаторов отсутствуют) показывают отсутствие вызовов аллокатора в теле `batch`. Runtime-счётчика native-аллокаций и полного наблюдения native-пути в сохранённых свидетельствах нет; вывод ограничен этой сохранённой границей и не распространяется на аллокации вне тела `batch` или системные/runtime-эффекты.
- Разрешимость: граница определена как `q1(P/Invoke) − q3(native-only) > 0`; таймерная
  дискретность 1 нс/тик пренебрежимо мала относительно интервалов. Native-only медианы двух
  процессов согласованы (напр. batch0 1.471 vs 1.470; batch4096 4998.830 vs 4995.483).
- Атрибуция (исправлено corrective n=2 по ключу `step41-baseline-overhead-attribution`): оценка batch 0 `+5.943 нс/вызов` есть разность медиан ordinary P/Invoke пути (7.413 нс/вызов) и native-only контроля (1.470 нс/вызов). Этот остаток включает также обвязку P/Invoke (marshaling/stub/проверки перехода рантайма) и различия вызывающих циклов хоста и control-программы; данные компоненты данным сравнением не разделены и в этом дизайне не разделимы, поэтому остаток **не является изолированной стоимостью CLR-перехода**, а характеризует разность двух вызовных путей на этом хосте. Наблюдение: разрешённая разница видна только на пустом вызове (batch 0, ~5.9 нс/вызов в плотном цикле вызовов).
  пустом вызове (batch 0, ~5.9 нс/вызов через границу и обратно в плотном цикле вызовов).
  На непустых batch точечные оценки близки к нулю/положительны, но интервалы накрывают нуль;
  в плотном throughput-цикле добавка перехода при наличии работы ядра не разрешается данным
  дизайном (возможное перекрытие/конвейеризация перехода с работой — гипотеза, не измерена отдельно).
  Неубедительные разницы помечены `INCONCLUSIVE` везде, где интервал накрывает нуль; за нуль
  они не выдаются. Разница IL−native (batch0 −0.017; batch4096 +45.960 нс/вызов) стоимостью
  перехода не является и не использовалась.

## Окружение и команды (факт из логов)

- Хост: WSL2 Linux `6.18.58.1-microsoft-standard-WSL2` x86_64, Ubuntu 22.04, AMD Ryzen 7 5800HS, 8 ядер
  (`logs/env-cpu.log`); LLVM pinned user-local 14.0.0 (`opt`/`llc`/`llvm-config` по абсолютным путям
  `$HOME/.local/llvm-14/usr/lib/llvm-14/bin`, `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`,
  `L=$HOME/.local/llvm-14/usr/lib/llvm-14` — caveat из PLAN, записан в `run_step41.py`);
  gcc 11.4.0; dotnet SDK 10.0.401; Python 3.10.12. Provisioning/downloads/sudo не выполнялись.
  LLVM-сборка для собственных бинарников использует rpath/предзагруженные библиотеки окружения хоста.
- Команды/выходы: `run_step41.py` (build opt/llc/lib/control/host/inspector, inspector, verify ×2,
  timing хоста, timing контроля ×2 — все exit 0, argv/env/UTC в шапках логов), `fix_inspector41.py`
  (inspector v3 exit 0), `analyze41.py` (exit 0), `verify_step41.py` 46/46 PASS (`logs/verify-step41.log`).
- Сохранённые неудачи: `logs/first-failed/` — opaque `ptr` в LLVM 14 (opt exit 1, исправлено typed
  pointers), inspector v1 без ImplMap-видимости, неудачная компиляция inspector v2 (BCL API).
  Codegraph MCP по новому C#-коду: символ не в индексе (код под `.pdca/`); семантика — компилятор +
  inspector + исполнение.

## Что не заявляется

Сопоставимая серия с forced blocking GC, native progress при паузе, callback/re-entry delay,
batch crossover, `lend`/`lend mutable`, failure-path exception containment, остальные
eligibility-проверки, конкурентная ABA, cleanup при перекрытии с forced GC — не измерялись и не
закрываются. Отсутствие forced GC не есть доказательство отсутствия обычной GC вне измеряемых
интервалов. **`105-S2` этим шагом не закрыт; #105 не завершён.** Порога ускорения нет; скорость
сама по себе приёмкой не является — приёмка шага есть сопоставимость контроля и честность границ.
