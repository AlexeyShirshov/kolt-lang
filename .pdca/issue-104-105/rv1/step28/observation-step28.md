# Observation — Step 28: первый pending `await` с прямым CLR → native resume (#105, pending срез)

Статус документа: DO-свидетельство шага 28 для независимого CHECK
(`105-PENDING-1..4`); вердикт не выносится. Это изолированный прототипный
путь по плану шага; production parser/binder и stage-0 `koltc` не используются
(план прямо разрешает DO выбрать изолированный путь связывания и границу).

Критерии — `.pdca/issue-104-105/rv1/plan-step28-boundary.md`
(sha256 `15e16afd20b5737fa9c71a73e0fbca6a19919af92c60c192da2a6eda5a7c546a`):
`105-PENDING-1` (сгенерированный из Kolt код ожидает реальный pending
`Task<int>` от `Reader.ReadAsync()`; continuation регистрируется, корутина
приостанавливается и возвращает управление loop без синхронного ожидания или
polling; completion удерживается до подтверждённого yield и наблюдаемого
прогресса loop, пока Task ещё pending), `105-PENDING-2` (managed Task
continuation вызывает native C ABI trampoline с opaque operation token;
та же сгенерированная корутина возобновляется ровно один раз после
подтверждения yield, без re-entry; libuv wakeup, выделенный ожидающий поток
и Kolt scheduler не используются; loop-affine операции остаются на
потоке-владельце loop), `105-PENDING-3` (продолжение той же frame использует
сохранённое до suspension `seed=7` и фактический результат Task `35`;
нативный вызывающий получает один терминальный результат `42`),
`105-PENDING-4` (Task удерживается opaque rooted handle, frame и token
действительны до последнего использования, освобождение однократно без
одновременного resume/destroy).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `69ac3dd47789e5d2e92dfcd783ee03547cb8465c`, ветка
`experiment/104-105-native-async`; шаг 27 закрыт (`N=27/r=1/n=1/3`, принят
только fast path уже завершённого Task; pending там явно отклонялся trap’ом,
не приостанавливался) и не переоткрывается; шаги 24–26 не переоткрываются.
Native hook шага 15 (оба порядка handoff через native test hook на
сгенерированной корутине #104) здесь НЕ используется и не выдаётся за
CLR completion: resume доставляет реальное завершение CLR Task через
managed continuation. Все остальные требования #105 целиком (миграция той же
корутины A→B с OS TIDs внутри той же корутины при живом A, раннее/inline
completion, гонки, ошибка/отмена, измерения, смешанный синхронный прототип)
этим шагом не засчитываются и не сужаются.

## 1. Маршрут (что именно исполняется)

```
managed host loop thread A (PendingPendingHost, C#)
  │  HOST_CALLING_GENERATED caller seed=7
  ▼
generated @caller(i32 %seed) -> i8*            (C ABI wrapper в IR)
  │  %tok = call @kolt_clr_token_create()      ── мост ──▶ TOKEN_CREATE (zeroed 64B struct)
  │  %parent = call @caller.coro(%seed, %tok)
  ▼
generated @caller.coro (LLVM coroutine ramp, presplit)
  │  coro.begin; store %hdl -> token+8 (parent frame)
  │  %child = call @readValue.coro(%seed, %tok)
  ▼
generated @readValue.coro (LLVM coroutine ramp, presplit)
  │  coro.begin; store %hdl -> token+0 (child frame); %save = coro.save
  │  %task = call @kolt_clr_reader_read_async()        ── мост ──▶ Reader.ReadAsync() (pending, gate held)
  │  %done = call @kolt_clr_task_is_completed(%task)   ──▶ completed=False (ровно один запрос)
  │  br pending -> await1.Register:
  │  %reg = call @kolt_clr_task_register_continuation(%task, %tok)  ── мост ──▶ managed ContinueWith(token)
  │  %s = coro.suspend(%save, false)  →  return child handle        (yield; seed и task handle спулятся в frame lowering’ом)
  ▼
@caller.coro: coro.done(child)=false → coro.suspend → return parent handle
  ▼
host: HOST_AFTER_YIELD_RETURN (parentDone=0, childDone=0, taskState=Pending),
      HOST_YIELD_ACK (подтверждение yield потоком-владельцем loop),
      LOOP_PROGRESS iter=1..3 (taskState=Pending, tokenDone=0, claim=0, continuationEnter=0)
  │  HOST_COMPLETING_GATE: Reader.CompletePending(35)   (только после ack и прогресса)
  ▼
CLR continuation (существующий threadpool worker; ExecuteSynchronously на TaskScheduler.Default)
  │  CLR_CONTINUATION_ENTER token=… antecedentStatus=RanToCompletion
  │  %r = call exported @kolt_resume_token(%tok)       (прямой managed→native вызов trampoline)
  ▼
generated @kolt_resume_token(i8* %tok) -> i32
  │  trace stage=1; claim token+24: 0→1 (ровно один вход; повтор — stage=9 refused)
  │  coro.resume(child) → @readValue.coro.resume: result_i32 (35, тот же handle) → release →
  │      %sum = add i32 %seed.reload(frame slot), %v35 → store token+16 → final suspend (childDone)
  │  trace stage=2 (child_done=1, result=42); coro.resume(parent) → @caller.coro.resume:
  │      load token+16, store обратно, store token+20 done=1 → final suspend (parentDone)
  │  trace stage=3; ret token result (42)
  ▼
CLR_CONTINUATION_AFTER_TRAMPOLINE result=42; host: HOST_OUTCOME_WAIT signaled,
HOST_RESUME_OBSERVED (tokenResult=42, claim=1, parentDone=1, childDone=1),
trampoline reprobe (stage=9 refused, claim остаётся 1, без re-entry),
HOST_DESTROY_CHILD / HOST_DESTROY_PARENT (каждый ровно один раз, поток-владелец loop;
повторы guarded), TOKEN_RELEASE (1 затем 0), HOST_RELEASE_PROBE (handle уже освобождён
generated-кодом в resume-сегменте: second_ret=0, Missing) → RESULT=OK result=42
```

