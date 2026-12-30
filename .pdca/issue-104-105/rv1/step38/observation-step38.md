# Observation — Step 38: затраты completed и pending `await` (#105, await-cost срез)

Статус документа: DO-свидетельство шага 38 для независимого CHECK
(`105-AWAIT-COST-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются (план прямо разрешает DO выбрать средства
учёта, CHECK — доказательство).

Критерии — `.pdca/issue-104-105/rv1/plan-step38-boundary.md`
(sha256 `f51a308e373e05c5d76349c88692f614ee458ffb561a72aa56c13ed6d685c66f`):
`105-AWAIT-COST-1` (обе серии исполняют сгенерированный из реального
Kolt путь с одинаковым вычислением и проверенным результатом;
completed Task без suspension, pending Task подтверждённо
приостанавливает корутину и доставляет результат прямым
CLR → native resume), `105-AWAIT-COST-2` (наблюдённые аллокации на
операцию и отдельно добавленный вклад await/interop с разделением
managed/native там, где наблюдаемо; база — получение Task без await
при сопоставимом режиме fixture; несопоставимые итоги не
вычитаются), `105-AWAIT-COST-3` (rooted handles на операцию и
наблюдённый пик живых handles; вызовы через ABI на операцию по
направлениям native→managed и managed→native, единица — вход в
межъязыковой вызов, обычный возврат новым вызовом не считается;
opaque tokens отдельно от rooted handles).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `3d3f70aeffffb5a791ba7bd175c7a718d532781f`, ветка
`experiment/104-105-native-async`; шаг 37 закрыт (`N=37/r=1/n=1/3`,
принято только перекрытие доставок двух независимых Task в двух
наблюдённых прогонах; не доказывает общую потокобезопасность,
ABA-безопасность или поведение при перекрытии с forced GC) и не
переоткрывается. Для замера используются уже принятые успешные
completed (`fastcompleted`) и pending (`after`) пути того же
сгенерированного артефакта, а не результаты шага 37 как численный
baseline. Полный #105 остаётся открытым; порога ускорения или
экономии нет; ABA/GC-overlap/миграция/смешанный синхронный прототип
этим шагом не засчитываются.

## 1. Один сгенерированный путь, два режима Task (105-AWAIT-COST-1)

Компилятор `compiler/kolt_cost_native.py` (sha256
`7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d`) —
байт-в-байт принятый компилятор шага 37; мост `bridge/bridge.c`
(sha256 `b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490`)
— байт-в-байт принятый мост шага 37. Исходник
`samples/migrationawait.kolt` (sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`):
`readValue(seed)` получает `Reader.ReadAsync()`, делает
`task.await()`, возвращает `seed + value`; `caller(seed)` —
whole-return tail call; `obtainTask()` — Task-only форма.
Capability (`build/costawait-capability.json`): `readValue`
directAwait/canSuspend=true, `caller` propagated=true,
`obtainTask`=false.

