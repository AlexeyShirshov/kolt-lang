# Observation — Step 36: перекрытие callback и teardown, оба порядка владения (#105, teardown-race срез)

Статус документа: DO-свидетельство шага 36 для независимого CHECK
(`105-TEARDOWN-RACE-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются (план прямо разрешает DO выбрать
синхронизацию и способ управлять порядком).

Критерии — `.pdca/issue-104-105/rv1/plan-step36-boundary.md`
(sha256 `96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891`):
`105-TEARDOWN-RACE-1` (для фактического Kolt `await` зарегистрированный
CLR continuation и запрос teardown входят в протокол одной операции на
разных OS-потоках с наблюдаемым перекрытием; отдельно оба порядка
получения права; события связывают тот же Task, token и frame,
подтверждённый yield, OS TIDs, границы обеих попыток и решение о
владении; callback после уже законченного teardown остаётся шагом 34),
`105-TEARDOWN-RACE-2` (callback первым — один прямой resume той же
frame и корректный результат, teardown не уничтожает frame, пока
продолжение ею пользуется; teardown первым — callback безопасно
отклоняется до доступа к закрытому состоянию; один терминальный исход,
без re-entry/повторного resume/потерянного результата; путь CLR
continuation → native C ABI trampoline с opaque token без libuv wakeup
или выделенного ожидающего потока),
`105-TEARDOWN-RACE-3` (frame, Task handle и данные callback
действительны до последнего использования; ресурсы освобождаются
однократно; закрытая операция не используется через retired token;
loop-affine работа на владельце loop; события доступа/relinquish/
освобождения привязаны к той же операции и наблюдаются до окончания
обеих попыток).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `1bfac8f95ab788ebdbb5db333193346bb4626e38`, ветка
`experiment/104-105-native-async`; шаг 35 закрыт (`N=35/r=1/n=1/3`) и
принят только как порядок `yield → forced GC при pending Task →
completion → один resume → cleanup`; шаг 34 проверил упорядоченный
callback после завершённого teardown. Эти приёмки не доказывают
безопасность перекрытия callback и teardown. Этот шаг **не
засчитывает**: общую потокобезопасность реестра, безопасность ABA при
переиспользовании token/адреса, то же перекрытие под forced GC,
concurrent completions независимых операций, миграцию, метрики/замеры,
ошибочные/измерительные сценарии или смешанный синхронный прототип.
Retired-token identity при введённом переиспользовании автоматически
доказательством не является. Полный #105 остаётся открытым.

## 1. Единый ownership-протокол (bridge + generated IR + host)

Компилятор `compiler/kolt_own_native.py` (sha256
`7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d`) —
производный от принятого компилятора шагов 32–35; мост
`bridge/bridge.c` (sha256
`b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490`);
host `host/Program.cs` (sha256
`1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7`,
производный от шага 35); fixture-cancel неизменен (sha256
`c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5`).
Token по-прежнему 88 байт; claim-протокол шага 30 (один `cmpxchg` на
+24 в `@kolt_token_try_claim_resume`) и cancel/fault/success ветки
resume-сегмента не изменены. Дельта шага:

- **Bridge ownership gate.** Отдельный control-реестр в bridge по
  значению указателя token: `OPEN=0 / RESUME_HELD=1 /
  TEARDOWN_CLOSED=2 / RESUME_DONE=3`, охраняется одним recursive
  mutex (`PTHREAD_RECURSIVE_MUTEX_INITIALIZER_NP`) + condition
  variable; live/retired реестры переведены под тот же mutex
  (helpers рекурсивно компонуются). Каждое ownership-событие получает
  `seq` под mutex и печатает token/OS TID. Записи control-реестра
  живут отдельно от аллокации token весь процесс; `state`-getter и
  refusal-пути разыменовывают только записи реестра по значению
  указателя.
  - `kolt_clr_token_ownership_try_resume(token)` (вызывается
    generated trampoline **первым**, до любого `getelementptr`/`load`
    по token): `OPEN→HELD` возвращает 1 (`OWNERSHIP_RESUME_ACQUIRED`);
    `TEARDOWN_CLOSED` возвращает 0 (`OWNERSHIP_RESUME_REFUSED_CLOSED`);
    `HELD/DONE` re-entry возвращает 2 (пропуск к существующему
    claim-guard'у, stage 9); нет записи или retired без close —
    `-1` (`OWNERSHIP_RESUME_UNKNOWN`, существующий stage-10 путь).
    Порядок проверок: сначала `CLOSED` (сохраняется после `free`),
    затем retired-реестр, затем `OPEN`.
  - `kolt_clr_token_ownership_close_for_teardown(token)`:
    `OPEN→CLOSED` возвращает 1 (`OWNERSHIP_TEARDOWN_WON`);
    `HELD` возвращает 2 без смены состояния
    (`OWNERSHIP_TEARDOWN_HELD`); `DONE` — 3; уже `CLOSED` — 0;
    нет записи — `-1`.
  - `kolt_clr_token_ownership_wait_resume_done(token)`: пока `HELD`,
    печатает `OWNERSHIP_TEARDOWN_WAIT_ENTER` и спит на cond-var;
    после release печатает `OWNERSHIP_TEARDOWN_WAIT_RETURNED`
    (`waited=1`; seq присваивается при входе в wait, поэтому равен
    seq WAIT_ENTER).
  - `kolt_clr_token_ownership_release_resume(token)` вызывается
    generated claimed-путём в `finish.exit` после stage-3 trace:
    `HELD→DONE` + broadcast (`OWNERSHIP_RESUME_RELEASED`); refused
    (stage-9) блок эту функцию не вызывает.
  - `kolt_clr_token_ownership_state(token)` — pointer-value getter
    control-состояния (`-1` нет записи); `..._refused_trace` печатает
    только `RESUME_TRACE stage=12` (pointer/entry/tid, без полей token).
- **Generated IR.** В `@kolt_resume_token` первый вызов —
  `@kolt_clr_token_ownership_try_resume`; ветки `1/2 → live`,
  `0 → own.refused.closed` (только refused-trace + `ret INT_MIN`),
  прочее → `is.retired` (только retired-trace + `ret INT_MIN`).
  `@kolt_token_ack_yield` не изменён (retired-first): ack выполняется
  до попыток шага 36, гонка ack/teardown не заявляется. Pre-lowering
  IR `build/migrationawait.ll` sha256
  `541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b`,
  lowered sha256 `a8e9c0d6e398d7ef3d24c55660d5c2f23a21d0807b1b677d0daf82b69fa0059f`;
  в обоих по-прежнему ровно один `cmpxchg` claim-точки.
- **Host попытки.** После подтверждённого yield (`HOST_ACK_RETURN
  acked=1 outcome=0 claim=0`, stage11→stage5 deferred) и 3
  loop-диспатчей при Pending loop-owner A печатает `HOST_OWN_BEGIN`
  (тот же handle/taskId/token/child/parent/Task-объект,
  `WaitingForActivation`, `ownershipState=0`, `liveRoots=1`) и
  запускает выделенный teardown-attempt поток TD (не A). Как в
  принятой гонке шага 33 (fixture-гейты внутри попыток), детерминированное
  перекрытие достигается гейтами внутри попыток; решение о владении
  при этом принимает только атомарный bridge-gate под mutex.
  Честная граница: перекрываются **интервалы попыток**
  `[ATTEMPT_ENTER, ATTEMPT_RETURN]` и владение сериализуется mutex;
  одновременное исполнение внутренних CAS друг против друга не
  заявляется — именно сериализация и есть проверяемый протокол.
  Loop-affine destroy/release в обоих режимах выполняет только A;
  TD владеет только close/wait, continuation-pool-поток — только
  trampoline/resume-сегмент.

## 2. Сценарий A: callback выигрывает, teardown ждёт (105-TEARDOWN-RACE-1..3)

Режим `own-resume` (CancelHost, тот же lib): TD входит
(`OWN_TEARDOWN_ATTEMPT_ENTER`, tid TD≠A), сигналит и ждёт
`callbackInside`. A завершает тот же Task (`CompletePending(35)`).
Фактический ранее зарегистрированный continuation на pool-потоке B
покупает владение в trampoline (`OPEN→HELD`), claim-точка
возобновляет ту же frame; resume-сегмент после `CORO_PROBE_AFTER`
вызывает cancel-query callback host'а, который печатает
`TASK_CANCEL_QUERY`, затем `OWN_RESUME_INSIDE_ENTER`
(`ownershipState=1`, тот же token, tid B), ставит `callbackInside` и
блокируется до `teardownWaiting`. TD после этого вызывает bridge
close, получает `HELD ret=2`, ставит `teardownWaiting` и входит в
bridge wait (cond). Только тогда B продолжается: fault-query (0),
`TASK_RESULT_EXTRACT result=35`, generated release handle, store
`seed+35`, final suspend/parent resume, stage 2/3, generated
`release_resume` (`HELD→DONE`, broadcast). TD wait возвращается,
TD завершается deferred; A присоединяет TD
(`HOST_OWN_TEARDOWN_JOINED closeRet=2 ownershipState=3`) **до**
generic cleanup и только потом уничтожает frames на A.

```
own-resume seed7 (лог run-own-resume-seed7.log sha256 229e0eeb…63e07e, exit 0):
A: HOST_ACK_RETURN acked=1 outcome=0 claim=0 (3 loop-диспатча Pending до этого)
A: HOST_OWN_BEGIN handle=1 taskId=1 token=0x7b54a40059b0 child=0x5772b7d22610
   parent=0x7b54a4000f80 taskObjectId=1 WaitingForActivation ownershipState=0 intendedWinner=callback
TD(626626): OWN_TEARDOWN_ATTEMPT_ENTER token=<тот же> mode=own-resume loopOwnerOsTid=626625
A: HOST_OWN_COMPLETING_GATE → CompletePending того же Task
B(626627): CLR_CONTINUATION_ENTER (тот же handle/taskId/token, RanToCompletion)
  → OWNERSHIP_RESUME_ACQUIRED seq=1 state OPEN→RESUME_HELD (tid B)
  → stage1/stage6 claim → CORO_PROBE_AFTER seq=1 (та же childframe, tid B)
  → TASK_CANCEL_QUERY isCanceled=0 → OWN_RESUME_INSIDE_ENTER ownershipState=1 (tid B, frame in use)
TD: OWN_TEARDOWN_CLOSE_CALLING (callbackInsideSignaled)
  → OWNERSHIP_TEARDOWN_HELD seq=2 ret=2 state=RESUME_HELD (tid TD)
  → OWNERSHIP_TEARDOWN_WAIT_ENTER seq=3 state=RESUME_HELD (tid TD, спит на cond)
B: OWN_RESUME_INSIDE_RELEASED teardownWaitingSignaled=True
  → TASK_RESULT_EXTRACT result=35 → tokenResult=42 (seed7+35) claim=1 resume_count=1
  → stage3 → OWNERSHIP_RESUME_RELEASED seq=4 HELD→DONE (tid B, broadcast)
TD: OWNERSHIP_TEARDOWN_WAIT_RETURNED waited=1 state=RESUME_DONE → ATTEMPT_RETURN closeRet=2
A: HOST_OWN_TEARDOWN_JOINED joined=True closeRet=2 ownershipState=3 (до destroy)
  → generic cleanup: destroys=2 по одному на A, tokenRelease 1/0,
    retired resume/ack=-2147483648, liveRoots=0 releaseCount=1 до выхода
  → RESULT=OK mode=own-resume result=42 claim=1 resume_count=1 origin=1
    ownTeardownRet=2 ownTeardownJoined=True ownershipStateAfterResume=3 exit 0
```

По 2 прогона (seed7→42, seed0→35) exit 0, stderr пуст
(`logs/own-summary.log` sha256 `30d800d0370962d6a75543014761d85d81f06a5e80143cc5c55e15ab438ac3d9`).
Ключевые различения:

- **Перекрытие истинное, не последовательное:** teardown attempt
  entered строго до completion gate (`OWN_TEARDOWN_ATTEMPT_ENTER`
  tid TD, затем `HOST_OWN_COMPLETING_GATE`), а его close-вызов и
  wait происходят, пока continuation уже купила владение и находится
  внутри исполняющейся frame (`OWN_RESUME_INSIDE_ENTER
  ownershipState=1` < `OWNERSHIP_TEARDOWN_HELD` seq=2 <
  `OWNERSHIP_TEARDOWN_WAIT_ENTER` < `OWN_RESUME_INSIDE_RELEASED` <
  extract). Seq-порядок gate-решений: acquire(1) < held(2) <
  wait_enter(3) < release(4), wait_returned несёт seq=3 (присвоен при
  входе в wait) и печатается после release по stdout-индексам —
  предикат/verifier проверяют и seq, и индексы.
- **Teardown не уничтожает активную frame:** TD уничтожает ничего;
  после `HELD` он только ждёт на cond; A присоединяет TD до первого
  destroy. Destroy child/parent ровно по одному после resume.
- **Один прямой resume того же Task/frame:** ровно один
  `CLR_CONTINUATION_ENTER` с тем же token; antecedent —
  тот же объект Task (`antecedentTaskObjectId` == снапшот
  `HOST_OWN_BEGIN`); `CORO_PROBE_AFTER seq=1` с той же childframe;
  claim=1/resume_count=1/origin=1; путь — фактический continuation →
  `@kolt_resume_token` (ручных проб как источника resume нет; generic
  live reprobe после join уходит в stage 9 штатно).

## 3. Сценарий B: teardown выигрывает, callback отклоняется (105-TEARDOWN-RACE-1..3)

Режим `own-teardown`: TD входит так же до gate и ждёт
`callbackEntered`. A завершает тот же Task. Фактический continuation
на B входит (`CLR_CONTINUATION_ENTER` + identity), печатает
`OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True`, ставит
`callbackEntered` и блокируется до `teardownComplete` — попытка
активна, но trampoline ещё не вызывала. TD вызывает bridge close:
`OPEN→TEARDOWN_CLOSED ret=1` (`OWNERSHIP_TEARDOWN_WON` seq=1, tid TD),
ставит `teardownWon`. A наблюдает won, на себе (loop-owner) уничтожает
child/parent ровно по одному, выпускает token (bridge retire-снапшот
claim=0, затем `free`) и handle ровно один раз, печатает
`HOST_OWN_TEARDOWN_COMPLETE ownershipState=2` и только тогда ставит
`teardownComplete`. B просыпается, вызывает trampoline: первый же
вызов — bridge gate по значению указателя (control-запись
`TEARDOWN_CLOSED` отделена от освобождённого token) возвращает
refused (`OWNERSHIP_RESUME_REFUSED_CLOSED` seq=2 > won seq=1, tid B),
generated ветка печатает только stage 12 и возвращает `INT_MIN` —
ни одного `getelementptr`/`load`, ни claim, ни resume.

```
own-teardown seed7 (лог run-own-teardown-seed7.log sha256 19f0acc6…455aca, exit 0):
A: HOST_ACK_RETURN acked=1 (3 loop-диспатча Pending)
A: HOST_OWN_BEGIN ... ownershipState=0 intendedWinner=teardown (тот же Task/token/child)
TD(626652): OWN_TEARDOWN_ATTEMPT_ENTER mode=own-teardown (до gate)
A: HOST_OWN_COMPLETING_GATE → CompletePending того же Task
B(626653): CLR_CONTINUATION_ENTER + IDENTITY (тот же объект Task)
  → OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True (попытка активна, trampoline не вызывалась)
TD: OWN_TEARDOWN_CLOSE_CALLING (callbackEnteredSignaled)
  → OWNERSHIP_TEARDOWN_WON seq=1 OPEN→TEARDOWN_CLOSED ret=1 (tid TD)
A: HOST_OWN_TEARDOWN_WON_OBSERVED closeRet=1 ownershipState=2
  → HOST_OWN_DESTROY_CHILD/PARENT destroyCountAfter=1/2 (tid A, ровно по одному)
  → HOST_OWN_TOKEN_RELEASE first=1 retiredClaimAtTeardown=0
  → HOST_OWN_HANDLE_RELEASE first=1 liveRoots=0 releaseCount=1
  → HOST_OWN_TEARDOWN_COMPLETE ownershipState=2 destroys=2
B: OWN_CALLBACK_ATTEMPT_RELEASED teardownCompleteSignaled=True
  → OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 (tid B, только pointer-value)
  → RESUME_TRACE stage=12 entry=resume_token ownership=teardown_closed
  → CLR_CONTINUATION_AFTER_TRAPOLINE trampoline_result=-2147483648 → RETIRED
A: HOST_OWN_OBSERVED teardownRet=1 joined=True retiredClaim 0/0
   ownershipState 2/2 destroys=2 tokenReleaseSecond=0 handleReleaseSecond=0
  → RESULT=OK mode=own-teardown result=none_closed claim=0 resume_count=0
    origin=0 destroys=2 tokenRelease=1/0 handleRelease=1/0 ownershipState=2 exit 0
```

По 2 прогона (seed7/seed0) exit 0, stderr пуст; исходы одинаковы
(`none_closed`), seed сохраняется в RESULT. Ключевые различения:

- **Попытка callback уже вошла до выигрыша teardown:** ENTER B
  стоит до `OWN_TEARDOWN_CLOSE_CALLING`/`OWNERSHIP_TEARDOWN_WON`;
  это не шаг 34 (там continuation приходила после завершённого
  teardown без активной попытки до gate-решения) и не ручная проба:
  доставка ровно одна, antecedent — тот же Task-объект.
- **Отказ до freed-state — позитивно наблюдаем:** stage 12 ровно
  один с тем же token/tid B, seq отказа (2) > seq won (1);
  stage 1/2/3/6/9/10, probe_after, все extract и bridge
  result/release/fault/cancel вызовы generated-сегмента отсутствуют
  (counts в RESULT: result=0/release=0/isFaulted=0/isCanceled=0);
  статически closed-ветка IR не содержит GEP/load/claim (§4).
- **Один терминальный исход, без повторов:** native-исхода нет
  (`result=none_closed`, claim/resume/origin=0); destroys ровно два
  в teardown на A; вторые token/handle release после отказа = 0
  (bridge `TOKEN_RELEASE ret=1` затем `ret=0`); retired claim-снапшот
  0 до/после; control-состояние `TEARDOWN_CLOSED` сохраняется после
  `free` и наблюдается pointer-value getter'ом до выхода (`liveRoots=0`).

## 4. Статика: ownership-first, один cmpxchg, pointer-only решения

Verifier (293/293, §6) считает инструкции/тела функций, не
комментарии: declares ownership ops в IR; в `@kolt_resume_token`
первый вызов — `@kolt_clr_token_ownership_try_resume`, до него нет
`getelementptr`/`load`, `@kolt_clr_token_is_retired` в функции
отсутствует; closed-блок содержит только refused-trace + `ret
INT_MIN` без GEP/load/claim; retired-блок — только retired-trace +
`ret`; в claim-функции ровно один `cmpxchg`, release ownership
вызывается только в claimed `finish.exit` после stage-3 и не
вызывается в refused-блоке. В bridge телах `try_resume`,
`refused_trace`, `state` нет разыменования (`->` отсутствует;
решения — по реестрам значений указателей под mutex); `wait`
содержит `pthread_cond_wait`, `release` — `pthread_cond_broadcast`;
`token_release` по-прежнему сначала retire-снапшотит и только затем
`free`. Host-статика: inside-gate в `OnIsCanceled` стоит до
`_ownTeardownWaiting.Wait` после `OWN_RESUME_INSIDE_ENTER`;
callback-hold в own-teardown стоит до `_resumeToken(token)`;
в own-ветке порядок TD-start < CompletePending, destroy на A <
teardown-complete < signal complete.

## 5. Контроли и чувствительность (без own-кредита)

- **Живые регрессии на том же lib** (все exit 0 ×2, stderr пуст):
  gc шага 35 (gen2Delta=1 внутри интервала, 42/35), late шага 34
  (`none_retired`, stage 10), sequential cancel шага 32
  (`-987654322` kind3), faultreg шага 31 (`-987654321` kind2),
  after success (42/35), race-success/race-cancel шага 33.
  Без own-кредита; доказывают, что ownership-first вход trampoline
  не сломал прежние пути (в успешных путях gate acquire/release
  печатается штатно).
- **Completed fast path** (exit 0): тот же модуль, `claim=0`, без
  ownership acquire. **Task-only obtain** (exit 0): только
  `read_async`. Без own-кредита.
- **Own-предикат** (`own_predicate36.py` sha256
  `161580379a9b44883d91cfe9f50c6948b86fc16af95b916abedc31050f4e3986`):
  own-трассы приняты только под своими режимами и только с
  seq/index-перекрытием обеих попыток, привязкой Task-объекта/token/
  frame/TIDs и ровно одним победителем; последовательные/race/late/gc
  трассы — только под своими режимами; кросс-режимные (own-resume на
  own-teardown и gc; own-teardown на own-resume/late/after;
  after/gc/late на own-*) и fastcompleted отклонены — итого
  13 accept / 21 reject (`logs/regression-own-summary.log` sha256
  `ba16424897bed1692cba4b19fa9059f72e2a5da18ebdef38e28407380fd2f88e`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `5efeccc374ce01500e9972f3c3bcf75765adc4dc8a9e002754bb276a55da8334`):
  call-вариант (mode=cancel) — инвокация и canceled-исход, nocall —
  без bridge.
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода
  (`logs/unsupported-summary.log` sha256
  `95d4787f2ccf3dbec96f9317a4d1b7c574aac3db098922c5dbf5bd4726a278a4`).

## 6. Сохранённые неудачи

- **Runner, попытка 1**: exit 1 только на predicate receipts
  own-режимов (runtime-прогоны own и все регрессии проходили):
  (а) предикат ожидал строго возрастающие seq, а bridge присваивает
  wait-seq при входе в wait (`WAIT_RETURNED seq == WAIT_ENTER seq`);
  (б) общий outcome-wait print наследованного кода печатал
  `HOST_LATE_OUTCOME_WAIT` также в own-teardown. Снимки —
  `logs/first-failed/runner1/` (own-summary sha256 `ba5203fa…fb6ec4`).
  Исправление `fix_predicate36.py` (sha256
  `cd9e9fb1e70304533d3ff73f164f706a03bc63f1746030d0eb91bcacaa17d7c9`):
  seq-предикат в форме §2 и host-print разделён на
  `HOST_OWN_OUTCOME_WAIT` в own-teardown (протокольный printing-only;
  bridge/compiler/IR не менялись).
- **Runner, попытка 2**: exit 0, но в `HOST_OWN_TEARDOWN_JOINED`
  печатался `taskId=-1` (QueryTaskId после generated release handle);
  трассы попытки сохранены в `logs/first-failed/runner2/`.
  Исправлено печатание taskId из снапшота + предикатная проверка;
  runner перезапущен полностью, финально exit 0 `failures=[]`
  (`logs/own-summary.log` sha256 выше; runner sha256
  `73d85b3c573ce31a5fbd082c889e61bf71e1b4fe7c9ddca6584754e7516ede0b`).
- **Verifier**: первый проход exit 1 (292/293) — единственная FAIL
  собственная preservation-проверка (снимка первого прохода ещё не
  существовало); снимок сохранён в
  `logs/first-failed/verify-step36-firstpass.log` (sha256
  `6ac0bca5244e9f7d7c7c5b3a1c9aee10f5afc25f316e5ef41025481b5ea4e894`),
  кандидат не менялся. Финал: 293/293 PASS exit 0
  (`logs/verify-step36.log` sha256
  `c652fea2ce0d2c623d8b526569ac7c59ff54e7162aee55e467cd0abb10a28733`,
  verifier sha256 `bac7f161a8cbdb36ead587bfeac84238f7df218e2945f5b26d936bf7c18880f6`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC — в каждом логе `logs/`; caveat плана
сохранён, DT_TEXTREL non-blocking как в шагах 26–35), dotnet
10.0.401, gcc 11.4.0, python3; target `x86_64-pc-linux-gnu`.
Bridge linked штатной gcc-командой runner без `-pthread` (pthread
символы разрешились системной libc наблюдаемого хоста; переносимость
за пределы этой среды не заявляется). Новых .NET API вне уже
использованных принятым host-кодом (Thread/ManualResetEventSlim/
Interlocked) не вводилось, поэтому отдельный Context7-запрос не
требовался; codegraph консультировался первым по production
C#-символам (production frontend не тронут и не является маршрутом;
прототипный код под `.pdca/` в индекс не входит — факты сверены
чтением и компилятором). Compatibility: `logs/compat-step36.log`
(sha256 `c9078928410691f685943d7e0165f67646d397dc5522a23228873506307a0265`)
+ `logs/task-start-compat-step36.log` (sha256
`34596506a80a312503fd701f8afa364875b91aac09b2bb1592d47e589d35f843`)
PASS (backward-compatible; cumulative delta от task-start
`a35bd10c…` не выходит за `.pdca/`). Артефакты шагов 24–35
hash-checked неизменны (runner pins + verifier §1). Новых внешних
зависимостей, provisioning, sudo, загрузок нет;
production/normal-build/existing-tests не изменялись.

**Не заявляется:** общая потокобезопасность bridge-реестров вне
проверенных callback/teardown путей (прочие счётчики/getters не
синхронизированы как ownership gate); ABA при переиспользовании
адреса token (создание нового token с тем же адресом сбрасывает
retired/control записи — в сценариях после release новые token не
создаются); перекрытие при forced GC; миграция по факту разных TIDs;
concurrent completions независимых операций; одновременное
исполнение внутренних CAS (решения сериализует mutex); гонка
ack-entry с teardown; произвольный планировщик CLR и произвольные
сценарии teardown вне двух детерминированных случаев; измерения;
смешанный синхронный прототип. Полный #105 остаётся открытым.