Ключевые анти-подстановочные свойства маршрута (проверяемы в логах):

- **Task не создаётся заранее и не завершается рано.** Callback’и регистрируются до
  вызова generated-функции; host фиксирует `Reader.InvocationCount == 0` дважды
  (до и после регистрации). Счётчик становится 1 только внутри generated-вызова.
  Completion gate (`Reader.CompletePending`) вызывается host’ом строго после
  `HOST_YIELD_ACK` и трёх `LOOP_PROGRESS` при всё ещё `taskState=Pending`
  (`tokenDone=0`, `claim=0`, `continuationEnter=0` в каждой итерации).
- **Suspend и resume решает сгенерированный код, а не адаптер.** Регистрация
  continuation вызывается из pending-ветви generated IR до `coro.suspend`;
  извлечение результата и сложение `seed + 35` происходят в
  `@readValue.coro.resume` (lowered IR: `%seed.reload` из frame-слота 4,
  `%v14 = add i32 %seed.reload, %v12`). Тот же мост/адаптер/host при теле без
  вызова Reader даёт ноль вызовов и тот же напечатанный 42 (§6).
- **Не CLR-only демонстрация и не hook-подмена.** Без generated native-вызовов
  callback’и недостижимы; порядок трассы строго
  `HOST_CALLING_GENERATED → TOKEN_CREATE → read_async → is_completed(0) →
  register_continuation → HOST_AFTER_YIELD_RETURN → HOST_YIELD_ACK →
  LOOP_PROGRESS×3 → HOST_COMPLETING_GATE → CLR_CONTINUATION_ENTER →
  RESUME_TRACE 1/2/3 → … → RESULT`. Native test hook шага 15 в маршруте
  отсутствует (publish исхода делает реальное завершение fixture Task).

## 2. Fixture с удерживаемым completion и точная метаданная декларация (105-PENDING-1, вход)

`fixture-pending/Reader.cs` (sha256
`534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91`) — байт-в-байт
преемник pending-fixture шагов 26/27: та же декларация
`InteropProbe.Reader.ReadAsync(): Task<int>`, тело создаёт `TaskCompletionSource<int>`
с `RunContinuationsAsynchronously`, задача остаётся pending до
`CompletePending(35)` (`TrySetResult` ровно один раз). Completed-контроль
(`fixture-completed/Reader.cs` sha256
`7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3`) — преемник шага 27
(`Task.FromResult(35)` + инвентаризация). Артефакты шагов 24–27 hash-checked
неизменны (verifier §1).

Точная идентичность декларации доказана инспектором на `System.Reflection.Metadata`
(тот же паттерн шагов 24/26/27): `inspector/Program.cs`, прогоны
`logs/metadata-inspector-completed.log`, `logs/metadata-inspector-pending.log`,
`logs/metadata-inspector-step24.log`, все exit 0:

