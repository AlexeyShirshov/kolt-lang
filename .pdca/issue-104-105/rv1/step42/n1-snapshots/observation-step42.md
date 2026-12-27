# Шаг 42 — observation: native progress внутри подтверждённой managed-паузы forced blocking GC (105-GC-PROGRESS-1..3)

Кандидат DO (не вердикт; вердикт принадлежит CHECK). Критерии — дословно в frozen PLAN
`.pdca/issue-104-105/rv1/plan-step42-boundary.md` (sha256 `928d3f0c…ac3ff74`), шаг открыт
`N=42/r=1/n=1/3` свежим sole writer против primary-attested boundary-пара `bf1c63d5…b4177`.
Одна парная серия по `105-S2`: сколько работы native kernel выполняет внутри подтверждённой
managed-паузы forced blocking GC, против сопоставимого контроля без принудительной GC.
Отдельная оценка transition overhead, callback/re-entry delay и batch crossover здесь не
выполняется и не заявляется (шаг 41 — принятый baseline без forced GC; его числа не
использовались как контроль этой серии).

## Нагрузка и реализации (105-GC-PROGRESS-1)

Одинаковая проверяемая нагрузка в обеих реализациях и обоих режимах, над заранее выделенным
unmanaged storage (`NativeMemory.Alloc`, ring из 4096 `uint32`):

```
for i in [0,n): j=i&4095; x=(x^a[j])*1664525u+1013904223u; a[j]=x
                if ((i&255)==255 && p!=NULL) *p++ = stamp();
if (p!=NULL) *p = stamp();
```

- `n=65536` итераций/batch (размер, на котором методика #62 показала устойчивый видимый
  прогресс), `2048` batches на traced-процесс (134 217 728 итераций), x цепочкой между
  batches, сброс `a[j]=(uint)j+17`, `x=1` перед измеряемым циклом; marks: каждые 256
  итераций + финальный перед `ret` — 257 marks/batch в заранее выделенное storage
  (`points`, `AllocZeroed`, страницы тронуты до измеряемого цикла — storage preparation
  вне интервалов).
