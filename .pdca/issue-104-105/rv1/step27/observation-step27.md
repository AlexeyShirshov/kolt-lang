# Observation — Step 27: native fast-path `await` уже завершённого CLR Task (#105, fast-path срез)

Статус документа: DO-свидетельство шага 27 для независимого CHECK
(`105-FAST-AWAIT-1..3`); вердикт не выносится. Это изолированный прототипный
путь по плану шага; production parser/binder и stage-0 `koltc` не используются
(план прямо разрешает DO выбрать изолированный путь связывания и границу).

Критерии — `.pdca/issue-104-105/rv1/plan-step27-boundary.md`
(sha256 `7e0b52d92cd7269367092399f4671b681933f9e9496e9cecc5b45abff2da8807`):
`105-FAST-AWAIT-1` (возможность suspension выводится из `await` у `readValue`
и распространяется на прямого Kolt-вызывающего без ручной разметки; Task-only
форма остаётся несуспендирующей; исполняемый путь сгенерирован из этих
Kolt-исходников), `105-FAST-AWAIT-2` (тот же реальный `Task<int>` от CLR fixture
успешно завершён до входа в `await`; результат извлекается непосредственно:
без регистрации continuation, suspension/resume, синхронного ожидания,
polling или принудительного переключения потока), `105-FAST-AWAIT-3`
(сгенерированный native-код получает результат `35` и использует вычисленное
до `await` значение из `seed=7`, возвращая `42` через прямого вызывающего;
Task удерживается через opaque rooted handle до последнего использования;
освобождение однократно).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `f61ca1d8cb7c9216861c04741368175669532bd6`, ветка
`experiment/104-105-native-async`; шаг 26 закрыт (`N=26/r=1/n=1/3`, принят
только обычный возврат opaque handle к pending `Task<int>` из сгенерированного
native-кода; значение `35` тогда прочитал managed-наблюдатель после gate, не
native `await`) и не переоткрывается; шаги 24–25 не переоткрываются. Все
остальные требования #105 (`105-T/P/M/E/D/S` целиком: pending-await lowering,
continuation-регистрация при pending, оба порядка handoff, миграция той же
корутины A→B с `7 + 35 = 42`, гонки, ошибка/отмена, прямой CLR continuation →
native trampoline, смешанный синхронный прототип) этим шагом не засчитываются
и не сужаются.

## 1. Маршрут (что именно исполняется)

```
managed host (FastAwaitCompletedHost, C#)
  │  HOST_CALLING_GENERATED caller seed=7        (обычный P/Invoke, без SuppressGCTransition)
  ▼
generated native caller(i32 %seed)
  │  %v1 = call i32 @readValue(i32 %seed)        (прямой Kolt-вызов, без маркера в исходнике)
  ▼
generated native readValue(i32 %seed)
  │  %task = call i64 @kolt_clr_reader_read_async()        ── мост ──▶ адаптер: Reader.ReadAsync()
  │  %done = call i32 @kolt_clr_task_is_completed(%task)   ── мост ──▶ адаптер: IsCompleted/Status
  │  br pending→trap / completed→extract
  │  %value = call i32 @kolt_clr_task_result_i32(%task)    ── мост ──▶ адаптер: Result (только если completed)
  │  %rel = call i32 @kolt_clr_task_release(%task)         ── мост ──▶ адаптер: GCHandle.Free (ровно один раз)
  │  %sum = add i32 %seed, %value ; ret i32 %sum           (обычный возврат, без корутины)
  ▼
caller возвращает %sum хосту; host фиксирует result=42, счётчики моста и пробует повторный release
```

Ключевые анти-подстановочные свойства маршрута (проверяемы в логах):

- **Task не создаётся заранее.** Callback’и регистрируются до вызова generated-функции;
  host фиксирует `Reader.InvocationCount == 0` дважды — до регистрации и после неё
  (`HOST_CALLBACKS_REGISTERED invocations_after_register=0`). Счётчик становится 1 только
  внутри generated-вызова (`CALLBACK_ENTER invocations_before=0` →
  `CALLBACK_AFTER_READER invocations=1 … completed=True … sameAsLast=True`).
- **Вызов и извлечение решает сгенерированное тело, а не адаптер.** Тот же мост, тот же
  адаптер, тот же path: тело `return seed + 35` без вызова Reader даёт ноль вызовов моста
  и ноль вызовов `ReadAsync` при том же результате 42 (§6, same-path контроль). Мост не
  содержит ветвления по смыслу Kolt-программы — только форвард в зарегистрированные callback’и.
