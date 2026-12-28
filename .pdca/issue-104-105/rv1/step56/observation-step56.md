# Observation — Step 56: прежние sentinel-значения в `before` и `inline` handoff (#105, early-payload срез)

Статус документа: DO-свидетельство шага 56 для независимого CHECK
(`105-EARLY-PAYLOAD-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step56-boundary.md`
(sha256 `af9b28f3738f6e2977394e96e03bd198f5953f8134674acf7e1900844fcbce4a`):
`105-EARLY-PAYLOAD-1` (в `before` реальный CLR continuation публикует
исход после регистрации, но до подтверждения yield; в `inline` тот же
Task, исходно наблюдавшийся pending, даёт inline completion внутри ещё
не вернувшегося вызова регистрации; прямой native trampoline принимает
исход, не возобновляя активную frame; события связывают Task и token с
границами регистрации, публикацией и фактическим acknowledgement и
отличают inline от completed fast path и от callback другого потока
между метками регистрации),
`105-EARLY-PAYLOAD-2` (в каждом из четырёх сочетаний после
подтверждённого yield единый синхронизированный claim приводит к одному
resume той же сгенерированной frame; продолжение использует сохранённое
состояние и результат Task; native caller получает ожидаемое крайнее
значение с исходом success на границе нативного результата, без потери
пробуждения или повторной доставки),
`105-EARLY-PAYLOAD-3` (rooted handle, token и frame действительны до
последнего использования; cleanup однократен, без concurrent
resume/destroy или обращения через retired token в проверенных запусках).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `ffeb25ab1bf4f48fa2e885c033b6979a33c86ba8`, ветка
`experiment/104-105-native-async`; шаг 55 закрыт (`N=55/r=1/n=1/3`).
Успешные `-2147483647`/`-2147483648` приняты для `after`; `before` и
`inline` на том же двухканальном ABI были восстановлены (evidence
round 1 шага 55) только с результатом `42`. Шаг 56 доставляет те же
крайние значения как успешные данные в обоих ранних порядках. Полный
#105 остаётся открытым; приёмка миграции A→B на `before`/`inline` не
переносится.

## 1. Кандидат и метод (выбор DO)

- Компилятор `compiler/kolt_async_outcome.py` sha256
  `4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf`,
  мост `bridge/bridge.c` sha256
  `b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383`,
  сэмпл `samples/migrationawait.kolt` sha256
  `40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4` —
  все три байт-в-байт принятых артефактов шага 55 (шаг 55, в свою
  очередь, байт-в-байт шага 39 по мосту/сэмплу); `logs/predecessor-pins.log`
  фиксирует совпадение копий и пинов предшественников.
- Библиотека пересобрана в `build/libasyncoutcome.so` sha256
  `c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a` —
  байт-в-байт совпадает с принятой библиотекой шага 55 (verifier:
  `step56-lib-identical-step55`). Pre-IR `build/migrationawait.ll`
  sha256 `eb81dae35c034d531daad4de3890122fe31a961708b5d145e68e593aa6c0ad57`
  также идентичен шагу 55; lowered IR sha256
  `9ed54f43fd4dddde54ac5ed162b05a3acac258e9f24ea738f7eda46e408ca4eb`
  отличается от шага 55 только первой строкой `ModuleID` (путь модуля),
  остальные строки идентичны (verifier: `lowered-differs-only-moduleid`).
  `build/migrationawait.o` sha256
  `cd3e50d0e65895a4bd6acc66aa21eb8bcf292d28b2215b98e22f123a249948f5`.
- Harness `host-handoff/Program.cs` sha256
  `5678eac4d7c86c1143459be924a324f8d2030f0fdabedc5d8dddbd6c8a664378` —
  выведен скриптом `transform56.py` sha256
  `12b6d7149bbb9555d8ba3db5ab3b86f9e9ac8ea590e5f02d11c56f3bab8eb62b`
  из принятого handoff-хоста шага 55 round 1 (sha256 `bd6249c4…caa`)
  **только** параметризацией gate: pending-режимы принимают явные
  `<seed> <gate>` (ожидаемый результат `seed+gate`), `gateValue` пишется
  в gate-события границ регистрации/публикации и в `RESULT`, добавлены
  явные Expect тождества потока continuation (inline — тот же поток A,
  before — pool-поток ≠ A). Логика порядков шага 30/55 (before: gate до
  ack; inline: gate внутри registration callback) не менялась; CLI и
  ожидания `fastcompleted`/`obtain` не менялись.
- Фикстуры: `fixture-pending` (TCS с `RunContinuationsAsynchronously`,
  для `before`) sha256 `534d95e8…eb91`; `fixture-inline` (TCS без RCA,
  для `inline`) sha256 `f1e54802…f27`; `fixture-completed` (для
  fast-контроля) sha256 `7220b2e2…90c3` — все байт-в-байт принятых.
  Метаданные `ReadAsync` у всех трёх фикстур разрешаются в одну
  идентичность `Task<int>` (`all_resolved_equal=True`,
  `logs/metadata-blob-compare.log`).
- Пары seed/gate те же, что в принятых `after`-запусках шага 55:
  `-2147483647` = seed `-2147483640` + gate `-7`;
  `-2147483648` = seed `-2147483648` + gate `0`. Seed — сохранённое в
  frame локальное значение сгенерированного `caller(seed)`; gate —
  фактический результат Task (`CompletePending(gate)`).

## 2. Четыре целевых запуска (105-EARLY-PAYLOAD-1/-2)

Все запуски — свежие процессы, exit 0, `RESULT=OK`, stderr пуст;
`claim=1 resume_count=1 origin=2`, `ack_outcome=0`,
`ack_payload=<крайнее значение>`, `cont_outcome=1 cont_payload=0`
(continuation trampoline отложил исход как deferred dummy),
`destroys=2 tokenRelease=1/0`, retired-пробы `outcome=2` (см. §4).

| запуск | лог | seed (frame) | gate (Task) | payload на границе | ack origin |
|---|---|---|---|---|---|
| before-1 | `logs/run-before-minus2147483647.log` | -2147483640 | -7 | -2147483647 | 2 |
| before-2 | `logs/run-before-minus2147483648.log` | -2147483648 | 0 | -2147483648 | 2 |
| inline-1 | `logs/run-inline-minus2147483647.log` | -2147483640 | -7 | -2147483647 | 2 |
| inline-2 | `logs/run-inline-minus2147483648.log` | -2147483648 | 0 | -2147483648 | 2 |

Общий хвост каждого запуска (порядок claim → извлечение → публикация):
`RESUME_TRACE stage=6 … claim=1 origin=2 resume_count=1` (claim-трейс
пишет claim перед `coro.resume`) → resume-сегмент той же frame:
`TASK_RESULT_EXTRACT … result=<gate>` (тот же rooted handle/taskId,
`completed_before_extract=True`, ровно один extract) → вычисление
`seed+value` из frame-состояния → `RESUME_TRACE stage=2 … result=<payload>`;
затем возврат ack-входа в нативный caller:
`HOST_ACK_RETURN … ack_outcome=0 ack_payload=<payload>` →
`HOST_RESUME_OBSERVED tokenResult=<payload>` → `RESULT=OK result=<payload>
seed=<seed> gateValue=<gate>`. Live reprobe до cleanup
(`HOST_TRAMPOLINE_REPROBE second_outcome=0`, claim/resume остались 1/1) —
второй доставки нет; `CORO_PROBE_BEFORE`/`CORO_PROBE_AFTER` seq=1/1 на
том же child handle (`tokenChildNow` равен child из yield).

### 2.1 `before`: публикация после регистрации, до acknowledgement

Цепочка по одному handle/taskId/token (`1/1/0x8`):

- регистрация и yield: `TASK_QUERY_COMPLETED completed=False
  status=WaitingForActivation` (pending-ветка сгенерированного кода) →
  `CONTINUATION_REGISTERED … antecedentCompleted=False
  continuationEnterSoFar=0` на A → `HOST_YIELD_OBSERVED taskState=Pending
  outcome=0 acked=0 claim=0`, probe_before seq=1 на A;
- публикация до ack: `HOST_GATE_COMPLETED_BEFORE_ACK gateValue=<gate>
  completeRet=1 taskState=Completed acked=0 claim=0` на A (тот же
  handle/taskId) → реальный CLR continuation на pool-потоке
  (`CLR_CONTINUATION_ENTER … osTid≠A`, тот же handle/taskId/token,
  `antecedentStatus=RanToCompletion`) → прямой native trampoline:
  `RESUME_TRACE stage=4 … outcome=1 acked=0 claim=0 resume_count=0`
  (исход опубликован, yield ещё не подтверждён — claim отложен без
  resume активной frame), `CLR_CONTINUATION_AFTER_TRAMPOLINE
  trampoline_result=0 trampoline_outcome=1`, extract до ack отсутствует;
- `HOST_DEFERRED_OBSERVED outcome=1 acked=0 claim=0 continuationOutcome=1`
  на A → ack: `HOST_YIELD_ACK` → ровно один claim/resume (хвост выше):
  stage=6 origin=2, extract=`<gate>`, stage=2 `result=<payload>`,
  probe_after на A той же frame.

### 2.2 `inline`: completion внутри ещё не вернувшегося registration

Цепочка по одному handle/taskId/token (`1/1/0x8`), всё на потоке A:

- сгенерированный код наблюдает Task pending: `TASK_QUERY_COMPLETED
  completed=False status=WaitingForActivation queries=1` (это отличает
  путь от completed fast path, где запрос дал бы `True`, регистрации и
  claim нет вовсе — fast-контроль §5: `bridgeRegister=0 claim=0`);
- gate внутри registration callback: `REGISTER_INLINE_GATE_BEFORE
  gateValue=<gate> taskCompletedBeforeGate=False` →
  `REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True`
  (тот же поток A, тот же handle/taskId/token);
- `ExecuteSynchronously`-continuation выполняется inline во время
  `ContinueWith`-регистрации: `CLR_CONTINUATION_ENTER … osTid=A` строго
  между `REGISTER_INLINE_GATE_DONE` и `CONTINUATION_REGISTERED`
  (`continuationEnterSoFar=1`, `antecedentCompleted=True` в метке
  регистрации), тождество потока дополнительно asserted хостом
  (`CHECK_PASS inline continuation osTid=… expected same thread A=…`) —
  это отличает inline от callback другого потока, случайно пришедшего
  между метками регистрации: continuation не мог выполниться на A до
  `CONTINUATION_REGISTERED`, кроме как внутри ещё не вернувшегося
  registration-вызова;
- публикация до suspend и до ack: `RESUME_TRACE stage=4 … outcome=1
  acked=0 claim=0 resume_count=0 osTid=A` (trampoline принимает исход,
  не возобновляя ещё работающую корутину), затем только после настоящего
  suspension возврат в хост: `HOST_YIELD_OBSERVED taskState=Completed
  outcome=1 acked=0 claim=0` (probe_before seq=1 той же frame),
  `HOST_DEFERRED_OBSERVED inlineAlready=True outcome=1 acked=0`;
- ack на A: ровно один claim/resume (хвост выше): stage=6 origin=2,
  extract=`<gate>`, stage=2 `result=<payload>`, probe_after seq=1.

## 3. Сохранённое состояние, Task-данные и нативная граница

- Seed передаётся один раз в `caller(seed)` и живёт в сгенерированной
  frame (`readValue(seed)`: `seed + task.await()`); resume-сегмент после
  suspension перезагружает seed из frame и прибавляет извлечённый
  результат того же Task. Связка видна в трассах: extract равен именно
  gate (`-7`/`0`), stage=2 равен именно `seed+gate`, probe_after — та же
  child frame, что probe_before (`tokenChildNow` равен child).
- Нативная граница результата: успешная публикация — `stage=stage2
  result=<payload>` + возвраты trampoline-входов с раздельными каналами:
  ack-вход `ack_outcome=0 ack_payload=<payload>` (native caller получает
  payload как данные с исходом success), `HOST_RESUME_OBSERVED
  tokenResult=<payload>`, `RESULT cont… ack_payload=<payload>`.
  Ранний continuation-trampoline до ack возвращает `trampoline_outcome=1`
  с dummy payload 0 — значение не классифицируется и не доставляется
  раньше времени ни в одном из четырёх запусков.
- Отсутствие `stage=5` во всех четырёх запусках (deferred-ack ветка не
  задействована: единственный claim — origin=2 на ack после
  подтверждённого yield).

## 4. Владение и cleanup (105-EARLY-PAYLOAD-3)

В каждом целевом запуске:

- rooted handle: `GCHandle` аллоцируется в read-callback и живёт до
  единственного release после resume (`allocRoots=1 releaseCount=1`,
  второй release даёт 0/`Missing`); extract и все continuation-события
  несут тот же handle/taskId;
- token/frame: `probe_before` (seq=1, tid=A) записан внутри корутины до
  suspension на том же child; `tokenChild` неизменен до probe_after;
  frame не уничтожается до завершения resume;
- cleanup ровно один раз: `HOST_DESTROY_CHILD`/`HOST_DESTROY_PARENT`
  по одному разу (повторные destroy — `…_REFUSED … second=guarded`,
  счётчик не растёт), `HOST_TOKEN_RELEASE first=1 second=0
  bridgeTokenRelease=1`, `destroys=2`;
- retired-пробы после cleanup: непрозрачная идентичность (`0x8`)
  предъявляется обоим входам — `HOST_RETIRED_PROBE resume_outcome=2
  resume_result=0 ack_result=2 ack_payload=0 retired_claim_before=1
  retired_claim_after=1`, трасса `RESUME_TRACE stage=13` дважды
  (generation-aware разрешение до доступа к состоянию), claim-снимок
  неизменен, дополнительного resume/destroy/результата нет;
  concurrent resume/destroy и обращения через retired token в
  проверенных запусках отсутствуют (все события одного запуска строго
  последовательны в логе, cleanup на потоке-владельце A после resume).

## 5. Сохранённые пути (контроли на той же библиотеке)

- `after` seed=7 gate=35 (`logs/run-after-seed7-gate35.log`, exit 0):
  ack deferred `outcome=1`/dummy до gate, stage=5, continuation success
  payload `42` outcome=0 (origin=1), retired outcome=2.
- Fast completed (`logs/run-fastcompleted-seed7.log`, exit 0):
  `result=42 claim=0 bridgeRegister=0`, continuation отсутствуют,
  retired outcome=2 — обычный completed fast path сохранён и отделён от
  inline-пути §2.2.
- Task-only (`logs/run-obtain-001.log`, exit 0): только `read_async`,
  `invocations=1 bridgeRead=1`.
- Прямой путь: во всех запусках continuation — прямой CLR →
  native C ABI trampoline без ожидания, polling, libuv wakeup или Kolt
  scheduler (механика и мост байт-в-байт шага 55/39).
- Fault/cancel контроли в этой серии не перезапускались: библиотека,
  компилятор и мост байт-в-байт приняты шага 55, где fault
  (`-987654321`, outcomeKind=2) и cancel (`-987654322`, outcomeKind=3)
  на том же ABI приняты CHECK; перезапуск не нужен для критериев
  шага 56 и не заявляется как новое свидетельство.

## 6. Пробы, сохранённые неудачи, среда, совместимость

- Отклонения: поддельный descriptor (`08→09`) и отсутствие descriptor —
  compile exit 1 без выходного файла (`logs/unsupported-summary.log`,
  2/2); resolved TypeRef identity фикстур pending/inline/completed одна
  (`all_resolved_equal=True`).
- Первая неудача раннера сохранена в `logs/first-failed-runner/`:
  все хост-запуски exit 0 с целевыми payload, но раннер ошибочно требовал
  `taskId` в строке `HOST_ACK_RETURN` (там только handle/token) и не имел
  пина инспектора в списке predecessor pins. Исправление
  `fix_runner56.py` — только проверки/пины раннера; кандидат не менялся.
  Финальный раннер exit 0, `failures=[]` (`logs/summary.log`).
- Первая неудача верификатора сохранена в
  `logs/first-failed-verify/verify-step56-first.log` (204/206):
  inline-ordering искала `CONTINUATION_REGISTERED` по всему файлу лога и
  нашла прозу заголовка раннера раньше stdout-события. Исправление
  `fix_verify56.py` — только якорь поиска в верификаторе; кандидат и
  логи запусков не менялись. Финальный verifier 206/206 PASS exit 0.
- Среда: pinned user-local LLVM 14.0.0 абсолютными путями с
  `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (caveat сохранён), dotnet 10.0.401, gcc 11.4.0, target
  `x86_64-pc-linux-gnu` (версии/идентичности — `logs/env-*.log`,
  `logs/env-tool-identity.log`). Context7 (`/dotnet/runtime`:
  `ContinueWith` с `ExecuteSynchronously` может выполнить continuation
  до возврата из регистрации; TCS без `RunContinuationsAsynchronously`
  допускает inline continuations) проконсультирован перед изменением
  async/Task harness; codegraph C# semantic search проконсультирован
  (новый изолированный код не индексируется; семантика —
  компилятор+инспекторы+IR+исполнение).
- Совместимость (backward-compatible): `logs/compat-step56.log` и
  `logs/task-start-compat-step56.log` PASS — tracked-дельта только под
  `.pdca/`; кумулятивно от task-start `a35bd10c…` изменений существующих
  тестов/production нет. Принятые артефакты шагов 39/55 hash-checked
  неизменны (`logs/predecessor-pins.log`, verifier).

## 7. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step56/run_step56.py        # exit 0 failures=[]; build + 4 targets + 3 controls
python3 .pdca/issue-104-105/rv1/step56/collect_compat56.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step56/verify56.py           # exit 0 (logs/verify-step56.log)
```

## 8. Пределы и не-заявки

- Проверены только четыре сочетания `before`/`inline` ×
  `-2147483647`/`-2147483648` (seed/gate пары §1) на библиотеке,
  байт-в-байт принятой шага 55, плюс контроли `after`/fast/obtain.
  Приёмка миграции A→B на `before`/`inline` не переносится и этим
  шагом не заявляется; concurrent ABA, cleanup под forced GC и
  containment других исключений не проверялись и не заявляются.
- Retired-контроль последователен: одна завершённая операция, затем
  пробы её же идентичности; адрес не принуждался (пределы шага 39/55
  сохранены). Время операций не измерялось. Полный #105 остаётся открытым.
