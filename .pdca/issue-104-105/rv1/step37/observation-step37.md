# Observation — Step 37: конкурентное завершение двух независимых CLR Task (#105, multi-complete срез)

Статус документа: DO-свидетельство шага 37 для независимого CHECK
(`105-MULTI-COMPLETE-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются (план прямо разрешает DO выбрать способ
получить перекрытие, CHECK — доказательство).

Критерии — `.pdca/issue-104-105/rv1/plan-step37-boundary.md`
(sha256 `de345bcbd3bae7eab3722917d614eb71815fcdc29bdcf7a183d70271a2ce75b2`):
`105-MULTI-COMPLETE-1` (обе операции одновременно pending после
подтверждённого yield на общем экземпляре CLR/native адаптера;
попытки доставки двух реальных завершений входят в протокол на
разных OS-потоках с наблюдаемым перекрытием; сериализация внутри
защищённого участка допустима; два последовательных callback или
два независимых процесса не засчитываются),
`105-MULTI-COMPLETE-2` (каждый managed continuation через native
C ABI trampoline и свой opaque token получает единственный
синхронизированный claim для своей frame; ровно один resume и один
правильный нативный результат на операцию; входы/результаты
различимы так, чтобы перестановка была заметна; порядок завершения
не фиксируется), `105-MULTI-COMPLETE-3` (каждая операция сохраняет
собственные rooted handles и frame до последнего использования;
завершение/cleanup одной не повреждает другую; ресурсы каждой
освобождаются однократно, без concurrent resume/destroy или
использования retired token; loop-affine работа на владельце loop).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `5a43431cae97dc75780af9811b8f491644aee68b`, ветка
`experiment/104-105-native-async`; шаг 36 закрыт (`N=36/r=1/n=1/3`) и
принят только как два управляемых порядка конкуренции callback и
teardown **одной** операции плюс свидетельство о времени жизни
ownership record без изменения кандидата. Это не проверка
нескольких одновременно живых операций и не общая гарантия
безопасности реестра. Этот шаг **не засчитывает**: одновременное
исполнение внутренних CAS за Task-источники (решения сериализует
bridge mutex — это и есть проверяемый протокол), доказательство
миграции по разным TIDs участников, общую потокобезопасность
реестра вне проверенных путей, ABA при переиспользовании
token/адреса, то же перекрытие при forced GC, измерения и
смешанный синхронный прототип. Полный #105 остаётся открытым.

## 1. Кандидат и сценарий (один процесс, общий адаптер)

Компилятор `compiler/kolt_multi_native.py` (sha256
`7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d`) —
байт-в-байт принятый компилятор шага 36; мост `bridge/bridge.c`
(sha256 `b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490`)
— байт-в-байт принятый мост шага 36 (ownership gate
OPEN/RESUME_HELD/TEARDOWN_CLOSED/RESUME_DONE под одним recursive
mutex); host `host/Program.cs` (sha256
`00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0`,
производный от шага 36); новый `fixture-multi/Reader.cs` (sha256
`1d890039ba700e380a27a20cc18d24a61361aa9114a1168b2ee151534d095841`):
та же декларация `public static Task<int> ReadAsync()` без
параметров; каждый вызов возвращает **различный** pending
`Task<int>` в invocation-слоте (первый — слот 0, второй — слот 1),
control-поверхность `CompleteSlot(slot, value)` завершает слот
ровно один раз. Host `host-multi/MultiHost.csproj` ссылается на
fixture-multi; прежние хосты/фикстуры неизменны.

Режим `multi` (supervisor запускает loop-owner A как в принятых
pending-режимах):

1. A вызывает сгенерированный `caller(seed1)` — корутина получает
   Task слота 0, регистрирует continuation, yield; A вызывает
   `caller(seed2)` — вторая корутина получает Task слота 1,
   регистрирует continuation, yield. Оба handle/token/child/parent
   различны и ненулевые; обе Task — `WaitingForActivation`;
   registrations=2, liveRoots=2, claim/result/outcome/acked = 0/0/0/0
   у обеих; `CORO_PROBE_BEFORE` каждой записан на A (tid=A, seq=1).
2. A подтверждает **оба** yield (`HOST_MULTI_ACK1/2`,
   ack_result=DeferredSentinel, acked=1, outcome=0, claim=0 у обеих)
   и выполняет 3 loop-диспатча, пока **обе** операции ещё pending
   (`LOOP_PROGRESS` ×3: taskState/taskState2=Pending, оба claim=0).
3. Только после этого A завершает оба Task различимыми значениями:
   `HOST_MULTI_GATE1 slot=0 value=111`, `HOST_MULTI_GATE2 slot=1
   value=222` (каждый ret=1). Async-continuations реального CLR
   запускаются на pool-потоках.
4. Перекрытие попыток доставки: каждый фактический continuation
   печатает `MULTI_ATTEMPT_ENTER` до trampoline, покупает ownership
   своего token в bridge gate (`OWNERSHIP_RESUME_ACQUIRED`), и
   внутри исполняющейся resume-сегмента вызывает cancel-query
   callback host'а, где срабатывает multi-hold
   (`MULTI_RESUME_INSIDE_ENTER`, ownershipState=1, distinct OS tid):
   первый прибывший держится внутри своей frame, пока второй не
   вошёл в свою (`MULTI_RESUME_INSIDE_RELEASED
   bothInsideSignaled=True`); второй после установки both-inside
   держится до возврата trampoline первого
   (`MULTI_RESUME_INSIDE_HELD_RELEASED firstDoneSignaled=True`).
   Сериализация resume-сегментов этим защищённым участком — принятый
   протокол плана; перекрываются интервалы попыток
   `[ATTEMPT_ENTER, ATTEMPT_RETURN]` и владение сериализует mutex.
   Одновременное исполнение внутренних CAS друг против друга не
   заявляется.
5. Каждый resume-сегмент извлекает результат **своего** Task
   (111 для слота 0, 222 для слота 1), прибавляет собственный seed
   из своей frame (seed1=seed, seed2=seed+893), один synchronized
   claim, ровно один resume; trampoline возвращает только свой
   ожидаемый результат. Перестановка различима: op1 обязан дать
   seed1+111, op2 — seed2+222; обратные значения (1122/118 при
   seed=7) были бы наблюдаемым swap. Порядок завершения не
   фиксируется (в формальном прогоне seed7 первым вошёл op2,
   acquisition seq=1 достался ему, внутри первым оказался op1).
6. Cleanup на A по операциям: сначала op1 (destroy child/parent,
   tokenRelease 1/0) при снимке op2 до/после неизменным
   (result/claim/parentDone op2 не меняются), затем op2 (destroy
   ×2, tokenRelease 1/0); retired-пробы обоих token (resume/ack =
   INT_MIN, claim-снапшоты 1/1); вторые handle-release = 0/0
   (generated-сегмент каждой операции уже освободил свой handle
   ровно один раз; allocRoots=2, releaseCount=2, liveRoots=0 до
   выхода). Прямой путь continuation → C ABI trampoline; libuv
   wakeup, polling, синхронное ожидание, выделенный ожидающий поток
   и Kolt scheduler для доставки не используются. Loop-affine
   работа (вызовы caller, ack, диспатчи, гейты, destroy/release)
   — только на A.

Pre-lowering IR `build/migrationawait.ll` sha256
`541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b`,
lowered sha256
`617ea8c7d214e7840c7956b3ab4f2260672fc5909151dc2cf2aa078f4718f544`;
библиотека `build/libmultiawait.so` sha256
`6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32`.
В обоих IR по-прежнему ровно один `cmpxchg` claim-точки на операцию
(verifier §4).

## 2. Формальные прогоны multi (105-MULTI-COMPLETE-1..3)

Runner `run_step37.py` (sha256
`ba1d64db05b344ffe1c2c66b552abf497d19acd33a9670eff4e730ae265dba61`)
exit 0, `failures=[]` на финальном кандидате. Два multi-прогона
(точные argv — в логах; MultiHost `multi <libmultiawait.so> <seed>`):

```
multi seed7 (лог run-multi-seed7.log sha256 2b3614ca…ede8bd2, exit 0, stderr пуст):
A(671912): HOST_MULTI_YIELD1 handle=1 token=0x719300004370 WaitingForActivation
A: HOST_MULTI_YIELD2 handle=2 token=0x719300008b00 WaitingForActivation
A: HOST_MULTI_ACK1/ACK2 ack_result=-2147483647 acked=1 outcome=0 claim=0 (обе)
A: 3× LOOP_PROGRESS Pending/Pending claim=0/0, continuationEnter=0
A: HOST_MULTI_GATE1 slot=0 value=111 ret=1 → HOST_MULTI_GATE2 slot=1 value=222 ret=1
B2(671915): MULTI_ATTEMPT_ENTER handle=2 → OWNERSHIP_RESUME_ACQUIRED seq=1 (token op2)
B1(671913): MULTI_ATTEMPT_ENTER handle=1 → OWNERSHIP_RESUME_ACQUIRED seq=2 (token op1)
B1: MULTI_RESUME_INSIDE_ENTER insideOrder=1 ownershipState=1 (tid 671913)
B2: MULTI_RESUME_INSIDE_ENTER insideOrder=2 ownershipState=1 (tid 671915)  ← оба внутри до extract/return
B1: MULTI_RESUME_INSIDE_RELEASED bothInsideSignaled=True
B1: TASK_RESULT_EXTRACT handle=1 result=111 → MULTI_ATTEMPT_RETURN trampoline_result=118
B2: MULTI_RESUME_INSIDE_HELD_RELEASED firstDoneSignaled=True firstHandle=1
B2: TASK_RESULT_EXTRACT handle=2 result=222 → MULTI_ATTEMPT_RETURN trampoline_result=1122
A: HOST_MULTI_OP1_OBSERVED tokenResult=118 claim=1 resume_count=1 antecedentSameObject=True ownershipState=3
A: HOST_MULTI_OP2_OBSERVED tokenResult=1122 claim=1 resume_count=1 antecedentSameObject=True ownershipState=3
A: HOST_MULTI_REPROBE op1Result=118 op2Result=1122 (claim guard: вторых resume нет)
A: cleanup op1 (destroys 1-2, tokenRelease 1/0), op2ResultAfterOp1Cleanup=1122 неизменен
A: cleanup op2 (destroys 3-4, tokenRelease 1/0), retired INT_MIN×4 claim 1/1, handleSecond 0/0
→ RESULT=OK mode=multi result1=118 result2=1122 seed1=7 seed2=900 value1=111 value2=222
  continuationEnter=2 insideCount=2 firstHandle=1 secondHandle=2 claim=1/1 resume_count=1/1
  destroys=4 tokenRelease=1/0,1/0 liveRoots=0 releaseCount=2 exit 0
```

```
multi seed0 (лог run-multi-seed0.log sha256 ce6f5f63038733f437bd7eaf4df9a492c949659afe7301e4563ac0e32a4c6a0f, exit 0):
seed1=0 seed2=893 value1=111 value2=222 → result1=111 result2=1115,
claim=1/1 destroys=4, тот же перекрывающийся порядок внутри-гейта.
```

Ключевые различения:

- **Обе одновременно pending после подтверждённого yield:** оба
  `HOST_MULTI_YIELD` предшествуют обоим ack; 3 loop-диспатча видят
  обе операции Pending при continuationEnter=0; гейты стоят после
  `HOST_MULTI_BEGIN_COMPLETIONS` (обе WaitingForActivation,
  acked=1/1, liveRoots=2). Это не два последовательных callback и
  не два процесса: один процесс, один shared adapter (`bridgeRead=2`,
  `bridgeTokenCreate=2` на одном экземпляре библиотеки).
- **Перекрытие истинное:** второй `OWNERSHIP_RESUME_ACQUIRED`
  (seq=2) и второй `MULTI_RESUME_INSIDE_ENTER` лежат строго до
  первого `TASK_RESULT_EXTRACT` и первого `MULTI_ATTEMPT_RETURN`
  (проверяют runner `overlap_ok`, predicate и verifier по индексам);
  continuation-TID различны и отличны от A.
- **Нет перепутывания:** extract handle=1 даёт 111, handle=2 —
  222; trampoline-возвраты и tokenResult равны seed_s+111 /
  seed_s+893+222 своей операции (118/1122 и 111/1115); antecedent
  каждого continuation — свой Task-объект (sameObject=True);
  probe_after каждой операции несёт tid её continuation и ту же
  childframe, что и её probe_before.
- **Ровно один resume на операцию:** claim=1, resume_count=1,
  origin=1 у обеих; живые reprobe обоих token возвращают свои же
  результаты при неизменных claim/resume_count (stage 9 ×2).
- **Cleanup без помех и ровно однократно:** destroys child+parent
  каждой операции ×1, все на A (destroy_count 1..4); tokenRelease
  каждой операции 1 затем 0 (bridge-строки по token разделены);
  снимок op2 (result/claim/parentDone) после cleanup op1 неизменен;
  retired-пробы INT_MIN у обоих token с claim-снапшотами 1/1 до/после;
  каждый handle освобождён generated-сегментом ровно один раз
  (второй release 0/0), оба rooted handle удерживались до своих
  последних использований.

## 3. Статика: ownership-first вход, один cmpxchg, per-op привязка

Verifier (316/316, §6) считает инструкции/тела функций, не
комментарии: declares ownership ops в IR; в `@kolt_resume_token`
первый вызов — `@kolt_clr_token_ownership_try_resume`, до него нет
`getelementptr`/`load`; closed-блок содержит только refused-trace +
`ret INT_MIN` без GEP/load/claim; в claim-функции ровно один
`cmpxchg`; release ownership вызывается только в claimed
`finish.exit`. Bridge байт-в-байт как в принятом шаге 36 (те же
проверки тел ownership-функций). Host-статика multi: гейт внутри
`OnIsCanceled` (MULTI_RESUME_INSIDE_ENTER до `_multiBothInside.Wait`,
`_multiBothInside?.Set()` до `_multiFirstDone.Wait`); attempt-границы
в continuation-лямбде (ENTER до `_resumeToken`, RETURN и
`_multiFirstDone?.Set()` после); порядок ветки multi в исходнике:
YIELD1 < YIELD2 < ACK1 < ACK2 < BEGIN_COMPLETIONS < CompleteSlot(0)
< CompleteSlot(1) < CLEANUP_OP1_DONE < DESTROY op=2. Fixture-multi:
два TCS-слота, `ReadAsync` без параметров, `.Result` отсутствует.

## 4. Контроли и чувствительность (без multi-кредита)

- **Живые регрессии на том же lib** (все exit 0 ×2, stderr пуст):
  own-resume/own-teardown шага 36, gc шага 35, late шага 34,
  sequential cancel шага 32, faultreg шага 31, after-wins (42/35),
  race-success/race-cancel шага 33. На том же libmultiawait.so с
  ownership-first входом trampoline.
- **Completed fast path** (exit 0): тот же модуль, claim=0.
  **Task-only obtain** (exit 0): только `read_async`.
- **Multi-предикат** (`multi_predicate37.py` sha256
  `0c59d52bb93ebeebd7f4a3d0bd0ff792b586695793518dcf70d51a46a2cb2b6f`):
  multi-трассы приняты только под mode=multi и только с seq/index-
  перекрытием обеих попыток, per-op привязкой Task/token/frame/TID,
  собственными extract/trampoline-результатами и ровно одним
  cleanup на операцию; sequential/race/late/gc/own-трассы — только
  под своими режимами; кросс-режимные (multi на after/own-resume/
  cancel; after/own-resume/gc/late на multi) отклонены — итого
  15 accept / 28 reject (`logs/regression-multi-summary.log` sha256
  `d1d18a91375393f181c9e30564f19226cfddaeab7adee208d89fbfc33ffe94a7`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `20d37e653c9187559857158cfee55b15effbd8e334358a0f82d0cc774609b29a`):
  call-вариант (mode=cancel) — инвокация и canceled-исход, nocall —
  без bridge.
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода
  (`logs/unsupported-summary.log` sha256
  `b73dab6b858efcf7ceec9c49967ead76f926ae0e8cb9c785bfe67600decb0b09`).

## 5. Сохранённые неудачи

- **Runner, целевой вызов 1**: exit 1 оболочки (`logs/` ещё не
  существовал для перенаправления stdout) — кандидат не запускался;
  выполнен повторный запуск runner после создания каталога,
  финально exit 0 `failures=[]`
  (`runner37-stdout.log` sha256
  `77445d07a9025753da87860b86a2787f6c065fd7d186102d85e9e6307b086ce9`).
- **Multi-predicate, pre-run smoke** (scratch вне формального
  runner): две instrument-only находки — ожидание
  `HOST_MULTI_BEGIN` без хвостового пробела матчалось также с
  `HOST_MULTI_BEGIN_COMPLETIONS`; фильтр destroys включал
  REFUSED-строки без osTid. Исправлены только predicate-якоря;
  формальный runner после этого прошёл с первого полного запуска.
- **Verifier, первый проход**: exit 1, 314/316 — (а) собственная
  preservation-проверка (снимка первого прохода ещё не было);
  (б) `host-gc-source-order`: глобальный `find("LOOP_DISPATCH_EXECUTED")`
  в verifier теперь находил multi-строку раньше single-op ack —
  verifier-якорь ограничен поиском после `ackResult = _ackYield(token);`,
  кандидат не менялся. Снимок сохранён в
  `logs/first-failed/verify-step37-firstpass.log` (sha256
  `5a109ce37420700141a85a81b34ab52ccd4112ebcb4b019756c4f49fc1d4cb73`);
  финал: 316/316 PASS exit 0 (`logs/verify-step37.log` sha256
  `85f86e3b176e47616823720f1df8dfaaf4604dd06a4c4089ff57c1efd35e6b88`,
  verifier sha256 `e9295c754c014f91a796dac337aa17e78eb4c40aff47fcd9da748e3e58d5868e`).

## 6. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC — в каждом логе `logs/`; caveat плана
сохранён, DT_TEXTREL non-blocking как в шагах 26–36), dotnet
10.0.401, gcc 11.4.0; target `x86_64-pc-linux-gnu`. Новых .NET API
вне уже использованных принятым host-кодом (Thread/
ManualResetEventSlim/Interlocked/Dictionary) не вводилось, поэтому
отдельный Context7-запрос не требовался; codegraph консультировался
первым по production C#-символам (production frontend не тронут и
не является маршрутом; прототипный код под `.pdca/` в индекс не
входит — факты сверены чтением и компилятором). Compatibility:
`logs/compat-step37.log` (sha256
`e56d98936ce03d7489a6725733df5460e457d24dda7e507efe6357c21fade08c`)
+ `logs/task-start-compat-step37.log` (sha256
`109141a3ba91158939d74e6a4ec765155f36dcf9091ac0d2baeaf208ed6ece51`)
PASS (backward-compatible; cumulative delta от task-start
`a35bd10c…` не выходит за `.pdca/`). Артефакты шагов 24–36
hash-checked неизменны (runner pins + verifier §1). Новых внешних
зависимостей, provisioning, sudo, загрузок нет;
production/normal-build/existing-tests не изменялись.

**Не заявляется:** одновременное исполнение внутренних CAS за
Task-источники (решения о владении сериализует bridge mutex;
перекрываются интервалы попыток, включая одновременное нахождение
обеих continuation внутри защищённого участка); общая
потокобезопасность bridge-реестров вне проверенных путей (прочие
счётчики/getters не синхронизированы как ownership gate); ABA при
переиспользовании адреса token; перекрытие при forced GC;
миграция по факту разных TIDs продолжений; измерения и смешанный
синхронный прототип; произвольный планировщик CLR и произвольные
сценарии нескольких операций вне двух проверенных успешных
завершений. Полный #105 остаётся открытым.
