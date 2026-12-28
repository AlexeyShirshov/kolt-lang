# Observation — Step 35: lifetime pending await при forced GC (#105, gc-lifetime срез)

Статус документа: DO-свидетельство шага 35 для независимого CHECK
(`105-GC-LIFETIME-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются (план прямо разрешает DO выбрать способ вызвать
и наблюдать GC; этот шаг проверяет только фактическое завершение
forced GC внутри подтверждённого suspension-интервала, не конкурентное
исполнение).

Критерии — `.pdca/issue-104-105/rv1/plan-step35-boundary.md`
(sha256 `217541f0c4fc9c678fe7856336b2efff910eac51095f468c27702b824da723e8`):
`105-GC-LIFETIME-1` (реальный `Task<int>` остаётся pending после
подтверждённого yield; в этом интервале фактически завершается
принудительная managed GC; completion Task удерживается до её
окончания; в течение сборки операция сохраняет действительный opaque
rooted handle и приостановленную frame; наблюдения во время запуска
связывают yield, факт состоявшейся сборки, состояние Task и жизненный
цикл handle с той же операцией; вызов `GC.Collect` в исходнике или
сборка вне pending-интервала не засчитываются),
`105-GC-LIFETIME-2` (после сборки результат того же Task проходит
через реальный managed continuation → native C ABI trampoline; та же
сгенерированная корутина возобновляется ровно один раз, использует
сохранённое значение и возвращает один проверенный результат без
потерянного пробуждения; generated IR и события completion, claim,
resume и результата отличают успешное продолжение от повторного
запуска, результата из хоста или обращения к другому Task),
`105-GC-LIFETIME-3` (после последнего использования приобретённые
handles и frames освобождаются ровно один раз; к завершению сценария
у операции не остаётся принадлежащих ей живых handles или frames; нет
обращения через retired token; события фактического освобождения и
итоговое состояние ресурсов наблюдаются до выхода процесса).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a`, ветка
`experiment/104-105-native-async`; шаг 34 закрыт (`N=34/r=1/n=1/3`) и
принят только как упорядоченный поздний callback после teardown
(yield → teardown → завершение того же Task → реальный поздний
continuation → отказ до обращения к освобождённому состоянию); ни
один из шагов не доказывает поведение при forced GC. Этот шаг **не
засчитывает** безопасность при перекрытии callback/release/destroy,
ABA, общую GC-нагрузку, миграцию, concurrent completions,
метрики/замеры или смешанный синхронный прототип. Полный #105
остаётся открытым.

## 1. Протокол forced-GC интервала (что сгенерировано и как наблюдается завершение сборки)

Компилятор `compiler/kolt_gc_native.py` (sha256
`0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232`) —
байт-в-байт принятый компилятор шагов 32–34 (hash-checked неизменным в
runner/verifier); мост `bridge/bridge.c` (sha256
`0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101`)
неизменен; token 88 байт как в шагах 30–34. Дельта шага 35 —
host-жизненный цикл режима `gc` (host `host/Program.cs` sha256
`b240f70a41e69069dce941e175b57e5a0d3f54889cabac609ec7b397dfc30082`,
производный от принятого шага 34 через `adapt_host35.py` sha256
`d0f111e200dd51ab1cd80b98d1d57df340dc2f6ad9187e421fa09a7a4e05e6f1`;
шаг 34 host не изменён):

1. Как в шагах 28–34: сгенерированная корутина на loop-owner A
   создаёт реальный pending `Task<int>` (fixture-cancel TCS с
   `RunContinuationsAsynchronously`), один запрос `is_completed`
   (`completed=False`), регистрирует CLR continuation на opaque token,
   `probe_before` и suspends; host доказывает yield acknowledgement
   (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, stage11→stage5
   deferred) и выполняет 3 loop-диспатча при Pending.
2. **Forced GC внутри suspension-интервала** — всё на A, пока тот же
   Task ещё `WaitingForActivation`, до любого gate/result/cleanup:
   снапшот идентичности (`_gcTaskObj = Reader.LastTask`, taskObjectId,
   token/child/parent, `liveRoots=1`, `GCHandle.Alloc`-запись
   `rootAllocated=True`, `coroIsDone(child/parent)=0`,
   `tokenChild==child`) → `HOST_GC_BEGIN`; аллокация недостижимого
   мусора (`AllocateGcGarbage`, 128×65536 = 8388608 байт, ссылки после
   возврата метода не сохраняются) → `HOST_GC_GARBAGE_ALLOCATED`;
   чтение `GC.CollectionCount(0/1/2)` и `GC.GetTotalMemory(false)`
   непосредственно перед сборкой → `HOST_GC_FORCING`; ровно одна
   `GC.Collect(2, GCCollectionMode.Forced, blocking:true,
   compacting:true)` + `GC.WaitForPendingFinalizers()`; повторное
   чтение счётчиков после возврата → `HOST_GC_COLLECT_RETURNED`.
   Факт завершённости сборки засчитывается только по наблюдаемому
   росту `CollectionCount(2)` между чтением перед `Collect` и чтением
   после её возврата (`gen2Delta>=1`, `gen2After-gen2BeforeCollect ==
   gen2Delta`) — документированное назначение этого API; блокирующий
   Forced-вызов по документации возвращается, когда сборка завершена.
   Вызов в исходнике без роста счётчика предикат/verifier отклоняют.
3. **И только после `HOST_GC_COMPLETE_CONFIRMED`** host завершает тот
   же Task (`HOST_GC_COMPLETING_GATE` → `CompletePending(35)`,
   `TrySetResult`); ранее зарегистрированный continuation фактически
   вызывается на CLR pool-потоке и передаёт тот же token в native
   trampoline (общий success-путь режима `after`).

Rooted handle во время сборки: Table-запись операции (`Entry.Root` —
`GCHandle` Normal, `IsAllocated=True`) и сильная ссылка `Entry.Task`
на тот же объект Task; счётчик `liveRoots=1` наблюдается до, во время
подтверждения и после сборки и становится `0` только при освобождении
после последнего использования (§3). Native suspended frame —
heap-объект вне managed heap; GC его не перемещает и не освобождает,
что и показывает повторная проверка `childDone=0/parentDone=0` и
`tokenChildSame=True` после сборки.

## 2. Фактическая сборка в интервале (105-GC-LIFETIME-1)

Исходник Kolt — тот же текст, что принят в шагах 27–34
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
По 2 прогона (seed7/seed0) exit 0, stderr пуст (`logs/gc-summary.log`
sha256 `e00d138cde89328ce303ab9c1b7bf7412501dfdda487f7aea75042562c703a3b`):

```
gc seed7 (лог run-gc-seed7.log sha256 76d62b29…3cfad):
A: HOST_ACK_RETURN acked=1 outcome=0 claim=0 (3 loop-диспатча Pending до этого)
A: HOST_GC_BEGIN handle=1 taskId=1 token=0x7efe7c005a40 child=0x5ea0a3bc9b90
   parent=0x7efe7c000f80 taskObjectId=1 taskStatusBefore=WaitingForActivation
   acked=1 outcome=0 claim=0 resumeCount=0 bridgeReleaseBefore=0 bridgeResultBefore=0
   continuationEnter=0 liveRoots=1 allocRoots=1 releaseCount=0 rootAllocated=True
   sameTaskObject=True gen2Before=0 totalMemoryBefore=343424
A: HOST_GC_GARBAGE_ALLOCATED garbageBytes=8388608 taskStatus=WaitingForActivation
   continuationEnter=0 gen2BeforeCollect=0 totalMemoryBeforeCollect=458080
A: HOST_GC_FORCING generation=2 mode=Forced blocking=True compacting=True
   taskStatusBeforeCollect=WaitingForActivation gen2BeforeCollect=0
A: HOST_GC_COLLECT_RETURNED taskStatusAfterGc=WaitingForActivation sameTaskObject=True
   liveRoots=1 rootAllocated=True childDone=0 parentDone=0 tokenChildSame=True
   tokenDone=0 outcome=0 acked=1 claim=0 resumeCount=0 continuationEnter=0
   bridgeRelease=0 bridgeResult=0 gen0Delta=1 gen1Delta=1 gen2Delta=1
   gen2BeforeCollect=0 gen2After=1 totalMemoryBeforeCollect=458080
   totalMemoryAfter=65280 gcCompleted=1
A: HOST_GC_COMPLETE_CONFIRMED gcCompleted=1 gen2Delta=1
   taskStatus=WaitingForActivation sameTaskObject=True liveRoots=1 continuationEnter=0
A: HOST_GC_COMPLETING_GATE taskStatusBefore=WaitingForActivation gcCompleted=1
   gen2Delta=1 continuationEnter=0
A: HOST_GC_GATE_COMPLETED completeRet=1 taskStatus=RanToCompletion sameTaskObject=True
B (pool tid ≠ A): CLR_CONTINUATION_ENTER handle=1 taskId=1 token=<тот же>
   antecedentStatus=RanToCompletion
 → CLR_CONTINUATION_IDENTITY antecedentTaskObjectId=1 sameAsGcSnapshot=True
 → RESUME_TRACE stage=1/6 (claim ровно один) → CORO_PROBE_AFTER seq=1 (та же childframe)
 → TASK_RESULT_EXTRACT result=35 → tokenResult=42 (seed7+35) claim=1 resume_count=1
A: HOST_TOKEN_RELEASE first=1 second=0 → HOST_RETIRED_PROBE stage10 x2
 → HOST_RELEASE_PROBE second_ret=0 liveRoots=0 releaseCount=1 state=Missing
 → RESULT=OK mode=gc result=42 claim=1 resume_count=1 destroys=2
   gcCompleted=1 gcGen2Delta=1 gcGen2BeforeCollect=0 gcGen2AfterCollect=1 exit 0
```

Ключевые различения:

- **Yield подтверждён строго до GC:** `HOST_ACK_RETURN acked=1
  outcome=0 claim=0` и 3 loop-диспатча при Pending стоят до
  `HOST_GC_BEGIN` (`taskStatusBefore=WaitingForActivation`); предикат,
  runner и verifier проверяют индексы и поля.
- **Сборка фактически завершилась внутри интервала:** gen2-счётчик
  растёт ровно на наблюдаемой границе — `gen2BeforeCollect=0` в
  `HOST_GC_FORCING` и `gen2After=1` в `HOST_GC_COLLECT_RETURNED`
  (seed7 и seed0 одинаково: `gen0Delta=1 gen1Delta=1 gen2Delta=1`,
  `totalMemoryAfter=65280` после `458080`); между этими маркерами нет
  gate/result/cleanup (`continuationEnter=0`, `bridgeRelease=0`,
  `bridgeResult=0` в обеих точках). Сборка вне интервала или голый
  вызов без роста счётчика критерий бы не выполнили.
- **Completion удержан до окончания сборки:** тот же Task в
  `HOST_GC_COLLECT_RETURNED`/`HOST_GC_COMPLETE_CONFIRMED` по-прежнему
  `WaitingForActivation`, `sameTaskObject=True` (снапшот до GC);
  `HOST_GC_COMPLETING_GATE` стоит после `HOST_GC_COLLECT_RETURNED` по
  индексам, а `CLR_CONTINUATION_ENTER` — после запроса завершения.
  (Печать `HOST_GC_GATE_COMPLETED` на A может стоять до или после
  ENTER pool-потока — конкурентная stdout-печать; причинный порядок
  collect→запрос завершения→ENTER проверяется индексами, §6 как в
  шаге 34.)

## 3. Resume того же Task/frame и ровно один cleanup (105-GC-LIFETIME-2..3)

- **Прямой CLR → native путь того же Task:** ровно один
  `CLR_CONTINUATION_ENTER` с тем же `handle=1/taskId=1/token`, что
  регистрация до yield и `HOST_GC_BEGIN`; `CLR_CONTINUATION_IDENTITY`
  привязывает antecedent-объект (`t.Id=1`, `ReferenceEquals` со
  снапшотом до GC = True, `sameAsGcSnapshot=True`). Это не ручная
  проба trampoline: host после подтверждённой сборки завершает Task и
  ждёт `_doneEvent`, выставляемый именно фактическим continuation.
- **Та же frame ровно один раз:** `CORO_PROBE_AFTER seq=1` с той же
  `childframe`, что `CORO_PROBE_BEFORE seq=1` до suspend; claim=1,
  `resume_count=1`, `origin=1`; stage6 ровно один, stage5 ровно один
  (ack), stage9 ровно один (живой reprobe после resume отклонён claim-
  guard'ом), stage10 ровно два (retired resume+ack после cleanup).
  Результат из сохранённого seed: `TASK_RESULT_EXTRACT result=35`
  (значение того же Task), `tokenResult=seed+35` (42 при seed7, 35 при
  seed0), `resultExtracts=1`, `completed_before_extract=True`.
  Потерянного пробуждения нет: `_doneEvent` сигнализируется
  continuation, supervisor присоединяет A, процесс завершается exit 0.
- **Освобождение ровно по одному, наблюдаемо до выхода:** generic
  success-cleanup после последнего использования — destroy child и
  parent ровно по одному (`destroys=2`, `HOST_DESTROY_CHILD/PARENT`
  по одному разу), `HOST_TOKEN_RELEASE first=1 second=0`
  (`bridgeTokenRelease=1`), второй handle release = 0
  (`HOST_RELEASE_PROBE liveRoots=0 releaseCount=1
  state_after_release=Missing` — до `RESULT=` и до выхода процесса).
  После освобождения token — retired-отказ: `HOST_RETIRED_PROBE`
  resume/ack = `-2147483648`, retired claim неизменно `1`;
  обращений через retired token, кроме этих pointer-value проб,
  нет. Не требуется доказывать немедленную сборку самого объекта
  Task (у него есть другие законные владельцы — fixture TCS).

## 4. Статика: GC-блок до gate в host, retired-first в IR и bridge

Verifier считает инструкции/маркеры, не комментарии: в host порядок
`ackResult = _ackYield(token)` < loop-диспатчи < `HOST_GC_BEGIN` <
`HOST_GC_FORCING` < `GC.Collect(2, GCCollectionMode.Forced, true,
true)` < `HOST_GC_COLLECT_RETURNED` < `HOST_GC_COMPLETING_GATE` <
`cret = Reader.CompletePending(35)` (в gc-блоке), а в сегменте от
`HOST_GC_BEGIN` до этого `CompletePending` нет `coroDestroy`,
`tokenRelease(token)` и `ReleaseHandle(handle)`; до самого
`GC.Collect` в gc-блоке нет `CompletePending`. В pre-lowering IR
`build/migrationawait.ll` — как в шагах 30–34: единственная точка claim
(один cmpxchg), `@kolt_resume_token` первым вызывает
`@kolt_clr_token_is_retired` до любого `getelementptr`/`load`, а
`is.retired`-ветка содержит только `@kolt_clr_token_retired_trace` и
`ret i32 -2147483648`. В `bridge.c` retired-функции не содержат
разыменования (`->` отсутствует), `kolt_clr_token_release` сначала
retire-снапшотит и только затем `free(token)`.

## 5. Контроли и чувствительность (без gc-кредита)

- **Живые регрессии на том же lib** (все exit 0 ×2, stderr пуст):
  последовательная cancel (`run-cancel-seed7.log` sha256
  `73fdf694…da68f`), faultreg (`run-faultreg-seed7.log` sha256
  `3a03881a…e848d`), after success (`run-after-seed7.log` sha256
  `76dafdf7…4ac9`, 42/35), race-success/race-cancel шага 33
  (`d08b7986…9553`/`f014e2f8…43270`), late шага 34
  (`RESULT mode=late result=none_retired`). Без gc-кредита; доказывают
  сохранность прямого пути и отсутствие влияния gc-полей RESULT на
  чужие режимы (`gcCompleted=0` в их строках RESULT).
- **Completed fast path** (exit 0): тот же модуль, `claim=0`.
  **Task-only obtain** (exit 0): только `read_async`. Без gc-кредита.
- **GC-предикат** (`gc_predicate35.py` sha256
  `99d9c645fba51fb11d4f0e7d9c6a6ad0e016d33a7f12615d412e71ee4f2f09d0`):
  gc-трассы приняты только под `mode=gc` и только с ростом
  gen2-счётчика строго между `HOST_GC_FORCING` и
  `HOST_GC_COLLECT_RETURNED`, удержанием Task/handle/frame и порядком
  collect→gate→continuation→extract; последовательные
  cancel/fault/after, race и late трассы — только под своими режимами;
  кросс-режимные (gc на after; after/cancel/fault/late на gc) и
  fastcompleted-контроль отклонены — итого 9 accept / 13 reject
  (`logs/regression-gc-summary.log` sha256
  `3d205929f7380a086fc5caf9d7239c405e6fd755b8fb4bc444d7de44a9430931`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `a1bcc740d97a3a59c984862d654a3e51e3074832af499eca14c220be3c97c595`):
  те же argv-пути и cancel host; call-вариант (mode=cancel) —
  инвокация и canceled-исход, nocall — без bridge.
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода
  (`logs/unsupported-summary.log` sha256
  `bcfff5be923d276d57391cc8a0f2c47abe702603cbd28ea0e7c50421296abcfb`).

## 6. Сохранённые неудачи

- **Runner**: первый полный запуск на финальном кандидате exit 0
  `failures=[]` (`logs/gc-summary.log`). До него выполнялся только
  smoke-build host-cancel (exit 0, 0 warnings/errors; временные
  артефакты smoke удалены до freeze, в свидетельства не входит).
- **Отладочная правка runner-note**: адаптация runner при вставке
  gc-note в сводку временно вводила битую конкатенацию строк
  (SyntaxError при `py_compile`, кандидат не запускался); исправлено
  `fix_runner_note35.py` (sha256
  `8a57179de11a374a96767cdac317531040c16a4b51c1677dea3db3a1d8808db8`)
  до первого запуска; host/compiler/bridge/IR при этом не менялись.
- **Verifier**: первый проход exit 1 (232/234) — единственные FAIL:
  (а) собственная preservation-проверка (`first-verifier-pass-preserved`,
  снимка первого прохода ещё не существовало); (б)
  `host-late-no-destroy-or-deref-after-completion` — унаследованная
  шаг34-проверка очерчивала сегмент от `HOST_LATE_GATE_COMPLETED` до
  `bool signaled;`, а gc-блок шага 35 легально читает живые поля token
  между late-блоком и этой точкой. Снимок сохранён в
  `logs/first-failed/verify-step35-firstpass.log` (sha256
  `8f77ef76c546030c69a1091e8d4b3048903c538ca37e5f510a7bb544b0af2280`);
  исправление — только очерчивание сегмента verifier'а до конца
  late-блока (`else if (gcMode)`), `fix_verify35_late_scope.py`
  (sha256 `48cdd2a94782dd67911bb5f2bbeffea50e0a4c33a1cbda8448669e7c4101c36f`),
  кандидат (host/compiler/bridge/IR) не менялся. Финал: 234/234 PASS
  exit 0 (`logs/verify-step35.log` sha256
  `8fb51bd922168581c269e4917c1ef001bea0e0218baa2fdecb3c9ade54be288b`,
  verifier sha256 `1fe6fffc8fc374a3e9740f8a241040126bfc70d468ecb6a8d5152034d82aedde`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC — в каждом логе `logs/`; caveat плана
сохранён, DT_TEXTREL non-blocking как в шагах 26–34), dotnet
10.0.401, gcc 11.4.0, python3; target `x86_64-pc-linux-gnu`.
Context7 (`/websites/learn_microsoft_en-us_dotnet`: `GC.CollectionCount`
возвращает число сборок поколения с начала процесса и документирован
для определения, произошла ли сборка с предыдущего вызова; Forced
blocking `Collect` возвращается, когда сборка завершена, gen2 —
после запуска/завершения блокирующей gen2-сборки) консультировался
до нового GC-кода. Codegraph консультировался первым по существующим
C#-символам (production frontend не тронут и не является маршрутом;
прототипный код под `.pdca/` в индекс не входит — факты сверены
чтением и компилятором). Compatibility: `logs/compat-step35.log`
(sha256 `3bc3f589fdf33354dd07c5ecec2a1ea29dc0b3076d415d025c13df1ebb1d7b9b`)
+ `logs/task-start-compat-step35.log` (sha256
`40ee090f932c0c1f4847e4ea4f80de944e9bb59d223871c2114091e09f4b475e`) PASS
(backward-compatible; cumulative delta от task-start `a35bd10c…` не
выходит за `.pdca/`). Артефакты шагов 24–34 hash-checked неизменны
(runner pins + verifier §1). Новых внешних зависимостей, provisioning,
sudo, загрузок нет; production/normal-build/existing-tests не
изменялись.

**Не заявляется:** безопасность при перекрытии callback, release и
destroy; ABA при переиспользовании идентичности; миграция;
concurrent completions; общая GC-нагрузка/стресс и поведение при
произвольных сборках вне проверенного интервала; немедленная сборка
объекта Task; измерения; смешанный прототип. GC во время suspension
не доказывает безопасность при перекрытии callback/release/destroy.
Полный #105 остаётся открытым.
