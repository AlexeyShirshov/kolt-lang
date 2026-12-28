# Observation — Step 63: async fault, опубликованный inline внутри регистрации (#105, срез 105-INLINE-FAULT)

Статус документа: DO-свидетельство шага 63 для независимого CHECK
(`105-INLINE-FAULT-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step63-boundary.md`
(sha256 `e85f98d9f1a8fd45cc9a4585d091726cc7d351d79af36d622683629df7f9c955`):
`105-INLINE-FAULT-1` (при выборе пути `await` тот же реальный Task ещё
pending; внутри активного вызова регистрации он становится `Faulted`, а
его continuation **inline**, на потоке регистрации, вызывает native C ABI
trampoline с opaque token; исход сохраняется без claim или resume
активной frame; записанные состояние Task, границы регистрации, вложенный
вызов continuation и OS TID отличают inline-fault от completed fast path,
`before` после возврата ramp и callback другого потока между двумя
метками регистрации),
`105-INLINE-FAULT-2` (после фактического yield и его подтверждения — один
синхронизированный claim и один resume той же сгенерированной frame;
native caller получает ровно один `fault` исходного Task, не success,
cancellation или вторичный diagnostic fault; используется fixture с
бросающим `Message`; если getter читается, вторичное исключение
удерживается на managed-стороне; отчёт различает защищённое исполненное
чтение `Message` и намеренный отказ читать его — неисполненный accessor
не засчитывается),
`105-INLINE-FAULT-3` (Task handle, token и frame действительны до
последнего использования, включая активный вызов регистрации; cleanup
однократен, без повторного resume, concurrent destroy или использования
retired token в проверенном порядке).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `eada4cf71e53660bdf91300a3c59b50fdcb9e823`, ветка
`experiment/104-105-native-async`; шаг 62 закрыт (`N=62/r=1/n=1/3`) и
принят только как before-fault (публикация после возврата ramp, но до
подтверждения yield, бросающий `Message` прочитан под защитой). Шаг 56
подтвердил inline-тайминг для success, а не для fault; эти результаты не
заменяют проверку их сочетания. Обязательная миграция A→B остаётся
принята в сценарии шага 29 с completion после подтверждённого yield и на
inline не переносится. Не заявляются: миграция на fault-пути, отмена,
прочие диагностические аксессоры (`StackTrace`/`ToString`/`InnerException`
и т. п.), конкурентный ABA, новые гарантии cleanup при forced GC,
измерения и смешанный прототип. Полный #105 остаётся открытым.

## 1. Протокол без изменений + дельта шага (host: порядок `faultinline`)

Компилятор `compiler/kolt_fault_native.py` (sha256
`0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0`) и
мост `bridge/bridge.c` (sha256
`e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5`) —
байт-в-байт принятые артефакты шагов 31/61/62: тот же generated
resume-сегмент (pre-lowering IR `build/migrationawait.ll` sha256
`5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad`,
совпадает с шагами 31/61/62; lowered IR sha256
`97ed190aeeb69659f81944bef6569400bc54b64dec7700e46b1d7e2e54aa01ba`),
fault-ветка перед извлечением результата, терминальный fault
`result=-987654321`, `fault_kind=2`, единственный `cmpxchg`
claim-протокола с двумя флагами (outcome-ready + yield-acked) и
deferred-трассами stage=4 (completion path) / stage=5 (ack path).
Библиотека `build/libfaultawait.so` sha256
`e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1` —
байт-в-байт совпадает с принятой библиотекой шагов 61/62.

Новая fixture `fixture-faultinline/Reader.cs` (sha256
`bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd`,
выведена `scaffold63.py` из принятой fixture шага 61/62 только тремя
заменами): (1) TCS создаётся **без** `RunContinuationsAsynchronously` —
иначе continuation никогда не исполняется inline на завершающем/
регистрирующем потоке (см. §7 Context7); (2) вторичный текст getter'а —
`second-exception-from-Message-getter-step63-diag` (отличает inline-
фикстуру от step61-фикстуры в трассах); (3) комментарии. Декларация
`ReadAsync(): Task<int>` и класс `BadMessageException` (getter `Message`
при фактическом чтении печатает `DIAG_MESSAGE_GETTER_ATTEMPT` и бросает
второе `System.InvalidOperationException`) — без изменений; сама fixture
`Message` никогда не читает. Fixture `fixture-faultdiag/Reader.cs`
(sha256 `92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a`)
сохранена байт-в-байт для регрессий faultbefore/faultdiag/fault/after на
том же хосте/библиотеке.

Host `host/Program.cs` (sha256
`50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac`,
дельта — `adapt_host63.py` на принятом host шага 62): только новый
pending-режим `faultinline`, собираемый отдельным хостом
`host-inline/FaultInlineHost.csproj` против `fixture-faultinline`
(хосты `host-fault`/`host-completed` — против faultdiag/completed
фикстур, тот же `host/Program.cs`):

- в callback регистрации continuation (`OnRegisterContinuationCallback`,
  ещё внутри не вернувшегося `ContinueWith`-вызова из generated-кода и
  на потоке A) при `_mode == "faultinline"` хост печатает
  `REGISTER_INLINE_GATE_BEFORE` (Task ещё не завершён), вызывает
  `Reader.FaultPendingBadMessage()` на том же Task и печатает
  `REGISTER_INLINE_GATE_DONE` (Task уже `Faulted`); вызов защищён
  `#if COMPLETED_FIXTURE` для completed-сборки;
- только затем выполняется `ContinueWith(..., ExecuteSynchronously,
  TaskScheduler.Default)` — на уже `Faulted` antecedent CLR вызывает
  continuation inline, во время самой регистрации, на потоке A;
- после настоящего suspension и возврата ramp хост печатает
  `HOST_DEFERRED_OBSERVED_INLINE` (`inlineAlready=True`, нулевое
  извлечение), затем `HOST_YIELD_ACK` → `@kolt_token_ack_yield`:
  единственный claim origin=2 возобновляет ту же frame на потоке A;
  внутри resume-сегмента защищённое чтение `inner.Message` в
  `OnFaultCodeCallback` (унаследовано от шага 61 без изменений:
  локальный try/catch, `caught-threw`, код 31061 по типу исходного
  исключения) фактически выбрасывает step63-вторичное исключение и
  перехватывается на managed-стороне;
- режимы `faultbefore` (before, origin=2, pool-поток), `faultdiag`
  (after, origin=1), `fault` (31031) и `after` (success) сохранены на
  fault-хосте и той же библиотеке.

Прямой путь: CLR continuation → `@kolt_resume_token`, host loop-owner
→ `@kolt_token_ack_yield`; resume выполняет только claim-победитель.
Libuv wakeup для await, выделенный ожидающий поток для await, Kolt
scheduler, синхронное ожидание awaited Task и polling в маршруте
отсутствуют (bench-inline-gate — только упорядочивание контролируемого
сценария внутри callback регистрации; доставка исхода — ack claim/resume,
а не ожидание awaited Task).

## 2. Faultinline-путь (105-INLINE-FAULT-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–31/56/61/62
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
Supervisor спавнит не-pool Thread A и join'ит его. На A generated-
корутина создаёт реальный Task, один запрос `is_completed`
(`completed=False`, `status=WaitingForActivation`, queries=1), входит
в `register_continuation` с opaque token — и всё дальнейшие события
inline-фазы происходят до возврата этого вызова и до suspension:

```
A: TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False status=WaitingForActivation
A: BRIDGE_ENTER op=register_continuation handle=1 token=<opaque> calls=1
A: REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False taskStatusBeforeGate=WaitingForActivation (тот же handle/taskId/token, osTid=A)
A: FaultPendingBadMessage()  -> тот же Task становится Faulted
A: REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True taskStatusAfterGate=Faulted (osTid=A)
A: CLR_CONTINUATION_ENTER antecedentStatus=Faulted (тот же handle/taskId/token, osTid=A, A жив)
   -> stage1 outcome=0 acked=0 -> stage4 outcome=1 acked=0 claim=0 resume_count=0 osTid=A (deferred, без resume)
   -> CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483647
   -> CLR_CONTINUATION_DEFERRED
A: CONTINUATION_REGISTERED antecedentCompleted=True continuationEnterSoFar=1 (метка после возврата ContinueWith)
A: BRIDGE_EXIT op=register_continuation ret=1
A: CORO_PROBE_BEFORE (внутри корутины, tid=A, seq=1, тот же token/child frame) -> coro.suspend
A: HOST_AFTER_YIELD_RETURN -> HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 claim=0 (parentDone=0, suspension genuine)
A: HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True outcome=1 acked=0 claim=0 resume_count=0 continuationEnter=1 continuationResult=-2147483647 continuationOsTid=A faultExtracts=0 resultExtracts=0 bridgeFaultCode=0 bridgeIsFaulted=0 antecedentStatus=Faulted
A: HOST_YIELD_ACK -> stage11 (outcome=1 acked=0) -> stage6 claim=1 origin=2 resume_count=1
   -> CORO_PROBE_AFTER (тот же frame/token, tid=A, distinct=0)
   -> TASK_FAULT_QUERY status=Faulted (A)
   -> DIAG_MESSAGE_GETTER_ATTEMPT (getter вызван на A после ack и бросил step63-второе исключение)
   -> TASK_FAULT_EXTRACT status=Faulted innerType=InteropProbe.BadMessageException
      innerMessage=<message-getter-threw> messageDiag=caught-threw
      secondType=System.InvalidOperationException
      secondMessage=second-exception-from-Message-getter-step63-diag faultCode=31061
   -> release handle -> stage2/3 result=-987654321 fault_kind=2 fault_code=31061
   -> HOST_ACK_RETURN ack_result=-987654321 acked=1 outcome=1 claim=1
-> reprobe stage9 refused (result=-987654321, claim/resume_count=1)
-> destroys×1 -> token release 1/0 -> retired stage10×2 (INT_MIN)
-> RESULT=OK mode=faultinline … exit процесса 0, stderr пуст
```

3 прогона exit 0: `logs/run-faultinline-001.log` (sha256
`0ef30cd5445a3790707b3964543c066600b34863ba88dbc6d1ac24818e05b653`,
seed7), `run-faultinline-002.log` (sha256
`39dad8e40300b11b6f334eb4e81ec98315341e74d02cd212c1b96fd650701e8b`,
seed7), `run-faultinline-seed0.log` (sha256
`ae0e47a7bd1e9b2f1f2687a0c2259bbc0dd8406d8bc45316c6cb26e4dc50ddd8`,
seed0) — результат fault от seed не зависит. Ключевые различения:

- **Pending при выборе пути, Faulted внутри регистрации:**
  единственный `TASK_QUERY_COMPLETED completed=False
  status=WaitingForActivation` строго раньше
  `REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False
  taskStatusBeforeGate=WaitingForActivation`; тот же handle/taskId/token
  в `REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True
  taskStatusAfterGate=Faulted`. Это отличает inline от completed fast
  path (там запрос дал бы `True`, регистрации/claim нет вовсе —
  fast-контроль §5: `bridgeRegister=0 claim=0`).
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
- **Отличие от `before`:** маркеры `HOST_FAULTING_GATE_BEFORE_ACK` /
  `HOST_FAULT_GATE_DONE_BEFORE_ACK` в inline-трассах отсутствуют
  (предикат требует count=0), `HOST_YIELD_OBSERVED` уже несёт
  `taskState=Completed outcome=1 acked=0` (а не `Pending/0/0` порядка
  before), continuation — поток A внутри регистрации, а не pool-поток
  после возврата ramp; `probe_before` (seq=1, tid=A) записан уже после
  inline-публикации, но до suspension той же frame.
- **Отложенность без преждевременного resume:** до ack `claim=0
  resume_count=0`, `probe_after` отсутствует, извлечений нет
  (`HOST_DEFERRED_OBSERVED_INLINE faultExtracts=0 resultExtracts=0
  bridgeFaultCode=0 bridgeIsFaulted=0`), stage=4 возвращает
  DEFERRED-значение, active frame не возобновляется и повторно не
  входит (единственный `CORO_PROBE_AFTER` — после ack).
- **Getter выбросил именно после ack на resume-потоке A и был
  перехвачен:** `DIAG_MESSAGE_GETTER_ATTEMPT` ровно один раз, между
  `CORO_PROBE_AFTER` и `TASK_FAULT_EXTRACT`, `thread` равен managed
  потоку A (verifier сверяет с `THREAD_A_ENTER`), строго после
  `HOST_YIELD_ACK`. `TASK_FAULT_EXTRACT` несёт `messageDiag=caught-threw`,
  `innerMessage=<message-getter-threw>` и step63-идентичность второго
  исключения (`second-exception-from-Message-getter-step63-diag`).
  Это отличает перехваченный сбой чтения от намеренного решения не
  читать (в этом случае маркера попытки не было бы и `caught-threw` не
  засчитывался бы; неисполненный accessor здесь не засчитывается —
  маркер именно исполненного чтения).
- **Сбой диагностики не подменил исход:** ровно один терминальный
  `fault` после ack — `HOST_ACK_RETURN ack_result=-987654321`,
  `result=-987654321 faultKind=2 faultCode=31061`, origin=2,
  faultExtracts=1, resultExtracts=0 (`bridgeResult=0`, строки
  `TASK_RESULT_EXTRACT` нет), claim/resume_count=1, один stage6.
  Код 31061 связан с типом исходного исключения и фактом перехвата.
  Ни success (`seed+35`), ни cancellation, ни вторичный diagnostic
  fault нативным вызывающим не получены.
- **Исключение не пересекает C ABI:** continuation после deferred-
  возврата и ack/host после fault-возврата завершаются штатно;
  unhandled-исключений в stdout/stderr нет, процесс exit 0.

Before-регрессия шага 62 на том же исполняемом fault-хосте и той же
библиотеке (режим `faultbefore`): 3 прогона exit 0, origin=2, pool-
continuation после ramp return, код 31061 — порядок различим на
разных хостах/фикстурах и на одной библиотеке. After-регрессия шага 61
(режим `faultdiag`): 3 прогона exit 0, origin=1, код 31061.
Plain-fault (режим `fault`): 2 прогона exit 0, code 31031,
`faultMessageDiag=ok`, getter-попытки нет. Success-регрессия (режим
`after`): 2 прогона exit 0, `result=42/35`, `faultKind=0`.

## 3. Lifetime, claim, retired (105-INLINE-FAULT-3)

Как в принятых шагах 31/61/62, без изменений протокола: единая
claim-точка (один `cmpxchg` в pre-lowering и lowered IR — verifier
считает инструкции), `resume_count=1`, `probe_after seq=1`, stage6
ровно один; живой reprobe уходит в stage 9 с тем же терминальным
fault, claim/resume_count остаются 1. Within-registration валидность:
Task rooted `GCHandle` с момента read-callback до единственного
release в fault-сегменте resume (после извлечения диагностических
данных; вторая проба из host даёт ret=0/Missing) — handle живёт и
через активный вызов регистрации (gate, inline continuation и
trampoline несут тот же handle/taskId/token); opaque token валиден
через inline-публикацию внутри регистрации и до release после destroys
на A; frame не уничтожается до завершения resume (probe_before после
inline-публикации — та же child frame, `tokenChildNow` равен child из
yield). Destroy child/parent ровно по одному (повторы guarded), token
release ровно один раз (1 затем 0); после release обе entry по
устаревшему указателю отказываются retired-реестром моста по значению
(stage10×2, `retiredClaim=1` до/после, INT_MIN). В faultinline-трассах
все счётчики RESULT связаны с той же операцией
(handle/taskId/token/child/parent, TID'ы), cleanup наблюдается до
выхода процесса (`SUPERVISOR_JOINED`). Повторного resume, concurrent
destroy и использования retired token в проверенном порядке нет.

## 4. Метаданные, capability, IR (статика)

Четыре fixture-сборки (completed, pending, faultdiag, faultinline) и
шаг 24 дают одну разрешённую идентичность
`InteropProbe.Reader.ReadAsync(): Task<int>` (TypeRef `Task`1`/
`System.Threading.Tasks`, generic arg I4, static, 0 generic params;
`logs/metadata-blob-compare.log` sha256
`a2cd721abe64c371c181311609658c07ee96b0adf46064e96a6cad9979748eab`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шагах
31/61/62 (`build/faultawait-capability.json` sha256
`e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b`).
Fault-ветка видна в pre-lowering и lowered IR (§1).

## 5. Контроли и чувствительность (без inline-кредита)

- **Предикат** (`inlinefault_predicate63.py` sha256
  `9545802250d4da4bb1a4c10d0a6a7be519af98c0ed3f36fe798e6c2991d68ef5`):
  faultinline-трассы приняты exit 0 только под режимом faultinline;
  faultbefore — только под faultbefore; faultdiag — только под
  faultdiag; plain fault — только под fault; after — только под after;
  кросс-режимные трассы (включая inline↔before, inline↔faultdiag,
  различаемые gate-маркерами, stage4-таймингом и origin) и
  fastcompleted/obtain отклонены exit 1 (6 accept / 19 reject;
  `logs/regression-fault-summary.log` sha256
  `b8f2a9ee4da87ed8803e0b9aa690e2f1d99060ccabb1c1cd051460533acbdc8e`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `2b667761a1ea302e312cb91cc54b2995d6c75235a03c6651f3f8004ea33625e2`):
  одинаковые argv-пути и inline-host, меняется только тело `.kolt`:
  call-вариант (режим faultinline) `invocations=1 result=-987654321
  faultKind=2 faultCode=31061`, nocall — `invocations=0 bridgeRead=0`.
- **Completed fast path / Task-only obtain** (exit 0) — без
  inline/fault-кредита, как в шагах 31/61/62.
- **Integer slice**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода.

## 6. Сохранённые неудачи

- **Runner, первый проход**: exit 0, `failures=[]` — неудач раннера
  нет; все среды/пробы/контроли собраны и выполнены с первого прохода.
  Adapt-скрипты (`adapt_runner63.py`/`adapt_host63.py`/
  `adapt_predicate63.py`/`adapt_verify63.py`) до успешной записи
  дважды останавливались на assert'ах текстовых якорей (комментарий
  фикстуры в scaffold, счётчик sensitivity-текста, дубль plan-пины) —
  все до любой записи в кандидатные файлы (запись только в конце
  скрипта, assert на память); исправлены только якоря adapt-скриптов,
  кандидатные исходники этим не менялись.
- **Verifier, первый проход**: exit 1, 181/183. Отказы:
  (1) `predicate-receipts` — верификатор ожидал 18 reject при фактических
  19 (6 accept / 19 reject в списке раннера; `grep -c` по
  `regression-fault-summary.log` = 19) — арифметическая ошибка DO в
  ожидании верификатора, не в поведении; (2)
  `first-verifier-pass-preserved` (снимок первого прохода ещё не
  существовал). Первый проход сохранён дословно:
  `logs/first-failed/verify-step63-firstpass.log` sha256
  `b7b77596e2032be132a42cd7cba57fa0582796b967882a9347b8a759bf514041`.
  Фикс `fix_verify63.py` — только счётчик ожидаемых reject 18→19 в
  верификаторе и само сохранение снимка; трассы/хост/фикстура/IR между
  проходами не менялись. Финал: 183/183 PASS exit 0
  (`logs/verify-step63.log` sha256
  `743616b22e95c1a9d0a41d869b5306490aa1deceef375bea4ce40b970553f05f`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC/target в каждом логе `logs/`; caveat плана
сохранён), dotnet 10.0.401, gcc 11.4.0, python3; target
`x86_64-pc-linux-gnu`. Context7 (`/dotnet/runtime`, консультировался до
изменения async/registration harness): `ContinueWithCore` — если
antecedent уже завершён, continuation не ставится в очередь, а
`Run(canInlineContinuationTask: true)` вызывается немедленно, и при
`ExecuteSynchronously` может выполниться до возврата из регистрации;
`RunContinuations` вычисляет `canInlineContinuations` как false при
`RunContinuationsAsynchronously` (continuation никогда не inline на
завершающем потоке) и true без неё — отсюда выбор TCS без RCA в
faultinline-фикстуре и с RCA в faultdiag-фикстуре; codegraph
консультировался первым по существующим C#-символам (production
frontend не тронут и не является маршрутом; прототипный код под
`.pdca/` в индекс production не входит — факты сверены чтением и
компилятором). Compatibility: `logs/compat-step63.log` (sha256
`0055cf837d237736705ba5025d18819c7239416ec51ab90b75c1d9fed8e4f410`) +
`logs/task-start-compat-step63.log` (sha256
`ab6dcc744600cf0a88cb43dbad214044a8e02a690e83b3801ec74f99adee2e4d`)
PASS (backward-compatible; cumulative delta от task-start `a35bd10c…` —
все пути под `.pdca/`). Артефакты шагов 24–31, 56, 61 и 62 hash-checked
неизменны (runner pins + verifier §1). Новых внешних зависимостей,
provisioning, загрузок и sudo нет; production/normal-build/existing-tests
не изменялись.

**Не заявляется:** миграция корутины на fault-пути (resume на потоке A
при ack-claim и inline-публикация на A — наблюдаемые следствия
claim-протокола/порядки, не миграционное доказательство шага 63);
приёмка A→B остаётся за сценарием шага 29 после подтверждённого yield,
inline её не расширяет; отмена на этом пути; прочие бросающие
diagnostic-аксессоры (`StackTrace`, `ToString`, `InnerException` и т. п.
— защищено только чтение `Message`); гонки completion/cancellation/
release/destroy; concurrent ABA при переиспользовании адреса token;
новые гарантии cleanup при forced GC; измерения; смешанный прототип.
Полный #105 остаётся открытым.

## 8. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step63/run_step63.py        # exit 0 failures=[]; build + faultinline/before/diag/fault/after + controls
python3 .pdca/issue-104-105/rv1/step63/collect_compat63.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step63/verify_step63.py     # exit 0 (logs/verify-step63.log, 183/183)
```