- completed fixture: blob `00001512390108` (TypeRef строка 14, `0x39`) — байт-в-байт как
  шаг 24; pending fixture: blob `000015123d0108` (строка 15, `0x3d`; pending-fixture
  ссылается на больше типов, как в шагах 26/27);
- разрешённая идентичность во всех трёх сборках одна: coded kind 1 (TypeRef), имя
  `Task\`1`, namespace `System.Threading.Tasks`, 1 generic-аргумент, элемент `0x08`
  (`System.Int32`); `MethodIsStatic=True`, generic-параметров 0. Сравнение —
  `logs/metadata-blob-compare.log` (sha256 `25fc86c6…8412`, `all_resolved_equal=True`).

Компилятор не верит имени в тексте `.kolt`: для формы с вызовом обязателен
metadata-descriptor (`build/metadata-descriptor.json` sha256
`222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308`, как в шаге 27).
Без descriptor’а или с поддельным (пробы §7) компиляция отклоняется exit 1 до эмиссии.

## 3. Фактический .kolt, capability и сгенерированный IR (105-PENDING-1..3, статика)

Источник `samples/pendingawait.kolt` (sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4` — тот же текст,
что `fastawait.kolt` шага 27) — целевая форма #105 плюс прямой вызывающий и
Task-only форма:

```kolt
import InteropProbe.Reader

fun readValue(seed: Int): Int {
    val task = Reader.ReadAsync()
    val value = task.await()
    return seed + value
}

fun caller(seed: Int): Int {
    return readValue(seed)
}

fun obtainTask(): OpaqueTask {
    val task = Reader.ReadAsync()
    return task
}
```

Компилятор `compiler/kolt_pending_native.py` (sha256
`eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387`, собран из копии
шага 27 скриптом `make_compiler28.py`) — тот же parser/binder поднабора плюс
pending lowering; прежние компиляторы шагов 25/26/27 не тронуты (hash-checked).

**Capability — из исходника (как шаг 27):** `directAwait[readValue]=true`,
`canSuspend[readValue]=true`; `caller` — propagated `canSuspend=true`
(directAwait=false); `obtainTask canSuspend=false` (capability-JSON sha256
`bd88bbac…1cbe`, комментарии в IR). Поднабор шага 28 документированно допускает:
не более одного `await` в функции; прямой await — единственная suspend-точка
функции; propagated-функция — только whole-return tail call прямого await
(хостовый вход, ровно одна такая функция); прочие suspension-формы отклоняются
exit 1 (пробы `u-two-awaits`, `u-suspending-call` в §7).

**Pre-lowering IR** `build/pendingawait.ll` (sha256 `5eedcf98…ee4d6`, 8358 байт):
`@readValue.coro` и `@caller.coro` — `#4 {"coroutine.presplit"}` ramp’ы по
протоколу `llvm.coro.id/alloc/begin/save/suspend/done/resume/destroy/free/end`
(тот же паттерн, что принятый генератор шага 9). Токен (compiler-internal native
ABI, 64 байта, zeroed `calloc` в мосте): `+0` child frame, `+8` parent frame,
`+16` i32 result, `+20` i32 done, `+24` i32 claim count, `+28` i32 child-done.
Child initial-сегмент: `read_async → is_completed → br`
(completed: как шаг 27 — extract/release/add/store token+16/final suspend;
pending: `register_continuation(task, tok)` → `coro.suspend` → return handle).
Resume-сегмент child: `result_i32 → release → add %seed,%v → store token+16 →
final suspend`. Parent: вызывает child ramp с тем же токеном; если child не done —
сам `coro.suspend`; resume-сегмент перекладывает token-result и ставит done.
Экспортируемый trampoline `@kolt_resume_token(i8*) -> i32` (plain C ABI):
trace stage 1 → claim-guard по token+24 → `coro.resume(child)` → trace stage 2 →
`coro.resume(parent)` если есть → trace stage 3 → return token+16; повторный вход
видит claim≠0 и уходит в stage 9 refused без resume.

**Lowering:** `opt --enable-new-pm=0 -coro-early -coro-split -coro-elide
-coro-cleanup` (legacy PM; probe `logs/probe-opt28.log` sha256 `acb30a1d…0084`
показывает: new-PM имена `coro-split`/`coroutines` в LLVM 14 неизвестны, exit 1
сохранены; legacy-маршрут того же набора, что шаг 9, даёт exit 0). Lowered IR
`build/pendingawait-lowered.ll` (sha256 `6659556a…cd86`, 32024 байта) содержит
настоящие outlined-функции `@readValue.coro.resume/.destroy/.cleanup` и
`@caller.coro.resume/.destroy/.cleanup`, frame-типы `%readValue.coro.Frame`
(40 байт) / `%caller.coro.Frame` (32 байта); seed спиллится в слот 4 child-frame
(`%seed.spill.addr … i32 4; store i32 %seed`) и перезагружается в resume-сегменте
(`%seed.reload … i32 4`), откуда `%v14 = add i32 %seed.reload, %v12`.
Цепочка стадий — отдельные логи с argv/exit (все exit 0):
`compile-pendingawait.log`, `opt-verify-pendingawait-pre.log`,
`opt-lower-pendingawait.log`, `opt-verify-pendingawait-lowered.log`,
`llc-pendingawait.log`, `nm-pendingawait.log` (`T caller/caller.coro/readValue.coro/
kolt_resume_token/kolt_coro_is_done/kolt_coro_destroy/obtainTask`, `U` по всем
bridge-операциям incl. register/token_create/resume_trace), `link-pendingawait.log`
(gcc, только warning DT_TEXTREL от resumers-таблицы lowered coro — exit 0),
`nm-lib-pendingawait.log`. Артефакты: `pendingawait.o` sha256 `02459c47…7d54`,
`libpendingawait.so` sha256 `067dc548…5dae`.

## 4. Исполнение pending: suspend, yield ack, прогресс loop, один прямой resume (105-PENDING-1..3)

Пять свежих host-процессов pending-fixture (`logs/run-pending-001..003.log`
seed=7 ×3, `logs/run-pending-seed0.log`, `logs/run-pending-seed10.log`; сводка
`logs/pending-summary.log` sha256 `3ce08099…8412`) дают идентичный по порядку
маршрут (фрагмент run-001; verifier машины-проверяет порядок на каждом прогоне):

```
HOST_CALLING_GENERATED caller seed=7 thread=1 osTid=A
TOKEN_CREATE token=0x… calls=1
BRIDGE_ENTER op=read_async → CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=False status=WaitingForActivation sameAsLast=True
BRIDGE_ENTER op=is_completed → TASK_QUERY_COMPLETED completed=False queries=1
BRIDGE_ENTER op=register_continuation handle=1 token=0x… → CONTINUATION_REGISTERED registrations=1 antecedentCompleted=False
HOST_AFTER_YIELD_RETURN parent=0x… thread=1
HOST_YIELD_OBSERVED parentDone=0 taskState=Pending tokenResult=0 tokenDone=0 claim=0 registrations=1 (childDone=0 тем же helper’ом)
HOST_YIELD_ACK yieldConfirmed=True thread=1
LOOP_PROGRESS iter=1..3 taskState=Pending tokenDone=0 claim=0 continuationEnter=0 thread=1
HOST_COMPLETING_GATE → Reader.CompletePending(35) ret=1 → HOST_GATE_COMPLETED taskState=Completed
CLR_CONTINUATION_ENTER handle=1 taskId=1 token=0x… antecedentStatus=RanToCompletion thread=4 osTid=B
RESUME_TRACE stage=1 … result=0 done=0 claim=0
BRIDGE_ENTER op=result_i32 → TASK_RESULT_EXTRACT result=35 extraction_count=1 (тот же handle/taskId, completed_before_extract=True)
BRIDGE_ENTER op=release → TASK_RELEASE_CALLBACK ret=1
RESUME_TRACE stage=2 … result=42 claim=1 child_done=1
RESUME_TRACE stage=3 … result=42 done=1 claim=1 child_done=1
CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=42 thread=4
HOST_OUTCOME_WAIT signaled=True → HOST_RESUME_OBSERVED tokenResult=42 tokenDone=1 claim=1 parentDone=1 childDone=1
RESUME_TRACE stage=1/stage=9/stage=3 (reprobe) → HOST_TRAMPOLINE_REPROBE second_result=42 claim_after=1
HOST_DESTROY_CHILD / HOST_DESTROY_PARENT (destroy_count=2, повторы guarded) thread=1
TOKEN_RELEASE ret=1 затем ret=0 (bridgeTokenRelease=1)
HOST_RELEASE_PROBE second_ret=0 state_after_release=Missing
RESULT=OK mode=pending result=42 seed=7 invocations=1 bridgeRead=1 bridgeIsCompleted=1 bridgeResult=1 bridgeRelease=1 bridgeRegister=1 continuationEnter=1 claim=1 destroys=2 tokenRelease=1/0
```

- **Настоящий pending, настоящая приостановка (105-PENDING-1).** Задача создана
  внутри generated-вызова уже `completed=False status=WaitingForActivation` и
  `sameAsLast=True` (тот же Task объекта fixture). Единственный запрос статуса
  (`queries=1`) возвращает false; затем generated-код регистрирует continuation
  (`CONTINUATION_REGISTERED … antecedentCompleted=False`, bridge register=1) и
  уходит в suspend: оба ramp’а возвращают handle’ы с `coro.done=false`
  (`parentDone=0`, `childDone=0` наблюдаемо через экспортируемый
  `@kolt_coro_is_done`), управление вернулось host’у без ожидания: ни
  `.Result`-чтения до completion (адаптер отказывает `TASK_RESULT_WHILE_PENDING`,
  в трассах отсутствует), ни polling (ровно один is_completed запрос на всё
  исполнение; loop-progress host’а наблюдает только fixture-состояние и токен,
  а не опрашивает await), ни `ContinueWith` до регистрации generated-кодом.
- **Outcome удерживается до подтверждённого yield (105-PENDING-1).** Между
  возвратом ramp’а и completion gate: `HOST_YIELD_ACK` (поток-владелец loop
  подтверждает yield) и три `LOOP_PROGRESS` — в каждой `taskState=Pending`,
  `tokenDone=0`, `claim=0`, `continuationEnter=0`. Только после этого host
  completes gate. Исход (result/done) появляется в токене лишь в трассах stage 2/3.
- **Прямой resume через C ABI trampoline, ровно один раз (105-PENDING-2).**
  Managed continuation (`Task.ContinueWith`, `ExecuteSynchronously`,
  `TaskScheduler.Default` — существующий CLR worker; в прогонах thread=4,
  отдельный OS TID) напрямую вызывает экспортируемый native
  `@kolt_resume_token` с opaque token-указателем (P/Invoke делегат из
  `NativeLibrary.GetExport`): `CLR_CONTINUATION_ENTER → RESUME_TRACE stage=1/2/3 →
  CLR_CONTINUATION_AFTER_TRAMPOLINE`. Trampoline: claim token+24 (0→1), затем
  `coro.resume(child)` и `coro.resume(parent)` — те же frame’ы, что вернулись из
  ramp’ов (child/parent указатели в RESUME_TRACE совпадают с
  HOST_YIELD_OBSERVED). Ровно один раз: `claim=1`, `continuationEnter=1`;
  диагностический reprobe trampoline’а после done даёт stage=9 refused, claim
  остаётся 1, `result_i32/release` не вызываются повторно (счётчики моста 1/1).
  Libuv wakeup, выделенный ожидающий поток и Kolt scheduler отсутствуют:
  completion доставляет сам CLR Task (TCS gate fixture), continuation — CLR
  threadpool; host ждёт outcome один раз через `ManualResetEventSlim` после
  gate (это наблюдение host’а, не механизм доставки resume).
  Loop-affine операции (yield ack, цикл progress, gate completion, destroy’ы,
  token release) выполнены потоком-владельцем loop (thread=1/osTid неизменен во
  всех этих точках во всех прогонах; verifier сверяет).
  **Миграция A→B не засчитывается:** то, что continuation в этих запусках
  исполнился на другом OS-потоке, — лишь записанное наблюдение; обязательное
  доказательство (вход в ту же корутину на B при живом A с OS TIDs внутри
  корутины) остаётся отдельным шагом, как требует план.
- **Данные той же frame (105-PENDING-3).** Seed — аргумент host-процесса
  (7→42 ×3, 0→35, 10→45): значение, вычисленное до await, спиллится lowering’ом
  в child-frame до suspend и перезагружается в resume-сегменте (§3); результат
  35 извлекает resume-сегмент того же handle/taskId после completion
  (`TASK_RESULT_EXTRACT … extraction_count=1`), сумму считает
  `@readValue.coro.resume` (`add %seed.reload, %v35`); родительская frame
  публикует тот же token-result и done. Нативный вызывающий (host через
  trampoline return и token) получает один терминальный результат; повторный
  вызов trampoline’а возвращает тот же результат без нового resume.

## 5. Владение: корень до последнего использования, один release, destroy без конкурентности (105-PENDING-4)

Адаптер (`host/Program.cs` sha256 `80223112…7b0e`): каждый вызов создаёт запись
`GCHandle.Alloc(task, Normal)` в таблице по последовательному id (handle в native —
непрозрачный i64). В pending-трассах: `liveRoots=1` от создания задачи до
извлечения в resume-сегменте; последнее использование handle — извлечение
результата в `@readValue.coro.resume`, там же generated-код вызывает release
ровно один раз (`TASK_RELEASE_CALLBACK ret=1`, `releaseCount=1`); host-проба после
resume: `second_ret=0`, состояние `Missing`.

Frame’ы принадлежат generated ramp’ам (malloc/free внутри lowered
coro: frame выделяет `@readValue.coro`/`@caller.coro`, освобождает только
`.destroy/.cleanup`). Host уничтожает child затем parent ровно по одному разу
через экспортируемый `@kolt_coro_destroy` **после** наблюдаемого done обеих
frame и после завершения continuation (`HOST_OUTCOME_WAIT signaled`) — resume и
destroy не пересекаются во времени ни в одной трассе; повторные destroy host
guard-отклоняет без native-вызова (`HOST_DESTROY_*_REFUSED … second=guarded`,
счётчик остаётся 2). Токен освобождается после destroy’ов ровно один раз
мостом (`TOKEN_RELEASE ret=1`, повтор `ret=0`, `bridgeTokenRelease=1`);
frame/token не использовались после освобождения. Delegate-callback’и и
continuation-таск удерживаются статическими полями/списком на весь процесс
(Context7 `/dotnet/docs`: `TaskScheduler.Default` для ContinueWith, delegate
rooting для function pointers — консультировалось до кода; codegraph MCP по
существующему C# консультировался, production frontend этим шагом не изменяется
и как маршрут не используется).

Пределы §5: один цикл handle/токена на процесс и один контролируемый порядок
completion (gate удерживается до регистрации и suspend); конкурентные
release/resume/destroy и GC-стрессы не проверялись и не заявляются.

## 6. Контроли: completed fast path, Task-only, same-path чувствительность

**Completed fast path того же модуля** (`logs/run-fastcompleted-001.log`, сводка в
`pending-summary.log`): canonical библиотека против completed-fixture —
`parentDone=1 childDone=1 tokenDone=1 claim=0 bridgeRegister=0 continuationEnter=0
tokenResult=42`; мосты read/is_completed/result/release = 1/1/1/1; trampoline и
регистрации нет, frame’ы уничтожаются, токен освобождается 1/0. Это сохранённый
контракт шага 27 внутри того же артефакта (не отдельный trap-путь).

**Task-only obtain** (`logs/run-obtain-001.log`, pending-fixture, тот же модуль):
generated `obtainTask` возвращает opaque handle к ещё pending задаче после ровно
одного вызова fixture; generated-код не запрашивает статус, не извлекает, не
регистрирует и не создаёт токен (`bridge…=1/0/0/0/0 tokenCreate=0`); задача по тому
же handle — `Pending` после возврата и после форсированного GC (`liveRoots=1`);
host release первый=1/второй=0, затем `Missing`.

**Same-path чувствительность** (`sensitivity/preserved/{call,nocall}/`, сводка
`logs/sensitivity-summary.log` sha256 `884e202b…7ec`): один и тот же путь входа/
выхода и argv компиляции/линковки, тот же pending-host бинарь; меняется только тело
`readValue`. Call-вариант (канонический текст pendingawait.kolt): тот же полный
pending-маршрут, `invocations=1 bridgeRead=1 result=42`, IR содержит
register/suspend/coro. Nocall-вариант (`return seed + 35`, `return 0`):
`invocations=0 bridgeRead=0 result=42`, `BRIDGE_ENTER` отсутствует, capability всех
функций false, IR без bridge-вызовов и без coro. Оговорка (как у CHECK шага 27):
режимы host различаются (`pending` против `nocall`, т.к. ABI входа caller
различается — coro-handle против обычного i32), поэтому это контроль
чувствительности компиляции/тела, а не single-variable runtime-контроль;
вывод об исполнении опирается на основные трассы §4 и lowered IR.

## 7. Отклонения вне поднабора и сохранённые первые неудачи

10 проб exit 1 `unsupported` без выходного файла (`logs/unsupported-summary.log`
sha256 `30207fc1…7efa`, 10/10): `suspend fun`, task как Int, `seed.await()` на
не-задаче, вызов неопределённой функции, await в return-выражении, чужой член
`Reader.OtherAsync()`, **более одного await** (`u-two-awaits`), **вызов
suspension-capable функции из direct-await функции** (`u-suspending-call`),
вызов без metadata-descriptor’а, вызов с поддельным descriptor’ом. Тихого стаба нет.

Первые неудачи сохранены, а не скрыты:
(а) probe lowering: new-PM `opt -passes=coro-early,coro-split,…` exit 1
`unknown function pass 'coro-split'` и `-passes=coroutines` exit 1
(`logs/probe-opt28.log`), legacy-PM маршрут принят;
(б) первый smoke хоста: CS0136/CS0149/CS0165 (локал `tokenParent` затенял
делегат) и CS0117 `CompletePending` в completed-сборке —
`logs/first-smoke-failed.log` (исправления только host: переименование локала,
`#if PENDING_FIXTURE` для CompletePending, capture claim до token release;
generated IR не менялся);
(в) первый формальный прогон раннера: pending-маршрут фактически проходил
(RESULT=OK ×5), но раннер отклонял его по порядку маркеров
(`RESUME_TRACE stage=9` раньше строки `HOST_TRAMPOLINE_REPROBE`), nocall-сравнение
шло со старым именем моды `fastawait-nocall` (exit 2), tampered-проба ссылалась на
отсутствовавший `fastawait.kolt`, пин моста шага 27 был неверен —
`logs/first-runner-failed/` (исправлены только раннер/верификатор; кандидат не менялся);
(г) первый проход verifier’а 122/124 (`logs/verify-step28-first-failed.log` sha256
`66b17aa2…8787`: два дефекта самого verifier’а — первое вхождение result-вызова в
completed-сегменте раньше register, helper секции не искал i32 trampoline;
финальный — 124/124 PASS, `logs/verify-step28.log` sha256 `96cfcbda…e506`).

## 8. Сохранённый целочисленный срез и совместимость

Тот же компилятор теми же формами компилирует образцы шага 25 (`samples/int-v1.kolt`/
`int-v2.kolt`): pre-IR → verify → legacy coro lowering (пустой для не-coro модуля) →
llc → native; `(7,5)` даёт 19 (v1) / 51 (v2), `(0,0)` даёт −7 / 11
(`logs/int-summary.log` sha256 `3616ae6a…72f9`, все exit 0). Compat:
`logs/compat-step28.log` (sha256 `76626597…bed0`) и `logs/task-start-compat-step28.log`
(sha256 `7d84f304…fc8f`) RESULT=PASS (backward-compatible; tracked-дельта против HEAD —
только `.pdca/`; cumulative от task-start `a35bd10c…` — 1495 путей, все под `.pdca/`,
27 коммитов; baseline `make verify-frontend` exit 0, 32 passed на task-start, этим
изолированным экспериментом не перезаявляется). Production
compiler/frontend/backend/stdlib, штатная сборка и существующие тесты не изменялись.

## 9. Воспроизведение

Из worktree (`L=/home/alex/.local/llvm-14/usr/lib/llvm-14`,
`LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu` для извлечённых
LLVM-инструментов — абсолютные пути `$L/bin/{opt,llc,llvm-config,llvm-nm,llvm-objdump}`;
dotnet `~/.dotnet/dotnet` 10.0.401; gcc 11.4.0; target `x86_64-pc-linux-gnu` в IR и
llc `-mtriple`):

```bash
python3 .pdca/issue-104-105/rv1/step28/run_step28.py       # exit 0; builds + 5 pending + fastcompleted + obtain + sensitivity + int + 10 negatives
python3 .pdca/issue-104-105/rv1/step28/collect_compat28.py # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step28/verify_step28.py     # exit 0; 124/124 PASS (logs/verify-step28.log)
```

Context7 (`/dotnet/docs`) консультировался до кода по `Task.ContinueWith`/
`TaskScheduler.Default`, `RunContinuationsAsynchronously`, delegate rooting и
`ManualResetEventSlim`; codegraph MCP — по существующему C# (production frontend
не изменяется и как маршрут не используется; маршрут изолированный, что и заявлено).