Сборка (каждая стадия — отдельный лог с argv/exit в `logs/`):
pre-IR `build/migrationawait.ll` sha256
`541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b`
(байт-в-байт как у принятого шага 37) → `opt -passes=verify` →
legacy `opt -coro-early -coro-split -coro-elide -coro-cleanup` →
lowered IR (`.resume/.destroy/.cleanup` обеих frame) →
verify → `llc -O0 -mtriple=x86_64-pc-linux-gnu` → gcc link с
мостом в `build/libcostawait.so` (sha256
`6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32` —
тот же хэш, что у принятой `libmultiawait.so` шага 37: детерминированная
сборка из тех же входов; warning DT_TEXTREL — неблокирующее
наблюдение всех принятых шагов). Метаданные декларации
`Reader.ReadAsync(): Task<int>` сверены инспектором на
`System.Reflection.Metadata` для completed/pending/cancel fixture
и шага 24: разрешённая идентичность одна (`Task`1`/
`System.Threading.Tasks`, generic I4; `logs/metadata-blob-compare.log`,
`all_resolved_equal=True`); descriptor из completed-сборки;
поддельный и отсутствующий descriptor — отклонения exit 1 (§6).

Канонические однооперационные трассы на той же библиотеке
(принятый `host/Program.cs` шага 37 байт-в-байт, sha256
`00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0`):

- **Completed** (`logs/run-fastcompleted-001.log`, exit 0):
  задача создана внутри generated-вызова уже
  `completed=True status=RanToCompletion`; ровно по одному
  read/is_completed/result/release; `bridgeRegister=0 claim=0`;
  извлечение `result=35` тем же handle; `RESULT=OK … result=42`.
  Приостановки нет: coro-ramp завершается синхронно, trampoline и
  регистрации продолжения не происходит.
- **Pending** (`logs/run-after-seed7.log`, exit 0): задача
  `completed=False status=WaitingForActivation`; одна регистрация
  продолжения; `CORO_PROBE_BEFORE` на loop-owner A; подтверждённый
  yield + ack (`HOST_ACK_RETURN` строго до
  `HOST_COMPLETING_GATE`), 3 loop-диспатча при ещё pending Task;
  только затем gate завершает Task значением 35, фактическое CLR
  continuation на pool-потоке входит в native trampoline и
  возобновляет ту же frame ровно один раз (`claim=1 resume_count=1
  origin=1`); resume-сегмент извлекает 35 того же handle,
  прибавляет seed из frame: `RESULT=OK mode=after result=42`.
  Это genuinely pending direct-resume путь: suspend подтверждён
  до completion, resume доставлен прямым вызовом
  `CLR continuation → @kolt_resume_token`, без libuv wakeup,
  polling, синхронного ожидания или выделенного ожидающего потока.
- **Obtain** (`logs/run-obtain-001.log`, exit 0): только
  `read_async`, без query/extract/token/регистрации.

Одинаковое вычисление и результат в обеих сериях: `seed=7`,
`35` из того же Task, которое создал generated-вызов, сумма
`42` в native коде; каждая измеренная операция проверяет
`token_result == seed+35` до подтверждения (§3).

## 2. Граница операции и измерительная конструкция

**Граница операции** — от входа в generated-вызов
(`caller`/`obtainTask`) до завершения cleanup этой операции:
для await-режимов — destroy child+parent frame ровно один раз
каждым и `token_release` ровно один раз с результатом 1, таблица
rooted handles пуста; для obtain — внутренний release хоста
ровно один раз с результатом 1. Знаменатель — только подтверждённые
успешно завершённые операции (все проверки внутри операции
пройдены); неподтверждённые операции в знаменатель не входят и
фиксируются как failures процесса.

**Тихий cost-хост** (`costhost/Program.cs` sha256
`5889fd4a49f8e722c22de65e47de177e21c0131e0a41e6bbcc98dff302998fb9`)
исполняет тот же сгенерированный путь и тот же мост, но callback’и
только обновляют счётчики: ни одного `Console.*` в callback’ах и
в цикле операций (проверено verifier’ом по исходнику); весь вывод —
после снимков. Мост (принятый бинарь) по-прежнему печатает
`BRIDGE_ENTER/EXIT` с `fflush` на каждый вход/выход в callback —
это native-инструментация, её временная стоимость здесь не
измеряется (критерии шага — аллокации/handles/пересечения, не
время), managed-аллокаций она не создаёт; stdio-буфер выделяется
при первых warmup-вызовах, т.е. до снимка, и в дельту не попадает.
Аллокации печатающего канонического хоста (строковая
интерполяция на каждый callback) в эти числа намеренно не входят:
это разница измерительной обвязки, см. §5.

**Почему одна операция на свежий процесс.** Первая конструкция —
повторные операции в одном процессе (200 warmup + 5×1000) —
сохранена как dev-неудача (`logs/first-failed-loop/`): принятый
мост рассчитан на один цикл token/handle на процесс (предел,
записанный уже в шаге 28). Наблюдаемо: completed-серия ровно
500/1000 успешных `token_release` на батч (переиспользование
адреса токена упирается в одиночный `g_released_token` guard —
токен не освобождается), pending-серия после исчерпания
128-записного ownership-реестра получает
`OWNERSHIP_RESUME_UNKNOWN note=no_control_record` и отказы resume
(4950 неподтверждённых операций, рост живых handles). Это пределы
принятой прототипной обвязки, а не свойства измеряемого пути;
поэтому финальный замер: **ровно одна измеренная операция на
свежий процесс**, 200 процессов на серию. Прогрев внутри процесса
не потребляет token-цикл: 30 obtain-операций (generated
`obtainTask` + внутренний release) + прямые вызовы managed
callback’ов с handle 0 + dummy `ContinueWith` на хостовой задаче +
null-token проба trampoline (ownership gate отказывает по значению
указателя до дереференции — канонический retired-путь). Снимок
`GC.GetTotalAllocatedBytes(true)` (процессный точный счётчик;
Context7 `/dotnet/runtime` консультировался до кода) берётся после
прогрева, операция исполняется, снимок повторяется; idle-дельта
двух подряд снимков на пустом месте — 0 байт в 778 из 800
процессов и 80..4200 байт в остальных 22 (поле
`idleSnapshotDeltaBytes` в каждой серии; фоновые аллокации
рантайма между снимками — тот же фон, что объясняет единичные
выбросы серий в §5). Компиляция,
startup, прогрев и шестчёрка snapshot-getter’ов моста между
батчами исключены из знаменателя и из дельты.

## 3. Managed-аллокации на операцию и добавленный вклад await (105-AWAIT-COST-2)

Процессная точная дельта на одну подтверждённую операцию
(200 процессов на серию; `logs/cost-runs/`, сводка
`logs/cost-summary.log`):

| серия | распределение байт/операцию | медиана | среднее |
|---|---|---|---|
| await-completed | 120 ×200 | **120** | 120.000 |
| obtain-completed (база) | 120 ×197, 208, 376, 472 по одному | **120** | 123.480 |
| await-pending | 392 ×194, 368 ×4, 456, 608 по одному | **392** | 392.920 |
| obtain-pending (база) | 144 ×199, 560 ×1 | **144** | 146.080 |

**Добавленный вклад await/interop** (await минус сопоставимый
obtain-only на том же fixture; вычитаются только парные серии
одного хоста, одной библиотеки, одной границы операции):

- completed: медиана **0 байт** (120 − 120); по средним -3.480
  байта (шум трёх выбросов в obtain-серии, см. §5). На уровне
  серии в целом completed-путь не добавляет наблюдаемых managed
  байт поверх obtain; из медианной разницы 0 не следует, что
  отдельные callback’и completed-пути (is_completed/result/release
  поверх obtain) по отдельности аллокационно нулевые — сегментарного
  замера отдельных callback’ов нет (corrective n=3, см. ниже).
- pending: медиана **248 байт** (392 − 144); по средним 246.840
  байта. Несопоставимые итоги (completed минус pending или
  obtain-completed минус obtain-pending как «вклад») не вычитаются
  и не интерпретируются.

Разнесение внутри 248 байт: obtain-pending (144) — создание
TCS/Task fixture’а и запись адаптера (Entry + GCHandle-запись);
добавленные 248 — регистрация продолжения и resume-сегмент как
целое. Отдельного наблюдения внутри этих 248 (closure/delegate/
continuation-Task против работы resume-callback’ов) точный
процессный счётчик не даёт — это ненаблюдаемая подчасть, а не
ноль, и записывать её нулём нельзя. Это не та же группа вызовов,
что на completed-пути: в pending-трассе `is_completed` исполняется
**до** yield, а после resume generated-сегмент выполняет другую
группу — `is_canceled`, `is_faulted`, `result`, `release`
(`logs/cost-runs/cost-await-pending-000.log`, строки is_canceled/
is_faulted/result/release после CORO_PROBE_AFTER; всего
native→managed в pending 7 против 4 у completed, §4). Процессный
точный счётчик аллокации этой группы не выделяет, поэтому
completed-медиана 0 поверх obtain не доказывает нулевые аллокации
pending resume-callback’ов; их вклад остаётся внутри
ненаблюдаемых 248 Б как целое (corrective n=3 по ключу
`step38-await-cost-2/pending-callback-zero-attribution`;
прежняя формулировка снимка n=2 о косвенной бесплатности
отозвана, §9 и её пределы без изменений). Потоки: completed-аллокации — только на
loop-потоке; pending-аллокации включают pool-поток продолжения
(процессный счётчик их видит; поточный
`GetAllocatedBytesForCurrentThread` здесь не использовался).

## 4. Native-аллокации, handles, токены, пересечения ABI (105-AWAIT-COST-3)

**Native (запрошенные байты malloc/calloc на операцию)** —
наблюдаемо по дизассемблированию (§6 verifier):

- await-обеих серий: opaque token `calloc(1, 88)` ×1 = **88 байт**
  + child-frame `malloc(40)` + parent-frame `malloc(32)` =
  **160 байт запрошено на операцию**, освобождается при cleanup
  (destroy frame ×2, token_release ×1); в obtain-сериях — 0
  (токена и frame нет). Реестры моста (live/retired/ownership,
  по 128 записей) — статические массивы, на операцию heap не
  выделяют. Не наблюдалось и потому не записывается нулём:
  usable-size/округление аллокатора сверх запрошенных 160 байт,
  native-аллокации рантайма (JIT-воркспейс, threadpool), размер
  stdio-буфера (выделяется на прогреве, до снимка).

**Rooted handles:** во всех четырёх сериях создано ровно **1
rooted handle на операцию** (`allocRootsDelta=1`,
`releaseCountDelta=1` в каждом из 800 процессов; `GCHandle.Alloc`
в read-callback’е, освобождение generated-сегментом в await и
внутренним release в obtain ровно один раз); наблюдённый пик
одновременно живых — **1** во всех сериях (последовательные
операции, cleanup до следующей); в конце каждого процесса живых
нет (`liveRootsEnd=0`).

**Opaque tokens — отдельно:** `token_create` 1/операцию в обеих
await-сериях и 0 в obtain; токен — native-указатель на структуру
в мосте, rooted handle он не является и в счёт handles не входит.
Токен всех await-операций создан generated-обёрткой до ramp’а и
освобождён ровно один раз в cleanup (в completed-пути — без
claim’а: `claim=0`, как в канонической трассе).

**ABI-пересечения на операцию** (единица — вход в межъязыковой
вызов; обычный возврат не считается; числа — дельты bridge-
счётчиков и счётчиков хоста, одинаковы во всех 200 процессах
каждой серии):

| направление | await-completed | await-pending | obtain (обе) |
|---|---|---|---|
| native→managed (callback’и моста) | **4** (read, is_completed, result, release) | **7** (read, is_completed, register, is_canceled, is_faulted, result, release) | **1** (read) |
| managed→native, generated-путь | **1** (host→caller) | **2** (host→caller + CLR continuation→trampoline) | **1** (host→obtainTask) |
| managed→native, протокол хоста | 7 (last_token, token_result, coro_is_done, token_child, destroy×2, token_release) | 9 (last_token, token_done, ack_yield, token_result, token_claim, token_child, destroy×2, token_release) | 0 |
| итого managed→native | 8 | 11 | 1 |

Подсчёт вызовов не выдаётся за трассу внутренних CLR-переходов:
внутри managed-стороны (например, переходы `Task.Result`/
continuation-машинерии) пересечений здесь не считается; заявлены
только наблюдаемые входы через мост/trampoline.

**Покрытие потоков:** completed — все 4 callback’а на loop-потоке
(`cbOnPoolThreadDelta=0`, 200/200). Pending — read/is_completed/
register на dedicated loop-owner A (3), resume-callback’и
(is_canceled/is_faulted/result/release) на CLR pool-потоке (4 —
`cbOnPoolThreadDelta=4`, 200/200); continuation-лямбда на том же
pool-потоке, что и resume-сегмент. TID продолжения внутри тихого
хоста не печатается; off-loop факт держат pool-дельты и
каноническая трасса той же библиотеки (`afterTid != aTid`,
`a_alive=1`). Obtain — 1 callback на loop-потоке.

## 5. Разброс, обвязка, ненаблюдаемое

- Разброс почти вырожден: completed-обе и obtain-pending —
  константа (120/144) во всех процессах, кроме единичных выбросов
  obtain-pending (560 ×1) и obtain-completed (208/376/472 по
  одному процессу из 200). Pending: мода 392 (194/200), ниже 368
  (×4), выше 456/608 (по одному) — выбросы приписываются первому
  использованию pool-инфраструктуры/tiered-JIT в процессе и не
  разлагаются дальше; на медиану и на вывод о 248 они не влияют
  (среднее pending-вклада 246.840 против медианы 248).
- Влияние обвязки: тихий хост добавляет на операцию только
  счётчики и словарные операции адаптера (входят одинаково в
  await и obtain); печатающий канонический хост добавлял бы
  managed-строки на каждый callback — его аллокации здесь не
  измерены и не равны нулю, они вне конструкции замера. Bridge
  `printf`+`fflush` — временная, не аллокационная часть
  инструментации (native stdio; буфер — до снимка).
- Ненаблюдаемо (явно не ноль): под-разнесение 248 байт внутри
  pending-вклада; native-округление аллокатора сверх
  запрошенных 160 байт; native-составляющая рантайма; время
  (не измерялось, порога нет). Startup/компиляция/JIT прогрева
  исключены снимком после прогрева; первая tiered-JIT компиляция
  лямбды продолжения в измеряемой операции остаётся возможной
  составляющей единичных выбросов pending-серии.

## 6. Пробы, сохранённые неудачи, среда, совместимость

- Отклонения: поддельный descriptor (generic-arg `08→09`) и
  отсутствие descriptor’а — compile exit 1 без выходного файла
  (`logs/unsupported-summary.log`, 2/2).
- Первая in-process loop-конструкция (200 warmup + 5×1000)
  сохранена в `logs/first-failed-loop/` и диагностирована в §2
  (completed: `bridgeTokenReleaseDelta=500` на батч; pending:
  `OWNERSHIP_RESUME_UNKNOWN` ×4950) — кандидат-путь при этом не
  менялся, менялась только измерительная конструкция хоста.
  Smoke одиночных процессов по всем четырём режимам — exit 0 до
  полного runner’а.
- Verifier: первый проход 66/71 (снимок
  `logs/first-failed/verify-step38-firstpass.log`): дефекты только
  verifier’а и отчёта — cmpxchg считался по комментариям, окно
  дизассемблирования token_create было коротко,
  `continuationEnterDelta` искался в BATCH вместо SERIES,
  unicode-минус в числе отчёта, и idle-дельта ошибочно
  предполагалась нулём везде (фактически 778/800 нулей, см. §2);
  второй проход 66/70 с тем же idle-утверждением (снимок
  `verify-step38-secondpass.log`). Кандидат при исправлениях
  verifier’а/отчёта не менялся; финальный — 71/71 PASS
  (`logs/verify-step38.log`, построчные PASS — в
  `logs/verify-step38-stdout.log`).
- Среда: pinned user-local LLVM 14.0.0 абсолютными путями с
  `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (caveat сохранён: извлечённым `opt`/`llvm-config` нужен этот
  loader-путь; собственным бинарникам допустим rpath), dotnet
  10.0.401, gcc (версии — `logs/env-*.log`), target
  `x86_64-pc-linux-gnu`. Новых внешних зависимостей,
  provisioning, sudo, загрузок нет. Context7 (`/dotnet/runtime`)
  консультировался до кода по точным аллокационным счётчикам;
  codegraph консультировался первым по существующим C#-символам
  (production frontend не тронут и маршрутом не является;
  прототип под `.pdca/` в индекс не входит — факты сверены
  чтением, компилятором и дизассемблированием).
- Совместимость (backward-compatible): `logs/compat-step38.log` и
  `logs/task-start-compat-step38.log` PASS — tracked-дельта
  только под `.pdca/` (статус + step38); кумулятивно от
  task-start `a35bd10c…` изменений существующих тестов/production
  нет. Принятые артефакты шагов 24–37 hash-checked неизменны
  (runner pins + verifier §1). Production compiler/frontend/
  backend/stdlib, штатная сборка и существующие тесты не
  изменялись.

## 7. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step38/run_step38.py       # exit 0 failures=[]; canonical + 800 cost processes (200/mode) + 2 probes
python3 .pdca/issue-104-105/rv1/step38/collect_compat38.py # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step38/verify_step38.py     # exit 0 (logs/verify-step38.log)
```

## 8. Пределы и не-заявки

- Измерен только принятый прототипный маршрут (generated LLVM
  coro IR + native мост + managed адаптер) на одной машине и
  одном рантайме; числа не обобщаются за пределы стенда и не
  являются оценкой production-compiler или штатного await.
- По одной операции на процесс — следствие принятого предела
  моста (один token-цикл на процесс); конкурентные операции,
  ABA при переиспользовании адреса токена и поведение при
  перекрытии с forced GC этим шагом не проверяются и не
  заявляются (шаги 35–37 их пределы сохраняют).
- Время операций не измерялось; выводов о скорости/экономии
  времени нет. Вклад pending (248) относится к одной
  последовательной операции с подтверждённым yield и gate на
  loop-owner’е; иные порядки completion (раннее/inline) не
  измерялись. Миграция A→B как свойство здесь не заявляется:
  pool-поток продолжения — покрытие, а не миграционное
  доказательство. Mixed-синхронный прототип не измерялся.
  Полный #105 остаётся открытым.

## 9. Вывод об осуществимости и оставшаяся compiler/runtime-работа (105-E3; corrective n=2)

Этот раздел — обязательный вывод сравнительного отчёта по `105-E3`
(`plan-step38-boundary.md:17`, `plan-r1.md:70`), добавленный
коррекцией n=2 после CHECK `not accepted` по ключу
`step38-e3-feasibility-and-remaining-work`
(`check-report-step38-r1.md`); замеры §§1–5 при этом не менялись
и не пере запускались, а пределы формулировок CHECK сохранены
дословно по смыслу: **+248 Б — разница процессных медиан, а не
отдельный замер continuation или resume-callback’ов; медианная
разница 0 Б на completed не доказывает нулевые аллокации
отдельных callback’ов на pending**.

**Вывод об осуществимости (на этом стенде).** Оба пути
осуществимы на принятом прототипном маршруте с малыми
добавленными затратами относительно получения того же Task без
await: completed fast path не добавляет наблюдаемых managed
аллокаций поверх obtain (медианы 120 против 120 Б; по средним
−3.480 Б — шум единичных выбросов obtain-серии), а его native
цена — token+frame’ы coro-обёртки, 160 запрошенных байт на
операцию; pending direct-resume путь добавляет медианно +248 Б
managed (392 против 144 Б; по средним 246.840 Б) при тех же 160
native запрошенных байтах, 7 native→managed входах против 4 у
completed и одном дополнительном managed→native входе
(continuation→trampoline) на generated-пути. Иными словами,
прямой механизм (без suspension при уже завершённом Task и с
одной приостановкой/resume при pending) не требует ни
блокирующего ожидания, ни polling, ни выделенного потока, а
его аллокационная цена на этом стенде — сотня-другая байт
managed и 160 байт native на операцию, что не является
препятствием осуществимости; препятствием для многократного
использования в одном процессе является не цена, а жизненный
цикл токена (см. работу 1 ниже).

**Что именно измерено и что из этого не следует.** Медиана 0 Б
на completed — это разница процессных медиан двух серий, а не
доказательство того, что каждый из callback’ов
is_completed/result/release в отдельности аллокационно нулевой
на pending (отдельного сегментарного замера callback’ов нет;
те же callback’и в pending входят в состав непокрытых разложением
248 Б). Равно +248 Б не атрибутируется здесь изолированно
continuation-лямбде: между снимками лежат регистрация
(`ContinueWith` + closure + continuation-Task), работа pool-
потока и resume-callback’и; процессный точный счётчик видит
сумму, а не части. Native 160 Б — запрошенные байты
malloc/calloc по дизассемблированию, без округления аллокатора.

**Оставшаяся compiler/runtime-работа** (в порядке наблюдаемых
ограничений этого стенда, а не новых измерений):

1. **Жизненный цикл токена при повторных операциях** —
   блокирующая для многократного использования работа:
   однопроцессные циклы упираются в `g_released_token` (адресное
   переиспользование) и 128-записные реестры моста
   (`logs/first-failed-loop/`). Нужны ABA-безопасная идентичность
   токена и реестры с удалением/ротацией записей; без этого
   маршрут остаётся «один token-цикл на процесс».
2. **Completed-специализация без token/frame’ов** — compiler
   работа: ветвь completed сейчас платит token calloc 88 +
   две frame-аллокации (72) и 7 протокольных managed→native
   входов хоста (getters/destroy/token_release) только затем,
   что вход оформлен как coro-ramp. Лёгкая non-coro форма
   извлечения (как plain-caller шага 27) устранила бы до
   160 native запрошенных байт/операцию и большую часть
   протокольных пересечений на completed-пути; решение о двух
   формах входа — compiler/runtime дизайн, здесь не принятое.
3. **Дешёвая регистрация продолжения** — runtime работа:
   непокрытый разложением вклад pending (+248 Б медиана) нельзя
   сократить адресно, пока не измерены сегменты; следующий
   измерительный шаг (не этот) — поточные/сегментные счётчики
   вокруг registration и resume, затем кандидаты: переиспользуемое
   continuation-состояние, меньше closure/Task-аллокаций.
4. **Сокращение resume-запросов** — compiler работа: pending
   resume делает is_canceled + is_faulted + result (3 входа)
   до извлечения; один статусный запрос с enum-исходом снял бы
   до 2 native→managed пересечений на операцию.
5. **Протокольные пересечения хоста** (completed 7, pending 9
   managed→native на операцию) — стоимость прототипной
   наблюдаемости (token getters, is_done, destroys), а не
   семантики await; production runtime не должна нуждаться в
   этой форме на каждую операцию.
6. **Обобщение за пределы стенда** остаётся неизмеренным:
   раннее/inline completion, конкурентные операции, перекрытие
   с forced GC, пути ошибки/отмены по стоимости, время
   (порога скорости нет и не вводился), mixed-синхронный
   прототип. Эти пункты — пределы применимости вывода выше,
   а не нулевые значения.

Итоговая формулировка для `105-E3`: на измеренном стенде
completed и pending пути осуществимы с малыми добавленными
затратами (completed: +0 медианных managed байт и 160 native
запрошенных байт на операцию поверх obtain; pending: +248
медианных managed байт и те же 160 native байт), а оставшаяся
работа — жизненный цикл/переиспользование токена, лёгкая
completed-форма без token/frame’ов, сегментарно обоснованное
сокращение регистрации продолжения и снятие протокольных
пересечений хоста; скорость, конкурентность и GC-перекрытие
этим выводом не заявляются.
