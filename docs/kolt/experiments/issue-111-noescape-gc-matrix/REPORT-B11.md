# #111 — B11: фазовая атрибуция R111-2 в совместной трассе (одна ячейка B5)

Статус: шаг B11 кампании #110/#111, результат ещё не проверен независимым CHECK.
Документ отвечает на один вопрос: в одной EventPipe-трассе каждого процесса
видно ли, внутри какой фазы пробы произошло GC-событие, — и чего эта видимость
не доказывает. Объём — одна ячейка B5; это не повтор матрицы B6/B7, не запуск
исходного scratch-прототипа и не измерение памяти.

**Correction note (CHECK round1, ключ `B11.3/unsupported-trigger-start-binding`):**
первый анализ связывал `GC/Triggered` с ближайшим `GC/Start` по соседству
в порядке событий. Payload `GC/Triggered` не содержит `Count`, поэтому такая
связь тождество не устанавливает и настоящим текстом superseded: ассоциация
подтверждается только совпадением Count (правило R4), здесь она не подтверждена
ни для одного Triggered. Временная принадлежность фазе (общая шкала rel_ms)
этим не затрагивается и остаётся проверенной отдельно. Исходный анализ
сохранён в evidence шага как история; повторного захвата трасс не было.
Воспроизводимость по сохранённым трассам и совместимость матричной пробы —
evidence-действия `b11-reproduce-analysis` / `b11-matrix-compat` шага.

**Correction note 2 (recheck round1, ключ `B11.3/unsupported-double-count-claim`):**
объяснение верхней границы больше не утверждает задвоение: подсчёт Triggered
отдельными сборками лишь *мог бы* задвоить плановые эпизоды, если бы конкретный
Triggered и следующий Start относились к одной сборке; трасса этого совпадения
не устанавливает. Нижняя граница (0/0, по Start) этим не затрагивается, верхняя
по-прежнему не установлена. Анализатор теперь поставляется tracked-файлом
`Analysis/analyze_b11.py` (тот же код, что запускался из evidence), и команды
выше ведут к нему; воспроизводимость по сохранённым трассам — раунд 2
`b11-reproduce-analysis`, инвариант привязки — отдельными exit-квитанциями
`b11-trigger-binding-regression-exit` на исторической и исправленной таблицах.

## Условия

- Stock runtime фактически 10.0.12 (`Environment.Version=10.0.12`, workstation GC,
  `MaxGeneration=2`), сборка SDK 10.0.401; точный 10.0.0 не использовался и его
  отсутствие — отдельный остаток R110-3, здесь не закрываемый.
- Одна ячейка: `int[4096]`, один рабочий поток (main), 20 циклов; варианты
  `stock` (без региона) и `region` (`TryStartNoGCRegion(1048576,
  disallowFullBlockingGC:true)` на окно, `EndNoGCRegion()` только при успехе).
- Работа цикла: alloc → descending fill → sort → scalar 4097; pinned alloc/fill/read
  scalar 4109. Расписание одинаково: forced blocking Gen2 на живом owner в цикле 10
  (live, до окна) и forced blocking POST после каждого цикла. Входы/выходы,
  включая отказы, не исключались из серии (в финальной паре отказов не было:
  stock entry `skipped-stock`×20; region `started`×20, `ended`×20).

## Как получена совместная трасса

Проба (`PhaseProbe/Program.cs`) эмитит маркеры через `EventSource`-провайдер
`Kolt.Issue111.Phase` (Informational). Команда трассировки включает этот провайдер
и профиль `gc-collect` в одну EventPipe-сессию процесса, поэтому маркеры пробы и
GC-события runtime лежат на одной шкале `rel_ms` распарсенной трассы. Часы
Stopwatch↔trace для классификации не калибруются и не подгоняются: поля stdout
используются только для проверки скаляров и сегментных дельт счётчиков.

Маркеры на границах: `ProcessBegin/End`, `CycleBegin/End`, `LiveBegin/End`
(только цикл 10), `EntryBegin/End`, `WindowBegin/End`, `ExitBegin/End`,
`PostBegin/End`; `EntryEnd`/`ExitEnd` несут outcome-code (0 skipped-stock,
1 started/ended, 2 returned-false/not-called, 3 threw). Интервал фазы —
`[Begin, End]` маркеров той же трассы; событие строго внутри — «внутри фазы»,
на границе — «на границе».

