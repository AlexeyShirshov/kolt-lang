# Observation — Step 33: гонка успешного завершения и отмены одного CLR Task (#105, cancel-race срез)

Статус документа: DO-свидетельство шага 33 для независимого CHECK
(`105-CANCEL-RACE-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются (план прямо разрешает DO выбрать способ
управлять конкуренцией и представление исхода на ABI).

Критерии — `.pdca/issue-104-105/rv1/plan-step33-boundary.md`
(sha256 `11531d6798c16f67d257a0dcb8424b8a60d3e9835a75f013ea4bacdc3799d4ba`):
`105-CANCEL-RACE-1` (в обоих запусках попытки завершить и отменить
один и тот же Task входят в окно конкуренции, пока исход ещё не
зафиксирован, на разных OS-потоках; одна попытка выигрывает, вторая
не меняет терминальное состояние; последовательный второй вызов,
начинающийся после завершения Task, не засчитывается),
`105-CANCEL-RACE-2` (победивший исход проходит через реальный managed
Task continuation → native C ABI trampoline с opaque token; после
единственного синхронизированного claim та же сгенерированная frame
возобновляется ровно один раз; native caller получает один
соответствующий результат — значение при success либо `canceled`, не
`fault`, при победе отмены; нет потерянного пробуждения, повторного
resume или re-entry), `105-CANCEL-RACE-3` (Task, token и frame
остаются действительными до последнего использования в проверенных
запусках; cleanup однократен; нет concurrent resume/destroy или
доступа через retired token в проверенных сценариях; команды,
версии, target и exit codes записаны).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `fd42fd405389a8f172eee8d33a83ee6b0423d242`, ветка
`experiment/104-105-native-async`; шаг 32 закрыт (`N=32/r=1/n=1/3`) и
принят только как последовательный порядок подтверждённый yield →
отмена → один native canceled; шаги 26/27 (контроли), 28 (pending
direct path), 29 (миграция только для success completion после
yield), 30 (три порядка CLR handoff), 31 (fault) и 32 (последовательная
отмена) не переоткрываются и не переписываются. Этот шаг **не
засчитывает** гонки callback с release/destroy, поздние callback при
teardown, безопасность при переиспользовании token (ABA), forced GC,
другие сценарии concurrent completion, метрики/замеры или смешанный
синхронный прототип. Разные TIDs участников гонки не выдаются за
миграцию корутины. Наличие claim-точки и реестров в исходниках не
выдаётся за доказательство общей race-безопасности. Полный #105
остаётся открытым.

## 1. Протокол гонки (что именно сгенерировано и как управляется перекрытие)

Компилятор `compiler/kolt_race_native.py` (sha256
`0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232`) —
байт-в-байт принятый компилятор шага 32 (`kolt_cancel_native.py`,
hash-checked неизменным в runner/verifier): сгенерированный
resume-сегмент уже ветвится canceled → faulted → success с ровно
одним cmpxchg claim-протокола шага 30. Дельта шага 33 — только
fixture/host-оркестрация конкуренции за терминальный исход того же
Task; production-код, мост и claim-протокол не изменены (мост
`bridge/bridge.c` sha256
`0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101`
неизменен; token 88 байт и outcome-поля как в шаге 32:
kind 0=success/2=fault/3=canceled, коды 31031/32031,
`result=-987654322` при canceled, `-987654321` при fault,
`seed+35` при success).

Fixture `fixture-race/Reader.cs` (sha256
`ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f`):
та же декларация `ReadAsync(): Task<int>` (разрешённая идентичность
та же, §4) и тот же pending TCS (`RunContinuationsAsynchronously`) с
CTS, чей token-callback переводит тот же TCS в Canceled. Добавлены
только race-поверхность и гейты: `ArmRace(mode)` создаёт свежие
`ManualResetEventSlim`-гейты прогона; глобальный счётчик
`_raceSeq` (`Interlocked.Increment`) присваивает каждому race-событию
seq до печати; каждое событие печатает seq, taskId, managed thread и
OS tid (`gettid`).

Две попытки (каждая на своём выделенном OS-потоке host-процесса, не
на loop-owner A и не друг на друге):

- **success-попытка** `RaceCompletePending(35)`: печатает
  `RACE_ATTEMPT_ENTER who=success`, ставит success-entered флаг, затем
  по режиму либо ожидает entered-флаг cancel-callback, либо блокируется
  на success-gate внутри метода — и только потом вызывает
  `tcs.TrySetResult(35)` (`RACE_SUCCESS_TRY_ENTER` →
  `RACE_SUCCESS_TRY_RETURN tryOk=...` → `RACE_ATTEMPT_RETURN`).
- **cancel-попытка** `RaceCancelPending()`: печатает
  `RACE_ATTEMPT_ENTER who=cancel`, ожидает success-entered флаг, затем
  вызывает `cts.Cancel()`; зарегистрированный callback выполняется
  синхронно на этом же потоке (`RACE_CANCEL_TRY_ENTER` →
  `RACE_CANCEL_TRY_RETURN`).

Детерминированное перекрытие (не зависящее от того, какой поток OS
запланирует первым после общего старта) достигается гейтами *внутри*
попыток проигравшего:

- **Режим success-win (`race-success`)**: cancel-callback печатает
  `RACE_CANCEL_CALLBACK_ENTER gate=blocked_before_try`, ставит флаг и
  блокируется на release-gate *внутри* `Cancel()`, до `TrySetCanceled`.
  Success-поток ждёт этот флаг, поэтому его `TrySetResult` выполняется,
  пока cancel-попытка активна и заблокирована посреди перехода; success
  выигрывает (`tryOk=True`), после чего success-поток ставит
  release-gate, и callback завершает `TrySetCanceled` с `tryOk=False`.
- **Режим cancel-win (`race-cancel`)**: success-поток печатает ENTER и
  блокируется на success-gate *внутри* `RaceCompletePending`, до
  `TrySetResult`. Cancel-поток ждёт success-entered флаг, затем
  `Cancel()`-callback выполняет `TrySetCanceled` (`tryOk=True`), пока
  success-попытка активна и заблокирована; только после этого
  cancel-поток ставит success-gate, и `TrySetResult` возвращается с
  `tryOk=False`.

Честная граница утверждения: перекрываются **интервалы попыток**
`[ENTER, TRY_RETURN/ATTEMPT_RETURN]` — проигравшая попытка уже вошла
(и заблокирована внутри попытки) до того, как выигрышная завершила
терминальный переход, и завершает свой Try-вызов только после выигрыша.
Именно seq-предикат §2 это проверяет: оба ENTER seq < winner
TRY_RETURN seq < loser TRY_RETURN seq. Утверждение о одновременном
исполнении обеих CAS-инструкций внутри TCS не делается (хука внутри
TCS нет); `TrySetResult`/`TrySetCanceled` атомарны и первый выигрыш
фиксирует состояние (Context7 §7). Последовательный второй вызов
(вторая попытка *начинается* после терминального состояния) этим
предикатом отклоняется: его ENTER seq был бы > winner seq. Порядок
строк в stdout при конкурентной печати может отличаться от seq-порядка
(печать после присвоения seq); авторитетен seq, что и проверяют
предикат и verifier.

Host `host/Program.cs` (sha256
`750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873`;
RaceHost собирается с `RACE_FIXTURE` против fixture-race, остальные
host'ы — как в шаге 32): после подтверждённого ack и трёх pending
loop-диспатчей ветка `raceMode` печатает `HOST_RACE_REQUESTING`
(`WaitingForActivation`, `acked=1`, `bridgeReleaseBefore=0`), создаёт
два выделенных потока `race-success-thread`/`race-cancel-thread`,
join'ит обоих (timeout-aware) и печатает `HOST_RACE_JOINED` +
CHECK_PASS-проверки: ровно один ret=1 и один ret=0, TIDs попыток
попарно различны и отличны от A, терминальный статус Task равен
статусу победителя. Дальше — принятый путь шага 30–32: CLR
continuation напрямую вызывает `@kolt_resume_token` с тем же opaque
token, единственная claim-функция (один cmpxchg), та же frame
возобновляется ровно один раз; `race-cancel` маппится в те же
cancel-ассерты, `race-success` — в success-ассерты.
`ArmRace` вызывается host'ом до generated-вызова (гейты существуют до
создания Task), только в race-режимах и только под `RACE_FIXTURE`.
Прямой путь без libuv wakeup, выделенного ожидающего await потока,
Kolt scheduler, синхронного ожидания и polling; loop-affine работа
остаётся на владельце loop A.

## 2. Гонка (105-CANCEL-RACE-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–32
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
Supervisor спавнит не-pool Thread A и join'ит его. На A generated-
корутина создаёт реальный Task внутри вызова, один запрос
`is_completed` (`completed=False`, queries=1), регистрирует
continuation на opaque token, `probe_before` (OS TID A, тот же
token/child frame) и suspends; host доказывает yield acknowledgement
(`HOST_ACK_RETURN acked=1 outcome=0 claim=0`) и выполняет 3
loop-диспатча при Pending — и только после этого запускает обе
race-попытки.

```
race-success (seed7, лог run-race-success-seed7.log sha256 aca3a10a…b74b3):
A: HOST_RACE_REQUESTING intendedWinner=success taskStatusBefore=WaitingForActivation acked=1 bridgeReleaseBefore=0
C (tid …325): RACE_ATTEMPT_ENTER seq=1 → RACE_CANCEL_GATE_RELEASED seq=3
              → RACE_CANCEL_CALLBACK_ENTER seq=4 (blocked inside Cancel)
S (tid …324): RACE_ATTEMPT_ENTER seq=2 → RACE_SUCCESS_GATE_RELEASED seq=5
              → RACE_SUCCESS_TRY_RETURN seq=7 tryOk=True taskStatus=RanToCompletion
              → release cancel-callback gate
C: RACE_CANCEL_TRY_RETURN seq=10 tryOk=False callbackReleased=True → cancelRet=0
B (pool): CLR_CONTINUATION_ENTER antecedentStatus=RanToCompletion (тот же handle/taskId/token)
   → stage6 claim origin=1 → CORO_PROBE_AFTER (тот же frame/token, B≠A, A жив)
   → TASK_RESULT_EXTRACT result=35 → release handle → stage2/3, result=42 (seed7)
→ reprobe stage9 refused (result=42, claim/resume_count=1)
→ destroys×1 → token release 1/0 → retired stage10×2 (INT_MIN) → RESULT=OK exit 0
race-cancel (seed7, лог run-race-cancel-seed7.log sha256 ea330a11…62578):
A: HOST_RACE_REQUESTING intendedWinner=cancel taskStatusBefore=WaitingForActivation acked=1 bridgeReleaseBefore=0
S (tid …352): RACE_ATTEMPT_ENTER seq=2 (затем blocked on success-gate)
C (tid …353): RACE_ATTEMPT_ENTER seq=1 → RACE_CANCEL_GATE_RELEASED seq=3
              → RACE_CANCEL_TRY_RETURN seq=5 tryOk=True taskStatus=Canceled
              → release success-gate
S: RACE_SUCCESS_GATE_RELEASED seq=8 → RACE_SUCCESS_TRY_RETURN seq=10 tryOk=False → successRet=0
B (pool): CLR_CONTINUATION_ENTER antecedentStatus=Canceled
   → stage6 claim origin=1 → CORO_PROBE_AFTER → TASK_CANCEL_EXTRACT 32031
   → release handle → result=-987654322 outcomeKind=3/code=32031 cancelFlag=1
→ reprobe stage9 refused → destroys×1 → token release 1/0 → retired×2 → RESULT=OK exit 0
```

По 2 прогона каждого режима exit 0 (race-success seed7/seed0 →
result 42/35; race-cancel seed7/seed10 → canceled; все в
`logs/race-summary.log` sha256
`45e114f824caed38ddd078783c7153c71e80ef17035165a17029b2be33d71001`).
Ключевые различения:

- **Ack до гонки наблюдаем:** `HOST_ACK_RETURN acked=1 outcome=0
  claim=0` и 3 loop-диспатча при Pending стоят строго до
  `HOST_RACE_REQUESTING` (`taskStatusBefore=WaitingForActivation
  bridgeReleaseBefore=0`); предикат и verifier проверяют индексы и
  поля.
- **Обе попытки вошли до фиксации исхода:** seq-предикат
  (`race_predicate33.py` sha256
  `3dc010fb689b43a78296aa31286cccec29fbdb3a403a45410814371c62a1e565`):
  оба `RACE_ATTEMPT_ENTER` seq < winner `TRY_RETURN` seq < loser
  `TRY_RETURN` seq; TIDs событий обеих попыток попарно различны,
  отличны от TID A и совпадают с `raceSuccessOsTid`/`raceCancelOsTid`
  в RESULT. В race-success проигравшая cancel-попытка к моменту
  выигрыша success уже находилась внутри `Cancel()` (callback-enter
  seq=4 < winner seq=7); в race-cancel проигравшая success-попытка
  уже вошла (seq=2 < winner seq=5) и была заблокирована внутри метода.
  Это не второй последовательный вызов: ENTER проигравшего предшествует
  терминальной фиксации.
- **Ровно один победитель:** winner `tryOk=True`, loser `tryOk=False`;
  `raceSuccessRet+raceCancelRet=1`; терминальный статус того же Task
  (`QueryStatus` handle=1/taskId=1 до release, `antecedentStatus` в
  continuation, `TASK_*_EXTRACT` с тем же handle/taskId) совпадает с
  победителем. Проигравшая попытка не меняет состояние (TrySet* на
  финальном Task возвращает false по семантике .NET, §7).
- **Один соответствующий native исход:** success-win —
  `result=seed+35` (42/35), ровно один `TASK_RESULT_EXTRACT result=35`,
  `outcomeKind=0 cancelCode=0 cancelExtracts=0 bridgeResult=1`;
  cancel-win — `result=-987654322 outcomeKind=3 outcomeCode=32031
  cancelFlag=1 cancelExtracts=1`, без `TASK_RESULT_EXTRACT` и без
  `TASK_FAULT_EXTRACT` (`bridgeResult=0 bridgeIsFaulted=0`), то есть
  чистый canceled, отличимый от fault (`-987654321`/kind2/31031) сохранён
  регрессией на том же бинаре/библиотеке (§5). Managed-исключение через
  C ABI не проходит: continuation после trampoline получает обычное
  int-значение, процесс завершается exit 0.
- **Нет потерянного пробуждения/re-entry:** continuation входит ровно
  один раз после выигрыша, claim origin=1 ровно один (stage6×1,
  resume_count=1, probe_after seq=1), живой reprobe уходит в stage 9 с
  тем же терминальным результатом; оба потока попыток join'ятся
  (`joinedSuccess/joinedCancel=True`) — зависания нет.

## 3. Lifetime, claim, retired (105-CANCEL-RACE-3)

- **Запросы гонки не освобождают ресурсы:** до `HOST_RACE_REQUESTING`
  и в нём `bridgeRelease=0 tokenDone=0 claim=0`; единственное
  `BRIDGE_ENTER op=release` стоит строго после winner-extract
  (индексы проверяют runner, предикат и verifier) — release выполняет
  только сгенерированный сегмент победителя после claim. Fixture-методы
  гонки handle/token/frame не трогают вообще.
- **Единая точка claim:** как в шаге 30 — ровно один cmpxchg в
  pre-lowering (`build/migrationawait.ll` sha256
  `555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b`,
  байт-в-байт как в шаге 32) и lowered IR (ша256
  `dfa5f2d34a23f0fb66b379bcb087ef79c468863cb4a3231233100c3f48ec2aa9`);
  verifier считает инструкции, не комментарии.
- **Владение до последнего использования:** Task rooted `GCHandle`
  Normal от создания до единственного release сгенерированным кодом
  (вторая проба из host даёт ret=0/Missing); outcome-данные извлекаются
  до release; token валиден до release после destroys; frame жив до
  destroy на A. Гонка не вводит второго release/destroy-пути:
  cleanup после исхода — тот же, что в шагах 30–32, и выполняется на
  loop-owner A после resume (destroys ровно по одному, token release
  1/0). В проверенных сценариях concurrent destroy/retired access нет:
  попытки завершаются (join) до cleanup-последовательности host'а.
- **Retired token недоступен:** как в шаге 30 — после release обе
  entry спрашивают bridge-реестр по значению без разыменования,
  печатают stage 10 и возвращают `-2147483648`; retired claim-снапшот
  1 до/после. Граница как в шаге 30: адрес, переиспользованный новым
  live-token, удаляется из retired при создании; общий ABA и общая
  race-безопасность реестра вне проверенных сценариев не заявляются.
- **Воспроизводимость:** фактические argv/cwd/exit/UTC — в каждом логе
  `logs/`; версии: dotnet 10.0.401, gcc 11.4.0, LLVM 14.0.0 pinned
  user-local абсолютными путями с записанным `LD_LIBRARY_PATH`; target
  `x86_64-pc-linux-gnu`.

## 4. Метаданные, capability, IR (статика)

Пять fixture-сборок (completed, pending, fault, cancel, race — тело
`ReadAsync` по декларации идентично) и шаг 24 дают одну разрешённую
идентичность `InteropProbe.Reader.ReadAsync(): Task<int>` (TypeRef
`Task`1`/`System.Threading.Tasks`, generic arg I4, static, 0 generic
params; `logs/metadata-blob-compare.log` sha256
`ecaa251c5b5bed4079cd3a637bdf0d4479526e4ad4b22e0618b61f00e10c8380`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шаге 32:
`readValue directAwait/canSuspend=true`, `caller` propagated,
`obtainTask` без suspension. Cancel/fault/success ветки сегмента —
как в шаге 32; в completed fast-path ветке того же модуля
cancel/fault-запросов нет, в `obtainTask` их тоже нет (verifier §IR).

## 5. Контроли и чувствительность (без race-кредита)

- **Последовательная cancel-регрессия шага 32 (тот же lib)** (exit 0 ×2,
  `run-cancel-seed7.log` sha256 `17bedf37…582a80f`): ack→cancel как
  принято, без race-событий; доказывает сохранность последовательного
  пути и что race-предикат его в race-режиме отклоняет. Без race-кредита.
- **Fault-регрессия (тот же lib)** (exit 0 ×2): faultKind=2/code=31031,
  cancel-запрос отрицателен. Без race-кредита.
- **Success-регрессия `after` (тот же cancel-бинарь)** (exit 0 ×2):
  result 42/35, outcomeKind=0. Без race-кредита.
- **Completed fast path** (exit 0): тот же модуль, `claim=0`,
  fault/cancel-запросов 0. **Task-only obtain** (exit 0): только
  `read_async`, без query/extract/token/claim. Без race-кредита.
- **Race-предикат** (`race_predicate33.py`): race-трассы приняты exit 0
  под своими режимами; последовательные cancel/fault/after приняты под
  своими; кросс-режимные трассы (race-success↔race-cancel,
  cancel↔race-cancel, race-success на последовательной cancel,
  race-cancel на after, fault на race-cancel, after на race-success) и
  fastcompleted-контроль отклонены exit 1 — итого 5 accept / 8 reject
  (`logs/regression-race-summary.log` sha256
  `cc435b0f1f1e6c4a5d2ef7587820fb83e4ec4eb77cf3e03804ac5c8a3a4b5cb0`).
  Отказ строится не на одном значении результата: race-режимы требуют
  seq-перекрытия ENTER/TIDs/гейтов и терминальной привязки исхода.
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `781257050d4c0907d74475b369f9138010dae8fa1831c7c0d67746174c0b043b`):
  одинаковые argv-пути и cancel host, меняется только тело `.kolt`:
  call-вариант (режим cancel) `invocations=1 result=-987654322
  outcomeKind=3 outcomeCode=32031 cancelFlag=1`, nocall —
  `invocations=0 bridgeRead=0`, без bridge-входов.
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода.