## 10. Пределы и не-заявки

- Изолированный прототипный маршрут (generated LLVM coro IR + native мост + managed
  адаптер), не production compiler/frontend/backend/stdlib; формы `task.await()`,
  `OpaqueTask`, token-разметка и capability-JSON — документированный
  экспериментальный поднабор шага, а не языковая норма. Поднабор допускает один
  await и один propagated tail-call parent; прочие suspension-формы отклоняются.
- Один контролируемый порядок: completion удерживается fixture gate до регистрации,
  suspend и подтверждения yield. Раннее/inline completion (в т.ч. завершение между
  is_completed-проверкой и регистрацией или между регистрацией и suspend) НЕ
  проверялось и не заявляется: в этой гонке continuation мог бы войти до suspend —
  именно поэтому план выносит её за пределы шага.
- Обязательная миграция A→B НЕ засчитана: continuation в прогонах исполнился на
  CLR worker (thread=4, отдельный OS TID) — это записанное наблюдение, а не
  доказательство требуемого свойства (вход в ту же корутину на B при живом A).
- Failure/cancellation пути, гонки completion/cancel/release/destroy, GC-поведение
  под нагрузкой, конкурентный destroy и измерения не проверялись и не заявляются;
  token/bridge реестр рассчитан на один цикл token/handle на процесс в хосте.
