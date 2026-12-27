# Observation — Step 34: безопасная обработка CLR callback после teardown (#105, late-callback срез)

Статус документа: DO-свидетельство шага 34 для независимого CHECK
(`105-LATE-CALLBACK-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются (план прямо разрешает DO выбрать реализацию
жизненного цикла и синхронизации; этот шаг проверяет только
упорядоченный late callback, не конкурентное исполнение).

Критерии — `.pdca/issue-104-105/rv1/plan-step34-boundary.md`
(sha256 `0b38a27f2585d267ff9031dbf5bf98fc8c652adb9cc662399fffb875c114b08c`):
`105-LATE-CALLBACK-1` (корутина из фактического Kolt-исходника
регистрирует continuation на pending Task и подтверждённо уступает
управление; операция проходит teardown, frame уничтожается; после
этого тот же CLR Task завершается и фактически вызывает ранее
зарегистрированное continuation; события связывают исходник/generated
IR с регистрацией, yield, teardown, состоянием Task и доставкой
callback по одной идентичности; ручная проба trampoline или отсутствие
callback не засчитываются), `105-LATE-CALLBACK-2` (позднее уведомление
безопасно отклоняется до обращения к освобождённому состоянию; без
resume, второго терминального исхода и повторного destroy; для ещё
живых операций сохраняется прямой CLR → native путь; событие доставки
и наблюдаемый отказ вместе с границей проверки жизненного цикла
отличают безопасное отклонение от обращения к retired operation или
простого отсутствия записи о resume), `105-LATE-CALLBACK-3` (один
терминальный исход; frame и handles освобождаются однократно после
последнего использования; данные для безопасного отклонения отделены
по сроку жизни от уничтоженной frame; события закрытия/последнего
использования/освобождения связаны с той же операцией и наблюдаются до
завершения callback).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b`, ветка
`experiment/104-105-native-async`; шаг 33 закрыт (`N=33/r=1/n=1/3`) и
принят только как перекрытие попыток success и cancellation после
yield, не одновременное исполнение внутренних CAS; cleanup шёл после
возврата trampoline, поздний callback после teardown не проверялся.
Этот шаг **не засчитывает** гонки callback с release/destroy,
безопасность при переиспользовании идентичности (ABA), forced GC,
concurrent completions, метрики/замеры или смешанный синхронный
прототип. Полный #105 остаётся открытым.

## 1. Протокол teardown (что сгенерировано и как отделён срок жизни callback-данных)

Компилятор `compiler/kolt_late_native.py` (sha256
`0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232`) —
байт-в-байт принятый компилятор шагов 32–33 (hash-checked неизменным в
runner/verifier): generated trampoline `@kolt_resume_token` первым
действием вызывает bridge-проверку retired по значению указателя и
только для живого token обращается к его полям (§4). Мост
`bridge/bridge.c` (sha256
`0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101`)
неизменен; token 88 байт как в шагах 30–33. Дельта шага 34 —
host-жизненный цикл режима `late` (host `host/Program.cs` sha256
`3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421`,
производный от принятого шага 33 через `adapt_host34.py` sha256
`15d393bc3cba090a11a78459dafa293e15fdcce2117cbe03f9cad97c9010a292`):

1. Как в шагах 28–33: сгенерированная корутина на loop-owner A
   создаёт реальный pending `Task<int>` (fixture-cancel TCS с
   `RunContinuationsAsynchronously`), один запрос `is_completed`
   (`completed=False`), регистрирует CLR continuation на opaque token,
   `probe_before` и suspends; host доказывает yield acknowledgement
   (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, stage11→stage5
   deferred) и выполняет 3 loop-диспатча при Pending.
2. **Teardown при ещё живом (pending) Task** — все строки ниже на A
   до любого завершения Task: снапшоты последних живых чтений
   (`claim=0 resumeCount=0 outcome=0 acked=1` при
   `WaitingForActivation`, continuationEnter=0, bridgeRelease=0);
   `coro.destroy` child-frame и parent-frame ровно по одному
   (`HOST_LATE_DESTROY_CHILD/PARENT`, destroyCountAfter=1/2, статус
   по-прежнему `WaitingForActivation` — destroy приостановленной
   frame ничего не возобновляет и через bridge ничего не вызывает);
   затем `kolt_clr_token_release` ровно один раз и освобождение
   адаптерного handle (`GCHandle`/Table-запись) ровно один раз.
   С этого момента host **никогда не разыменовывает** token/child/
   parent: только локально сохранённые `IntPtr`-значения для печати и
   bridge-запросы по значению указателя (`tokenRetiredClaim`).
3. **И только после `HOST_LATE_TEARDOWN_COMPLETE`** host завершает
   тот же Task (`CompletePending(35)`, `TrySetResult`); ранее
   зарегистрированный continuation фактически вызывается на CLR
   pool-потоке и передаёт тот же token в native trampoline.

Отделение сроков жизни (105-LATE-CALLBACK-3): освобождённое native
состояние операции — token-аллокация (88 байт, `free` в
`kolt_clr_token_release` после retire-снапшота) и обе coroutine-frame.
Данным, нужным callback для безопасного отклонения, отдельные носители
с большим сроком жизни в этом упорядоченном сценарии: (а) bridge
retired-реестр — статичные массивы процесса, хранящие только значение
указателя токена и снапшот полей `claim_count/result` на момент
release; сам освобождённый token не читается; (б) managed-замыкание
continuation, захватившее значения `handle/taskId/token` на момент
регистрации и получающее antecedent-Task объектом при вызове; оно
живёт, пока живёт регистрация на Task (fixture TCS владеет Task до
позднего завершения). Между token-release и late callback новые token
не создаются (`bridgeTokenCreate=1` на teardown и после), поэтому
переиспользования адреса в проверенном сценарии нет; ABA вне сценария
не заявляется. Task-объект как таковой принадлежит fixture/CLR
(TCS обязан существовать, чтобы позднее завершиться); адаптерный
handle (Table+`GCHandle`) освобождён в teardown (`liveRoots=0`), что
и наблюдаемо (§3).

## 2. Поздний callback (105-LATE-CALLBACK-1)

Исходник Kolt — тот же текст, что принят в шагах 27–33
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
По 2 прогона (seed7/seed0) exit 0, stderr пуст (`logs/late-summary.log`
sha256 `07f4f7f4d2f3536e4fea389db45120b59eae340ff00eba3903b35b1765caaa95`):

```
late seed7 (лог run-late-seed7.log sha256 297b6a70…ad776):
A: HOST_LATE_TEARDOWN_BEGIN handle=1 taskId=1 token=0x7d95fc005a90 child=0x7d95fc001050
   parent=0x7d95fc0059a0 taskObjectId=1 taskStatusBefore=WaitingForActivation
   acked=1 outcome=0 claim=0 resumeCount=0 bridgeReleaseBefore=0 continuationEnter=0
A: HOST_LATE_DESTROY_CHILD destroyCountAfter=1 taskStatus=WaitingForActivation
A: HOST_LATE_DESTROY_PARENT destroyCountAfter=2 taskStatus=WaitingForActivation
A: HOST_LATE_TOKEN_RELEASE first=1 bridgeTokenRelease=1 bridgeTokenCreate=1
A: HOST_LATE_HANDLE_RELEASE first=1 liveRoots=0 releaseCount=1 retiredClaimAtTeardown=0
   taskStatusViaFixture=WaitingForActivation sameTaskObject=True
A: HOST_LATE_TEARDOWN_COMPLETE retiredClaim=0 bridgeRelease=0 bridgeResult=0
   bridgeRegister=1 continuationEnter=0 taskStatus=WaitingForActivation destroys=2
A: HOST_LATE_COMPLETING_GATE taskStatusBefore=WaitingForActivation retiredClaim=0 continuationEnter=0
A: HOST_LATE_GATE_COMPLETED completeRet=1 taskStatus=RanToCompletion sameTaskObject=True retiredClaim=0
B (pool tid 560885 ≠ A 560884): CLR_CONTINUATION_ENTER handle=1 taskId=1 token=0x7d95fc005a90
   antecedentStatus=RanToCompletion
 → CLR_CONTINUATION_IDENTITY antecedentTaskObjectId=1 sameAsLateSnapshot=True
 → RESUME_TRACE stage=10 token=0x7d95fc005a90 retired=1 entry=resume_token
 → CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483648
 → CLR_CONTINUATION_RETIRED trampoline_result=-2147483648
A: HOST_LATE_OUTCOME_WAIT signaled=True continuationEnter=1 continuationAfter=1
 → TOKEN_RELEASE второй =0 → HOST_LATE_OBSERVED retiredClaimAfterLate=0 destroys=2
 → RESULT=OK mode=late result=none_retired claim=0 resume_count=0 exit 0
```

Ключевые различения:

- **Yield подтверждён до teardown:** `HOST_ACK_RETURN acked=1
  outcome=0 claim=0` и 3 loop-диспатча при Pending строго до
  `HOST_LATE_TEARDOWN_BEGIN` (`taskStatusBefore=WaitingForActivation`);
  предикат, runner и verifier проверяют индексы и поля.
- **Teardown строго до завершения:** все destroy/release-события и
  `HOST_LATE_TEARDOWN_COMPLETE` стоят до `HOST_LATE_COMPLETING_GATE`
  (`continuationEnter=0`, статус ещё `WaitingForActivation`), а уже
  `CLR_CONTINUATION_ENTER` — после запроса завершения. Continuation
  не могла войти раньше терминального перехода того же Task, который
  host выполняет только после teardown. (Печать
  `HOST_LATE_GATE_COMPLETED` на A может стоять до или после ENTER
  pool-потока — конкурентная stdout-печать; причинный порядок
  teardown→запрос завершения→ENTER проверяется индексами, §6.)
- **Фактическая доставка тем же continuation:** ровно один
  `CLR_CONTINUATION_ENTER` с тем же `handle=1/taskId=1/token`, что
  регистрация до yield; `CLR_CONTINUATION_IDENTITY` привязывает
  antecedent-объект (`t.Id=1`, `ReferenceEquals` со снапшотом Task на
  teardown = True) — тот же объект, что завершён после teardown.
  Это не ручная проба: host после teardown сначала завершает Task и
  ждёт `_lateEvent`, выставляемый именно retired-веткой фактически
  вызванного continuation; ручных `HOST_TRAMPOLINE_REPROBE`/
  `HOST_RETIRED_PROBE` в late-трассе нет (предикат их отклоняет).

## 3. Отказ до доступа, один исход, ровно один cleanup (105-LATE-CALLBACK-2..3)

- **Отказ до разыменования — позитивно наблюдаем, не отсутствием:**
  фактический continuation входит (`CLR_CONTINUATION_ENTER` +
  `CLR_CONTINUATION_IDENTITY`), вызывает trampoline, и trampoline
  сразу печатает `RESUME_TRACE stage=10 retired=1 entry=resume_token`
  с тем же token и возвращает `-2147483648`
  (`CLR_CONTINUATION_RETIRED`, `HOST_LATE_OUTCOME_WAIT signaled=True`).
  Stage10-печать bridge не содержит полей token (только pointer/
  entry/tid), а живой вход печатал бы stage1 с полями — граница
  проверки в IR/bridge §4: `@kolt_resume_token` вызывает
  `kolt_clr_token_is_retired` до любого `getelementptr`/`load` по
  токену, а retired-ветка только трейсит и возвращает INT_MIN.
- **Нет resume:** stage1/6/9/2/3 отсутствуют, `CORO_PROBE_AFTER`
  отсутствует, снапшот claim в bridge-реестре `0` на teardown и
  неизменно `0` после callback (`retiredClaim=0/0`), `claim=0
  resume_count=0 origin=0`. Позднее уведомление не получило claim.
- **Нет второго терминального исхода:** `TASK_RESULT_EXTRACT`/
  `TASK_FAULT_EXTRACT`/`TASK_CANCEL_EXTRACT` отсутствуют; bridge-счёты
  после регистрации не растут (`result=0 release=0 isFaulted=0
  faultCode=0 isCanceled=0 cancelCode=0`, read/isCompleted/register
  по одному ещё до suspend) — сгенерированный resume-сегмент не
  выполнялся. Единственный терминальный исход наблюдаемой операции —
  `RanToCompletion` того же Task; native-исхода корутины нет
  (`result=none_retired`).
- **Нет повторного destroy/release:** destroy ровно по одному на
  teardown (до завершения); late callback вызывает только
  retired-проверку/трейс — `destroyCount` остаётся 2 после callback
  (`HOST_LATE_OBSERVED destroys=2`). Вторые попытки host после
  callback: `tokenReleaseSecond=0 handleReleaseSecond=0`
  (bridge `TOKEN_RELEASE ret=1` на teardown, затем `ret=0`),
  `bridgeTokenRelease=1 releaseCount=1 liveRoots=0` — освобождение
  ровно по одному, повторный free не выполняется (bridge no-op по
  retired-реестру без разыменования).
- **Живые операции — прежний прямой путь:** те же трассы/библиотека:
  последовательная cancel-регрессия шага 32, fault-регрессия шага 31,
  `after` success-регрессия и race-регрессии шага 33 проходят с одним
  claim/resume и своими исходами (§5), т.е. прямой CLR → native путь
  для живых операций сохранён; late-режим ему не подменяет.

## 4. Статика: retired-first в IR и bridge

Verifier (§4d) считает инструкции, не комментарии: в pre-lowering IR
`build/migrationawait.ll` единственная точка claim — как в шагах
30–33 (один cmpxchg); в `@kolt_resume_token` первый вызов —
`@kolt_clr_token_is_retired`, до него нет `getelementptr`/`load`, а
`is.retired`-ветка содержит только `@kolt_clr_token_retired_trace` и
`ret i32 -2147483648`, без вызова claim-функции. В `bridge.c`
`kolt_clr_token_is_retired`, `kolt_clr_token_retired_claim` и
`kolt_clr_token_retired_trace` не содержат разыменования (`->`
отсутствует; только сравнение значений указателей с live/retired
реестрами), а `kolt_clr_token_release` сначала retire-снапшотит
(ptr/claim/result), и только затем `free(token)`. Host-статика:
в late-ветке порядок `HOST_LATE_TEARDOWN_BEGIN <
HOST_LATE_DESTROY_CHILD < HOST_LATE_DESTROY_PARENT <
tokenRelease < ReleaseHandle < CompletePending`, а после gate-completed
нет `coroDestroy`/`tokenResult(token)`/`tokenClaim(token)`.

## 5. Контроли и чувствительность (без late-кредита)

- **Живые регрессии на том же lib** (все exit 0 ×2, stderr пуст):
  sequential cancel (`run-cancel-seed7.log` sha256 `334b4c27…db290`),
  faultreg (`run-faultreg-seed7.log` sha256 `047914dd…583a5`),
  after success (`run-after-seed7.log` sha256 `35d8f314…990b`, 42/35),
  race-success/race-cancel шага 33 (`88fbac4b…5cdb5`/`180b07a3…667`).
  Без late-кредита; доказывают сохранность прямого пути.
- **Completed fast path** (exit 0): тот же модуль, `claim=0`.
  **Task-only obtain** (exit 0): только `read_async`. Без late-кредита.
- **Late-предикат** (`late_predicate34.py` sha256
  `9a738857a106a1f838f85a4255a79152f78a0b4222874a0124401ad8bf9d7f66`):
  late-трассы приняты только под `mode=late`; последовательные
  cancel/fault/after и race-трассы — только под своими режимами;
  кросс-режимные (late на after/cancel/race-success; after/cancel/
  fault/race-success на late) и fastcompleted-контроль отклонены —
  итого 7 accept / 8 reject (`logs/regression-late-summary.log`
  sha256 `e41887e4…5959e`). Приём late требует teardown-before-
  completion индексов, ровно одной фактической доставки
  continuation с той же идентичностью Task-объекта, ровно одного
  stage10 и нулей по claim/resume/extract/manual-probe маркерам.
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `d840596d…293c`): те же argv-пути и cancel host; call-вариант
  (mode=cancel) — инвокация и canceled-исход, nocall — без bridge.
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода
  (`logs/unsupported-summary.log` sha256 `db977fd3…71`).

