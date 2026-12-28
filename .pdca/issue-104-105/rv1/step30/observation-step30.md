# Observation — Step 30: CLR handoff вокруг регистрации и yield (#105, handoff срез)

Статус документа: DO-свидетельство шага 30 для независимого CHECK
(`105-CLR-HANDOFF-1..3`); вердикт не выносится. Это изолированный прототипный
путь по плану шага; production parser/binder и stage-0 `koltc` не используются
(план прямо разрешает DO выбрать изолированный путь связывания и границу).

Критерии — `.pdca/issue-104-105/rv1/plan-step30-boundary.md`
(sha256 `3dad7c2635c2e9ca72344926016d53e7fe35ffe480908d19f94f0aace5bb00ab`):
`105-CLR-HANDOFF-1` (исход публикуется до и после фактического yield
acknowledgement в отдельных управляемых запусках; в обоих тот же frame
возобновляется ровно один раз после подтверждённого yield с правильным
результатом; прямого libuv wakeup/выделенного ожидающего потока/Kolt
scheduler/синхронного ожидания/polling нет, loop-affine работа на владельце
loop), `105-CLR-HANDOFF-2` (отдельно inline-случай: Task pending при выборе
ветки await, continuation публикует исход inline в ещё не вернувшемся вызове
регистрации; исход не теряется, re-entry нет; отличается от precompleted fast
path и от callback другого потока между метками), `105-CLR-HANDOFF-3` (перед
каждым resume ровно одна сторона получает право через единую
синхронизированную claim-точку; нет повторного входа в активный frame,
повторного терминального исхода или доступа через retired token; владение и
однократное освобождение определены для проверенных порядков).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `23821e10b73408c46caf888862addb9f81aade60`, ветка
`experiment/104-105-native-async`; шаг 29 закрыт (`N=29/r=1/n=1/3`) и принят
только как миграция той же корутины A→B для completion **после**
подтверждённого yield; шаги 15 (native hook граница), 26/27 (контроли), 28
(pending direct path) и 29 не переоткрываются и не переписываются. Этот шаг
**не переносит доказательство миграции на ранний или inline-путь**: в
before/inline-прогонах дополнительная миграционная трактовка не заявляется и
не засчитывается. Не засчитываются и не заявляются: общая атомарность вне
управляемых порядков, гонки completion/cancellation/release/destroy вне
проверенных сценариев, отмена, ошибки задачи, GC-стресс, измерения и
смешанный синхронный прототип. Полный #105 остаётся открытым.

## 1. Протокол claim (что именно сгенерировано)

Компилятор `compiler/kolt_handoff_native.py` (sha256
`333996acd993391860449edae7c8d0665f88ce262b0bea19400478ab060f786b`) —
наследник принятого компилятора шага 29 (`e15b1a75…599a9306`, hash-checked
неизменным в runner/verifier). Поддерживаемое подмножество Kolt, привязка
`Reader.ReadAsync(): Task<int>` по descriptor, capability-инференция и
корутинные рампы — как в шаге 29; добавлен ровно один выразительный шаг:
единая синхронизированная claim-точка на opaque token.

Состояние token (88 байт, calloc моста; `bridge/bridge.c` sha256
`8a802f9a3c70ad13f0a5cbc760ec04260e7faa7273d3ba0fa80e1a686e2d55d8`):
+0 child frame, +8 parent frame, +16 result, +20 done, +24 claim count,
+28 child-done, **+32 outcome-ready, +36 yield-acked, +40 claim origin**
(1 = completion-путь, 2 = ack-путь), **+44 resume count**, +48… probe-поля
шага 29.

Сгенерированный код (pre-lowering IR `build/migrationawait.ll` sha256
`0fe7e5ecc4654e6f7b227c0d7c9c3f670aea8254f7c9927baa32d60f06626b5a`;
lowered `487bef6f57a464b99665692f5299243d1a2263df2c682ea6ff9f23a4d73dc96f`):

