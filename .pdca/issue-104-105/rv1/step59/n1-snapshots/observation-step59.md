# Observation — Step 59: forced GC при перекрытии callback и teardown, callback выигрывает (#105, GC-overlap срез)

Статус документа: DO-свидетельство шага 59 для независимого CHECK
(`105-GC-OVERLAP-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step59-boundary.md`
(sha256 `00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611`):
`105-GC-OVERLAP-1` (после подтверждённого yield настоящий CLR
continuation и запрос teardown входят в протокол одной операции с
наблюдаемым перекрытием; принудительная managed GC фактически
происходит в этом интервале, пока frame и ещё нужные callback ресурсы
действительны; события связывают Task, token и frame, границы обеих
попыток и факт состоявшейся сборки, отличая интервал от GC до начала
callback, сборки после cleanup и двух последовательных попыток),
`105-GC-OVERLAP-2` (callback получает единственное синхронизированное
право на resume; та же сгенерированная из Kolt корутина возобновляется
ровно один раз, использует сохранённое значение и доставляет один
правильный результат; teardown не уничтожает активную frame и не
публикует второй исход; трасса `CLR continuation → native C ABI
trampoline → claim → resume → результат` и события teardown показывают
владение frame и когда уничтожение стало допустимым; прямой путь без
libuv wakeup, polling или ожидания Task), `105-GC-OVERLAP-3` (rooted
handles, token и frame сохраняются до последнего разрешённого
использования; после окончания обеих попыток ресурсы освобождены
однократно; нет доступа через retired token; события последнего
использования и освобождения относятся к той же операции и наблюдаются
до выхода процесса).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `3213a1e1f9ebca838cc5398a1ec4518bf9353486`, ветка
`experiment/104-105-native-async`; шаг 58 закрыт (`N=58/r=1/n=2/3`) и
принят только как унифицированное containment в синхронной границе —
его синхронный containment не распространяется на async. Шаг 35
подтвердил forced GC **до** completion, пока Task оставался pending;
шаг 36 — перекрытие callback и teardown без forced GC; их сочетание
этим шагом проверяется впервые. Приёмка A→B остаётся за сценарием
шага 29 после подтверждённого yield; шаг 56 не расширяет её на
`before` или `inline`. Этот шаг **не засчитывает**: второй порядок
(teardown выигрывает) под forced GC, конкурентный ABA, другие
межпоточные комбинации, одновременное исполнение resume и destroy
(проверяется перекрытие попыток, а не одновременное исполнение
внутренних операций), новую миграцию, общую GC-нагрузку/стресс,
немедленную сборку объекта Task, измерения или смешанный прототип.
Полный #105 остаётся открытым.

## 1. Протокол без изменений + host-дельта шага (GC внутри overlap)

Компилятор `compiler/kolt_own_native.py` (sha256
`7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d`) и
мост `bridge/bridge.c` (sha256
`b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490`) —
байт-в-байт принятые артефакты шага 36: единый ownership gate
(`OPEN→RESUME_HELD→RESUME_DONE` для callback-wins), generated
`@kolt_resume_token` первым вызывает gate до любого разыменования
token, claim-протокол (один `cmpxchg`) и cancel/fault/success ветки
неизменны; pre-lowering IR `build/migrationawait.ll` sha256
`541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b`
(совпадает с шагом 36). Единственная продуктовая дельта шага — host
`host/Program.cs` (sha256
`fcbf4afb549dcb856f8c1604360711cb66c2d5432a3ebd75fd3dbe8a47f2cfe7`,
производный от host шага 36 адаптацией `adapt_host59.py`):

- Новый режим `gc-own-resume` = порядок `own-resume` шага 36 плюс один
  forced GC, выполняемый loop-owner A строго внутри перекрытия.
- Hold callback внутри frame (`OnIsCanceledCallback`, после
  `OWN_RESUME_INSIDE_ENTER ownershipState=1`) в этом режиме ждёт не
  событие teardown-waiting, а `_gcOverlapRelease`, которое A ставит
  только после завершённой сборки; строка-release теперь наблюдает
  на callback-потоке `gcOverlapCompleted=1 gcGen2Delta=<дельта>`.
- Teardown-поток после возврата из bridge wait ставит
  `_ownTeardownReturned=1` до печати `OWN_TEARDOWN_ATTEMPT_RETURN`,
  поэтому оба GC-снапшота A позитивно показывают `teardownReturned=0`
  (попытка ещё активна) и живой TD-поток.
- Новых .NET API не вводилось: `GC.Collect(2, Forced, true, true)` /
  `GC.WaitForPendingFinalizers` / `GC.CollectionCount(0/1/2)` /
  `GC.GetTotalMemory(false)` / `AllocateGcGarbage` переиспользованы
  дословно из принятого host шага 35 (семантика переподтверждена
  поиском по Microsoft Learn до кода: Forced — полная блокирующая
  сборка всех поколений немедленно; `CollectionCount` — число
  состоявшихся сборок поколения с начала процесса).

Порядок попыток: после подтверждённого yield (`HOST_ACK_RETURN
acked=1 outcome=0 claim=0`, 3 loop-диспатча при Pending) TD входит
(`OWN_TEARDOWN_ATTEMPT_ENTER`), A завершает тот же Task, фактический
ранее зарегистрированный CLR continuation на pool-потоке покупает
`OPEN→HELD` и держится внутри исполняющейся frame, TD close получает
`HELD ret=2` и входит в bridge wait на cond-var. Затем A сам выполняет
forced GC и только после возврата сборки освобождает callback.
Честная граница синхронизации попыток — та же, что принята в шаге 36
(гейты внутри попыток + атомарный bridge gate под mutex); дополнительно
факт «teardown уже внутри wait, а не только перед ним» доказывается в
каждой принятой трассе bridge-seq (`OWNERSHIP_TEARDOWN_WAIT_ENTER`
seq=3 присвоен при входе в wait и предшествует release seq=4;
`WAIT_RETURNED` несёт seq=3 и `waited=1`) — предикат и verifier
отклонили бы трассу, где release обогнал вход в wait.

## 2. Сценарий: GC внутри перекрытия, callback выигрывает (105-GC-OVERLAP-1..3)

Режим `gc-own-resume` (CancelHost, тот же canonical lib шагов 35/36;
fixture-cancel неизменен):

```
seed7 (лог run-gc-own-resume-seed7.log sha256 c2ecc00e9b7e76fee1b5ff39d3ad57d74ae4c317b0e96e67b690c24cb47b0a44, exit 0, stderr пуст):
A(1434002): HOST_ACK_RETURN acked=1 outcome=0 claim=0 (3 loop-диспатча Pending до этого)
A: HOST_OWN_BEGIN handle=1 taskId=1 token=0x7424580059b0 child=0x5a91bf29a560
   parent=0x742458000f80 taskObjectId=1 WaitingForActivation ownershipState=0 intendedWinner=callback
TD(1434003): OWN_TEARDOWN_ATTEMPT_ENTER <тот же token> mode=gc-own-resume
A: HOST_OWN_COMPLETING_GATE → CompletePending того же Task (ret=1)
B(1434004): CLR_CONTINUATION_ENTER (тот же handle/taskId/token, RanToCompletion)
   → OWNERSHIP_RESUME_ACQUIRED OPEN→RESUME_HELD → stage1/stage6 claim=1 resume_count=1
   → CORO_PROBE_AFTER seq=1 (та же childframe) → TASK_CANCEL_QUERY isCanceled=0
   → OWN_RESUME_INSIDE_ENTER ownershipState=1 (tid B; frame in use, hold на _gcOverlapRelease)
TD: OWN_TEARDOWN_CLOSE_CALLING (callbackInsideSignaled)
   → OWNERSHIP_TEARDOWN_HELD ret=2 state=RESUME_HELD → CLOSE_RETURNED closeRet=2
   → OWNERSHIP_TEARDOWN_WAIT_ENTER seq=3 (спит на cond; teardownReturned всё ещё 0)
A: HOST_GCOVERLAP_OBSERVED callbackInside=true teardownWaiting=true teardownReturned=0
   teardownAlive=true ownershipState=1 continuationEnter=1 continuationAfter=0
   liveRoots=1 rootAllocated=True claim=1 resumeCount=1 tokenDone=0 childDone=0 parentDone=0
   tokenChildSame=true bridgeRelease=0 bridgeResult=0 (тот же Task/token/child/parent)
A: HOST_GCOVERLAP_GARBAGE_ALLOCATED garbageBytes=8388608 ownershipState=1
   continuationAfter=0 teardownReturned=0 gen2BeforeCollect=0
   → HOST_GCOVERLAP_FORCING generation=2 mode=Forced blocking=True compacting=True
   → GC.Collect(2, Forced, true, true) + WaitForPendingFinalizers()
A: HOST_GCOVERLAP_COLLECT_RETURNED ownershipState=1 teardownReturned=0 teardownAlive=True
   taskStatusAfterGc=RanToCompletion sameTaskObject=True liveRoots=1 rootAllocated=True
   childDone=0 parentDone=0 tokenChildSame=True tokenDone=0 claim=1 resumeCount=1
   continuationEnter=1 continuationAfter=0 bridgeRelease=0 bridgeResult=0
   gen2BeforeCollect=0 gen2After=1 gen2Delta=1 (gen0 1→2, gen1 0→1)
   totalMemoryBeforeCollect=658720 totalMemoryAfter=208328 gcCompleted=1
A: HOST_GCOVERLAP_CONFIRMED gcCompleted=1 gen2Delta=1 ownershipState=1
   continuationAfter=0 teardownReturned=0 → _gcOverlapRelease.Set()
B: OWN_RESUME_INSIDE_RELEASED teardownWaitingSignaled=True gcOverlapCompleted=1 gcGen2Delta=1
   → TASK_RESULT_EXTRACT result=35 → tokenResult=42 (seed7+35) → stage2/stage3
   → generated claim-release HELD→DONE (broadcast)
TD: OWNERSHIP_TEARDOWN_WAIT_RETURNED seq=3 waited=1 → ATTEMPT_RETURN closeRet=2
A: HOST_OWN_TEARDOWN_JOINED joined=True closeRet=2 ownershipState=3
   mode=gc-own-resume gcCompleted=1 gcGen2Delta=1 (ДО первого destroy)
   → generic cleanup: destroys=2 по одному на A, tokenRelease 1/0,
     retired resume/ack=-2147483648, liveRoots=0 releaseCount=1 (HOST_RELEASE_PROBE)
   → RESULT=OK mode=gc-own-resume result=42 claim=1 resume_count=1 origin=1
     destroys=2 gcCompleted=1 gcGen2Delta=1 gcGen2BeforeCollect=0 gcGen2AfterCollect=1
     ownTeardownRet=2 ownTeardownJoined=True ownershipStateAfterResume=3 exit 0
```

Seed0 — та же трасса с `result=35`, `gen2 0→1`, память
658696→208304 (`run-gc-own-resume-seed0.log` sha256
`721852b8831077f8a5f93f0ca0ee779281a5325b77eb7947d5f4ff75b2d04b68`).
Ключевые различения по критериям:

- **GC фактически внутри интервала overlap (105-GC-OVERLAP-1):**
  сборка завершается между двумя снапшотами A, где в обоих
  `ownershipState=1`, `continuationEnter=1`, `continuationAfter=0`,
  `teardownReturned=0`, TD жив, а `CollectionCount(2)` вырос ровно на
  наблюдаемую дельту (0→1) и `GetTotalMemory(false)` упал после
  возврата блокирующего `Collect`. Это отличает случай от GC до
  начала callback (там `continuationEnter=0`, такого снапшота нет),
  от GC после cleanup (`liveRoots=0`, release сделан) и от двух
  последовательных попыток (TD close/wait и callback inside
  перекрываются по индексам и bridge-seq acquire1 < held2 <
  wait_enter3 < release4).
- **Callback выигрывает единственный resume (105-GC-OVERLAP-2):**
  ровно один `CLR_CONTINUATION_ENTER`/acquire/stage6/probe_after/
  extract; antecedent — тот же объект Task (`antecedentTaskObjectId`
  == снапшот `HOST_OWN_BEGIN`, `sameTaskObject=True` в обоих
  GC-снапшотах); сохранённый seed frame даёт ровно `seed+35`;
  трасса `CLR_CONTINUATION_ENTER → OWNERSHIP_RESUME_ACQUIRED →
  stage1/stage6 → CORO_PROBE_AFTER → (GC interval) →
  TASK_RESULT_EXTRACT → stage2/stage3 → HELD→DONE` — прямой путь без
  libuv wakeup/polling/ожидания Task (ручных trampoline-проб как
  источника resume нет; live reprobe после join — штатный stage 9).
  TD не уничтожает ничего: получил `HELD`, ждал на cond и присоединён
  A до первого destroy; второе исходного события нет (stage12/won
  markers отсутствуют).
- **Ресурсы действительны до последнего использования, освобождение
  однократно после обеих попыток (105-GC-OVERLAP-3):** в обоих
  GC-снапшотах rooted handle жив (`liveRoots=1`, `rootAllocated=True`,
  `releaseCount=0`), token/frame валидны (`tokenChildSame=True`,
  done-флаги 0, `bridgeRelease=0 bridgeResult=0`); destroys child/
  parent ровно по одному на A после join teardown; token release
  1/0; retired resume/ack probes после release получают
  `-2147483648` без доступа через retired token; `HOST_RELEASE_PROBE`
  до выхода: `liveRoots=0 releaseCount=1`. Это cleanup в выбранном
  порядке, а не немедленная сборка самого объекта Task (тот же Task
  наблюдаемо RanToCompletion и жив в identity-снапшотах).

## 3. Статика verifier'а (323/323)

Verifier считает тела/индексы host-кода, не комментарии: режим
`gc-own-resume` в `IsPendingMode`; в `OnIsCanceledCallback`
`OWN_RESUME_INSIDE_ENTER` и `_ownCallbackInside?.Set()` строго до
`_gcOverlapRelease.Wait`, ветка читает `_overlapGcCompleted`;
в main порядок `HOST_GCOVERLAP_OBSERVED < GC.Collect(Forced) <
_gcOverlapRelease?.Set()`; всего в host ровно 3 вызова
`GC.Collect(2, GCCollectionMode.Forced, true, true)` — шаг 35
(gcMode), шаг 59 (overlap) и предсуществующий obtain-контроль.
Ownership-first IR/bridge проверки шага 36 неизменны (IR пересобран
тем же компилятором, `migrationawait.ll` sha совпадает с шагом 36).

## 4. Контроли, чувствительность, регрессии (без gc-overlap кредита)

- **Живые регрессии на том же lib** (все exit 0 ×2, stderr пуст):
  own-resume и own-teardown шага 36, gc шага 35, late шага 34,
  sequential cancel шага 32, faultreg шага 31, after success,
  race-success/race-cancel шага 33 — без gc-overlap кредита.
- **Completed fast path / Task-only obtain** (exit 0) — отдельно, без
  кредита.
- **Predicate** (`own_predicate59.py` sha256
  `bac6e307df3939565b937ba695f060e24fcbbdd07d8365b8a2eecd0c8a69ea17`):
  gc-own-трассы приняты только под `mode=gc-own-resume` и только с
  полным own-resume доказательством плюс маркерами
  `HOST_GCOVERLAP_*` каждый ровно раз, ростом gen2-счётчика между
  overlap-снапшотами и причинным порядком
  `COLLECT_RETURNED < INSIDE_RELEASED < TASK_RESULT_EXTRACT`;
  own-resume/gc/after/own-teardown трассы под gc-own-resume и
  gc-own-трасса под own-resume/gc отклонены — итого 15 accept /
  27 reject (`logs/regression-own-summary.log` sha256
  `9cce40c8081a34a0e52743996d188203a46456f09d883555a56de71d9e3828cc`).
- **Body sensitivity**: call-вариант (mode=cancel) — инвокация и
  canceled-исход, nocall — без bridge
  (`logs/sensitivity-summary.log` sha256
  `71c02d3375e63714c99b10a0c7a5c3eee19be8f927668b19683669044f0bccbc`).
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода
  (`logs/unsupported-summary.log` sha256
  `73bc1a3fd0a983454f59f1e448cea64e017b87687956595cd66d7663d1f10b97`).

## 5. Сохранённые неудачи

- **Runner**: первый и единственный проход exit 0, `failures=[]`
  (`logs/own-summary.log` sha256
  `6c541b1438b3b84385fd50ca949c70ce731c3416b2fe2b242efff33d1f787ea3`;
  runner sha256
  `5138a6aaac462d564e62f408e720a93a6e21a2223ddf2045bd6ad772caed5fa9`).
- **Verifier, первый проход**: exit 1, 319/323. Отказы:
  (а) `host-gc-source-order` (проверка шага 35): глобальный поиск
  `GC.Collect` нашёл новый overlap-вызов шага 59 раньше `HOST_GC_BEGIN`
  блока шага 35 — хрупкость якоря verifier'а, не кандидата;
  (б) `host-gcoverlap-mode`: ожидалось ровно 2 вызова `GC.Collect` в
  host, фактически 3 (третий — предсуществующий obtain-контроль);
  (в) `own-summary-runs`: подсчёт `run=gc-` стал матчить и новые
  `run=gc-own-resume-` строки (4 вместо 2);
  (г) `first-verifier-pass-preserved` — снимок первого прохода ещё не
  существовал. Снимок первого прохода сохранён дословно:
  `logs/first-failed/verify-step59-firstpass.log` sha256
  `c1ca7f267b6ef0ff2b3c08fb20f4558ebc8a4980d81aa400fcaf2569af500def`.
  Исправления только в verifier (`fix_verify59_firstpass.py`):
  поиск Collect anchored от `HOST_GC_BEGIN`, счётчик Collect ==3,
  подсчёт step35-прогонов по `run=gc-seed`; кандидат
  (host/compiler/bridge/runner-логи) не менялся. Финал: 323/323 PASS
  exit 0 (`logs/verify-step59.log` sha256
  `afbfaaed956ba6157776f46b6a6a126dffbd9411716097c0694316b6450a7507`;
  verifier sha256
  `32509a72684e20b54ffc0fcdd7eaf7c01ff1dc8177b78b60e546d79af02ab8b9`).

## 6. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC/target в каждом логе `logs/`; caveat плана
сохранён), dotnet 10.0.401, gcc 11.4.0, python3; target
`x86_64-pc-linux-gnu`, host CPU znver3 (записано в env-логах).
Bridge linked штатной gcc-командой runner без `-pthread`, как в
шагах 26–36; переносимость за пределы этой среды не заявляется.
Новых .NET API не вводилось (см. §1), Context7/MS Learn консультировался
до изменения GC-кода по уже использованным API; codegraph — первым по
production C#-символам (production не тронут и не является маршрутом;
прототипный код под `.pdca/` вне индекса — факты сверены чтением и
компилятором). Compatibility: `logs/compat-step59.log` (sha256
`59ac49171fd51be8401807f07d3bf91ba10d945bf8baf604ac25046b2e277377`) +
`logs/task-start-compat-step59.log` (sha256
`3385a69ef2ee9231ff48b1c79036df01ed5572f1ba7e1efcb412fde03a911378`)
PASS (backward-compatible; cumulative delta от task-start
`a35bd10c…` — 58 коммитов, все пути под `.pdca/`). Артефакты шагов
24–36 hash-checked неизменны (runner pins + verifier §1). Новых
внешних зависимостей, provisioning, загрузок и sudo нет;
production/normal-build/existing-tests не изменялись.

**Не заявляется:** второй порядок (teardown wins) под forced GC;
конкурентный ABA/переиспользование token; другие межпоточные
комбинации; одновременное исполнение resume и destroy (только
перекрытие интервалов попыток при сериализующем mutex); общая
GC-нагрузка/стресс и немедленная сборка объекта Task; миграция по
факту разных TIDs; concurrent completions независимых операций;
общая потокобезопасность bridge-реестров вне проверенных путей;
измерения; смешанный синхронный прототип. Полный #105 остаётся
открытым.