## 6. Сохранённые неудачи

- **Runner-попытка 1**: exit 1 на сборке всех host (CS0103 в
  late-блоке host — имя переменной снапшота без префикса;
  `logs/dev-failed-runner1/build-host-cancel.log` sha256
  `9d7b14d9…0cd`, exit=1, все run — 127 FileNotFound). Кандидат-компилятор/
  мост/IR при этом не менялись; исправлена только опечатка в
  адаптере host шага 34, host перевыведен из pristine-копии шага 33
  и smoke-собран до следующего запуска.
- **Runner-попытка 2**: exit 1 только на унаследованных regression-
  трассах (`logs/dev-failed-runner2/`): (а) stdout-индексы
  gate-done-печати потока A против ENTER pool-потока в
  after-seed7/faultreg-seed0 — конкурентная печать разных потоков,
  не причинный порядок (`run-after-seed7.log` sha256 `6d2e5f1c…13b`);
  (б) `HOST_RACE_JOINED` читал статус через Table после того, как
  continuation победителя уже освободила handle на pool-потоке
  (`status=Missing`, `run-race-success-seed0.log` sha256
  `d9fa2013…f1a`). Late-трассы попытки 2 проходили. Исправления —
  только инструментирование шага 34: в строгих order-списках
  runner/предиката/verifier причинным маркером остался запрос перед
  терминальным вызовом (done/returned-печати по-прежнему проверяются
  по полям), а race-статус после join читается через
  `Reader.LastTask` — тот же объект Task. Компилятор, мост, IR и
  поздний протокол не менялись. После исправлений runner exit 0
  `failures=[]` с первого полного запуска на исправленном кандидате.