- `@kolt_token_try_claim_resume(tok, origin)` — **internal, единственная
  claim-точка модуля**: ровно одна инструкция `cmpxchg` на весь модуль
  (verifier считает инструкции, не комментарии; в lowered IR тоже ровно
  один cmpxchg). Загружает outcome (+32) и acked (+36) как
  `load atomic … seq_cst`; если хотя бы одного флага нет — trace
  stage 4 (completion-путь) или 5 (ack-путь) и возврат сентинела
  `-2147483647` (DEFERRED) **без касания frame**. Если оба стоят —
  `cmpxchg claim(+24) 0→1 seq_cst seq_cst`: победитель пишет origin (+40)
  и resume_count (+44)=1, trace stage 6, `coro.resume` child, затем
  parent, trace 2/3, возврат result; проигравший — stage 9, возврат
  result без повторного входа.
- `@kolt_resume_token(tok)` — completion-entry (C ABI): сначала
  `kolt_clr_token_is_retired` (bridge сверяет только значение указателя с
  реестрами live/retired, **не разыменовывает** token); retired → trace
  stage 10 и `-2147483648`. Иначе trace stage 1, `store atomic outcome=1
  seq_cst`, `fence seq_cst`, вызов единственной claim-функции с origin=1.
- `@kolt_token_ack_yield(tok)` — ack-entry (C ABI): та же retired-проверка
  первым действием; иначе trace stage 11, `store atomic acked=1 seq_cst`,
  fence, claim-функция с origin=2.

Синхронизация (Dekker-схема на seq_cst): каждая сторона сначала
seq_cst-сохраняет свой флаг, fence и только затем seq_cst-загружает чужой
в claim-функции. В seq_cst-порядке вторая сохранившая сторона заведомо
увидит оба флага, поэтому ровно один вызов claim после прихода обеих
сторон выигрывает cmpxchg, а пробуждение не теряется ни при каком порядке
прихода. Утверждение ограничено управляемыми порядками шага (см. §6);
общая конкурентность вне них не заявляется.

Прямой путь: CLR continuation → `@kolt_resume_token`, host loop-owner →
`@kolt_token_ack_yield`; resume выполняет только claim-победитель.
Libuv wakeup, выделенный ожидающий поток для этого await, Kolt scheduler,
синхронное ожидание задачи и polling в маршруте отсутствуют (host ждёт
только события наблюдения исхода после gate/ack; сам resume доставляет
claim-вызов). Loop-affine операции (yield ack, loop-диспатчи, gate,
destroy, token release, retired-пробы) остаются на владельце loop A.

## 2. Три управляемых порядка (105-CLR-HANDOFF-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–29
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
Supervisor спавнит не-pool Thread A и join'ит его (pending-режимы).
На A generated-корутина создаёт реальный Task внутри вызова, один запрос
`is_completed` (`completed=False`, queries=1), регистрирует continuation на
opaque token, `probe_before` (внутри корутины, OS TID A, тот же token/child
frame) и suspends; caller возвращает невыполненные handles.

### after (публикация после ack) — порядок шага 29 внутри нового протокола

```
A: HOST_YIELD_OBSERVED Pending/outcome=0/acked=0 → HOST_YIELD_ACK
   stage11 → stage5 (ack deferred, outcome ещё нет) → HOST_ACK_RETURN acked=1 claim=0
   → 3× LOOP_DISPATCH/PROGRESS при Pending/tokenDone=0/claim=0
   → HOST_COMPLETING_GATE CompletePending(35)
B (pool worker; TCS RunContinuationsAsynchronously): CLR_CONTINUATION_ENTER
   → stage1 → stage6 claim origin=1 → CORO_PROBE_AFTER (тот же frame/token, B≠A,
     A жив) → extract 35 → stage2/3 → 42 на A
→ reprobe stage9 refused → destroys×1 → token release 1/0 → retired stage10×2
```

5 прогонов exit 0 (seed7×3→42, seed0→35, seed10→45;
`logs/run-after-001.log` sha256 `cb484cb87aec7392e061ac7d893788459b60757b7c56475df0fb6b064863f522`).
Claim выигрывает completion-путь (origin=1); миграция здесь — попутное
наблюдение порядка шага 29, отдельного кредита шага 30 за неё не заявляется.

### before (публикация до ack, после suspension)