Команды (из корня worktree; все через единый append-only wrapper шага):

```bash
python3 .pdca/issues-110-111/rv3/wrapper.py B11-N11-r1-n1-484-build-phaseprobe-final -- dotnet build docs/kolt/experiments/issue-111-noescape-gc-matrix/PhaseProbe/PhaseProbe.csproj -c Release --artifacts-path .pdca/issues-110-111/rv3/b11/artifacts-probe --nologo
python3 .pdca/issues-110-111/rv3/wrapper.py B11-N11-r1-n1-485-trace-stock-t1 -- dotnet-trace collect --profile gc-collect --providers Kolt.Issue111.Phase:0xffffffffffffffff:4 --format Chromium --show-child-io -o .pdca/issues-110-111/rv3/b11/trace/stock-t1 -- dotnet .pdca/issues-110-111/rv3/b11/artifacts-probe/bin/PhaseProbe/release/PhaseProbe.dll stock
python3 .pdca/issues-110-111/rv3/wrapper.py B11-N11-r1-n1-486-trace-region-t1 -- dotnet-trace collect --profile gc-collect --providers Kolt.Issue111.Phase:0xffffffffffffffff:4 --format Chromium --show-child-io -o .pdca/issues-110-111/rv3/b11/trace/region-t1 -- dotnet .pdca/issues-110-111/rv3/b11/artifacts-probe/bin/PhaseProbe/release/PhaseProbe.dll region
python3 .pdca/issues-110-111/rv3/wrapper.py B11-N11-r1-n1-487-parse-stock-t1 -- dotnet .pdca/issues-110-111/rv3/b11/artifacts-gcparse/bin/GcParse/release/GcParse.dll .pdca/issues-110-111/rv3/b11/trace/stock-t1
python3 .pdca/issues-110-111/rv3/wrapper.py B11-N11-r1-n1-488-parse-region-t1 -- dotnet .pdca/issues-110-111/rv3/b11/artifacts-gcparse/bin/GcParse/release/GcParse.dll .pdca/issues-110-111/rv3/b11/trace/region-t1
python3 .pdca/issues-110-111/rv3/wrapper.py B11-N11-r1-n3-535-run-tracked-analyzer -- python3 docs/kolt/experiments/issue-111-noescape-gc-matrix/Analysis/analyze_b11.py
```

## Что подтверждено первичными данными

Покрытие маркеров в обоих процессах полное и симметричное: ProcessBegin/End по 1,
CycleBegin/End, EntryBegin/End, WindowBegin/End, ExitBegin/End, PostBegin/End,
CycleEnd по 20, LiveBegin/End по 1 (цикл 10); pid из `ProcessBegin` совпал с pid
из ENV stdout того же процесса. Аналитическое окно — от `CycleBegin(1)` до
`PostEnd(20)` (stock 99,142–150,401 мс; region 80,428–122,447 мс): события трассы
до окна (по 8 на процесс: запуск) и после окна (по 7: завершение) перечислены
в анализе, а не отброшены; индикаторов потери событий (`lost`) в трассах нет —
это отсутствие обнаруженных индикаторов в проверенных границах, а не доказательство
полного отсутствия потерь.

| Наблюдение | stock | region |
|---|---|---|
| Скаляры stdout (20 циклов) | 4097/4109 везде, bad=0 | 4097/4109 везде, bad=0 |
| Сегментные дельты счётчиков (сумма 20 циклов) | p0/live [1,1,1], entry [0,0,0], post [20,20,20] | p0/live [1,1,1], entry [20,20,20], post [20,20,20] |
| Финальные counts stdout | 21,21,21 | 41,41,41 |
| `GC/Start`/`GC/Stop` в совместной трассе | 21/21, парность полная | 21/21, парность полная |
| `GC/Triggered` | 21 | 41 |
| Start строго внутри POST / live | 20/20, 1/1 | 20/20, 1/1 |
| Triggered строго внутри entry-интервала | 0 (entry-интервалы — no-op маркеры) | **20/20** |
| Triggered внутри entry без Start в том же интервале | 0 | 20 |
| Ассоциация Triggered→Start подтверждена (совпадение Count) | 0 из 21 | 0 из 41 |