- **Verifier**: первый проход exit 1 (201/202) — единственная FAIL
  собственная preservation-проверка (`first-verifier-pass-preserved`,
  снимка первого прохода ещё не существовало); снимок сохранён в
  `logs/first-failed/verify-step34-firstpass.log` (sha256
  `be5e7c83…8c2914`), кандидат не менялся. Финал: 202/202 PASS exit 0
  (`logs/verify-step34.log` sha256 `923a798f…59a00`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC — в каждом логе `logs/`; caveat плана
сохранён, DT_TEXTREL non-blocking как в шагах 26–33), dotnet
10.0.401, gcc 11.4.0, python3; target `x86_64-pc-linux-gnu`.
Context7 (`/websites/learn_microsoft_en-us_dotnet`: continuation на
pending Task не планируется до завершения antecedent; с
`RunContinuationsAsynchronously` continuation ставится в очередь
асинхронно — в трассах фактически pool-поток) консультировался до
interop-кода. Codegraph консультировался первым по существующим
C#-символам (production frontend не тронут и не является маршрутом;
прототипный код под `.pdca/` в индекс не входит — факты сверены
чтением и компилятором). Compatibility: `logs/compat-step34.log`
(sha256 `b742d304…8312`) + `logs/task-start-compat-step34.log`
(sha256 `93e6eb02…6d14`) PASS (backward-compatible; cumulative delta
от task-start `a35bd10c…` не выходит за `.pdca/`). Артефакты шагов
24–33 hash-checked неизменны (runner pins + verifier §1). Новых
внешних зависимостей, provisioning, sudo, загрузок нет;
production/normal-build/existing-tests не изменялись.

**Не заявляется:** одновременность teardown и callback (только
упорядоченная последовательность teardown → completion → late
callback); гонки с release/destroy; ABA при переиспользовании адреса
token; GC-поведение во время suspend (root только `GCHandle` Normal
до teardown, как в шагах 28–33); общая безопасность реестров при
конкурентном доступе; произвольный планировщик CLR вне проверенных
сценариев; измерения; смешанный прототип. Полный #105 остаётся
открытым.
