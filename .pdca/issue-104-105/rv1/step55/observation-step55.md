# Observation — Step 55: разделение исхода и полезной нагрузки на async ABI (#105, async-outcome срез)

Статус документа: DO-свидетельство шага 55 для независимого CHECK
(`105-ASYNC-OUTCOME-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step55-boundary.md`
(sha256 `d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90`):
`105-ASYNC-OUTCOME-1` (на проверяемых входах ack/resume протокольный
исход отличим от полезной нагрузки `Int`; deferred не завершает
операцию, retired refusal не публикует результат, успешное значение не
классифицируется по совпадению с прежним sentinel),
`105-ASYNC-OUTCOME-2` (в успешных запусках с реальным pending Task
продолжение, сгенерированное из Kolt, доставляет `-2147483647` и
`-2147483648` как успешные результаты на нативной границе; каждый запуск
подтверждает yield, прямой CLR continuation → native C ABI trampoline и
один resume той же frame с сохранённым состоянием; события и generated
IR связывают данные Task, сохранённое локальное значение, вычисление
результата и получение native caller),
`105-ASYNC-OUTCOME-3` (ack живого yield до публикации исхода даёт
deferred без преждевременного resume/терминального результата; после
закрытия opaque-идентичность даёт retired refusal до доступа к
состоянию, без дополнительного resume/destroy/результата; cleanup
однократен; контроль — через защищённую проверку идентичности без
обращения к освобождённой памяти или принудительного переиспользования
адреса).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `340ee364e5071c4224edfe8a66e776a3b8b6746d`, ветка
`experiment/104-105-native-async`; шаг 54 закрыт (`N=54/r=1/n=1/3`).
Прямая async-основа — принятый шаг 39 (финальный n=3): generation-aware
opaque handle, мост `b3cd3118…a383`, компилятор `a1477e10…ae504`,
sequential retired-refusal подтверждён, но deferred ack возвращал
`-2147483647`, а retired refusal `-2147483648` в том же скалярном канале,
что и полезная нагрузка. Шаги 52–54 разделили исход и данные только на
синхронных границах. Полный #105 остаётся открытым.

## 1. Контракт async handoff (выбор DO)

Компилятор шага 55 `compiler/kolt_async_outcome.py` (sha256
`4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf`) —
преемник принятого компилятора шага 39; мост
`bridge/bridge.c` sha256 `b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383`
байт-в-байт принятого моста шага 39 (изменений нет). Меняется только
ABI двух экспортируемых входов и внутренний claim:

- `@kolt_resume_token(i8* %hnd, i32* %payload.out, i32* %outcome.out)`
  и `@kolt_token_ack_yield(i8* %hnd, i32* %payload.out, i32* %outcome.out)`
  — `void` C ABI; оба out-канала присваиваются на **каждом** пути до
  возврата. Первая инструкция каждого входа: `payload=0, outcome=2`.
- Коды исхода: `0` = результат опубликован в payload_out;
  `1` = deferred («исход ещё не готов», payload — dummy 0, операция не
  завершена, frame не тронута); `2` = retired refusal (payload — dummy
  0, результат не публикуется).
- Внутренний claim `@kolt_token_try_claim_resume(tok, origin,
  payload.out, outcome.out)`: deferred-ветка (нет пары флагов) пишет
  `payload=0, outcome=1` и возвращает void без касания frame;
  `finish.result` пишет `payload=token[+16], outcome=0`. Единственный
  cmpxchg, ramp, resume-сегменты (success/fault/cancel, поля
  +72/+76/+80) и fast path не изменены.
- Retired-пути прежние по построению и теперь публикуют outcome=2:
  сначала `kolt_clr_token_resolve_handle` (generation-aware, шаг 39) —
  при несовпадении `RESUME_TRACE stage=13` до ownership/полей/frame;
  затем ownership gate (`stage=12` закрыт / `stage=10` retired).
  Ни один путь не возвращает прежние sentinel `-2147483647` /
  `-2147483648` как классификатор: этих литералов нет в generated IR
  (verifier проверяет сегменты claim/входов в pre-IR и lowered IR).
- Managed-потребитель (`host/Program.cs` sha256
  `fce6d23cd07a1dff8809d6bc1be60cd0b4ba4cacfd4ce2825fefa0feb074d7e4`):
  делегат `void ResumeTokenFn(IntPtr, out int payload, out int outcome)`;
  continuation классифицирует **только** по outcome
  (`OutcomeSuccess=0` → done, `OutcomeDeferred=1` → deferred-событие,
  `OutcomeRetired=2` → late-событие); сравнений payload с sentinel в
  хосте нет (константы `DeferredSentinel`/`RetiredSentinel` удалены).
  Host ack/reprobe/retired-пробы записывают outcome и payload раздельно
  и expect-ят их независимо.

## 2. Запуски: целевые payload как успешные данные (105-ASYNC-OUTCOME-2)

Один сгенерированный путь: `samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`
(байт-в-байт шага 39): `readValue(seed)` = `Reader.ReadAsync()` +
`task.await()` + `seed + value`; `caller(seed)` — whole-return tail call.
Pre-IR `build/migrationawait.ll` sha256
`eb81dae35c034d531daad4de3890122fe31a961708b5d145e68e593aa6c0ad57`;
lowered IR sha256
`7b5ef7113de5471844653f6ecbc650ff777bbe2c0cbd80ba4866199ba579d1d5`;
`build/libasyncoutcome.so` sha256
`c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a`
(gcc `-O2 -std=c11 -Wall -Wextra -Werror` с принятым мостом шага 39;
`build/migrationawait.o` sha256
`cd3e50d0e65895a4bd6acc66aa21eb8bcf292d28b2215b98e22f123a249948f5`).

Новый хост принимает необязательный gate value для режима `after`
(по умолчанию 35): completion pending Task значением gate, seed —
сохранённое в frame локальное значение шага 39. Два целевых запуска
(свежие процессы, pending-фикстура, exit 0, `RESULT=OK`):

| запуск | лог | seed (frame) | gate (Task) | payload на границе | outcome |
|---|---|---|---|---|---|
| outcome-1 | `logs/run-outcome-minus2147483647.log` | -2147483640 | -7 | -2147483647 | 0 |
| outcome-2 | `logs/run-outcome-minus2147483648.log` | -2147483648 | 0 | -2147483648 | 0 |

Каждый запуск связывает цепочку по одному токену/frame:

- подтверждённый yield: `CORO_PROBE_BEFORE` (probe_before seq=1 на
  loop-owner A), Task `WaitingForActivation`, outcome/acked/claim
  0/0/0 до ack; `HOST_ACK_RETURN … ack_outcome=1 ack_payload=0
  acked=1 outcome=0 claim=0` строго до gate —
  `RESUME_TRACE stage=5 … outcome=0 acked=1 claim=0 resume_count=0`
  (deferred, §3);
- gate: `HOST_COMPLETING_GATE … gateValue=<gate> seed=<seed>
  expectedResult=<seed+gate>`, `CompletePending(gate)` ret=1 того же
  Task (invocation/taskId=1);
- прямой trampoline: `CLR_CONTINUATION_ENTER` на pool-потоке →
  `TASK_RESULT_EXTRACT … result=<gate> …` (то же rooted handle) →
  resume-сегмент вычисляет `seed+value` из frame-состояния →
  `RESUME_TRACE stage=6 … claim=1 … resume_count=1 origin=1` →
  `RESUME_TRACE stage=2 … result=<payload> … fault_kind=0`;
- получение native caller: `CLR_CONTINUATION_AFTER_TRAMPOLINE …
  trampoline_result=<payload> trampoline_outcome=0`;
  `HOST_RESUME_OBSERVED tokenResult=<payload> … continuationResult=<payload>`;
  `RESULT=OK … result=<payload> cont_outcome=0 cont_payload=<payload>
  claim=1 resume_count=1` — ровно один resume той же frame
  (probe_after seq=1, afterTid = continuationOsTid ≠ A, tokenChild тот
  же child handle, сохранён в §2 хоста до cleanup).
- IL/IR: сегменты входов содержат stores outcome=2 в entry и
  payload/result + outcome=0 в `finish.result`; литералов
  `-2147483647`/`-2147483648` в claim/entry-сегментах нет — число
  появляется только как данные Task/gate и seed хоста, не как
  классификатор (verifier §4).

Канонический pending-контроль `after` seed=7 gate=35
(`logs/run-after-seed7.log`, exit 0): payload 42, outcome=0, та же
цепочка ack(1/dummy)→gate(35)→extract(35)→stage2 result=42;
reprobe живого токена (`HOST_TRAMPOLINE_REPROBE second_outcome=0`,
claim/resume_count остались 1/1) — второй resume не выполняется.

## 3. Deferred в живой операции (105-ASYNC-OUTCOME-1/-3)

Во всех pending-запусках ack выполняется после подтверждённого yield
и **до** gate: `HOST_ACK_RETURN ack_outcome=1 ack_payload=0 acked=1
outcome=0 claim=0`, `RESUME_TRACE stage=5` (deferred-ack). До gate:
`continuationEnter=0` в loop-диспетчах (`LOOP_PROGRESS … claim=0`),
`TASK_RESULT_EXTRACT` отсутствует, терминального результата нет —
deferred не завершает операцию; после gate тот же токен штатно
публикует результат одним claim (origin=1). Payload при deferred —
dummy 0 независимо от будущего результата, включая целевые значения.

## 4. Retired refusal после закрытия — отдельный последовательный контроль (105-ASYNC-OUTCOME-3)

В каждом pending/fault/cancel/fastcompleted запуске после cleanup
(destroys=2, token release 1/0 ровно один раз) сохранённая opaque
идентичность (generation-aware handle шага 39, напр. `0x8`) предъявляется
обоим входам последовательно, без новой операции и без принуждения
адреса (generation/slot не меняются хостом):

- `HOST_RETIRED_PROBE … resume_result=0 resume_outcome=2 ack_result=2
  ack_payload=0 retired_claim_before=1 retired_claim_after=1`
  (fastcompleted: claim 0/0);
- трасса: `RESUME_TRACE stage=13 token=0x8 stale_generation=1 …`
  дважды (resume и ack) — защищённая проверка идентичности в мосте
  разрешает handle **до** доступа к состоянию токена; освобождённая
  память не разыменовывается;
- счётчики до/после проб равны и записаны в той же строке:
  `contEnterSum_before_after=2/2`,
  `bridgeCounters_before_after=3/3`, destroys=2/2 — дополнительного
  resume, destroy или результата пробы не производят; claim-снимок
  retired-реестра неизменен.

## 5. Сохранённые пути

- Fast: `run-fastcompleted-001.log` exit 0, result=42, claim=0,
  bridgeRegister=0, retired outcome=2/payload dummy.
- Fault: `run-fault-seed7.log` exit 0 — ack outcome=1, затем
  `FaultPending`; resume-сегмент публикует payload `-987654321` с
  outcome=0 и `outcomeKind=2/faultCode=31031`, `bridgeResult=0`
  (Task.Result не тронут).
- Cancel: `run-cancel-seed7.log` exit 0 — ack outcome=1, затем
  terminal Canceled; payload `-987654322` outcome=0, `outcomeKind=3`.
- Obtain: `run-obtain-001.log` exit 0 (Task-only).
- Handoff прямой: continuation `ExecuteSynchronously` на pool-потоке →
  делегат trampoline без ожидания/polling/libuv wakeup/Kolt scheduler —
  механика шага 39 не менялась; мост байт-в-байт шага 39.

## 6. Пробы, сохранённые неудачи, среда, совместимость

- Отклонения: поддельный descriptor (`08→09`) и отсутствие descriptor —
  compile exit 1 без выходного файла (`logs/unsupported-summary.log`,
  2/2); resolved TypeRef identity сверена инспектором
  (`all_resolved_equal=True`).
- Первая неудачная попытка runner сохранена в `logs/first-failed/`:
  host build CS0103 (`retiredAck` в fastcompleted probe-логе после
  переименования канала). Исправление `fix_first_attempt55.py` — только
  строка лога retired-пробы fastcompleted; компилятор/мост при этом не
  менялись.
- Вторая неудача сохранена в `logs/first-failed-runner-order/`:
  все хост-запуски exit 0 с целевыми payload, но runner ошибочно ожидал
  extract до continuation ENTER. Исправление
  `fix_runner_order55.py` (только порядок проверки runner:
  ack < continuation < extract, т.к. extract-callback выполняется внутри
  trampoline); кандидат не менялся. Финальный runner exit 0,
  `failures=[]` (`logs/summary.log`).
- Среда: pinned user-local LLVM 14.0.0 абсолютными путями с
  `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (caveat сохранён), dotnet 10.0.401, gcc 11.4.0, target
  `x86_64-pc-linux-gnu` (версии/идентичности — `logs/env-*.log`,
  `logs/env-tool-identity.log`). Context7 (`/dotnet/runtime`:
  unmanaged Cdecl-делегат с out-параметрами маршалится как `int*`,
  присваиваемые native callee) проконсультирован перед изменением
  delegate/ABI; codegraph C# semantic search проконсультирован (новый
  изолированный код не индексируется; семантика — compiler+inspector+IL+execution).
- Совместимость (backward-compatible): `logs/compat-step55.log` и
  `logs/task-start-compat-step55.log` PASS — tracked-дельта только под
  `.pdca/`; кумулятивно от task-start `a35bd10c…` изменений существующих
  тестов/production нет. Принятые артефакты шагов 39/52/53/54
  hash-checked неизменны (`logs/predecessor-pins.log`, verifier).

## 7. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step55/run_step55.py        # exit 0 failures=[]; canonical + 2 outcome + descriptors
python3 .pdca/issue-104-105/rv1/step55/collect_compat55.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step55/verify55.py           # exit 0 (logs/verify-step55.log)
```

## 8. Пределы и не-заявки

- Проверены только exercised порядки: ack-после-yield → gate →
  continuation (after/fault/cancel), fast completed, obtain; два
  payload-значения `-2147483647`/`-2147483648` успешны только в этих
  запусках (seed/gate пары выше); другие порядки с этими payload,
  миграция в новых сценариях, конкурентный ABA, cleanup под forced GC,
  containment других исключений не заявляются и не проверялись.
- Retired-контроль последователен: одна завершённая операция, затем
  пробы её же идентичности; адрес не принуждался, конкурентное
  переиспользование слота пула не проверялось (пределы шага 39
  сохранены). Прежние входы с одним скалярным возвратом сукцессором не
  сохраняются — проверяемый ABI шага 55 именно двухканальный.
- Время операций не измерялось. Полный #105 остаётся открытым.