- IL kernel: `Program.ManagedKernel(uint*,uint,int,long*)` (unsafe, `NoInlining`) в
  `host/Program.cs`; тело в исполненном `build/host-out/host.dll` прочитано ilspycmd
  (`logs/il-inspect.log`: та же recurrence, константы 1664525/1013904223, вызовы
  `Stopwatch.GetTimestamp()` на mark'ах) — исходник C# телом не подменялся.
- Native kernel: рукописный LLVM IR `src/kernel.ll` (`define i32 @batch(i32*,i32,i32,i64*)`,
  typed pointers pinned LLVM 14 → `opt -O2` → `llc -O2 -relocation-model=pic` → `kernel.o`)
  + `src/stamp.c` (`clock_gettime(CLOCK_MONOTONIC)` → нс), линковка gcc в `libgcprog.so`.
- Native-вход — ordinary P/Invoke без `SuppressGCTransition` по исполненным метаданным
  (`logs/inspector-host.log`): `NativeBatch` с битом PInvokeImpl (`attrs=0x2091`, rva=0),
  `EntryPoint="batch"`, Cdecl; ссылок на типы с `Suppress` в хосте нет
  (`suppress-typeref-count=0`); эквивалентность исполнения доказана verify-путём.
- Allocation-free граница: unmanaged storage и marks; в измеряемом цикле главного потока
  дельта `GC.GetAllocatedBytesForCurrentThread()` равна 0 во всех 20 traced-процессах
  (поле `allocated=0` в каждой summary-строке). Аллокации setup/warmup/отчётности в
  интервалы не входят; второй GC-поток аллоцирует свой heap до точки готовности, до цикла.
- Verify-равенство: managed ≡ native ≡ native-unstamped (`p=NULL`) ≡ независимая
  Python-модель для n=256/4096/65536 (3 вызова от общего сброса; x и полный hash буфера
  совпали в 9/9 строк, `logs/host-verify.log`, пересчитано в `analyze42.py` и независимо
  в `verify42.py`). Все 20 traced-процессов закончили с одинаковыми
  `x=109658809, buffer=1070394062359582676`.
- Прогрев: 128 batches×4096 исполняемой реализации (состояние отбрасывается сбросом) до
  anchors/calibration/измерения; tiered compilation выключена (свойство csproj +
  `DOTNET_TieredCompilation=0`); компиляция/startup/подготовка storage/сверка результата —
  вне измеряемых интервалов (batch start/end — managed timestamps вокруг вызовов;
  points/bin пишется после цикла и join'а GC-потока).

### Отличия от методики #62 (явно)

1. Ядро: #62 — GCC C `kernel.c`; шаг 42 — LLVM IR через pinned `opt`/`llc -O2` +
   отдельная `stamp.c`. Recurrence, marks каждые 256 и финальный mark — те же. Шаг 41
   писал ядро без stamps; здесь stamps в ядре обязательны по критерию.
2. Охват: #62 — 5 размеров batch × 2 реализации × 2 режима × 3 повтора (60 процессов);
   шаг 42 — один размер 65536, 5 повторов на ячейку (20 процессов): это одна парная серия
   progress, не sweep и не batch crossover.
3. Прогрев: #62 грел обе реализации в одном процессе (512×4096); шаг 42 греет только
   исполняемую реализацию процесса (128×4096) и явно трогает страницы points-storage до
   цикла (в #62 первые обращения к страницам входили в замер — там это отмечено).
4. Обвязка замера та же по существу: EventPipe (`Microsoft-Windows-DotNETRuntime:0x1:4` +
   собственный `GC-Probe-Clock`), 32 anchors до/после, калибровка native↔managed часов
   (64+64 проб), второй managed-поток с heap 8192×256 Б и `Thread.Sleep(2)` в обоих
   режимах; forced добавляет только `GC.Collect(2, Forced, blocking:true, compacting:true)`.
5. Добавлена unstamped-вариант (`p=NULL`, тот же entry point) для цены инструментации —
   в #62 такого контроля нет; unstamped-путь используется только в stampcost-замере,
   не в traced-серии.
6. Окно паузы: как в #62 — подокно `GC/SuspendEEStop→GC/RestartEEStart`, суженное
   пересечением интервалов anchors; шаг 42 дополнительно считает для каждого окна
   строгую нижнюю границу итераций (сегментная арифметика в `analyze42.py`) и явные
   сопоставимые интервалы контроля (см. ниже); время вызова/возврата
   `GC.Collect` само по себе окном не считается нигде.

## Подтверждённые окна паузы и прогресс внутри них (105-GC-PROGRESS-2/3)

Общая шкала: события EventPipe (`TimeStampRelativeMSec` — время события, не доставки)
привязаны к managed `Stopwatch` таймстемпам 32 anchors; пересечение интервалов привязок
даёт офсет-окно шириной не более **1449 нс** во всех 20 прогонах. Native marks
(`clock_gettime` нс) привязаны к той же шкале калибровочными скобками clocks.csv —
ширина пересечения не более **40 нс**. Для окна из пары SuspendEEStop→RestartEEStart
гарантированное внутреннее окно в managed-шкале — `[begin+ehi, restart+elo]`
(подокно истинной паузы при любом допустимом офсете); пустых после сужения окон нет
(0 во всех forced-прогонах). Mark засчитывается только если весь его калибровочный
интервал строго внутри внутреннего окна (managed mark — точный timestamp строго внутри).
Окна учитываются только полностью внутри измеряемого спана `[первый batch start,
последний batch end]` managed-потока, то есть перекрытие окна с исполнением native batch
подтверждено самим положением marks внутри batch'ей, а не границами вызова GC.

Forced-серия: фактическая blocking collection подтверждена тремя независимыми признаками
в каждом forced-процессе: (i) пары SuspendEEStop→RestartEEStart в EventPipe;
(ii) счётчик Gen2 вырос за измеряемый цикл на 87–91 (forcedCalls 88–92);
(iii) forcedCalls второго потока > 0. Время между входом/выходом `GC.Collect` окном
не является и не использовалось.

| ячейка | подтверждённых окон | окон с progress | marks внутри окон | inner длительность, нс (min/p50/p99/max) | итерации/паузу нижняя граница (min/p50/p99/max) |
|---|---:|---:|---:|---|---|
| native forced | 444 | **425/444 (95.7%)** | 51206 | 350824 / **493454** / 2668173 / 19777752 | 0 / **27393** / 62209 / 64001 |
| managed forced | 449 | 0/449 | 0 | 349834 / 474960 / 2801921 / 37671611 | 0 / 0 / 0 / 0 |

- Для окон native forced с progress нижняя граница: p50 **30209** итераций/паузу
  (min 1, p99 62209, max 64001); суммарная нижняя граница по всем окнам 12 891 817
  итераций. Нижняя граница строгая: итерации, гарантированно выполненные внутри окна,
  посчитаны по сегментам batch'ей с учётом marks до/после окна; это не точное число
  итераций и не оценка по средней скорости — помечена как lower bound везде.
- 19/444 native-окон без единого mark'а — наблюдаемое отсутствие progress внутри
  гарантированного окна (длительности окон ≫ разрешений привязок 1449/40 нс и шага
  marks ~337 нс, то есть это не неубедительность разрешения; помечены как отсутствие,
  не как inconclusive).
- Managed forced — негативный контроль метода: 0 marks в 449 окнах, как и должно быть
  для кода, исполняемого suspended-потоком; случайное попадание managed marks в окна
  из-за ошибки сопоставления шкал не наблюдается.
- Outer длительности (raw pause ± ширина привязки): native forced p50 496317 нс —
  сужение mapping'ом меняет длительность на ≤0.6% при медиане; разрешение метода
  окном не является.

## Контроль без forced GC и сопоставимые интервалы (105-GC-PROGRESS-3)

Контроль: тот же второй managed-поток с тем же heap и пейсингом, без вызова
`GC.Collect` (`forcedCalls=0` во всех 10 контрольных процессах). Наблюдаемые естественные
сборки: в контрольных трассах **0 пар** SuspendEEStop→RestartEEStart, дельты счётчиков
Gen0/Gen1/Gen2 за измеряемый цикл **0 во всех 10 контрольных прогонах** — в записанных
трассах/измеряемых спанах collection не наблюдалась. Это НЕ утверждение «GC не было»:
вне измеряемого цикла (startup/warmup) сборок могло быть сколько угодно, а
не-останавливающие события данным методом не видны; формулировка везде — «нет forced GC»
и «естественных сборок в измеряемом спанане не наблюдалось».

Сопоставимые интервалы работы: измеряемый спан каждого контрольного прогона разрезан
на последовательные непересекающиеся интервалы длиной **D = 493454 нс** (медиана inner
длительности forced-native окон) с той же обвязкой marks; прогресс внутри — по тем же
marks на той же шкале:

| ячейка | интервалов D | marks/интервал (min/p50/p99/max) | масштаб итераций/интервал (marks×256, оценка) |
|---|---:|---|---|
| native control | 1813 | 1086 / **1458** / 1513 / 1513 | ~373 000 |
| managed control | 1850 | 1070 / **1446** / 1502 / 1512 | ~370 000 |
| native forced (та же разбивка, контекст) | 2481 | 0 / 1275 / 1523 / 1533 | ~326 000 |

Наблюдение (без причинной атрибуции): в произвольных интервалах той же длины native
kernel в контроле выполняет на порядок больше marks (~1458), чем гарантированно внутри
медианного окна паузы (среднее 115 marks/окно, нижняя граница p50 27393 итерации) —
то есть в наблюдаемом forced-исполнении темп native-прогресса внутри подтверждённой
паузы ниже, чем в сопоставимых интервалах без паузы; механизм (конкуренция GC-потоков
за CPU/память и т.п.) данным замером не разделяется и не заявляется. Общий throughput
по спанам: native control p50 744 902 301 ит/с, native forced p50 555 069 168 ит/с,
managed control 744 400 346, managed forced 558 070 796 — контекст, порога нет.

## Влияние измерительной обвязки (instrumentation impact)

Stampcost-контроль (3 процесса × 36 блоков: stamped vs unstamped `p=NULL`, сброс буфера
и x перед каждым блоком, порядок чередуется по rep; `logs/stampcost-1..3.log`):
native stamped медиана 1.369525 нс/итерацию против unstamped 1.302907
(**+0.066618 нс/итерацию, ×1.051**, т.е. ~+17 нс на mark каждые 256 итераций);
managed stamped 1.389882 против 1.329002 (**+0.060880, ×1.046**). Все блоки stamped и
unstamped дали одинаковые финальные x/buffer. Значит наблюдаемый progress — это
progress stamped-ядра: инструментация замедляет ядро примерно на 5% в обоих путях;
unstamped-прогресс под GC не измерялся и из этих чисел не выводится. Сама привязка
шкал (anchors/clocks, EventPipe) в измеряемый цикл не входит и на marks не влияет,
кроме стоимости stamp-вызовов выше. Шаг marks при этом ~337 нс (медиана gap между
соседними marks в контроле) — разрешение прогресса внутри окна.

## Окружение и команды (факт из логов)

- Хост: WSL2 Linux `6.18.58.1-microsoft-standard-WSL2` x86_64, Ubuntu 22.04, AMD Ryzen 7
  5800HS, 8 ядер (`logs/env-cpu.log`); dotnet SDK 10.0.401, runtime .NET 10.0.12
  (summary-строки прогонов); dotnet-trace 10.0.745401; gcc 11.4.0; pinned user-local
  LLVM 14.0.0 по абсолютным путям `$HOME/.local/llvm-14/usr/lib/llvm-14/bin`,
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (`L=$HOME/.local/llvm-14/usr/lib/llvm-14`) для извлечённых opt/llc/llvm-config —
  caveat записан в drivеr; собственных бинарников LLVM не требуется. Provisioning/
  downloads/sudo/сеть не выполнялись (TraceEvent 3.1.21 взят из локального NuGet-кэша).
- Команды/выходы: `run_step42.py` — env, native build (opt/llc/stamp/lib), host+inspector
  builds, inspector, ilspycmd IL dump, verify, stampcost×3, 20 traced-прогонов
  (`dotnet-trace collect --providers Microsoft-Windows-DotNETRuntime:0x1:4,GC-Probe-Clock:0x0:4`)
  + decode каждого — все exit 0 (`FAILURES: []`); `analyze42.py` exit 0
  (`logs/analysis42.json`, `logs/analysis42-summary.log`); `verify42.py` независимо
  пересчитал окна/marks/comparable/stampcost из raw-артефактов — **113/113 PASS**
  (`logs/verify-step42.log`); compat против task-start `a35bd10c…` PASS (дифф только
  `.pdca/`, рабочее дерево только `.pdca/` — в верификаторе).
- Сохранённые неудачи: pre-driver smoke (`logs/first-failed-smoke.log`: отсутствует
  `EntryPoint="batch"` → EntryPointNotFound, исправлено до candidate-прогонов; run без
  trace ожидаемо падает на отсутствующем провайдере); верификатор v1/v2
  (`logs/first-failed-verify42-v1.log`, `…-v2.log`: баги самого верификатора — путь и
  ключ anchors; кандидат не менялся). Context7 перед GC/timing API (`GC.Collect` forced/
  blocking/compacting, `GetAllocatedBytesForCurrentThread`, `Stopwatch`): `/dotnet/runtime`.
  Codegraph MCP по новому C#-коду: `.pdca/` не в индексе (`logs/codegraph-attempt.log`);
  семантика — компилятор + inspector + IL dump + исполнение.

## Что не заявляется

Отдельная оценка transition overhead, callback/re-entry delay, batch crossover,
`lend`/`lend mutable`, отказные пути (исключения через границу), остальные критерии #105,
безопасность конкурентного teardown под GC и ABA — не измерялись и не закрываются.
Результаты ограничены одним размером batch (65536), одним хостом/рантаймом и stamped-
ядрами (~5% instrumentation impact). Отсутствие forced GC в контроле не есть
доказательство отсутствия обычной GC вне измеряемых спанов. **`105-S2` этим шагом
полностью не закрыт; #105 не завершён.** Порога ускорения нет.
