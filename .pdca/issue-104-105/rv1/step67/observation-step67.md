# Observation — Step 67: отмена, опубликованная inline внутри регистрации (#105, срез 105-INLINE-CANCEL)

Статус документа: DO-свидетельство шага 67 для независимого CHECK
(`105-INLINE-CANCEL-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step67-boundary.md`
(sha256 `e797c37079a9b81188922d3354e7d0883feff06a75d19da8b531fb80ec77f93c`):
`105-INLINE-CANCEL-1` (фактический Kolt-исходник компилируется в
исполняемую native-корутину; тот же Task, который наблюдался pending при
выборе пути `await`, становится `Canceled` в активном вызове регистрации;
его реальный CLR continuation **вложенно, на потоке регистрации**
вызывает native C ABI trampoline с opaque operation token до возврата из
регистрации; записанные при запуске состояние Task, границы регистрации,
OS TID и вложенный вызов отличают этот случай от уже отменённого Task,
callback другого потока между метками регистрации и `before` после
возврата ramp),
`105-INLINE-CANCEL-2` (inline-публикация откладывается: до acknowledgement
нет claim, resume или терминальной доставки; после фактического yield и
его подтверждения единственный синхронизированный claim приводит к одному
resume той же сгенерированной frame; native caller получает ровно один
`canceled`, не `fault` или `success`; нет re-entry, потерянного исхода или
managed unwinding через C ABI; последовательность
`Canceled → inline publication → defer → yield/ack → claim → resume →
native canceled` связана с тем же Task, token и frame),
`105-INLINE-CANCEL-3` (Task handle, token и frame остаются действительными
до последнего использования, включая активную регистрацию; cleanup
однократен, без повторного resume, concurrent destroy или использования
retired token в проверенном сценарии; команды/версии/target/exit codes
записаны).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `fe57954d0e035feb68ee924eb078132fcbfe22a4`, ветка
`experiment/104-105-native-async`; шаг 66 закрыт (`N=66/r=1/n=1/3`) и
принят только как отмена после возврата ramp, но до acknowledgement
(callback на B опубликовал исход, frame возобновилась на A; это не inline
cancellation и не миграция). Шаги 56 и 63 подтвердили inline-тайминг для
success и fault соответственно; готовый контроль inline cancellation не
был подтверждён. Не заявляются: миграция в `before` или `inline`,
прогресс loop в `before`, гонка completion/cancellation, concurrent ABA,
cleanup под forced GC. Inline TID доказывает порядок регистрации, не
перенос корутины. Полный #105 остаётся открытым.

## 1. Протокол без изменений + дельта шага (host: порядок `cancelinline`)

Компилятор `compiler/kolt_cancel_native.py` (sha256
`0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232`) и
мост `bridge/bridge.c` (sha256
`0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101`) —
байт-в-байт принятые артефакты шагов 32/65/66: тот же generated
resume-сегмент (pre-lowering IR `build/migrationawait.ll` sha256
`555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b`,
совпадает с шагом 32), cancel-ветка перед fault-веткой и перед
извлечением результата, терминальный canceled `result=-987654322`,
`outcome_kind=3`, `outcome_code=32031`, `cancel_flag=1`, единственный
`cmpxchg` claim-протокола с двумя флагами (outcome-ready + yield-acked)
и deferred-трассами stage=4 (completion path) / stage=5 (ack path).
Библиотека `build/libcancelawait.so` sha256
`75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de`
(пересобрана раннером из тех же исходников; pre-lowering IR неизменен).

Новая fixture `fixture-cancelinline/Reader.cs` (sha256
`b25f04a3e8189fddf02a9db529824e9bb2144b476f2c489046bce61c8536880f`,
выведена `scaffold67.py` из принятой fixture шага 66 тремя заменами):
TCS создаётся **без** `RunContinuationsAsynchronously` — иначе
continuation не исполняется inline на регистрирующем потоке (см. §7
Context7); комментарии шага 67. Декларация
`Reader.ReadAsync(): Task<int>`, `CancellationTokenSource` с
зарегистрированным `tcs.TrySetCanceled(cts.Token)` и
`RequestCancelPending()` (возвращает 1 только при наблюдаемом
`IsCanceled` того же Task после `cts.Cancel()`) — без изменений; сама
отмена не делает cleanup. Fixture `fixture-cancel/Reader.cs` (sha256
`c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5`,
с RCA) сохранена байт-в-байт для регрессий
cancelbefore/cancel/cancelmig на том же хосте/библиотеке.

Host `host/Program.cs` (sha256
`21f900dfe6a038b0994f233494d9e2066dfd25e5262f9d41ec266054229cdf30`,
дельта — `adapt_host67.py` на принятом host шага 66): только новый
pending-режим `cancelinline`, собираемый отдельным хостом
`host-cancelinline/CancelInlineHost.csproj` против
`fixture-cancelinline` (хосты `host-cancel`/`host-fault`/`host-completed`
— против cancel/fault/completed фикстур, тот же `host/Program.cs`):

- в callback регистрации continuation (`OnRegisterContinuationCallback`,
  ещё внутри не вернувшегося `ContinueWith`-вызова из generated-кода и
  на потоке A) при `_mode == "cancelinline"` хост печатает
  `REGISTER_INLINE_GATE_BEFORE` (Task ещё не завершён:
  `taskCompletedBeforeGate=False`,
  `taskStatusBeforeGate=WaitingForActivation`), вызывает
  `Reader.RequestCancelPending()` на том же Task (вызов защищён
  `#if CANCEL_FIXTURE`; mode запускается только на cancelinline-хосте)
  и печатает `REGISTER_INLINE_GATE_DONE` (Task уже `Canceled`);
- только затем выполняется `ContinueWith(..., ExecuteSynchronously,
  TaskScheduler.Default)` — на уже `Canceled` antecedent CLR вызывает
  continuation inline, во время самой регистрации, на потоке A;
- после настоящего suspension и возврата ramp хост печатает
  `HOST_DEFERRED_OBSERVED_INLINE` (`inlineAlready=True`, нулевое
  извлечение), затем `HOST_YIELD_ACK` → `@kolt_token_ack_yield`:
  единственный claim origin=2 возобновляет ту же frame на потоке A, где
  cancel-ветка извлекает терминальный Canceled ровно один раз;
- режимы `cancelbefore` (before, origin=2, pool-поток B), `cancelmig`
  (after, origin=1, миграция на B), `cancel` (шаг 32), `fault` (31031)
  и `after` (success) сохранены на остальных хостах и той же библиотеке.

Прямой путь: CLR continuation → `@kolt_resume_token`, host loop-owner
→ `@kolt_token_ack_yield`; resume выполняет только claim-победитель.
Libuv wakeup для await, выделенный ожидающий поток для await, Kolt
scheduler, синхронное ожидание awaited Task и polling в маршруте
отсутствуют (bench-inline-gate — только упорядочивание контролируемого
сценария внутри callback регистрации; доставка исхода — ack claim/resume,
а не ожидание awaited Task).

## 2. Cancelinline-путь (105-INLINE-CANCEL-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–32/56/63/66
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
Supervisor спавнит не-pool Thread A и join'ит его. На A generated-
корутина создаёт реальный Task, один запрос `is_completed`
(`completed=False`, `status=WaitingForActivation`, queries=1), входит
в `register_continuation` с opaque token — и все дальнейшие события
inline-фазы происходят до возврата этого вызова и до suspension:

```
A: TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False status=WaitingForActivation
A: BRIDGE_ENTER op=register_continuation handle=1 token=<opaque> calls=1
A: REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False taskStatusBeforeGate=WaitingForActivation (тот же handle/taskId/token, osTid=A)
A: RequestCancelPending()  -> тот же Task становится Canceled (cts.Cancel -> TrySetCanceled(cts.Token))
A: REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True taskStatusAfterGate=Canceled (osTid=A)
A: CLR_CONTINUATION_ENTER antecedentStatus=Canceled (тот же handle/taskId/token, osTid=A, A жив)
   -> stage1 outcome=0 acked=0 -> stage4 outcome=1 acked=0 claim=0 resume_count=0 osTid=A (deferred, без resume)
   -> CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483647
   -> CLR_CONTINUATION_DEFERRED
A: CONTINUATION_REGISTERED antecedentCompleted=True continuationEnterSoFar=1 (метка после возврата ContinueWith)
A: BRIDGE_EXIT op=register_continuation ret=1
A: CORO_PROBE_BEFORE (внутри корутины, tid=A, seq=1, тот же token/child frame) -> coro.suspend
A: HOST_AFTER_YIELD_RETURN -> HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 claim=0 (parentDone=0, suspension genuine)
A: HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True inlineGateRet=1 outcome=1 acked=0 claim=0 resume_count=0 continuationEnter=1 continuationAfter=1 continuationResult=-2147483647 continuationOsTid=A cancelExtracts=0 resultExtracts=0 faultExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled
A: HOST_YIELD_ACK -> stage11 (outcome=1 acked=0) -> stage6 claim=1 origin=2 resume_count=1
   -> CORO_PROBE_AFTER (тот же frame/token, tid=A, distinct=0)
   -> TASK_CANCEL_QUERY status=Canceled (A)
   -> TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031 (osTid=A)
   -> release handle -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 acked=1 outcome=1 claim=1
-> reprobe stage9 refused (result=-987654322, claim/resume_count=1)
-> destroys×1 -> token release 1/0 -> retired stage10×2 (INT_MIN)
-> RESULT=OK mode=cancelinline … exit процесса 0, stderr пуст
```

3 прогона exit 0: `logs/run-cancelinline-001.log` (sha256
`80dad6f753b0038dd8a623c3863cd8fd26248863f3fd8bac167e67f6aee6c4ad`,
seed7), `run-cancelinline-002.log` (sha256
`38bd48c56bb23afada9964a8136a266b4b598054f75d474c1bbe868282592abe`,
seed7), `run-cancelinline-seed0.log` (sha256
`822c498133de07fb8f7aa94ce760e0e8a93c5bcb1252d3334b27dae190bfcd0f`,
seed0) — результат canceled от seed не зависит и ни в одном прогоне не
равен `seed+35`. Ключевые различения:

- **Pending при выборе пути, Canceled внутри регистрации:**
  единственный `TASK_QUERY_COMPLETED completed=False
  status=WaitingForActivation` строго раньше
  `REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False
  taskStatusBeforeGate=WaitingForActivation`; тот же handle/taskId/token
  в `REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True
  taskStatusAfterGate=Canceled`. Это отличает inline от already-cancelled
  Task (там запрос дал бы `completed=True` на уже завершённом Task, а
  `taskCompletedBeforeGate` не был бы `False`) и от completed fast path
  (там регистрации/claim нет вовсе — fast-контроль §5:
  `bridgeRegister=0 claim=0`).
- **Inline на потоке регистрации, до метки регистрации:**
  `CLR_CONTINUATION_ENTER … osTid=A` строго между
  `REGISTER_INLINE_GATE_DONE` и `CONTINUATION_REGISTERED`
  (`continuationEnterSoFar=1`, `antecedentCompleted=True` в метке
  регистрации, `BRIDGE_EXIT op=register_continuation` после неё);
  хост дополнительно assert'ит тождество потока
  (`CHECK_PASS inline continuation osTid=<A> expected same thread A=<A>`),
  а verifier сверяет `cont.osTid == THREAD_A_ENTER.osTid ==
  gate.osTid == stage4.osTid`. Continuation не мог выполниться на A до
  `CONTINUATION_REGISTERED`, кроме как внутри ещё не вернувшегося
  registration-вызова; это отличает inline от callback другого потока,
  случайно пришедшего между метками регистрации (там osTid ≠ A).
  Публикация — `RESUME_TRACE stage=4 … outcome=1 acked=0 claim=0
  resume_count=0 osTid=A` до `CONTINUATION_REGISTERED` и до
  `HOST_YIELD_OBSERVED`.
- **Отличие от `before`:** маркеры `HOST_CANCEL_REQUESTING_BEFORE_ACK` /
  `HOST_CANCEL_GATE_DONE_BEFORE_ACK` / `HOST_DEFERRED_OBSERVED_BEFORE_ACK`
  в inline-трассах отсутствуют (предикат требует count=0),
  `HOST_YIELD_OBSERVED` уже несёт `taskState=Completed outcome=1 acked=0`
  (а не `Pending/0/0` порядка before), continuation — поток A внутри
  регистрации, а не pool-поток B после возврата ramp; `probe_before`
  (seq=1, tid=A) записан уже после inline-публикации, но до suspension
  той же frame. Пример run1: A=1676412, continuation тот же A.
- **Отложенность без преждевременного resume:** до ack `claim=0
  resume_count=0`, `probe_after` отсутствует, извлечений нет
  (`HOST_DEFERRED_OBSERVED_INLINE cancelExtracts=0 resultExtracts=0
  faultExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0
  bridgeRelease=0`), stage=4 возвращает DEFERRED-значение, active frame
  не возобновляется и повторно не входит (единственный `CORO_PROBE_AFTER`
  — после ack).
- **Ack claim доставляет ровно один resume той же frame:** после ack
  единственный stage6 (origin=2), `CORO_PROBE_AFTER` тот же token/
  childframe (tid=A, seq=1, distinct=0), `TASK_CANCEL_EXTRACT` ровно один
  раз на A (`cancelExtractOsTid` == probe_after == beforeTid == A ==
  continuation osTid), `HOST_ACK_RETURN ack_result=-987654322`. Трасса
  `Canceled → inline publication (stage4) → defer → yield/ack (stage11) →
  claim (stage6) → resume (probe_after) → native canceled` показывает
  реальную доставку: без преждевременного resume (probe_after только
  после ack), без потерянного пробуждения (inline-deferred исход сохранён
  в token и забран ack-claim'ом), без завершения только в хосте
  (извлечение и терминальный исход производит generated cancel-сегмент
  той же frame).
- **Один терминальный canceled, отличимый от fault и success:**
  `result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1`,
  `cancelExtracts=1`, `resultExtracts=0` (`bridgeResult=0`, строки
  `TASK_RESULT_EXTRACT` нет), `faultExtracts=0`
  (`bridgeIsFaulted=0`/`bridgeFaultCode=0`); fault-исход
  `-987654321`/kind2/31031 и success `seed+35` той же библиотекой
  различаются регрессиями (§5).
- **Исключение не пересекает C ABI:** continuation после deferred-
  возврата и ack/host после canceled-возврата завершаются штатно;
  unhandled-исключений в stdout/stderr нет, процесс exit 0 (`Task.Result`
  на отменённом Task не читается: cancel-колбэки читают только
  `Status`/`IsCanceled`).

Before-регрессия шага 66 на том же исполняемом cancel-хосте и той же
библиотеке (режим `cancelbefore`): 3 прогона exit 0, origin=2, pool-
continuation после ramp return — порядок различим на разных
хостах/фикстурах и на одной библиотеке. Ack-first регрессии шага 65/32
(`cancelmig`/`cancel`): exit 0, origin=1. Plain-fault (режим `fault`):
exit 0, kind2/31031. Success-регрессия (режим `after`): exit 0,
`result=42/35`, `outcomeKind=0`.

## 3. Lifetime, claim, retired (105-INLINE-CANCEL-3)

Как в принятых шагах 32/62/63/65/66, без изменений протокола: единая
claim-точка (один `cmpxchg` в pre-lowering и lowered IR — verifier
считает инструкции), `resume_count=1`, `probe_after seq=1`, stage6
ровно один; живой reprobe уходит в stage 9 с тем же терминальным
canceled, claim/resume_count остаются 1. Within-registration валидность:
Task rooted `GCHandle` с момента read-callback до единственного release
в cancel-сегменте resume (после извлечения cancel-кода; вторая проба из
host даёт ret=0/Missing) — handle живёт и через активный вызов
регистрации (gate, inline continuation и trampoline несут тот же
handle/taskId/token); opaque token валиден через inline-публикацию
внутри регистрации и до release после destroys на A; frame не
уничтожается до завершения resume (probe_before после inline-публикации
— та же child frame, `tokenChildNow` равен child из yield). Ранний
inline-исход сам по себе ничего не освобождает: в
`HOST_DEFERRED_OBSERVED_INLINE` наблюдаемо `bridgeRelease=0`, а первое
(и единственное) `BRIDGE_ENTER op=release` стоит строго после
`TASK_CANCEL_EXTRACT` (indices-предикат runner/predicate/verifier).
Destroy child/parent ровно по одному (повторы guarded), token release
ровно один раз (1 затем 0); после release обе entry по устаревшему
указателю отказываются retired-реестром моста по значению (stage10×2,
`retiredClaim=1` до/после, INT_MIN). В cancelinline-трассах все счётчики
RESULT связаны с той же операцией (handle/taskId/token/child/parent,
TID'ы), cleanup наблюдается до выхода процесса (`SUPERVISOR_JOINED`).
Повторного resume, concurrent destroy и использования retired token в
проверенном порядке нет.

## 4. Метаданные, capability, IR (статика)

Пять fixture-сборок (completed, pending, fault, cancel, cancelinline —
тело `ReadAsync` идентично по декларации) и шаг 24 дают одну
разрешённую идентичность `InteropProbe.Reader.ReadAsync(): Task<int>`
(TypeRef `Task`1`/`System.Threading.Tasks`, generic arg I4, static,
0 generic params; `logs/metadata-blob-compare.log` sha256
`bb830d4d4b2c56a9187e649b0e7e85271bca30b4ec841f2082c5b616bc592bc2`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шагах
32/65/66 (`build/cancelawait-capability.json` sha256
`e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b`:
`readValue directAwait/canSuspend=true`, `caller` propagated,
`obtainTask` без suspension). Cancel-ветка видна в pre-lowering и
lowered IR (§1): `probe_after` первый в resume-сегменте, затем
`kolt_clr_task_is_canceled` перед fault-запросом и перед любым
извлечением результата; в cancel-блоке нет
`kolt_clr_task_result_i32`/`kolt_clr_task_fault_code` (verifier
проверяет по блокам IR и в lowered IR).

## 5. Контроли и чувствительность (без inline-кредита)

- **Предикат** (`inlinecancel_predicate67.py` sha256
  `81c3dd518dc3d5fb0c2ece66b2647f0d3c65dd377df61caf94205c8460fa04c1`):
  cancelinline-трассы приняты exit 0 только под режимом cancelinline;
  cancelbefore — только под cancelbefore; cancelmig — только под
  cancelmig; cancel — только под cancel; faultreg — только под fault;
  after — только под after; кросс-режимные трассы (включая
  inline↔before, inline↔ack-first, различаемые gate-маркерами,
  stage4-таймингом и origin) и fastcompleted/obtain отклонены exit 1
  (9 accept / 34 reject;
  `logs/regression-inlinecancel-summary.log` sha256
  `b35e2578390f8603a5dfe34c5ba777790a8742cf62465b77a6f523a8e9d03a27`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `721ff17b71fd506e7f029d31973bb088e67c27d9417f66f79a2cb8c7e8974306`):
  одинаковые argv-пути и cancelinline-host, меняется только тело `.kolt`:
  call-вариант (режим cancelinline) `invocations=1 result=-987654322
  outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelMig=0
  earlyCancel=0 deferredBeforeAck=0 inlineCancel=1 inlineAlready=1
  inlineGateRet=1`, nocall — `invocations=0 bridgeRead=0`.
- **Before/ack-first регрессии того же бинаря** (exit 0): cancelbefore
  (шаг 66), cancelmig (шаг 65), cancel ×4 (шаг 32), faultreg (шаг 31,
  kind2/31031, cancel-запрос отрицателен), after 42/35 (outcomeKind=0).
  Без inline-кредита; доказывают различимость порядков на одной
  библиотеке (before — на cancel-хосте, inline — на cancelinline-хосте).
- **Completed fast path / Task-only obtain** (exit 0) — без
  cancel/fault-кредита, как в шагах 32/65/66.
- **Integer slice**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода.

## 6. Сохранённые неудачи

- **Scaffold67, якоря до записи**: первые два запуска scaffold
  останавливались на assert'ах текстовых якорей (`&lt;int&gt;` в
  XML-комментарии fixture; проверка TCS-конструкции по сплиту на первом
  `ReadAsync()` в комментарии класса) — до записи в кандидатную fixture
  либо с перезаписью той же fixture из принятой копии шага 66;
  исправлены только якоря scaffold, кандидатные исходники этим не
  менялись (финальный derived sha256 совпал при повторном запуске).
- **Runner, первый проход**: exit 1 `NameError: name 'STEP66' is not
  defined` (env-пины существующих шагов, включая шаг 66, ещё не записаны;
  ни одной сборки/прогона не произведено, кандидатная fixture/host/
  compiler не тронуты). Причина — якорь вставки переменной `STEP66` в
  `adapt_runner67.py` (путь шага 65 не содержит подстроки `step66`).
  Снимок сохранён в `logs/first-failed-runner/`
  (`firstpass-note.log` + env-логи через `preserve_runner67_firstpass.py`);
  `adapt_runner67.py` исправлен (assert якоря), runner восстановлен из
  принятой копии шага 66 и пере-адаптирован; финальный раннер exit 0,
  `failures=[]` (`logs/inlinecancel-summary.log` sha256
  `89cf84bc81523999c00a015e49dd7612f232d0050c5ef4733a16d29e1d6594af`).
- **Adapt-якоря (до записи)**: `adapt_runner67.py` до успешной записи
  несколько раз останавливался на assert'ах текстовых якорей runner
  (отступ списка пинов, tuple resolved-фикстур, текст sensitivity) и
  один раз записал runner с разорванной строкой summary-note
  (regex-замена `\n`); файл восстановлен из принятой копии шага 66,
  `re.sub` заменён на lambda-замену, повторная адаптация прошла
  `py_compile`. Кандидатные трассы между этими итерациями не менялись
  (runner ещё не запускал кандидат).
- **Verifier, первый проход**: exit 1, 270/271. Единственный отказ —
  `first-verifier-pass-preserved` (снимок первого прохода ещё не
  существовал до этого прогона). Первый проход сохранён дословно:
  `logs/first-failed/verify-step67-firstpass.log` sha256
  `4da6a89a6c55a79026ec683acec61d2cfce1be5913ba22715a1f776dd0bef186`.
  Исправлений verifier не потребовалось: финальный verifier (sha256
  `90c867f988eda82bca67e73511ea4f18a39a399c604dfe1d390f74cd60419246`) —
  та же версия, что дала первый проход, а кандидат между проходами не
  менялся. Финал: 271/271 PASS exit 0 (`logs/verify-step67.log` sha256
  `b6750a8c70a5b42b12ada0f2c5f18a161f929c26dca78a20c79342e9c2f7f947`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC/target в каждом логе `logs/`; caveat плана
сохранён), dotnet 10.0.401, gcc 11.4.0, python3; target
`x86_64-pc-linux-gnu`. Context7 (`/dotnet/runtime`, консультировался до
изменения async/registration harness): `ContinueWith` с
`ExecuteSynchronously` может выполнить continuation до возврата из
`ContinueWith`, если antecedent уже завершён (`ContinueWithCore` →
`Run(canInlineContinuationTask: true)`); TCS без
`RunContinuationsAsynchronously` допускает inline continuations, а с ней
`canInlineContinuations=false` и continuation никогда не исполняется
inline на завершающем потоке — отсюда выбор TCS без RCA в
cancelinline-фикстуре и с RCA в cancel-фикстуре; codegraph
консультировался первым по существующим C#-символам (production
frontend не тронут и не является маршрутом; прототипный код под
`.pdca/` в индекс production не входит — факты сверены чтением и
компилятором). Compatibility: `logs/compat-step67.log` (sha256
`bc8bc1a2918cee796ce23a3832b2f8b506f64ef0bff63facf011f01ed7ef3f72`) +
`logs/task-start-compat-step67.log` (sha256
`cddf5f21d00f2ce7a32d7aea219fcb322f25a012025434e51f7f66577087f17b`)
PASS (backward-compatible; cumulative delta от task-start `a35bd10c…` —
все пути под `.pdca/`). Артефакты шагов 24–32/64/65/66 hash-checked
неизменны (runner pins + verifier §1). Новых внешних зависимостей,
provisioning, загрузок и sudo нет; production/normal-build/existing-tests
не изменялись.

**Не заявляется:** миграция корутины в `before`/`inline` (resume на
потоке A при ack-claim и inline-публикация на A — наблюдаемые следствия
claim-протокола/порядки, не миграционное доказательство шага 67; inline
TID доказывает порядок регистрации, не перенос корутины); прогресс loop
в `before`; новая гонка completion/cancellation; concurrent ABA;
cleanup под forced GC; измерения; смешанный прототип. Полный #105
остаётся открытым.

## 8. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step67/run_step67.py        # exit 0 failures=[]; build + cancelinline/before/mig/cancel/fault/after + controls
python3 .pdca/issue-104-105/rv1/step67/collect_compat67.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step67/verify_step67.py     # exit 0 (logs/verify-step67.log, 271/271)
```