```
A: HOST_YIELD_OBSERVED Pending → HOST_COMPLETING_GATE_BEFORE_ACK CompletePending(35)
B: CLR_CONTINUATION_ENTER → stage1 → stage4 DEFERRED (outcome=1 acked=0 claim=0)
   → CLR_CONTINUATION_DEFERRED (trampoline вернул -2147483647, resume НЕ было)
A: HOST_DEFERRED_OBSERVED (signaled, outcome/acked/claim=1/0/0)
   → LOOP_PROGRESS_BEFORE_ACK (claim=0: loop progress resume не доставляет)
   → HOST_YIELD_ACK → stage11 → stage6 claim origin=2 (тот же suspended frame
     возобновляется на вызывающем ack потоке A) → CORO_PROBE_AFTER (тот же
     token/childframe, seq=1) → extract 35 → 42
→ тот же exactly-once/retired хвост
```

3 прогона exit 0 (seed7×2→42, seed0→35;
`logs/run-before-001.log` sha256
`b5ca44f57854cc12c709f034fd19c4185f990d9c4b89d091b15dfb1ddde635f1`).
Определённость порядка: host ждёт `_deferredEvent`, установленный
continuation после возврата DEFERRED из trampoline, и только затем
acknowledges; stage4 с `outcome=1 acked=0 claim=0` в трассе — наблюдаемая
попытка claim до ack, завершившаяся без resume.

### inline (публикация внутри ещё не вернувшегося вызова регистрации)

Fixture `fixture-inline/Reader.cs` (sha256
`f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27`): та же
декларация `ReadAsync(): Task<int>` (resolved identity та же, см. §4), но
TCS создан **без** `RunContinuationsAsynchronously`. В inline-режиме host
завершает gate изнутри managed registration callback — после
`BRIDGE_ENTER register` и до `ContinueWith` — на том же потоке A; затем
`ContinueWith(ExecuteSynchronously, TaskScheduler.Default)` по уже
завершённой задаче выполняет continuation inline:

```
TASK_QUERY_COMPLETED completed=False (pending-ветка выбрана)
BRIDGE_ENTER op=register_continuation                 ← регистрация не вернулась
REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False (A)
REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True (A)
CLR_CONTINUATION_ENTER osTid=<A> antecedentStatus=RanToCompletion
RESUME_TRACE stage=1 → stage=4 outcome=1 acked=0 claim=0 (DEFERRED, без resume)
CLR_CONTINUATION_DEFERRED … CONTINUATION_REGISTERED continuationEnterSoFar=1
BRIDGE_EXIT op=register_continuation                  ← только теперь регистрация вернулась
CORO_PROBE_BEFORE tid=<A> → coro.suspend (подлинная приостановка ПОСЛЕ публикации)
HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 claim=0 parentDone=0
HOST_DEFERRED_OBSERVED → HOST_YIELD_ACK → stage11 → stage6 origin=2
→ CORO_PROBE_AFTER тот же frame → extract 35 → 42 → тот же хвост
```

3 прогона exit 0 (seed7×2→42, seed10→45;
`logs/run-inline-001.log` sha256
`bae24531981845fa24f16f0d5926690723463e2a4344037520a9a2f51a021a5b`).
Различение от других случаев — по наблюдаемым границам, не по намерению:
(a) от precompleted fast path — query выше показал `completed=False`, а
ветка Completed в IR не выполнялась (регистрация состоялась ровно один раз,
`bridgeRegister=1`, continuationEnter=1 — в fast path их было бы 0);
(b) от callback другого потока между метками — continuation вошёл
**строго между** `BRIDGE_ENTER register` и `BRIDGE_EXIT register`, на том
же OS TID, что и registration-поток A, и завершился до возврата регистрации
(`CONTINUATION_REGISTERED continuationEnterSoFar=1` печатается уже после
того, как continuation отработал). Inline deferred-claim не возобновляет
ещё исполняющуюся корутину: resume происходит только после подлинного
suspend и ack, ровно один раз (stage6 ровно один, probe_after seq=1).

## 3. Claim, lifetime, retired (105-CLR-HANDOFF-3)

