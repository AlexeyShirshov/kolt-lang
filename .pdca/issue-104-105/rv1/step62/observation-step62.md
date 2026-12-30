# Observation — Step 62: async fault, опубликованный до yield acknowledgement (#105, срез 105-EARLY-FAULT)

Статус документа: DO-свидетельство шага 62 для независимого CHECK
(`105-EARLY-FAULT-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step62-boundary.md`
(sha256 `8da2aee1c0a9fc83d2c927c20d268e0af3c33ddd7e32e1afcba672e33d16ac60`):
`105-EARLY-FAULT-1` (сгенерированная Kolt-корутина ждёт реальный pending
Task и уступает управление; CLR continuation того же `Faulted` Task
публикует fault через native C ABI trampoline после возврата ramp, но
до yield acknowledgement; исход откладывается без преждевременного
resume или повторного входа в frame),
`105-EARLY-FAULT-2` (после acknowledgement единственный
синхронизированный claim приводит к одному resume той же frame и
одному терминальному native `fault` исходного Task; проблемный
`Message` читается под защитой, вторичная ошибка диагностики не
подменяет исход и не пересекает C ABI; защищённое чтение и намеренный
отказ от чтения отмечаются раздельно),
`105-EARLY-FAULT-3` (Task handle, token и frame действительны до
последнего использования; cleanup однократен; retired token в
проверенном порядке не используется).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `a90f00a8a4f7ec7b0d023e2de2d1dc3baf605841`, ветка
`experiment/104-105-native-async`; шаг 61 закрыт (`N=61/r=1/n=1/3`) и
принят только как async `Faulted` с бросающим `Message` в порядке
`after`. Шаг 56 подтвердил раннюю публикацию для успешных исходов, но
не доставку fault. Обязательная миграция A→B остаётся принята в
сценарии шага 29 с completion после подтверждённого yield и не
переносится на `before` или `inline`. Не заявляются: inline-fault
delivery, миграция на fault-пути, прочие diagnostic accessor
(`StackTrace`/`ToString` и т. п.), конкурентный ABA, новые гарантии
cleanup при forced GC, измерения и смешанный прототип. Полный #105
остаётся открытым.

## 1. Протокол без изменений + дельта шага (host: порядок `faultbefore`)

Компилятор `compiler/kolt_fault_native.py` (sha256
`0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0`) и
мост `bridge/bridge.c` (sha256
`e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5`) —
байт-в-байт принятые артефакты шагов 31/61: тот же generated
resume-сегмент (pre-lowering IR `build/migrationawait.ll` sha256
`5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad`,
совпадает с шагами 31/61), fault-ветка перед извлечением результата,
терминальный fault `result=-987654321`, `fault_kind=2`, единственный
`cmpxchg` claim-протокола с двумя флагами (outcome-ready + yield-acked)
и deferred-трассами stage=4 (completion path) / stage=5 (ack path).
Библиотека `build/libfaultawait.so` sha256
`e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1`.

Fixture `fixture-faultdiag/Reader.cs` (sha256
`92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a`) —
байт-в-байт принятая fixture шага 61 без изменений: `ReadAsync():
Task<int>` на TCS с `RunContinuationsAsynchronously`,
`FaultPendingBadMessage()` ставит `BadMessageException`, чей getter
`Message` при фактическом чтении печатает `DIAG_MESSAGE_GETTER_ATTEMPT`
и бросает второе `System.InvalidOperationException`
(`second-exception-from-Message-getter-step61-diag`). Сама fixture
`Message` никогда не читает.

Host `host/Program.cs` (sha256
`cd6d43c8747abe2da00be8c37bf0ad293c4d7eddcab125fbb406d17b7cfaa214`,
дельта — `adapt_host62.py` на принятом host шага 61): только новый
pending-режим `faultbefore` и его ожидания/RESULT-поля
(`earlyFault`, `deferredBeforeAck`, `continuationResult`):

- после возврата ramp (`HOST_YIELD_OBSERVED` Pending/outcome=0/acked=0)
  хост на потоке A вызывает `FaultPendingBadMessage()` **до** ack
  (`HOST_FAULTING_GATE_BEFORE_ACK`, acked=0);
- ждёт bench-события deferred-возврата continuation-trampoline
  (только упорядочивание наблюдения в контролируемом сценарии;
  доставка исхода — ack claim/resume, а не это ожидание и не ожидание
  awaited Task) и печатает `HOST_FAULT_GATE_DONE_BEFORE_ACK` +
  `HOST_DEFERRED_OBSERVED_BEFORE_ACK`;
- затем `HOST_YIELD_ACK` → `@kolt_token_ack_yield`: единственный claim
  origin=2 возобновляет ту же frame на потоке A; внутри resume-
  сегмента защищённое чтение `inner.Message` в
  `OnFaultCodeCallback` (унаследовано от шага 61 без изменений:
  локальный try/catch, `caught-threw`, код 31061 по типу исходного
  исключения) фактически выбрасывает вторичное исключение и
  перехватывается;
- режимы `faultdiag` (after, origin=1), `fault` (31031) и `after`
  (success) сохранены на том же исполняемом файле и той же библиотеке;
  для completed-сборки вызов gate защищён `#if COMPLETED_FIXTURE`
  (см. §6 — первая неудача раннера).

Прямой путь: CLR continuation → `@kolt_resume_token`, host loop-owner
→ `@kolt_token_ack_yield`; resume выполняет только claim-победитель.
Libuv wakeup для await, выделенный ожидающий поток для await, Kolt
scheduler, синхронное ожидание awaited Task и polling в маршруте
отсутствуют.

## 2. Faultbefore-путь (105-EARLY-FAULT-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–31/56/61
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
Supervisor спавнит не-pool Thread A и join'ит его. На A generated-
корутина создаёт реальный Task, один запрос `is_completed`
(`completed=False`, queries=1), регистрирует continuation на opaque
token, `probe_before` (внутри корутины, OS TID A, тот же token/child
frame) и suspends; caller (ramp) возвращает невыполненные handles.

```
A: HOST_AFTER_YIELD_RETURN → HOST_YIELD_OBSERVED Pending/outcome=0/acked=0/claim=0
A: HOST_FAULTING_GATE_BEFORE_ACK taskStatusBefore=WaitingForActivation acked=0 outcome=0 claim=0
A: FaultPendingBadMessage()
B (pool worker; TCS RunContinuationsAsynchronously):
   CLR_CONTINUATION_ENTER antecedentStatus=Faulted (тот же handle=1/taskId=1/token, B≠A, A жив)
   → stage1 outcome=0 acked=0 → stage4 outcome=1 acked=0 claim=0 resume_count=0 (deferred, без resume)
   → CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483647
   → CLR_CONTINUATION_DEFERRED
A: HOST_FAULT_GATE_DONE_BEFORE_ACK faultRet=1 taskStatus=Faulted acked=0 outcome=1 claim=0 resume_count=0 faultExtracts=0 bridgeFaultCode=0
A: HOST_DEFERRED_OBSERVED_BEFORE_ACK deferredSignaled=True outcome=1 acked=0 claim=0 resume_count=0 continuationResult=-2147483647 faultExtracts=0 resultExtracts=0 bridgeFaultCode=0 bridgeIsFaulted=0
A: HOST_YIELD_ACK → stage11 (outcome=1 acked=0) → stage6 claim=1 origin=2 resume_count=1
   → CORO_PROBE_AFTER (тот же frame/token, tid=A, distinct=0)
   → TASK_FAULT_QUERY status=Faulted (A)
   → DIAG_MESSAGE_GETTER_ATTEMPT (getter вызван на A после ack и бросил второе исключение)
   → TASK_FAULT_EXTRACT status=Faulted innerType=InteropProbe.BadMessageException
     innerMessage=<message-getter-threw> messageDiag=caught-threw
     secondType=System.InvalidOperationException
     secondMessage=second-exception-from-Message-getter-step61-diag faultCode=31061
   → release handle → stage2/3 result=-987654321 fault_kind=2 fault_code=31061
   → HOST_ACK_RETURN ack_result=-987654321 acked=1 outcome=1 claim=1
→ reprobe stage9 refused (result=-987654321, claim/resume_count=1)
→ destroys×1 → token release 1/0 → retired stage10×2 (INT_MIN)
→ RESULT=OK mode=faultbefore … exit процесса 0, stderr пуст
```

3 прогона exit 0: `logs/run-faultbefore-001.log` (sha256
`2ba4444fda071ba147f723423ac859018bb19512347ccb08db6e21ed142855c5`,
seed7), `run-faultbefore-002.log` (sha256
`9823394296decbe633b972d55c4ca1548de39ab1db852ad95f129c351ae1703b`,
seed7), `run-faultbefore-seed0.log` (sha256
`8357682249f734b5f0fbf9d53d4d277e126ba0d95f8708408cbc1559e8ff1610`,
seed0) — результат fault от seed не зависит. Ключевые различения:

- **Публикация после ramp return, до ack наблюдаема:** `HOST_YIELD_OBSERVED`
  (Pending/outcome=0/acked=0) строго раньше
  `HOST_FAULTING_GATE_BEFORE_ACK`; тот же Task переходит в Faulted
  (`HOST_FAULT_GATE_DONE_BEFORE_ACK faultRet=1 taskStatus=Faulted
  acked=0`), а ack (`HOST_YIELD_ACK`) печатается только после
  `HOST_DEFERRED_OBSERVED_BEFORE_ACK`. Stage4-трасса моста несёт
  `outcome=1 acked=0 claim=0 resume_count=0`. Это отличает `before`
  от `after` (там stage5 + origin=1 + ack_result=DEFERRED до gate),
  от inline (continuation не на A и не внутри registration; здесь
  continuation — pool-поток B после возврата ramp) и от синтетической
  публикации из native host (статус Faulted наблюдает сам antecedent:
  `CLR_CONTINUATION_ENTER antecedentStatus=Faulted`, ветка fault в
  generated IR выбирается по `TASK_FAULT_QUERY status=Faulted`
  реального Task).
- **Отложенность без преждевременного resume:** до ack
  `claim=0 resume_count=0`, probe_after отсутствует, извлечений нет
  (`faultExtracts=0 resultExtracts=0 bridgeFaultCode=0
  bridgeIsFaulted=0` в HOST_DEFERRED_OBSERVED_BEFORE_ACK);
  continuation-trampoline возвращает DEFERRED-значение и завершается
  штатно (`CLR_CONTINUATION_DEFERRED`). Frame повторно не входила.
- **Getter выбросил именно после ack на resume-потоке A и был
  перехвачен:** `DIAG_MESSAGE_GETTER_ATTEMPT` ровно один раз, между
  `CORO_PROBE_AFTER` и `TASK_FAULT_EXTRACT`, `thread` равен managed
  потоку A (verifier сверяет с `THREAD_A_ENTER`; continuation-поток
  B другой), строго после `HOST_YIELD_ACK`.
  `TASK_FAULT_EXTRACT` несёт `messageDiag=caught-threw`,
  `innerMessage=<message-getter-threw>` и идентичность второго
  исключения. Это отличает перехваченный сбой чтения от намеренного
  решения не читать (в этом случае маркера попытки не было бы и
  `caught-threw` не засчитывался бы).
- **Сбой диагностики не подменил исход:** ровно один терминальный
  `fault` после ack — `HOST_ACK_RETURN ack_result=-987654321`,
  `result=-987654321 faultKind=2 faultCode=31061`, origin=2,
  faultExtracts=1, resultExtracts=0 (`bridgeResult=0`, строки
  `TASK_RESULT_EXTRACT` нет), claim/resume_count=1, один stage6.
  Код 31061 связан с типом исходного исключения и фактом перехвата.
- **Исключение не пересекает C ABI:** continuation после deferred-
  возврата и ack/host после fault-возврата завершаются штатно;
  unhandled-исключений в stdout/stderr нет, процесс exit 0.

After-регрессия шага 61 на том же исполняемом файле и той же
библиотеке (режим `faultdiag`): 3 прогона exit 0, origin=1, код 31061,
getter на continuation-потоке — порядок различим на одном бинаре.
Plain-fault (режим `fault`): 2 прогона exit 0, code 31031,
`faultMessageDiag=ok`, getter-попытки нет. Success-регрессия (режим
`after`): 2 прогона exit 0, `result=42/35`, `faultKind=0`.

## 3. Lifetime, claim, retired (105-EARLY-FAULT-3)

Как в принятых шагах 31/61, без изменений протокола: единая
claim-точка (один `cmpxchg` в pre-lowering и lowered IR — verifier
считает инструкции), `resume_count=1`, `probe_after seq=1`, stage6
ровно один; живой reprobe уходит в stage 9 с тем же терминальным
fault, claim/resume_count остаются 1; Task rooted `GCHandle` до
единственного release в fault-сегменте (getter-данные извлекаются до
release; вторая проба из host даёт ret=0/Missing); token валиден до
release после destroys на A; destroy child/parent ровно по одному
(повторы guarded), token release ровно один раз (1 затем 0); после
release обе entry по устаревшему указателю отказываются
retired-реестром моста по значению (stage10×2, `retiredClaim=1`
до/после, INT_MIN). В faultbefore-трассах все счётчики RESULT связаны
с той же операцией (handle/taskId/token/child/parent, TID'ы A/B),
cleanup наблюдается до выхода процесса (`SUPERVISOR_JOINED`).

## 4. Метаданные, capability, IR (статика)

Три fixture-сборки (completed, pending, faultdiag) и шаг 24 дают одну
разрешённую идентичность `InteropProbe.Reader.ReadAsync(): Task<int>`
(TypeRef `Task`1`/`System.Threading.Tasks`, generic arg I4, static,
0 generic params; `logs/metadata-blob-compare.log` sha256
`99d17fc88faf13384e164bac64815710d53752752fee50a23ad8a3dbb4b2eee1`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шагах
31/61 (`build/faultawait-capability.json` sha256
`e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b`).
Fault-ветка видна в pre-lowering и lowered IR (§1).

## 5. Контроли и чувствительность (без diag-кредита)

- **Предикат** (`earlyfault_predicate62.py` sha256
  `1050919819718a7a431ee91621ff3d567b205ea7402a749bdb64546ab69c1d3c`):
  faultbefore-трассы приняты exit 0 только под режимом faultbefore;
  faultdiag — только под faultdiag; plain fault — только под fault;
  after — только под after; кросс-режимные трассы (включая
  faultbefore↔faultdiag, различаемые stage4/stage5 и origin) и
  fastcompleted/obtain отклонены exit 1 (5 accept / 9 reject;
  `logs/regression-fault-summary.log` sha256
  `421e454dfaaf403ecd5fa88a7c1c692eafacd60a72a11af5e08ae5a39164c16a`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `7d5ab2db16957212aca663d2f9074f9adea75688fde7df195d45205bfa3e9d08`):
  одинаковые argv-пути и host, меняется только тело `.kolt`:
  call-вариант (режим faultbefore) `invocations=1 result=-987654321
  faultKind=2 faultCode=31061`, nocall — `invocations=0 bridgeRead=0`.
- **Completed fast path / Task-only obtain** (exit 0) — без
  diag/fault-кредита, как в шагах 31/61.
- **Integer slice**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода.

## 6. Сохранённые неудачи

- **Runner, первый проход**: exit 1, failures
  `[build-host-completed, run-fastcompleted-001]`. Причина: новый
  early-блок хоста напрямую вызывал `Reader.FaultPendingBadMessage()`,
  а общий `host/Program.cs` собирается также в completed-варианте
  (`COMPLETED_FIXTURE`, fixture-completed без этого метода) → CS0117.
  Все faultbefore/faultdiag/fault/after трассы первого прохода уже
  были exit 0. Снимки сохранены в `logs/first-failed-runner/`
  (`build-host-completed.log` sha256
  `a024de2a85735fcf7f40abfe4730a89dd2e10cf525d6c39cf93d1c2bc52c69c3`,
  `fault-summary.log` sha256
  `d101c58e95715bf1f8365657fe34332fc4d9ddf6d504832c731846542383a3a7`).
  Исправление — только `#if COMPLETED_FIXTURE` guard вокруг вызова
  gate в хосте (та же форма, что в принятой gate-ветке шага 61);
  поведение fault-сборки не меняется. Финальный раннер exit 0,
  `failures=[]` (`logs/fault-summary.log` sha256
  `daebf5ba7c2a23955562d250c246663084d9e34306df4a77cf1452d11f5c95f0`).
- **Verifier, первый проход**: exit 1, 136/137. Единственный отказ —
  `first-verifier-pass-preserved` (снимок первого прохода ещё не
  существовал до этого прогона). Снимок сохранён дословно:
  `logs/first-failed/verify-step62-firstpass.log` sha256
  `9be63c8790ba6758ec52be456290133ded0f1b803f16ca593691f1dd2ed21203`.
  Исправлений verifier не потребовалось: финальный verifier (sha256
  `b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366`) —
  та же версия, что дала первый проход, а кандидат между проходами не
  менялся. Финал: 137/137 PASS exit 0 (`logs/verify-step62.log`
  sha256 `0739001a225984c1810fc4969fd38656428d24d7aba2adf49e8c0ba4565cc473`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC/target в каждом логе `logs/`; caveat плана
сохранён), dotnet 10.0.401, gcc 11.4.0, python3; target
`x86_64-pc-linux-gnu`. Context7 (`/dotnet/runtime`:
`RunContinuationsAsynchronously` — continuation никогда не исполняется
inline на завершающем потоке, а планируется асинхронно;
`TrySetException` переводит underlying Task в Faulted) консультировался
до изменения async/Task harness; codegraph консультировался первым по
существующим C#-символам (production frontend не тронут и не является
маршрутом; прототипный код под `.pdca/` в индекс production не входит —
факты сверены чтением и компилятором). Compatibility:
`logs/compat-step62.log` (sha256
`3a77cfe4ef3239416e3ff5ffe483f335ea9623dab13775cf4d34ca87d97b5e3a`) +
`logs/task-start-compat-step62.log` (sha256
`1e288c584a748deee69b7686aa226c7b775e98f84e0adacfcec747deabb627e9`) PASS
(backward-compatible; cumulative delta от task-start `a35bd10c…` —
все пути под `.pdca/`). Артефакты шагов 24–31 и 61 hash-checked
неизменны (runner pins + verifier §1). Новых внешних зависимостей,
provisioning, загрузок и sudo нет; production/normal-build/existing-tests
не изменялись.

**Не заявляется:** inline-fault delivery; миграция корутины на
fault-пути (резюме на потоке A при ack-claim — наблюдаемое следствие
claim-протокола, не миграционное доказательство шага 62); отмена на
этом пути; прочие бросающие diagnostic-аксессоры (`StackTrace`,
`ToString`, InnerException и т. п. — защищено только чтение `Message`);
гонки completion/cancellation/release/destroy; ABA при
переиспользовании адреса token; новые гарантии cleanup при forced GC;
измерения; смешанный прототип. Полный #105 остаётся открытым.
