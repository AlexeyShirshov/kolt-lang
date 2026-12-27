# Observation — Step 39: повторные циклы pending `await` в одном процессе (#105, repeat-cycles срез)

Статус документа: DO-свидетельство шага 39 для независимого CHECK
(`105-REPEAT-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step39-boundary.md`
(sha256 `88f7baaeebbcb723f485c7a5bd228a7f0dc6779886f54784f52925bf59841254`):
`105-REPEAT-1` (серия проходит прежнюю границу в 128 завершённых
операций в одном процессе; каждый цикл — реальный pending Task,
suspension, подтверждённый yield, после него CLR continuation
через native C ABI trampoline возобновляет ту же сгенерированную
frame ровно один раз; один проверенный результат на операцию),
`105-REPEAT-2` (каждый цикл освобождает свои frame, rooted handle
и ресурсы операции после последнего использования; рабочие записи
завершённых операций не накапливаются как активные; сохраняемые
служебные данные и границы хранения указаны отдельно; одно
увеличение лимита не считается исправлением жизненного цикла),
`105-REPEAT-3` (идентичность завершённой операции не даёт доступа
к следующей живой операции и не позволяет её возобновить или
завершить; без принудительного совпадения адресов или обращения
к освобождённой памяти; вывод ограничен проверенной
последовательностью, не ABA-доказательство).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `d6c0b47909e047f61903e8e554a44ae569c56eae`, ветка
`experiment/104-105-native-async`; шаг 38 закрыт (`N=38/r=1/n=3/3`,
принят только await-cost срез с одной операцией на свежий процесс;
попытка серии внутри процесса выявила предел жизненного цикла
bridge включая исчерпание 128-записного реестра на pending-пути)
и не переоткрывается. Полный #105 остаётся открытым.

## 1. Протокол идентичности и жизненного цикла токена (выбор DO)

Компилятор и сгенерированный IR не менялись (см. §2); меняется
только жизненный цикл токена в изолированном мосте шага 39
(`bridge/bridge.c` sha256
`12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a`;
патч записан скриптом `patch_bridge39.py` от принятого моста
шага 38 sha256 `b855b9cd…158d7490`):

- **Хранилище токенов — фиксированный пул из 8 слотов** по 88 байт
  (704 байта статической служебной памяти моста), выдача
  round-robin, каждый слот зануляется при создании. Никакого
  per-operation heap-токена (`calloc` в `token_create` удалён);
  frame корутин по-прежнему malloc/free на операцию.
- **Поколение на операцию:** глобальный счётчик созданий; каждое
  создание получает следующее поколение, записываемое в поле
  токена +84 (бывшее padding-поле; layout остаётся 88 байт —
  `_Static_assert`, сгенерированные смещения +0..+80 не тронуты)
  и в записи реестров.
- **Live-записи** (pointer+generation) удаляются при release.
  **Retired-снимки** (pointer, claim, result, generation) живут в
  ограниченном FIFO-кольце из 8 записей: девятая различная
  завершённая операция вытесняет самую старую, а повторное
  создание слота удаляет его retired-запись. **Ownership-записи**
  шага 36 ограничены 8 слотами (одна запись на pointer value
  слота), сбрасываются в OPEN с новым поколением при повторной
  выдаче слота и после release остаются только скалярным
  состоянием слота; **активные** ownership-записи (OPEN/HELD)
  считаются отдельно от удержанных.
- **Release без singleton-guard:** прежний одиночный
  `g_released_token` удалён. `kolt_clr_token_release` решает по
  live-реестру значением указателя до любой разыменования:
  не-live токен (уже освобождённый, прежний, неизвестный) —
  no-op `ret=0 note=not_live_no_deref`, не-live токен никогда не
  разыменовывается. Это снимает обе наблюдавшиеся в шаге 38
  причины отказа: адресное переиспользование больше не блокирует
  release, а записи ownership/live больше не исчерпываются
  числом завершённых операций.
- Следствие для соседних токенов: последовательные операции
  всегда имеют **различные pointer value и поколения** в пределах
  пула; предшествующий токен при этом гарантированно в retired-
  кольце в момент следующей операции. Pointer value, повторно
  выданный через 8 созданий, является новым живым токеном по
  pointer-value идентичности — именно поэтому никакой
  конкурентной ABA-безопасности не заявляется (§5, §8).

Границы сохраняемых служебных данных моста, независимые от числа
циклов: пул 8×88 Б, live-записи ≤8, retired-кольцо 8 записей,
ownership-записи ≤8. Это не «поднятие лимита 128»: записи
завершённых операций удаляются из активных реестров при release,
а удержанное повторное использование ограничено размером пула.

## 2. Один сгенерированный путь (тот же компилятор и IR)

Компилятор `compiler/kolt_repeat_native.py` (sha256
`7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d`)
— байт-в-байт принятый компилятор шагов 37/38. Исходник
`samples/migrationawait.kolt` (sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`)
тот же: `readValue(seed)` получает `Reader.ReadAsync()`, делает
`task.await()`, возвращает `seed + value`; `caller(seed)` —
whole-return tail call; `obtainTask()` — Task-only форма.

Pre-IR `build/migrationawait.ll` sha256
`541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b`
— байт-в-байт принятый pre-IR шага 38 (runner сверяет пин).
Lowered IR sha256
`0ae05f3c3f57c6ccc46fe15b9b7fb181002bfdbbf592de61d687b54968af8733`
отличается от шага 38 ровно одной строкой — `ModuleID` с путём
каталога шага 39 (verifier сравнивает остальные строки);
`librepeat.so` sha256
`e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3`
собран из того же объекта с новым мостом (`gcc -O2 -std=c11
-Wall -Wextra -Werror` exit 0; warning DT_TEXTREL — сохранённое
неблокирующее наблюдение всех принятых шагов).

Канонические контроли на той же новой библиотеке (принятый
`host/Program.cs` шага 38 байт-в-байт, sha256
`00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0`):

- **Completed** (`logs/run-fastcompleted-001.log`, exit 0):
  `RESULT=OK mode=fastcompleted result=42 … bridgeRegister=0
  claim=0 destroys=2 tokenRelease=1/0 retiredResume=
  retiredAck=-2147483648 retiredClaim=0`.
- **Pending** (`logs/run-after-seed7.log`, exit 0):
  `RESULT=OK mode=after result=42 … claim=1 origin=1
  resume_count=1 ack_result=-2147483647 destroys=2 tokenRelease=1/0
  retiredClaim=1 loopDispatched=3 … ownershipStateAfterResume=3`.
- **Obtain** (`logs/run-obtain-001.log`, exit 0): Task-only,
  только `read_async`, rooted handle освобождён хостом один раз.

Sequential-хост (`host-sequential/Program.cs` sha256
`2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23`)
— копия принятого канонического хоста с добавленным только
режимом `sequential` (патч записан `patch_host39.py`; сборка
против принятой cancel-фикстуры, которая предоставляет тот же
`CompletePending`; канонический `host/Program.cs` не тронут).
Режим отклоняет `cycles <= 128` на входе (usage exit 2).

## 3. Серия в одном процессе (105-REPEAT-1)

Две серии в отдельных свежих процессах, каждая — один процесс,
одна загрузка библиотеки (`HOST_LIB_LOADED` ровно один раз),
один loop-owner A для всех циклов, bridge между циклами не
перезапускается:

| серия | лог | exit | циклов | seedBase | pid в SEQ_BEGIN/SEQ_SUMMARY/RESULT |
|---|---|---|---|---|---|
| sequential-200 | `logs/run-sequential-200-seed7.log` | 0 | 200 | 7 | 772135 (один и тот же) |
| sequential-140 | `logs/run-sequential-140-seed1000.log` | 0 | 140 | 1000 | 772147 (один и тот же) |

Каждый цикл (строки `SEQ_CYCLE_OK` в логах, по одному на цикл,
порядок и нумерация непрерывны 1..N):

- generated `caller(seed)` на A вызывает
  `Reader.ReadAsync()` — новый реальный pending `Task<int>`
  фикстуры (invocation/taskId цикла = номер цикла);
  `SEQ_YIELD` фиксирует `WaitingForActivation`, outcome/acked/
  done/claim = 0/0/0/0, parent/child frame не done,
  `probe_before` seq=1 на TID потока A, одна регистрация
  продолжения, живой/active токен ровно один.
- Предшествующий probe (§5), затем `ack` до gate
  (`ack_result=-2147483647`, acked=1, outcome/claim ещё 0) —
  подтверждённый yield строго до completion.
- Один loop-диспатч на A при ещё pending Task, затем gate
  `CompletePending(35)` ret=1 того же Task.
- Фактическое CLR continuation на pool-потоке входит в native
  trampoline; та же frame возобновляется ровно один раз
  (`probe_after` seq=1, afterTid = continuationOsTid ≠ A,
  claim=1/resume_count=1/origin=1); resume-сегмент извлекает 35
  того же handle и прибавляет seed цикла из frame: результат
  `seed+35` различен по циклам (7+35 … 206+35; 1000+35 …
  1139+35) и проверяется хостом до cleanup. Это прямой
  `CLR continuation → @kolt_resume_token` без ожидания, polling,
  libuv wakeup или Kolt scheduler.
- Дельты моста на цикл ровно 1/1/1/1/1/1/1 (read/is_completed/
  register/is_canceled/is_faulted/result/release-callback),
  fault/cancel code дельты 0; `TASK_RESULT_EXTRACT` и
  `CONTINUATION_REGISTERED` по одному на цикл.

Итого на серию: `TOKEN_CREATE`/`TOKEN_RELEASE ret=1` по одному
на цикл (200/200 и 140/140), поколения 1..N без пропусков,
pointer values — ровно 8 различных значений пула со stride 88
байт и повторением слота каждые 8 созданий (проверяется
verifier’ом), `OWNERSHIP_RESUME_UNKNOWN note=no_control_record`
— 0 раз (симптом исчерпания шага 38 отсутствует; встречающиеся
`OWNERSHIP_RESUME_UNKNOWN` на retired-probe — ветка
`retired_without_close` штатного отказа, §5).

## 4. Очистка каждого цикла и учёт удержанного (105-REPEAT-2)

После последнего использования результата, на loop-owner A,
до следующего цикла (`SEQ_CLEANUP` на каждый цикл):

- destroy child frame и parent frame — ровно по одному разу
  (повтор guarded и не выполняется);
- `token_release` — первый 1, второй 0 (`note=not_live_no_deref`,
  без разыменования);
- retired-probe того же цикла: resume/ack = INT_MIN (stage 10),
  retired claim snapshot = 1;
- rooted handle: generated resume-сегмент уже освободил его один
  раз; второй `ReleaseHandle` хоста = 0, таблица пуста;
- границы цикла по счётчикам моста: `liveTokens=0`,
  `ownershipActive=0`, `liveRoots=0` — в 200/200 и 140/140 циклах
  (`SEQ_CYCLE_OK … liveAfter=0 ownershipActiveAfter=0`).

Managed-ссылки цикла не удерживаются: запись таблицы удалена при
release handle, локальные снимки Task/Entry хоста сбрасываются в
конце цикла, список продолжений sequential-режима не накапливает
Task continuation-объекты (регистрация удерживается антецедентом
до исполнения, цикл ждёт своё continuation до сброса ссылок);
фикстура перезаписывает `_pending`/`_lastTask` следующим
`ReadAsync`. Момент фактической GC-сборки завершённых
Task/TCS-объектов не заявляется и не требуется критерием:
заявлено отсутствие удерживаемых хостом/фикстурой ссылок рабочих
записей после цикла.

Отдельно удержанное служебное состояние моста (не рабочие записи
операций, границы — константы пула, §1): в конце каждой серии
`retiredRing=8`, `ownershipRetained=8`, `poolSlots=8`,
`liveTokens=0`, `ownershipActive=0`, `generationSeq=200|140`
(счётчик поколений — скаляр, не запись на операцию). Frame
каждого цикла освобождаются destroy (malloc памяти корутин
шагов 28+), токеновый слот возвращается пулу и зануляется при
следующей выдаче; rooted handle освобождается ровно один раз
generated-сегментом.

## 5. Отказ прежней идентичности во время следующей операции (105-REPEAT-3)

В каждом цикле после первого, **пока следующая операция жива и
ещё не получила ack** (т.е. после yield, до ack/gate), хост
предъявляет сохранённый opaque IntPtr предшествующего токена
только как значение (managed-код его не разыменовывает) и
поколение:

- `prevResume=-2147483648`, `prevAck=-2147483648` (stage 10,
  retired-отказ до разыменования токена);
- `prevRelease=0` (`note=not_live_no_deref`) — попытка завершить
  прежней идентичностью ничего не освобождает;
- `prevCloseForTeardown=3` (ownership-запись слота в DONE;
  попытка teardown прежней идентичности — no-op);
- `prevRetiredClaim=1`, наблюдаемое поколение = поколение
  предшественника, поколение текущей операции не изменено;
- текущая операция после всех проб нетронута: claim/outcome/
  acked = 0/0/0, frames не done, Task `WaitingForActivation`,
  live/active токенов ровно 1; затем она обычным путём
  проходит ack→gate→resume с собственным результатом (тот же
  `SEQ_CYCLE_OK`, §3).

Проб — 199 (серия-200) + 139 (серия-140), все с этими значениями
(строки `SEQ_PREV_PROBE`). Адреса не принуждались к совпадению:
pointer предшественника и текущей операции различны по
round-robin пула (stride 88 Б, поколения соседние), мост решает
по значению указателя в отдельных реестрах до разыменования в
`token_release`/ownership-gate; retired-путь trampoline/ack
не разыменовывает токен по построению сгенерированного кода
шагов 30+. Вывод ограничен этой последовательной
последовательностью: токен той же адресной ячейки через 8
созданий — новый живой токен, и поведение при конкурентном
предъявлении, ABA при переиспользовании адреса другой
аллокацией или перекрытии с forced GC этим шагом не проверялось
и не заявляется.

## 6. Пробы, сохранённые неудачи, среда, совместимость

- Отклонения: поддельный descriptor (`08→09`) и отсутствие
  descriptor’а — compile exit 1 без выходного файла
  (`logs/unsupported-summary.log`, 2/2); identity сверена
  инспектором по resolved TypeRef (`all_resolved_equal=True`).
- Первая неудачная попытка runner’а сохранена в
  `logs/first-failed/`: sequential-хост не собирался (CS0136 —
  имена локальных переменных вложенного блока конфликтовали с
  generic pending-кодом; фикстура pending не предоставляет
  `FaultPending` generic-веткам хоста) и control `nocall` был
  ошибочно запущен на coroutine-библиотеке (хост корректно
  сообщил, что plain-int `caller` там нет). Исправления —
  `fix_first_attempt39.py`: блок sequential обёрнут в локальную
  функцию `RunSequential()` (без переименований и изменений
  текста логов), SequentialHost переключён на принятую
  cancel-фикстуру с теми же defines, что host-cancel, run
  `nocall` удалён из runner’а (nocall — plain-int библиотека,
  свидетельство прошлых шагов на том же компиляторе). Мост при
  этих исправлениях не менялся (sha256 выше неизменен с первого
  успешного canonical-прогона).
- Вторая неудача сохранена в `logs/first-failed-seq/`: все 200
  циклов и 199 predecessor-probe фактически проходили, но
  пред-cleanup Expect хоста ошибочно требовал token-release
  дельту +1 до cleanup. Исправление `fix_bridge_delta39.py`
  (только ожидание в хосте; release считается в cleanup-Expect).
  Финальный runner exit 0, `failures=[]`
  (`logs/seq-summary.log`).
- Среда: pinned user-local LLVM 14.0.0 абсолютными путями с
  `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (caveat сохранён: извлечённым `opt`/`llvm-config` нужен этот
  loader-путь; собственным бинарникам допустим rpath), dotnet
  10.0.401, gcc 11.4.0, target `x86_64-pc-linux-gnu` (версии и
  sha256 инструментов — `logs/env-*.log`,
  `logs/env-tool-identity.log`). Новых .NET API поверх принятого
  хоста не добавлено (те же `NativeLibrary`/`GCHandle`/
  `Task.ContinueWith`/`ManualResetEventSlim`), поэтому отдельный
  Context7 не потребовался; production C# не затронут и не
  является маршрутом, прототип под `.pdca/` в production-индекс
  не входит — факты сверены чтением принятого хоста,
  компилятором, дизассемблированием и трассами.
- Совместимость (backward-compatible): `logs/compat-step39.log`
  и `logs/task-start-compat-step39.log` PASS — tracked-дельта
  только под `.pdca/` (статус + step39); кумулятивно от
  task-start `a35bd10c…` изменений существующих
  тестов/production нет. Принятые артефакты шагов 24–38
  hash-checked неизменны (runner pins + verifier).

## 7. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step39/run_step39.py        # exit 0 failures=[]; canonical + sequential 200 + 140 + 2 probes
python3 .pdca/issue-104-105/rv1/step39/collect_compat39.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step39/verify_step39.py     # exit 0 (logs/verify-step39.log)
```

## 8. Пределы и не-заявки

- Измерена только принятая прототипная цепочка (generated LLVM
  coro IR того же компилятора + мост шага 39 + managed адаптер)
  на одной машине и одном рантайме; числа не обобщаются.
- Серии строго последовательны: одна живая операция за раз.
  Конкурентное переиспользование токена, конкурентная ABA при
  совпадении адреса, перекрытие callback с forced GC, миграция
  как свойство, раннее/inline completion этим шагом не
  проверяются и не заявляются (пределы шагов 35–37 сохранены на
  их собственных библиотеках).
- Повторные циклы completed fast path не засчитываются: canonical
  completed — одиночный контроль на новой библиотеке.
- Время операций не измерялось (порога скорости нет); смешанный
  синхронный прототип не измерялся. Создание токена при всех 8
  живых слотах возвращает NULL — вне последовательного объёма
  шага. Полный #105 остаётся открытым.

## 9. Corrective n=2: generation-aware граница (ключ `105-repeat3-stale-token-alias-on-natural-reuse`)

Recheck CHECK `not accepted` при n=1
(`check-report-step39-r2.md` sha256
`c1761eff7c4b0fe2811fd1cb5b8ef1b0b30087db467bae14252ffeaca605cc02`):
`105-REPEAT-1`/`105-REPEAT-2` met, `105-REPEAT-3` unmet —
подтверждённый дефект `105-repeat3-stale-token-alias-on-natural-reuse`
(первое подтверждение при n=1, исправлений ранее не было;
evidence round 1 попытку не потратил). Снимки n=1 сохранены до
правок (`n1-snapshots/manifest.log`); сохранённые n=1 трассы
round 1 в `logs/round1/` — сопоставимая регрессия вмешательства
на старом кандидате (библиотека `e6e04e0b…5cd3`).

Исправление (только изолированный прототип шага 39; патчи
`patch_bridge39_n2.py`/`fix_bridge_n2_include39.py`/
`patch_compiler39_n2.py`): host-предъявляемая opaque-идентичность
становится **generation-aware handle** `(generation<<3)|slot`
вместо сырого pool-pointer. `token_create` по-прежнему возвращает
struct-pointer для внутреннего generated-протокола;
`last_token` и register-forwarding предъявляют managed-коду
encoded handle. Сгенерированные `@kolt_resume_token`/
`@kolt_token_ack_yield` первым действием разрешают handle через
`kolt_clr_token_resolve_handle`: struct-pointer возвращается
только при exact совпадении поколения с живой записью; иначе —
`RESUME_TRACE stage=13` через `kolt_clr_token_stale_trace` и
INT_MIN **до** ownership/доступа к frame/полям токена.
Мостовые host-записи (все token-getters, `token_release`,
retired-claim/is_retired, ownership close/wait/state и
try/release-resume при handle-форме) валидируют предъявленное
поколение против записи слота до разыменования или изменения
состояния; generated-internal pointer-form после успешного
resolve работает как прежде. Новые идентичности: компилятор
`a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504`,
мост `f5a600811a0bb4bd960fcfe52781ae97880fe2eb57dc4894b5929fec65ace510`,
библиотека `7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666`,
pre-IR `09c0e30a…2284fd` отличается от шага 38 ровно на 20 строк
двух entry-прологов (verifier: confinement diff).

Post-fix targeted natural-reuse пробы
(`logs/round1-n2/`, runner `run_round1_probe39_n2.py` exit 0;
probe-хост обновлён `fix_probe_postfix39.py`, выполняется на
исправленной библиотеке): сохранённый handle цикла 1 (`0x8`,
gen 1, slot 0) на живом цикле 9 (`0x48`, gen 9, slot 0 —
natural reuse без форсирования) отказывается везде без
изменения состояния: resume/ack = INT_MIN stage=13
(outcome/acked/claim остались 0), release = 0 (liveTokens=1),
close = -1 (ownership OPEN), query generation=9≠1; во всех
шести процессах цикл 9 затем завершается штатно результатом
50 (seed1000-query: 1043), origin=1, `TASK_RESULT_WHILE_PENDING`
отсутствует. Основные серии перепроверены на исправленном
кандидате: canonical fastcompleted/after/obtain exit 0,
sequential 200 (seed 7) + 140 (seed 1000) exit 0 с прежним
per-cycle cleanup; predecessor/cleanup retired-refusal теперь
stage=13 (resolve) с тем же INT_MIN исходом. Пределы §8
сохраняются: вывод только о последовательной natural-reuse
последовательности, не о конкурентном ABA; генеральный
pointer-form внутренний протокол после resolve не заявляется
как внешняя граница.

## 10. Corrective fix 2 (n=3): read/query граница того же ключа

Recheck CHECK при n=2 (`check-report-step39-r3.md` sha256
`6a4abefda133bc22f8cc4e5eb373c5b07af925a39ed7c660be81028ea9c1d343`):
`105-REPEAT-1`/`105-REPEAT-2` met, `105-REPEAT-3` unmet
рекурренсом ключа `105-repeat3-stale-token-alias-on-natural-reuse` —
fix 1 закрыл state-changing вмешательство, но generation-query
по stale handle `0x8` возвращал поколение **9** новой живой
операции вместо отказа (read disclosure). Снимки n=2 сохранены
до правок (`n2-snapshots/manifest.log`).

Fix 2 (только мост; патч `patch_bridge39_n3.py`): generation
query для handle-формы возвращает поколение только при exact
совпадении с записью слота (live/retired/ownership), иначе -1;
`token_is_retired` handle-формы при несовпадении поколений
возвращает -1; stale-refusal трейсы ownership больше не печатают
record generation. Все остальные записи fix 1 неизменны;
компилятор/хосты неизменны. Новая библиотека
`b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987`,
мост `b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383`.

Comparable read-регрессия: сохранённые n=2 query-трейсы
(`logs/round1-n2/`: `savedGenObserved=9`, `isRetired=0` для
stale `0x8` при живом цикле 9) против post-fix targeted проб
(`logs/round1-n3/`, runner `run_round1_probe39_n3.py` exit 0):
stale handle gen1/slot0 (`0x8`) на живом gen9/slot0 (`0x48`)
теперь получает generation=-1, isRetired=-1, retiredClaim=-1,
ownershipState=-1 — ни текущего поколения, ни иного состояния
новой операции; resume/ack/release/close по-прежнему
отказываются без мутаций (INT_MIN stage13 / 0 / -1); все шесть
процессов завершают цикл 9 штатно (50; seed1000-query 1043).
Основные серии перепроверены на fix-2 библиотеке: canonical
контроли и sequential 200+140 exit 0, cleanup per-cycle и
stage=13 predecessor/cleanup отказы сохранены. Пределы §8/§9
сохраняются: только последовательная natural-reuse
последовательность, без конкурентного ABA.