- **Единая точка:** обе entry-функции вызывают только
  `@kolt_token_try_claim_resume`; `coro.resume` встречается только в ней
  (verifier: в entry-секциях вызовов coro.resume нет, cmpxchg-инструкций в
  модуле ровно одна — в claim-функции, и в lowered IR тоже одна).
  Происхождение каждого принятого resume видно в trace/result:
  after→origin=1, before/inline→origin=2; `resume_count=1` во всех
  pending-прогонах. Deferred-трассы stage4/5 показывают синхронизационные
  флаги в момент отказа.
- **Нет повторного входа:** живой reprobe после resume уходит в stage 9,
  claim/resume_count остаются 1, probe_after seq остаётся 1 (счётчики
  resume-сегмента не растут). Inline-deferred в ещё не suspend'ившейся
  корутине resume не вызывает (stage4 до suspend, claim=0).
- **Retired token недоступен:** bridge release переводит указатель из
  live-реестра в retired-реестр со снапшотом claim/result и frees память.
  После release host для каждого pending/fastcompleted-прогона вызывает
  **обе** entry с устаревшим значением указателя: обе сначала спрашивают
  bridge-реестр по значению (без разыменования), печатают stage 10 и
  возвращают `-2147483648`; retired claim-снапшот до/после = 1 (pending)
  или 0 (fastcompleted). `CORO_PROBE_AFTER` после release не появляется —
  frame через retired token недостижим. Повторный token release вторым
  вызовом возвращает 0 (реестр/уже освобождён), первый — 1.
  Предел: реестр различает значение указателя; адрес, переиспользованный
  новым live-token, удаляется из retired при создании (в управляемом пути
  между release и пробами токен не аллоцируется). Общий ABA-сценарий вне
  проверенного пути не заявляется.
- **Владение:** frame в malloc-памяти coro-alloc, token в calloc моста,
  Task rooted `GCHandle` Normal до единственного извлечения в resume
  (release ровно один раз generated-кодом; вторая проба `ret=0/Missing`).
  Через suspend живут только heap-объекты и спуленные lowering'ом значения
  frame (seed, handle id); continuation захватывает только opaque heap
  token + значения handle/taskId — указателей в стек A в удерживаемом
  состоянии нет. Destroy child/parent ровно по одному на A после исхода
  (повторы guarded), token release ровно один раз.

## 4. Метаданные, capability, IR (статика)