- Trampoline reprobe в host — диагностическая проба claim-guard после done, не
  механизм доставки; живой resume доставляет единственный continuation.
- Первые неудачи сохранены (§7). Коммита до CHECK нет; внешнего refresh до аттестации
  freeze-пары нет.

## 11. Corrective fix 1 (n=2): реальная обработка работы циклом между yield и gate

Дефект `step28-pending-loop-dispatch-absent` подтверждён recheck CHECK
(`check-report-step28-recheck.md` sha256 `67f7952681c3045b2b18a5c5942d232121456d171337931babe881803410ebf2`;
105-PENDING-1 `unmet` при n=1, первое подтверждение, предыдущих исправлений нет).
Evidence-only раунд 1 (`step28-pending-loop-dispatch-round1.md`) установил, что
замороженный хост в окне yield→gate не имеет механизма диспетча. Corrective DO
на том же шаге/ревизии при n=2 вносит единственное изменение — в pending-моду
хоста (`host/Program.cs` новый sha256
`ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118`): после
`HOST_YIELD_ACK` поток-владелец цикла обрабатывает очередь из трёх реальных,
не связанных с доставкой resume работ pump-циклом на том же потоке:
(1) `lib-bytes` — чтение байтов библиотеки-артефакта с диска и контрольная сумма;
(2) `lib-text` — чтение того же артефакта как текста и подсчёт строк;
(3) `payload-checksum` — взвешенная контрольная сумма полезной нагрузки в памяти.
Каждая работа печатает `LOOP_DISPATCH_EXECUTED item=<id> label=… <результат>
taskState=Pending thread=<loop-owner>`; затем `LOOP_PROGRESS` той же итерации.
Gate открывается только после полной обработки очереди (`dispatched=3`).
Generated-библиотека, IR, мост, fixture и маршрут resume не изменены
(`libpendingawait.so` sha256 прежний `067dc548…5dae`): dispatch — поведение
loop-хоста, не доставка resume; continuation→trampoline→same-frame resume,
seed/result и lifetime — как в §§4–5.