## 6. Сохранённые неудачи

Первый полный прогон runner завершился exit 0 `failures=[]` — сохранённых
неудач runner нет. Первый проход verifier завершился exit 1 (166/167):
единственная FAIL — собственная preservation-проверка verifier
(`first-verifier-pass-preserved`: снимка первого прохода ещё не
существовало в момент проверки); кандидат при этом не менялся, все
runtime/IR/race-проверки первого прохода прошли. Снимок —
`logs/first-failed/verify-step33-firstpass.log` (sha256
`1813569e4b4e8eaa5cb26ccb687fb072a87325e2b81d81ef7552c1aca804dfeb`).
После сохранения снимка verifier перезапущен без изменения кандидата:
финально 167/167 PASS exit 0 (`logs/verify-step33.log` sha256
`d446efbad5e8a2618ad2af22099a5df02b98580e76d4b3c3bea22df5b8b33ff6`).
Дополнительно: derivation-адаптеры runner/verifier падали assert'ами на
предварительных текстовых заменах до первого запуска кандидата
(пробел в `Step 32`, опечатка якоря metadata-тегов, глобальная замена
`cancel-summary.log` внутри `regression-cancel-summary.log`); исправления
внесены в сами адаптеры (`adapt_runner33.py`, `adapt_verify33.py`),
runner/verifier перевыведены из pristine-копий шага 32 — исполняемого
кандидата эти падения не касались, сохранённых run-логгов они не
производят.

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(протокол в логах runner; caveat из плана сохранён), dotnet SDK 10.0.401,
gcc 11.4.0, python3; точные argv/cwd/exit/UTC — в каждом логе `logs/`.
Context7 (`/websites/learn_microsoft_en-us_dotnet`: `TrySetResult`/
`TrySetCanceled` возвращают false, если Task уже в финальном состоянии
— первый completion выигрывает без исключений; `Cancel()` не
возвращается, пока callback не завершился, и callbackи выполняются
синхронно на вызывающем потоке) консультировался до interop-кода;
гонка поэтому строится на TrySet*-возвратах, а cancel-сторона —
на синхронности `Cancel()`-callback'а. Codegraph консультировался
первым по существующим C#-символам (production frontend не тронут и не
является маршрутом; прототипный код под `.pdca/` в индекс не входит —
факты сверены чтением и компилятором). Compatibility:
`logs/compat-step33.log` + `logs/task-start-compat-step33.log` PASS
(backward-compatible; cumulative delta от task-start `a35bd10c…` не
выходит за `.pdca/`). Артефакты шагов 24–32 hash-checked неизменны
(runner pins + verifier §1). Новых внешних зависимостей, provisioning,
sudo, загрузок нет; production/normal-build/existing-tests не изменялись.

**Не заявляется:** одновременное исполнение обеих CAS-инструкций внутри
TCS (перекрываются интервалы попыток, §1); гонки callback с
release/destroy и конкурентный teardown; поздние callback при
teardown; ABA при переиспользовании адреса token; GC-поведение во время
suspend (root только `GCHandle` Normal, как в шагах 28–32); общая
безопасность реестров при конкурентном доступе; миграция корутины по
факту разных TIDs участников; произвольный планировщик CLR вне
проверенных сценариев; измерения; смешанный прототип. Полный #105
остаётся открытым.