- **Не CLR-only демонстрация.** Инвокация fixture и извлечение результата происходят только
  в стеке `HOST_CALLING_GENERATED → BRIDGE_ENTER op=read_async → … → op=result_i32 →
  op=release → HOST_AFTER_GENERATED_RETURN`; без generated native-вызовов callback’и недостижимы.
  Сумму `seed + 35` считает сгенерированный native-код (`add i32 %seed, %v3`), host лишь печатает возврат.

## 2. Fixture с уже завершённым Task и точная метаданная декларация (105-FAST-AWAIT-2, вход)

Шаг 26 fixture удерживала completion, потому что критерий шага 26 требовал «ещё pending
при возврате». Здесь нужен противоположный вход — уже успешно завершённый Task. В step27
создан преемник `fixture-completed/Reader.cs` (sha256
`7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3`): та же декларация
`InteropProbe.Reader.ReadAsync(): Task<int>`, тело — `Task.FromResult(35)` (как шаг 24),
но с инвентаризацией вызовов шага 26 (`InvocationCount`, `LastInvocationId`, `LastTask`),
чтобы трасса могла доказать идентичность задачи. Артефакт шага 24 не изменён:
`fixture/Reader.cs` и его `InteropProbe.dll` hash-checked неизменны (`13e29337…63a0`,
`6dbcaf7a…e5c7c4`; verifier PASS). Pending-контроль шага 27
(`fixture-pending/Reader.cs`, sha256 `534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91`)
— тело байт-в-байт по смыслу как шаг 26 (hash шага 26 `2f96a5bb…635b5` проверен отдельно).

Точная идентичность декларации доказана инспектором на `System.Reflection.Metadata`
(тот же паттерн шагов 24/26; инспектор только читает PE, ничего не загружает и не исполняет):
`inspector/Program.cs`, прогоны `logs/metadata-inspector-completed.log`,
`logs/metadata-inspector-pending.log`, `logs/metadata-inspector-step24.log`, все exit 0:

- completed fixture: blob `00001512390108` (TypeRef строка 14, `0x39`) — байт-в-байт как
  шаг 24; pending fixture: blob `000015123d0108` (строка 15, `0x3d`; pending-fixture ссылается
  на больше типов, как в шаге 26);
- разрешённая идентичность во всех трёх сборках одна: coded kind 1 (TypeRef), имя
  `Task\`1`, namespace `System.Threading.Tasks`, 1 generic-аргумент, элемент `0x08`
  (`System.Int32`); `MethodIsStatic=True`, generic-параметров 0. Сравнение —
  `logs/metadata-blob-compare.log` (`all_resolved_equal=True`);
- completed `InteropProbe.dll` sha256 `22f0e7b84e80fd82339d605b561a07acbc34414627b884e3e961afd9761cb1dd`.

Компилятор не верит имени в тексте `.kolt`: для формы с вызовом обязателен metadata-descriptor
(`build/metadata-descriptor.json` sha256 `222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308`,
построен runner’ом из строки инспектора completed-сборки). Без descriptor’а или с поддельным
(пробы в §7) компиляция отклоняется exit 1 до эмиссии IR. Первая неудачная привязка сырого
ключа в шаге 26 (row 14 против 15) сохранена там и здесь не повторяется: идентичность —
разрешённый тип, а не номер строки; verifier проверяет resolved-identity по всем трём сборкам.

## 3. Фактический .kolt, вывод suspension capability и сгенерированный IR (105-FAST-AWAIT-1)