Три fixture-сборки (completed `7220b2e2…90c3` — байт-в-байт преемник
шагов 27–29; pending `534d95e8…bf91` — преемник без изменений тела;
inline — новый plain-TCS вариант) дают одну разрешённую идентичность
`InteropProbe.Reader.ReadAsync(): Task<int>` (TypeRef `Task`1`/
`System.Threading.Tasks`, generic arg I4, static, 0 generic params;
`logs/metadata-blob-compare.log` sha256
`1afcd2345be24e95c67207e18f1b7998dd0096e8673c03021e5e2227f933eaa3`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шаге 29:
`readValue directAwait/canSuspend=true`, `caller` propagated,
`obtainTask` без suspension. Pre-lowering IR сохраняет обе пробы шага 29
в позициях §2 (probe_before — последний вызов перед suspend в
pending-ветке; probe_after — первый в resume-сегменте), обе ветки
await1.Completed/Register и ровно один extract в каждой. В completed
fast-path ветке того же модуля claim-протокола нет (`outcome=0 acked=0`,
см. §5), в `obtainTask` его тоже нет.

## 5. Контроли и чувствительность (без handoff-кредита)

- **Completed fast path** (`run-fastcompleted-001.log` sha256
  `47fcb54da3d0153e47dbade3caf405a4633a632a6519884186b235c27a01c17e`, exit 0):
  тот же модуль, completed fixture — `result=42`, `claim=0`, `outcome=0`,
  `acked=0`, `bridgeRegister=0`, stage-трасс claim нет (только retired
  stage10×2 после release). По построению без handoff.
- **Task-only obtain** (exit 0): только `read_async`, без
  query/extract/token/claim; после return+GC задача всё ещё pending и
  rooted, release ровно один раз. Без handoff-кредита.
- **Same-executable предикат** (`handoff_predicate30.py` sha256
  `e774cb0f581a35926e5c2d98bdd2bbbc80f0430c77d84c4e6eccf377e74b54bb`,
  evidence helper): трассы after×2/before×2/inline×2 приняты exit 0 под
  своими режимами; fastcompleted/obtain отклонены exit 1 под режимом
  after (`logs/regression-handoff-summary.log` sha256
  `3cfccaebe7f24076ed777414a8ba8772b8b743c915c8c69abdb0e76a682502d8`) —
  fastcompleted печатает тот же `42`, поэтому принятие не следует из
  результата.
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `3995a995cfec8288843078884b34e6776bdb28f1c5e1fdf2a689715f2d2bc5b8`):
  одинаковые argv-пути и pending host, меняется только тело `.kolt`:
  call-вариант (режим after) `invocations=1 bridgeRead=1 result=42`,
  nocall — `invocations=0 bridgeRead=0`, без bridge-входов. Оговорка
  режима хоста, как в шагах 27–29.
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`
  (`logs/int-summary.log` sha256
  `8527f966fdc371fece994bbc39ed9165df9484f4eb80284072feacbba9add04a`).
  **10 unsupported/binding проб** exit 1 без вывода
  (`logs/unsupported-summary.log` sha256
  `cb17be50fdf259f4f5d92248860291721da7ba96630fb60ff7326691a1479291`).

## 6. Сохранённые неудачи

Первый полный прогон runner завершился exit 1 при exit 0 пробы-хозяев в
before/inline и содержательных `RESULT=OK` в after: (1) сборка
completed-хоста падала на `Reader.CompletePending` — completed fixture
этого метода не имеет (в шаге 29 вызов охранялся `#if`); (2) порядок
маркеров after в runner ложно срабатывал на префиксе `stage=1` внутри
`stage=11`; (3) предикат inline сравнивал osTid по BRIDGE_ENTER-строке
моста, где поля osTid нет. Снимки — `logs/first-failed/`. Кандидатные
исправления: host получил `#if COMPLETED_FIXTURE`-охраны трёх gate-вызовов
(недостижимы в completed-сборке; pending/inline поведение не менялось),
runner — маркеры с завершающим пробелом, предикат — строку
`REGISTER_INLINE_GATE_BEFORE` как регистрацию на потоке A. Первый проход
verifier (239/240) упал только на поиске секции internal-функции
(`define internal i32 …`); снимок — `logs/first-failed/verify-step30-firstpass.log`.
Финальные числа: runner exit 0 `failures=[]`, verifier 241/241 PASS
(`logs/verify-step30.log` sha256
`0152bb2dac245eeae2fd1b2aebe8d9fe7da9940b00908b53feb264f18d8d5aef`; число
выросло на preserved-failure проверку нового снимка).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(протокол в логах runner; caveat из плана сохранён), dotnet SDK 10.0.401,
gcc 11.4.0, python3; точные argv/cwd/exit/UTC — в каждом логе `logs/`.
Context7 (`/dotnet/docs`: `RunContinuationsAsynchronously` не запускает
continuations на завершающем потоке; overload `ContinueWith` с явным
`TaskScheduler.Default`) консультировался до interop-кода; поведение
`ExecuteSynchronously` на уже завершённой задаче (inline во время
`ContinueWith`) подтверждено эмпирически трассами §2, а не одной
документацией. Codegraph консультировался первым по существующим
C#-символам (production frontend не тронут и не является маршрутом;
прототипный код под `.pdca/` в индекс не входит — факты сверены чтением и
компилятором). Compatibility: `logs/compat-step30.log` + 
`logs/task-start-compat-step30.log` PASS (backward-compatible; cumulative
delta от task-start `a35bd10c…` не выходит за `.pdca/`). Артефакты шагов
24–29 hash-checked неизменны (runner pins + verifier §1). Новых внешних
зависимостей, provisioning, sudo, загрузок нет; production/
normal-build/existing-tests не изменялись.

**Не заявляется:** общая атомарность claim-протокола вне трёх управляемых
порядков; гонки completion/cancellation/release/destroy при конкурентном
release; отмена/ошибки задачи; GC-поведение во время suspend; ABA при
переиспользовании адреса token вне описанного предела реестра; миграция
корутины на раннем/inline пути (before/inline resume на потоке ack —
сравнение TID там не является миграционным доказательством, и шаг его
не заявляет); произвольный планировщик CLR вне сценария after;
измерения. Полный #105 остаётся открытым.