Comparable red/green (тот же argv `[host, pending, <libpendingawait.so>, 7]`,
та же библиотека): RED — хост, пересобранный раннером из байт-идентичного
сохранённого исходника исходного кандидата
(`sensitivity/preserved/red-old-host/Program.cs` sha256 `80223112…7b0e`;
`logs/build-red-old-host.log` exit 0): `logs/run-red-old-001.log` sha256
`de58ee04…ba29e`, exit 0, `RESULT=OK result=42`, `LOOP_PROGRESS` присутствует,
`LOOP_DISPATCH_EXECUTED` отсутствует (0 вхождений), `loopDispatched=` в RESULT нет —
дефект воспроизведён на исходном кандидате. GREEN — исправленный хост:
`logs/run-pending-001..003.log` (seed 7) + seed0/seed10, все exit 0, в каждом
ровно три `LOOP_DISPATCH_EXECUTED` (item 1/2/3, `taskState=Pending`, thread/osTid
потока-владельца, результаты сверены верификатором с фактическим файлом
библиотеки: length/checksum/lines) строго между `HOST_YIELD_ACK` и
`HOST_COMPLETING_GATE`; `RESULT=OK … loopDispatched=3`. Первая попытка red
только с apphost-бинарником без colocated dll упала exit 154
(`logs/first-corrective-failed/` сохранено) — восстановлен полный вывод из
сохранённого исходника; кандидат при этом не менялся.

Verifier 134/134 PASS exit 0 (`logs/verify-step28.log` sha256
`06812431…58eb0`; добавлены проверки dispatch-событий/результатов работ,
comparable red и source-формы pump’а). Compat + task-start PASS
(дельта только `.pdca/`). Незатронутые свидетельства шага (suspend/resume,
lifetime, fastcompleted/obtain, sensitivity, int, negatives, metadata)
пересобраны тем же раннером и снова зелёны (`logs/pending-summary.log` sha256
`9e3b52ba…5acf0`); утверждения §10 о раннем/inline completion, гонках и
миграции A→B по-прежнему не заявляются и не засчитываются.