Источник `samples/fastawait.kolt` (sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`, 292 байта) — дословно
целевая форма #105 плюс прямой вызывающий и Task-only форма в той же программе:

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

Компилятор `compiler/kolt_fastawait_native.py` (sha256
`b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1`) — общий parser/emitter
документированного поднабора (docstring в файле): несколько `fun` в одной программе;
`val t = Reader.ReadAsync()` — task-локал; `val v = t.await()` — единственный допустимый
синтаксис await (целым инициализатором); вызовы только определённых в программе Int-функций
(ациклический граф); прежние целочисленные формы шагов 25/26 компилируются тем же файлом
без изменения семантики. Прежние компиляторы шагов 25/26 не тронуты (hash-checked).

**Вывод capability — из исходника, не разметка.** `directAwait[f]` = функция содержит
`val v = t.await()`; `canSuspend[f]` = directAwait или canSuspend кого-то из прямых callee,
пропагируется до неподвижной точки по графу вызовов. Ключевое слово `suspend` в поднаборе
вообще отклоняется (`u-suspend` проба §7: capability выводится из await, а не пишется рукой).
В каноническом источнике `suspend` отсутствует везде, и тем не менее:

| функция | directAwait | callees | canSuspend | свидетельство |
|---|---|---|---|---|
| `readValue` | true | — | **true** | `build/fastawait-capability.json` sha256 `6c171a4003…201ea1`; строка capability в IR |
| `caller` | false | readValue | **true** (propagated) | тот же JSON; IR: `call i32 @readValue(i32 %seed)`, свой переезд в код читателя отсутствует |
| `obtainTask` | false | — | **false** | тот же JSON; IR ниже |

Same-path контраст (§6): в nocall-варианте тот же `caller` с тем же callee `readValue` получает
`canSuspend=false` во всех трёх функциях — меняется только тело `readValue`
(`samples/sensitivity/preserved/nocall/fast-capability.json`). Capability — функция
исходного текста и графа вызовов, а не константа фикстуры: одна и та же форма вызывающего
наследует suspension ровно тогда, когда его callee содержит await.

Сгенерированный IR `build/fastawait.ll` (sha256
`0555f97927f2e48c4afc88ea5b535c1270b693cdca1614f06d25674f032af34e`, 1637 байт):

```llvm
define i32 @readValue(i32 %seed) {
entry:
  %v1 = call i64 @kolt_clr_reader_read_async()
  %v2 = call i32 @kolt_clr_task_is_completed(i64 %v1)
  %v4 = icmp eq i32 %v2, 0
  br i1 %v4, label %await1.Pending, label %await1.Completed
await1.Completed:
  %v3 = call i32 @kolt_clr_task_result_i32(i64 %v1)
  %v5 = call i32 @kolt_clr_task_release(i64 %v1)
  br label %await1.Done
await1.Pending:
  call void @kolt_clr_pending_unsupported(i64 %v1)
  unreachable
await1.Done:
  %v6 = add i32 %seed, %v3
  ret i32 %v6
}

define i32 @caller(i32 %seed) {
entry:
  %v1 = call i32 @readValue(i32 %seed)
  ret i32 %v1
}
```

(`obtainTask` — только `call …read_async; ret i64 %v1`, как в шаге 26.) Цепочка каждой стадии —
отдельный лог с argv/exit (`logs/compile-fastawait.log`, `opt-verify-fastawait.log`,
`llc-fastawait.log`, `nm-fastawait.log`, `objdump-fastawait.log`, `link-fastawait.log`,
`nm-lib-fastawait.log`, все exit 0): `opt -passes=verify` → `llc -O0 -mtriple=x86_64-pc-linux-gnu`
→ `llvm-nm`: `T readValue/caller/obtainTask`, `U` по всем пяти bridge-операциям → линковка
моста в `build/libfastawait.so` (sha256 `79618df418466e03e198eff2419146b60f5d675562f79bf5491221a2661dd244`),
экспорты `T caller/readValue/obtainTask` и всех bridge-символов подтверждены `llvm-nm -D`.
В IR нет ни одного coroutine intrinsic (`llvm.coro.*` отсутствует — verifier проверяет):
**статическая capability не превращается в фактическую приостановку**; await скомпилирован
в обычную ветвь completed/pending над обычными функциями.

## 4. Исполнение fast path: та же задача, завершена до await, без приостановки (105-FAST-AWAIT-2/3)

Пять свежих host-процессов completed-fixture дают идентичную по порядку трассу
(`logs/run-fastawait-001..003.log` seed=7 ×3, `logs/run-fastawait-seed0.log`,
`logs/run-fastawait-seed10.log`; сводка `logs/fastawait-summary.log`; порядок событий
machine-проверен verifier’ом на каждом прогоне):

```
HOST_BEFORE_GENERATED invocations=0 liveRoots=0 thread=1
HOST_CALLBACKS_REGISTERED invocations_after_register=0
HOST_CALLING_GENERATED caller seed=7 thread=1
BRIDGE_ENTER op=read_async calls=1 read_set=1
CALLBACK_ENTER invocations_before=0 thread=1
CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=True status=RanToCompletion sameAsLast=True liveRoots=1 thread=1
BRIDGE_EXIT op=read_async handle=1 calls=1
BRIDGE_ENTER op=is_completed handle=1 calls=1
TASK_QUERY_COMPLETED handle=1 taskId=1 completed=True status=RanToCompletion queries=1 thread=1
BRIDGE_EXIT op=is_completed handle=1 completed=1 calls=1
BRIDGE_ENTER op=result_i32 handle=1 calls=1
TASK_RESULT_ENTER handle=1 taskId=1 completed_before_extract=True status=RanToCompletion thread=1
TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35 path=direct_completed_extraction extraction_count=1
BRIDGE_EXIT op=result_i32 handle=1 value=35 calls=1
BRIDGE_ENTER op=release handle=1 calls=1
TASK_RELEASE_CALLBACK handle=1 ret=1 bridge_release_callbacks=1 liveRoots=0 releaseCount=1
BRIDGE_EXIT op=release handle=1 ret=1 calls=1
HOST_AFTER_GENERATED_RETURN result=42 thread=1
HOST_RELEASE_PROBE handle=1 second_ret=0 liveRoots=0 releaseCount=1 state_after_release=Missing
RESULT=OK mode=fastawait result=42 seed=7 invocations=1 bridgeRead=1 bridgeIsCompleted=1 bridgeResult=1 bridgeRelease=1 allocRoots=1 releaseCount=1 queries=1 extracts=1
```

- **Тот же реальный Task, завершён до входа в await.** Задача создана внутри generated-вызова
  (`invocations 0→1`), и уже в строке создания зафиксировано `completed=True
  status=RanToCompletion sameAsLast=True` (`ReferenceEquals` с `Reader.LastTask`), т.е. к моменту,
  когда generated-код получает handle, задача **уже** успешно завершена — это не managed-наблюдатель
  после возврата (как в шаге 26), а состояние задачи на входе извлечения. Единственный запрос
  completed-статуса (`queries=1`) и единственное извлечение (`extraction_count=1`) идут по тому же
  handle=1/taskId=1; адаптер перепроверяет `IsCompleted` непосредственно перед чтением `Result`
  (`TASK_RESULT_ENTER completed_before_extract=True`) — чтение результата завершённой задачи не блокирует
  (Context7 `/dotnet/docs`: `Task.Result` блокирует только до завершения; здесь завершение предшествует чтению).
- **Прямое извлечение без ожидания.** Порядок операций моста строго `read_async →
  is_completed(1) → result_i32(35) → release(1)`, каждый по одному разу
  (`bridgeRead=1 bridgeIsCompleted=1 bridgeResult=1 bridgeRelease=1 bridgePending=0`):
  ни регистрации continuation (в host/bridge нет `ContinueWith`/`GetAwaiter`/`OnCompleted` — verifier
  сканирует исходники), ни suspension/resume (IR без coro intrinsics, функции обычные `define…ret`),
  ни синхронного ожидания (`GetResult(`/`.Wait(`/`Thread.Sleep`/`Task.Delay` отсутствуют;
  единственное чтение `.Result` в адаптере стоит после проверки completed на той же задаче),
  ни polling (ровно один запрос статуса), ни принудительного переключения потока
  (managed thread id = 1 в точках вызова, всех callback’ах и после возврата — verifier сравнивает).
  Статическая `canSuspend=true` у `readValue`/`caller` (§3) при этом нигде не проявляется как
  приостановка: возврат — обычный `ret` в том же вызове.
- **Данные: seed из runtime, 35 из того же Task, сумма в native.** `seed` — аргумент host-процесса:
  seed=7 → 42 (×3), seed=0 → 35, seed=10 → 45. Если бы 42 было зашито в host/мост, seed-пробы бы не
  различались; если бы 35 не доходило до native, сумма не собиралась бы. В IR сумма — `add i32 %seed, %v3`,
  где `%v3` — возврат bridge-извлечения из задачи handle=1. Один напечатанный 42 без этой связи не заявляется:
  связь держат строки `TASK_RESULT_EXTRACT result=35` (тот же handle/taskId) → `add` в IR →
  `HOST_AFTER_GENERATED_RETURN result=42`.

## 5. Handle: удержание до последнего использования, ровно один release (105-FAST-AWAIT-3)

Адаптер (`host/Program.cs` sha256 `cbe266078c5da433666078d370227bfa4fd7713b930a4af0534f205fd7eb21e3`)
на каждый вызов: создаёт запись `GCHandle.Alloc(task, Normal)` в таблице по последовательному id
(handle в native — непрозрачный i64 id). В трассах §4 наблюдаемо:

- **Удержание при живом handle:** в момент создания `liveRoots=1`; тот же root обслуживает запрос
  статуса и извлечение результата; после извлечения generated-код вызывает release — это и есть
  последнее использование handle (после него native работает только с i32-копией значения).
- **Ровно один release, из generated-кода:** `TASK_RELEASE_CALLBACK handle=1 ret=1 … releaseCount=1`
  строго между извлечением результата и возвратом вызывающему; host-проба после возврата:
  повторный release того же id `second_ret=0`, счётчик остаётся 1, запрос после release — `Missing`;
  release(0) также no-op. В obtain-контроле того же модуля (§6) release выполняет host после
  форсированного GC при всё ещё живом root (`liveRoots=1`), первый=1/второй=0 — тот же ровно-один-цикл.
- Delegate callback’и удерживаются статическими полями на весь процесс (указатель в native сам по себе
  delegate не корневит — Context7 `/dotnet/docs` по `Marshal.GetFunctionPointerForDelegate`, как в шаге 26).

## 6. Контроли: Task-only в том же модуле, pending-ловушка, same-path чувствительность

**Task-only obtain (completed fixture, тот же `libfastawait.so`).** `logs/run-obtain-001.log`:
generated `obtainTask` возвращает handle после ровно одного вызова fixture
(`completed=True sameAsLast=True`); мостовых операций запроса/извлечения/release generated-код не
выполняет (`bridgeIsCompleted=0 bridgeResult=0 bridgeRelease=0`); задача по тому же handle —
`Completed` сразу после возврата и после форсированного GC (`liveRoots=1`), taskId совпадает с
последней инвокацией; host release первый=1/второй=0, затем `Missing`. Это прямая runtime-пара к
статике §3: obtainTask без await не запрашивает статус и не извлекает — capability=false наблюдаемо
не только в JSON/IR-комментариях, но и в поведении.

**Pending явно unsupported (без блокирующей подмены).** Тот же generated `caller` против
pending-fixture (`logs/run-pending-control.log`, сводка `logs/pending-control-summary.log`):
задача создана с `completed=False status=WaitingForActivation`, единственный запрос статуса
возвращает false, generated-код уходит в ветвь `await1.Pending` → мост печатает
`PENDING_UNSUPPORTED_BRIDGE handle=1 pending_calls=1 exit_code=87` и завершает процесс `_Exit(87)`.
Exit=87, возврат prompt (не timeout), строк извлечения результата и `HOST_AFTER_GENERATED_RETURN`
нет. Никакого ожидания результата, polling-цикла или регистрации continuation на pending-пути не
существует — недостающее lowering для pending указано явно, как требует план; миграция этим не доказывается
и не заявляется.

**Same-path чувствительность.** `sensitivity/work/fast.kolt` по одному и тому же пути входа/выхода
компилируется в двух телах при байт-идентичных argv компиляции/линковки (verifier сравнивает
argv-строки логов), одинаковых сигнатурах, bridge и host-бинаре; меняется только тело.
Вариант вызова (канонический текст): `invocations=1 bridgeRead=1 result=42`, IR содержит
is_completed/result/release. Вариант `return seed + 35` / `return 0`:
`invocations=0 bridgeRead=0 result=42`, `BRIDGE_ENTER` в трассе отсутствует, IR без bridge-вызовов,
capability всех функций false. Снимки — `sensitivity/preserved/{call,nocall}/`, сводка —
`logs/sensitivity-summary.log`: одинаковый напечатанный 42 при нулевых счётчиках доказывает, что
число в каноническом прогоне не фабрикует host/мост, а производится сгенерированным телом из
результата реальной задачи.

## 7. Отклонения вне поднабора и сохранённые первые неудачи

8 проб exit 1 `unsupported` без выходного файла (`logs/unsupported-summary.log`, 8/8):
`suspend fun` (capability не пишется рукой), task как Int, `seed.await()` на не-задаче, вызов
неопределённой функции, await в return-выражении (только whole-initializer), чужой член
`Reader.OtherAsync()`, вызов без metadata-descriptor’а, вызов с поддельным descriptor’ом
(generic-аргумент `08→09`). Никакого тихого стаба.

Первые неудачи сохранены, а не скрыты (`logs/first-runner-failed/`): (а) первая сборка IR —
`opt` отклонил вызов без типов аргументов (`call i32 @readValue(%seed)`, «expected value token»);
исправлен эмиттер вызовов (`i32 %seed`), кандидат после исправления пере собран целиком;
(б) obtain-контроль сначала падал на argv-разборе host (exit 2, usage) — исправлен разбор аргументов
host’а. Первый проход verifier’а 85/90 сохранён (`logs/verify-step27-first-failed.log`: дефект
самого verifier’а — порог числа thread-точек; кандидат при исправлении verifier’а не менялся),
финальный — 90/90 PASS (`logs/verify-step27.log` sha256
`2f9e3a916e77140757e19973ef3c043dcec2ac65302867489f99d511aa0f33ab`).

## 8. Сохранённый целочисленный срез и совместимость

Новый компилятор теми же формами компилирует прежние образцы шага 25
(`samples/int-v1.kolt`/`int-v2.kolt` — копии тел шага 25 как новые файлы step27; сам шаг 25
hash-checked неизменен): IR → opt verify → llc → native; `(7,5)` даёт 19 (v1) / 51 (v2),
`(0,0)` даёт −7 / 11 (`logs/int-summary.log`, все exit 0). Compat: `logs/compat-step27.log` и
`logs/task-start-compat-step27.log` RESULT=PASS (backward-compatible; tracked-дельта только под
`.pdca/`; cumulative от task-start `a35bd10c25993937e578e981adc92c2c908fc7a4` — 1345 путей, все под
`.pdca/`; baseline `make verify-frontend` exit 0, 32 passed на task-start, этим изолированным
экспериментом не перезаявляется). Production compiler/frontend/backend/stdlib, штатная сборка и
существующие тесты не изменялись.

## 9. Воспроизведение

Из worktree (`L=/home/alex/.local/llvm-14/usr/lib/llvm-14`,
`LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu` для извлечённых
LLVM-инструментов; dotnet — `~/.dotnet/dotnet` 10.0.401; версии всех инструментов — в
`logs/env-*.log`, target `x86_64-pc-linux-gnu` в IR и llc `-mtriple`):

```bash
python3 .pdca/issue-104-105/rv1/step27/run_step27.py       # exit 0; builds + 3 canonical + seed0/10 + obtain + pending(87) + sensitivity + int + 8 negatives
python3 .pdca/issue-104-105/rv1/step27/collect_compat27.py # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step27/verify_step27.py     # exit 0; 90/90 PASS (logs/verify-step27.log)
```

Context7 (`/dotnet/docs`) консультировался до кода по `Task.IsCompleted`/`Status` и блокирующему
`Task.Result` (чтение только после completed-проверки) и по уже использованным в шаге 26
`NativeLibrary`/delegate-удержанию; codegraph MCP консультировался по существующему C#
(production frontend этим шагом не изменяется и как маршрут не используется; совпадений с
производственными символами поиску не вернулось — маршрут изолированный, что и заявлено).

## 10. Пределы и не-заявки

- Это изолированный прототипный маршрут (generated IR + native мост + managed адаптер), не
  production compiler/frontend/backend/stdlib; формы `task.await()`, `OpaqueTask`, capability-JSON —
  документированный экспериментальный поднабор шага, а не языковая норма. Capability — статический
  вывод прототипного компилятора по его поднабору; он не выдаётся за production inference.
- Fast path доказан только для уже завершённой успешной задачи одним циклом handle на процесс;
  pending-await lowering отсутствует и явно ловится (§6): нет регистрации continuation, нет
  сохранения frame, нет миграции той же корутины на другой OS-поток, нет проверки обоих порядков
  handoff, гонок completion/cancel, failure/cancellation путей — всё это не проверялось и не
  засчитывается; все требования #105 за пределами fast-path среза сохранены.
- Извлечение результата идёт через managed-адаптер по запросу generated-кода после completed-гейта
  в native; это не «native читает CLR-объект напрямую» и не общий await-механизм. Thread-неизменность
  наблюдалась на одном процессе ordinary P/Invoke; конкурентные release/GC-стрессы не проверялись —
  claim только по наблюдённому exactly-once в трассах (§5).
- Первые неудачи сохранены (§7). Коммита до CHECK нет; внешнего refresh до аттестации
  freeze-пары нет.