- Запланированное расписание подтверждено внутри той же трассы: все 20 POST-Start
  и единственный live-Start каждого варианта лежат строго внутри своих интервалов
  `PostBegin/PostEnd` / `LiveBegin/LiveEnd` (Count 1–21 stock с live Count=10;
  region Count 2,4,…,41 с live Count=19 — чётные Counts POST/live, нечётные остаются
  за entry-эпизодами без Start).
- В region-варианте каждый из 20 `GC/Triggered` внутри entry-интервалов
  (Reason=Induced, payload без Count, Start в том же интервале отсутствует) лежит
  строго внутри `[EntryBegin, EntryEnd]` своего цикла — временная связь
  «событие внутри вызова входа» установлена на общей шкале, в отличие
  от B5/B7, где leave-entry-out калибровка оставляла entry-эпизоды неатрибутированными.
  Ассоциация этих Triggered с каким-либо Start по Count не подтверждена (Count
  в payload отсутствует у всех 41 Triggered обоих вариантов; порядок событий
  и следующий Start — только наблюдение порядка, не тождество).

## Чего это не доказывает

- **Причинность.** Попадание Triggered внутрь интервала входа не доказывает, что
  сборку вызвал именно `TryStartNoGCRegion`. Интервал построен маркерами пробы:
  сама запись `EntryBegin` выполняется между сегментными снимками счётчиков и
  началом вызова, поэтому сегментная дельта entry и временная граница содержат
  и эмиссию маркера. Отдельного свидетельства причинности (например, контрпримера
  без вызова при тех же маркерах) B11 не предъявляет и причинного утверждения не делает.
- **Состоявшаяся сборка входа.** У entry-эпизодов нет `GC/Start`/`GC/Stop`:
  Depth, Type и длительность для них отсутствуют (n/a, не ноль и не «полная
  блокирующая»). `GC/Triggered` сам по себе состоявшуюся сборку не устанавливает.
- **Верхняя граница неплановых GC не установлена, защитимого арифметического
  кандидата нет.** Подтверждённая нижняя граница неплановых полных блокирующих GC
  (Start Depth=2/Type=NonConcurrentGC вне плановых и entry-интервалов) равна 0
  в обоих вариантах; она не зависит от привязки Triggered. Кандидат «посчитать
  Triggered отдельными сборками» не строится: тождество Triggered↔Start не
  подтверждено (нет Count). Такой подсчёт лишь мог бы задвоить плановые
  эпизоды — если конкретный Triggered и следующий за ним Start относятся
  к одной сборке; трасса этого совпадения не устанавливает, поэтому
  конкретное задвоение не утверждается. Кроме того, не доказано, что любая
  сборка обязательно эмитит Start или
  Triggered и не теряется в захвате. Вывод о сокращении неплановых полных
  блокирующих GC не доказан и не опровергнут — как и в B7, но теперь
  неоднозначность локализована: неизвестны именно entry-эпизоды без Start,
  а не их фаза во времени.

## Пределы

- Один traced-процесс на вариант; traced-время не пулится с untraced (untraced
  контроль B11 не повторял — B5-серия остаётся отдельным предварительным бейзлайном).
- Маркеры эмитит сама проба; их стоимость не измерена отдельно и входит в интервал.
- Отказов входа/выхода в финальной паре не встретилось; конструкция сохраняет их
  исходы (`EntryEnd`/`ExitEnd` outcome-code + stdout), границы отказа не исследованы.
- Память в B11 не измерялась: `PeakWorkingSet64` и снимки кучи пиком не заявляются.
- Scratch-прототип не запускался; scoped NO-GO #110 для названного внешнего пути
  сохраняется по ссылке на принятые B9/B10; раннее освобождение/reuse не выполнялись.
- Воспроизводимость: исходники этой пробы + `GcParse` (существующий tracked парсер),
  команды выше; первичные трассы, TSV журналов парсера, `analyze_b11.py` и полная
  таблица событий (`analysis-b11.json`: каждый Start/Triggered с idx, rel_ms,
  фазой и статусом ассоциации) — под evidence root шага B11
  (`.pdca/issues-110-111/rv3/b11/`, журналы wrapper — в `logs/` того же rv3).
