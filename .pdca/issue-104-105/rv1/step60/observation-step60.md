# Observation — Step 60: teardown выигрывает при перекрытии callback и forced GC (#105, GC-теardown-wins срез)

Статус документа: DO-свидетельство шага 60 для независимого CHECK
(`105-GC-TEARDOWN-WINS-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step60-boundary.md`
(sha256 `d0af36339a13e01ef2be718cd2705b7292e0ad390bc961fef120cd5cdb7cbcfb`):
`105-GC-TEARDOWN-WINS-1` (для фактического Kolt `await`
зарегистрированный CLR continuation и teardown одной операции входят
в протокол с наблюдаемым перекрытием попыток на разных OS-потоках;
принудительная managed GC фактически завершается внутри этого
перекрытия; записанные yield, идентичность Task, token и frame,
границы обеих попыток и факт завершения GC отличают случай от
`GC → callback` или `teardown завершён → callback`; одновременное
исполнение внутренних инструкций не требуется),
`105-GC-TEARDOWN-WINS-2` (teardown закрывает право на resume раньше
callback; callback отклоняется до доступа к закрытому состоянию: нет
resume, повторного destroy или второго терминального исхода; у
операции один документированный исход закрытия; связанные события
решения о владении, фактической доставки callback, отказа и закрытия
отличают безопасный отказ от отсутствия callback, таймаута или
обращения к retired state), `105-GC-TEARDOWN-WINS-3` (frame, rooted
handles и данные, нужные для безопасной обработки callback,
действительны до последнего использования участником; приобретённые
ресурсы освобождаются ровно один раз; окончание обеих попыток и
cleanup наблюдаются до выхода процесса; время жизни данных для
отклонения callback отделено от времени жизни уничтоженной frame;
порядок нельзя выводить из одного сигнала teardown или автоматически
переносить из callback-wins).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `4d27e92b15f1a932bd9c0fc2305a406193eaf0d5`, ветка
`experiment/104-105-native-async`; шаг 59 закрыт (`N=59/r=1/n=2/3`) и
принят только в callback-wins варианте (forced Gen2 GC внутри overlap,
единственный resume 42/35, rooted handle освобождён ровно один раз
только после возврата trampoline и join teardown через deferred
release). Шаг 36 проверил обратный исход без forced GC, а шаг 35 — GC
до completion; ни один не подтверждает обратный исход при перекрытии
с forced GC — это сочетание проверяется впервые этим шагом. Приёмка
A→B остаётся за сценарием шага 29 после подтверждённого yield; шаг 56
не расширяет её на `before` или `inline`. Этот шаг **не засчитывает**:
конкурентный ABA/переиспользование token, общую потокобезопасность
реестра, произвольные GC-порядки, одновременное исполнение resume и
destroy (проверяется перекрытие интервалов попыток при сериализующем
bridge mutex, как в принятых шагах 36/59), новую миграцию, общую
GC-нагрузку/стресс, немедленную сборку объекта Task, измерения или
смешанный прототип. Полный #105 остаётся открытым.

## 1. Протокол без изменений + host-дельта шага (GC внутри teardown-wins overlap)

Компилятор `compiler/kolt_own_native.py` (sha256
`7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d`) и
мост `bridge/bridge.c` (sha256
`b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490`) —
байт-в-байт принятые артефакты шагов 36/59: единый ownership gate
(`OPEN→RESUME_HELD→RESUME_DONE` для callback-wins,
`OPEN→TEARDOWN_CLOSED` для teardown-wins), generated
`@kolt_resume_token` первым вызывает gate до любого разыменования
token, claim-протокол (один `cmpxchg`) и cancel/fault/success ветки
неизменны; pre-lowering IR `build/migrationawait.ll` sha256
`541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b`
(совпадает с шагами 36/59). Единственная продуктовая дельта шага — host
`host/Program.cs` (sha256
`b3d64666569a18d27d992dc4110ea8c10d8c4335b020c746d085875a48884831`,
производный от принятого host шага 59 (`4fcf8ba9…`) адаптацией
`adapt_host60.py`):

- Новый режим `gc-own-teardown` = порядок `own-teardown` шага 36 плюс
  один forced GC, выполняемый loop-owner A строго внутри перекрытия
  **после** победы teardown в bridge gate и **до** любых destroy/release
  и до доставки callback.
- Teardown-поток после возврата из ожидания `_ownTeardownComplete`
  ставит `_ownTeardownReturned=1` до печати
  `OWN_TEARDOWN_ATTEMPT_RETURN` (в ветке teardown-wins), поэтому оба
  GC-снапшота A позитивно показывают `teardownReturned=0` (попытка ещё
  активна) и живой TD-поток.
- Фактический callback после освобождения дополнительно печатает
  `OWN_CALLBACK_GC_OBSERVED` (на callback-потоке, до trampoline):
  `gcCompleted=1 gcGen2Delta=<дельта>` — доставка наблюдаема как
  состоявшаяся, а не отсутствующая/таймаутная.
- RESULT строки teardown-режима теперь несут `mode={mode}` и
  нейтральные gc-поля (для `own-teardown` регрессии `gcCompleted=0`);
  для `gc-own-teardown` они связаны с наблюдаемой дельтой.
- Новых .NET API не вводилось: `GC.Collect(2, Forced, true, true)` /
  `GC.WaitForPendingFinalizers` / `GC.CollectionCount(0/1/2)` /
  `GC.GetTotalMemory(false)` / `AllocateGcGarbage` переиспользованы
  дословно из принятых host шагов 35/59 (семантика переподтверждена
  Context7/Microsoft Learn до кода: Forced — полная блокирующая сборка
  всех поколений немедленно; `CollectionCount` — число состоявшихся
  сборок поколения с начала процесса). Codegraph первым по production
  C# — только docs-эксперименты, production-маршрута нет; прототипный
  код под `.pdca/` вне индекса — факты сверены чтением и компилятором.

Порядок попыток: после подтверждённого yield (`HOST_ACK_RETURN
acked=1 outcome=0 claim=0`, 3 loop-диспатча при Pending) TD входит
(`OWN_TEARDOWN_ATTEMPT_ENTER`), A завершает тот же Task, фактический
ранее зарегистрированный CLR continuation на pool-потоке входит
(`OWN_CALLBACK_ATTEMPT_ENTER`, `beforeTrampoline=True`) и держится до
trampoline, TD close выигрывает `OPEN→TEARDOWN_CLOSED ret=1` (bridge
seq=1) и ждёт teardown-complete. Затем A сам выполняет forced GC и
только после возврата сборки уничтожает/освобождает ресурсы и лишь
потом отпускает callback к отказу. Честная граница синхронизации
попыток — та же, что принята в шагах 36/59 (гейты внутри попыток +
атомарный bridge gate под mutex); факт «callback уже вошёл, когда
teardown закрыл право» доказывается в каждой принятой трассе:
`OWN_TEARDOWN_CLOSE_RETURNED` несёт `callbackEnteredSignaled=True`
и предшествует `HOST_GCTEARDOWN_OBSERVED` — предикат и verifier
отклонили бы трассу, где close обогнал вход callback.

## 2. Сценарий: GC внутри перекрытия, teardown выигрывает (105-GC-TEARDOWN-WINS-1..3)

Режим `gc-own-teardown` (CancelHost, тот же canonical lib шагов 35/36/59;
fixture-cancel неизменен):

```
seed7 (лог run-gc-own-teardown-seed7.log sha256 5f5142a7affebec5c4fc0e416fdfba7ef49e3a16e1bc358883d4bfce9760c364, exit 0, stderr пуст):
A(1479361): HOST_ACK_RETURN acked=1 outcome=0 claim=0 (3 loop-диспатча Pending до этого)
A: HOST_OWN_BEGIN handle=1 taskId=1 token=0x759e340059b0 child=0x55fb3602b000
   parent=0x759e34000f80 taskObjectId=1 WaitingForActivation ownershipState=0 intendedWinner=teardown
TD(1479362): OWN_TEARDOWN_ATTEMPT_ENTER <тот же token> mode=gc-own-teardown
A: HOST_OWN_COMPLETING_GATE → CompletePending того же Task (ret=1)
B(1479363): CLR_CONTINUATION_ENTER (тот же handle/taskId/token, RanToCompletion)
   → OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True (hold до trampoline)
TD: OWN_TEARDOWN_CLOSE_CALLING callbackEnteredSignaled=True
   → OWNERSHIP_TEARDOWN_WON seq=1 OPEN→TEARDOWN_CLOSED ret=1
   → OWN_TEARDOWN_CLOSE_RETURNED closeRet=1 ownershipState=2 (ждёт complete)
A: HOST_OWN_TEARDOWN_WON_OBSERVED wonSignaled=True closeRet=1 ownershipState=2 continuationEnter=1
A: HOST_GCTEARDOWN_OBSERVED teardownWonSignaled=True closeRet=1 teardownReturned=0
   teardownAlive=True ownershipState=2 continuationEnter=1 continuationAfter=0
   liveRoots=1 rootAllocated=True claim=0 resumeCount=0 tokenDone=0
   childDone=0 parentDone=0 tokenChildSame=True bridgeRelease=0 bridgeResult=0
   (тот же Task/token/child/parent; teardownOsTid=…362 continuationOsTid=…363)
A: HOST_GCTEARDOWN_GARBAGE_ALLOCATED garbageBytes=8388608 ownershipState=2
   continuationAfter=0 teardownReturned=0 gen2BeforeCollect=0
   → HOST_GCTEARDOWN_FORCING generation=2 mode=Forced blocking=True compacting=True
   → GC.Collect(2, Forced, true, true) + WaitForPendingFinalizers()
A: HOST_GCTEARDOWN_COLLECT_RETURNED ownershipState=2 teardownReturned=0 teardownAlive=True
   taskStatusAfterGc=RanToCompletion sameTaskObject=True liveRoots=1 rootAllocated=True
   childDone=0 parentDone=0 tokenChildSame=True tokenDone=0 claim=0 resumeCount=0
   continuationEnter=1 continuationAfter=0 bridgeRelease=0 bridgeResult=0
   gen2BeforeCollect=0 gen2After=1 gen2Delta=1 (gen0 1→2, gen1 0→1)
   totalMemoryBeforeCollect=659576 totalMemoryAfter=209184 gcCompleted=1
A: HOST_GCTEARDOWN_CONFIRMED gcCompleted=1 gen2Delta=1 ownershipState=2
   continuationAfter=0 teardownReturned=0
A: HOST_OWN_DESTROY_CHILD destroyCountAfter=1 → HOST_OWN_DESTROY_PARENT …=2
A: HOST_OWN_TOKEN_RELEASE first=1 retiredClaimAtTeardown=0
A: HOST_OWN_HANDLE_RELEASE first=1 liveRoots=0 releaseCount=1
A: HOST_OWN_TEARDOWN_COMPLETE retiredClaim=0 ownershipState=2 destroys=2 → _ownTeardownComplete.Set()
B: OWN_CALLBACK_ATTEMPT_RELEASED teardownCompleteSignaled=True
   → OWN_CALLBACK_GC_OBSERVED gcCompleted=1 gcGen2Delta=1 beforeTrampoline=True
   → OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 → RESUME_TRACE stage=12
   → CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483648
TD: OWN_TEARDOWN_ATTEMPT_RETURN closeRet=1 teardownCompleteSignaled=True ownershipState=2
A: HOST_OWN_OBSERVED teardownJoined=True retiredClaim 0/0 ownershipState 2/2 destroys=2 …
A: HOST_GCTEARDOWN_OUTCOME gcCompleted=1 gcGen2Delta=1 gcGen2BeforeCollect=0
   gcGen2AfterCollect=1 teardownJoined=True closeRet=1 ownershipState=2
   continuationEnter=1 continuationAfter=1 trampolineResult=-2147483648 destroys=2
   → RESULT=OK mode=gc-own-teardown result=none_closed seed=7 claim=0 resume_count=0
     destroys=2 tokenRelease=1/0 handleRelease=1/0 retiredClaim=0 ownershipState=2
     ownTeardownRet=1 ownTeardownJoined=True gcCompleted=1 gcGen2Delta=1 exit 0
```

Seed0 — та же трасса с `gen2 0→1`, память 659576→209184
(`run-gc-own-teardown-seed0.log` sha256
`791e540fd4cccaba7b48922e03000bc0245de930fb12b85ec5dad122b15ac729`).
Ключевые различения по критериям:

- **GC фактически внутри интервала overlap после close-win
  (105-GC-TEARDOWN-WINS-1):** сборка завершается между двумя
  снапшотами A, где в обоих `ownershipState=2`, `continuationEnter=1`,
  `continuationAfter=0`, `teardownReturned=0`, TD жив, а
  `CollectionCount(2)` вырос ровно на наблюдаемую дельту (0→1) и
  `GetTotalMemory(false)` упал после возврата блокирующего `Collect`.
  Это отличает случай от `GC → callback` (сборка не до входа callback:
  `continuationEnter=1`, close уже won seq=1, а доставка callback —
  `OWN_CALLBACK_ATTEMPT_RELEASED/GC_OBSERVED` и refusal seq=2 — строго
  после сборки), от `teardown завершён → callback` (teardown ещё не
  завершён: `teardownReturned=0`, поток жив и ждёт complete; его
  `ATTEMPT_RETURN` и join наблюдаются только после destroys) и от двух
  последовательных попыток (TD close и callback enter перекрываются по
  индексам и bridge-seq won1 < refused2, attempts на разных OS-потоках
  1479362/1479363, ни один не loop-owner 1479361).
- **Teardown закрывает право раньше callback; безопасный отказ без
  resume/второго исхода (105-GC-TEARDOWN-WINS-2):** ровно один
  `OWNERSHIP_TEARDOWN_WON` (seq=1, TD-поток) до GC и destroys; ровно
  один `OWNERSHIP_RESUME_REFUSED_CLOSED` (seq=2, callback-поток) и
  `RESUME_TRACE stage=12 ownership=teardown_closed`. Фактическая
  доставка наблюдаема: `OWN_CALLBACK_ATTEMPT_RELEASED
  teardownCompleteSignaled=True` → `OWN_CALLBACK_GC_OBSERVED
  gcCompleted=1 gcGen2Delta=1` → refusal → `CLR_CONTINUATION_AFTER_
  TRAMPOLINE trampoline_result=-2147483648` — это отличает отказ от
  отсутствия callback и от таймаута (все ожидания с таймаутом 20с
  возвращают True). Resume segment никогда не запускался: нет
  stage1/6/9, `CORO_PROBE_AFTER`, `TASK_RESULT/Fault/Cancel_EXTRACT`,
  bridge result/release/fault/cancel вызовов (счётчики RESULT:
  `bridgeResult=0 bridgeRelease=0 bridgeIsFaulted=0 bridgeIsCanceled=0`),
  claim/resume_count навсегда 0, `retiredClaim=0` до и после отказа.
  Единственный документированный исход закрытия —
  `RESULT … result=none_closed ownershipState=2`; второго терминального
  исхода и повторного destroy со стороны callback нет
  (`tokenReleaseSecond=0 handleReleaseSecond=0`, destroys ровно 2 на A).
- **Ресурсы действительны до последнего использования, освобождение
  однократно, lifetimes разделены (105-GC-TEARDOWN-WINS-3):** порядок
  записывается **отдельно для каждого ресурса**, а не выводится из
  сигнала teardown-complete:
  - *Frame (child/parent):* последнее разыменование — retention-снапшоты
    GC-блока (`tokenChildSame=True childDone=0 parentDone=0`); destroy
    ровно по одному на A после `HOST_GCTEARDOWN_CONFIRMED`
    (`destroyCountAfter=1/2`); после destroy — только печать указателей.
    Callback frame никогда не разыменовывает (gate-first refusal).
  - *Token allocation:* последние разыменования — GC-снапшоты
    (`claim=0 resumeCount=0 tokenDone=0 tokenChildSame=True`) и retire-
    snapshot внутри `tokenRelease`; после `HOST_OWN_TOKEN_RELEASE`
    используются только pointer-value bridge-запросы
    (`ownershipState/retiredClaim`). Данные для отклонения callback —
    bridge control record состояния `TEARDOWN_CLOSED` и retired registry
    (статические массивы моста, время жизни процесса) — живут отдельно
    от освобождённой token allocation и уничтоженных frame: состояние 2
    наблюдается после освобождения токена в
    `HOST_OWN_TEARDOWN_COMPLETE`, в `HOST_OWN_OBSERVED` (2/2) и RESULT.
  - *Rooted handle:* последние табличные разыменования — GC-снапшоты
    (`liveRoots=1 rootAllocated=True`, `QueryTaskId/QueryStatus`);
    освобождён ровно один раз A (`HOST_OWN_HANDLE_RELEASE first=1
    liveRoots=0 releaseCount=1`) после GC и до отпускания callback.
    Refusal-путь handle не требует (generated resume segment не
    запускался: release/result/cancel колбэков 0), поэтому освобождение
    до доставки безопасно именно для этого пути. Управляемый объект
    Task при этом отдельно удерживается host-статиками
    (`_ownTaskObj`/`Reader.LastTask`) для identity-проверок после
    освобождения handle — его время жизни не выводится из одного
    teardown-сигнала.
  - *Порядок освобождения здесь — собственный порядок teardown-winner*
    (destroys → token → handle на A после GC, до callback release), а не
    перенесённый callback-wins порядок шага 59: deferred/immediate
    generated release событий нет (`TASK_RELEASE_CALLBACK_DEFERRED=0`,
    `TASK_RELEASE_CALLBACK=0`, `HOST_GCOVERLAP_HANDLE_RELEASE=0` —
    предикат отклоняет их присутствие в gc-teardown трассе).
  Окончание обеих попыток наблюдается до выхода: TD
  `ATTEMPT_RETURN`+join (`ownTeardownJoined=True`), callback
  `continuationAfter=1`, затем `HOST_GCTEARDOWN_OUTCOME`, RESULT,
  `SUPERVISOR_JOINED`.

## 3. Статика verifier'а (352/352)

Verifier считает тела/индексы host-кода, не комментарии: режим
`gc-own-teardown` в `IsPendingMode`; в `OnRegisterContinuationCallback`
`OWN_CALLBACK_ATTEMPT_ENTER` и ожидание `_ownTeardownComplete.Wait`
строго до `OWN_CALLBACK_GC_OBSERVED` и до `_resumeToken(token)`, ветка
читает `_overlapGcCompleted`; порядок в main
`HOST_OWN_TEARDOWN_WON_OBSERVED < HOST_GCTEARDOWN_OBSERVED <
GC.Collect(Forced) < HOST_OWN_DESTROY_CHILD < _ownTeardownComplete?.Set()`
при отсутствии `coroDestroy/tokenRelease(token)` между observed и
Collect; всего в host ровно 4 вызова
`GC.Collect(2, GCCollectionMode.Forced, true, true)` — шаг 35 (gcMode),
шаг 59 (overlap), шаг 60 (teardown-wins) и предсуществующий
obtain-контроль. Ownership-first IR/bridge проверки шагов 36/59
неизменны (IR пересобран тем же компилятором, `migrationawait.ll` sha
совпадает с шагами 36/59).

## 4. Контроли, чувствительность, регрессии (без gc-teardown-wins кредита)

- **Живые регрессии на том же lib** (все exit 0 ×2, stderr пуст):
  own-teardown и own-resume шага 36, gc-own-resume шага 59, gc шага 35,
  late шага 34, sequential cancel шага 32, faultreg шага 31, after
  success, race-success/race-cancel шага 33 — без gc-teardown-wins кредита.
- **Completed fast path / Task-only obtain** (exit 0) — отдельно, без
  кредита.
- **Predicate** (`own_predicate60.py` sha256
  `2a256fb9539e14c0b2ea30386248abd1e6209bfd782b86700c3d5d933196d480`):
  gc-teardown-трассы приняты только под `mode=gc-own-teardown` и только
  с полным own-teardown доказательством плюс маркерами
  `HOST_GCTEARDOWN_*`/`OWN_CALLBACK_GC_OBSERVED` каждый ровно раз,
  ростом gen2-счётчика между teardown-wins-снапшотами (state=2, claim=0)
  и причинным порядком
  `WON < COLLECT_RETURNED < DESTROY < CALLBACK_RELEASED < GC_OBSERVED < REFUSED`;
  gc-teardown-трасса под own-teardown/gc-own-resume и
  own-teardown/gc-own-resume/gc/after трассы под gc-own-teardown
  отклонены — итого 17 accept / 33 reject
  (`logs/regression-own-summary.log` sha256
  `5c135ef0cbf2e9426c561924f32e958d79187942f55464a71a51cc58420132df`).
- **Body sensitivity**: call-вариант (mode=cancel) — инвокация и
  canceled-исход, nocall — без bridge
  (`logs/sensitivity-summary.log` sha256
  `78fddc03e3826b982b88d96542760c0171383689e50f2b578a5c385885602869`).
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода
  (`logs/unsupported-summary.log` sha256
  `73f4967f297726386e8d21def2e1a867ac9b711bbf11456888c048dc79dbeec7`).

## 5. Сохранённые неудачи

- **Runner**: первый и единственный проход exit 0, `failures=[]`
  (`logs/runner60-stdout.log` sha256
  `6be10dee9008b38c7c1799e5c5d903bdb785a8b061bcb9be50c006f80bbcd768`;
  runner sha256
  `bfbf78c65f41e6238f04f18f4866c17c9c78c841df5b61f90f2dd5e9a52fcdfa`).
- **Verifier, первый проход**: exit 1, 351/352. Единственный отказ —
  `first-verifier-pass-preserved` (снимок первого прохода ещё не
  существовал до этого прогона) — тот же паттерн сохранения, что в
  шаге 59; содержательных отказов кандидата нет. Снимок первого
  прохода сохранён дословно:
  `logs/first-failed/verify-step60-firstpass.log` sha256
  `adbfe3b72a397ae1bae1fbaf338c157969f73da8c90842417be32648f2873efd`.
  Исправлений verifier не потребовалось; кандидат
  (host/compiler/bridge/runner-логи) не менялся. Финал: 352/352 PASS
  exit 0 (`logs/verify-step60.log` sha256
  `1fbe2932ec10b29fe7c37ed5b54de3a37cb23d92f8d82400d7bc422aa5ac4168`;
  verifier sha256
  `dd73863f464f3209813ac9f94a35d373d286d2fd51f425bea630f9e4fa5c8fa4`).

## 6. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC/target в каждом логе `logs/`; caveat плана
сохранён), dotnet 10.0.401, gcc 11.4.0, python3; target
`x86_64-pc-linux-gnu`, host CPU znver3 (записано в env-логах).
Bridge linked штатной gcc-командой runner без `-pthread`, как в
шагах 26–36/59; переносимость за пределы этой среды не заявляется.
Новых .NET API не вводилось (см. §1), Context7 консультировался до
изменения GC-кода по уже использованным API; codegraph — первым по
production C#-символам (production не тронут и не является маршрутом;
прототипный код под `.pdca/` вне индекса — факты сверены чтением и
компилятором). Compatibility: `logs/compat-step60.log` (sha256
`f26f3576ffa7b5b46391181d834c9312fe90832267e803d483d031397698e320`) +
`logs/task-start-compat-step60.log` (sha256
`672bd97372d77434123384cc286f6e360a2ff73f1b05da396c61833dcf92ef25`)
PASS (backward-compatible; cumulative delta от task-start
`a35bd10c…` — все пути под `.pdca/`). Артефакты шагов 24–36/59
hash-checked неизменны (runner pins + verifier §1). Новых внешних
зависимостей, provisioning, загрузок и sudo нет;
production/normal-build/existing-tests не изменялись.

**Не заявляется:** конкурентный ABA/переиспользование token; общая
потокобезопасность bridge-реестров вне проверенных путей; произвольные
GC-порядки (проверен только порядок «close-win → forced GC → destroys →
callback refusal»); одновременное исполнение resume и destroy (только
перекрытие интервалов попыток при сериализующем mutex); размещение GC
до close-win в этом срезе; общая GC-нагрузка/стресс и немедленная
сборка объекта Task; миграция по факту разных TIDs; concurrent
completions независимых операций; измерения; смешанный синхронный
прототип. Полный #105 остаётся открытым.
