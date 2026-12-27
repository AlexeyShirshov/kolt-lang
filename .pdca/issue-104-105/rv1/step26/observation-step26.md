# Observation — Step 26: получить CLR Task из нативного Kolt без приостановки (#105, Task-only срез)

Статус документа: DO-свидетельство шага 26 для независимого CHECK
(`105-TASK-ONLY-1..3`); вердикт не выносится. Это изолированный прототипный
путь по плану шага; production parser/binder и stage-0 `koltc` не используются
(план прямо разрешает DO выбрать изолированный путь связывания и границу).

Критерии — `.pdca/issue-104-105/rv1/plan-step26-boundary.md`
(sha256 `9a8c5eb17c04d44b385f30709684544b8c2386eeda1926f29cef87c2e28b08ee`):
`105-TASK-ONLY-1` (фактический `.kolt` → сгенерированные LLVM IR и native-код;
вызов связан с точной декларацией `Reader.ReadAsync(): Task<int>` и при
исполнении действительно вызывает её тело), `105-TASK-ONLY-2` (при удерживаемом
completion Kolt-функция возвращается обычным вызовом, пока Task ещё pending;
без suspension, синхронного ожидания, polling или await continuation),
`105-TASK-ONLY-3` (opaque handle удерживает тот же managed Task корнем, пока
вызывающий вправе им пользоваться; после последнего использования освобождается
однократно; воспроизводимость по фактическим командам/версиям/target/exit).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `84ab475fca4be204e7c899d75e1e1676336166f1`, ветка
`experiment/104-105-native-async`; шаг 25 принят и закрыт
(`N=25/r=1/n=1/3`, только синхронный целочисленный срез) и не переоткрывается;
шаг 24 (диагностика границы, сигнатура fixture доказана метаданными, тело не
вызывалось) не переоткрывается. Все остальные требования #105 (`105-T/P/M/E/D/S`
целиком: await, suspension inference, оба порядка handoff, миграция той же
корутины A→B с `7 + 35 = 42`, гонки, direct CLR completion, смешанный синхронный
прототип) этим шагом не засчитываются и не сужаются.

## 1. Маршрут (что именно исполняется)

```
managed host (TaskOnlyHost, C#)
  │  HOST_CALLING_GENERATED obtainTask          (обычный P/Invoke-переход, без SuppressGCTransition)
  ▼
generated native obtainTask (LLVM IR из .kolt, объект llc -O0, в libtask.so)
  │  %v1 = call i64 @kolt_clr_reader_read_async()
  ▼
native bridge (bridge/bridge.c — граница ABI, тела Kolt там нет)
  │  g_cb()  — только если generated-функция вызвала мост
  ▼
managed adapter callback (host/Program.cs, единственное место вызова)
  │  Task<int> task = Reader.ReadAsync();       ← тело настоящей fixture
  ▼
opaque handle (i64 id) возвращается тем же путём обратно в generated-функцию,
которая делает обычный ret; host после возврата проверяет состояние handle.
```

Ключевые анти-подстановочные свойства маршрута (проверяемы в логах):

- **Task не создаётся заранее.** Callback регистрируется в мосту до вызова
  generated-функции, и host фиксирует `Reader.InvocationCount == 0` дважды:
  до регистрации и после неё (`HOST_CALLBACK_REGISTERED invocations_after_register=0`).
  Счётчик становится 1 только внутри вызова generated-функции
  (`CALLBACK_ENTER invocations_before=0` → `CALLBACK_AFTER_READER invocations=1`).
- **Вызов решает сгенерированное тело, а не адаптер.** Тот же мост, тот же
  адаптер, тот же path: тело `return 0` даёт ноль вызовов моста и ноль вызовов
  `ReadAsync` (§4, same-path контроль). Мост не содержит ветвления по смыслу
  Kolt-программы — только форвард в зарегистрированный callback.
- **Не CLR-only демонстрация.** Инвокация fixture происходит только в стеке
  `HOST_CALLING_GENERATED → BRIDGE_ENTER → CALLBACK_* → BRIDGE_EXIT →
  HOST_AFTER_GENERATED_RETURN`; без generated native-вызова callback недостижим.

## 2. Fixture с удерживаемым completion и точная метаданная декларация (105-TASK-ONLY-1)

Шаг 24 fixture (`Task.FromResult(35)`) завершается синхронно и потому не может
удовлетворить «ещё pending при возврате». По исходному тексту #105 fixture
должна иметь *controllable completion* («Provide a small C# fixture returning
Task<int> with controllable completion»). Поэтому в step26 создан преемник
`fixture-pending/Reader.cs` (sha256
`2f96a5bb3995d7294fccde43bc0ea513b0bae1aee13a1d68474cc33d120635b5`, 2347 байт):
та же декларация `InteropProbe.Reader.ReadAsync(): Task<int>`, но тело создаёт
`TaskCompletionSource<int>(RunContinuationsAsynchronously)`, считает вызовы и
возвращает ещё незавершённый `tcs.Task`; завершение — только по явному
fixture-контролю `CompletePending(35)` со стороны host после проверок возврата.
Артефакт шага 24 не изменён: `fixture/Reader.cs` и его `InteropProbe.dll`
hash-checked неизменны (`13e29337…63a0`, `6dbcaf7a…e5c7c4`; verifier PASS).

Точная идентичность декларации доказана не поиском по тексту, а чтением
метаданных инспектором на `System.Reflection.Metadata` (тот же паттерн, что
принят в шаге 24; инспектор только читает PE, ничего не загружает и не
исполняет): `inspector/Program.cs` sha256
`8a552bf7a2253004ddea42caa610d1000008fd514833da7555ba50e169fdeded`, прогоны
`logs/metadata-inspector-pending.log` и `logs/metadata-inspector-step24.log`
exit 0:

- обе сборки: `AssemblyName=InteropProbe`, тип `InteropProbe.Reader`,
  метод `ReadAsync` — `MethodIsStatic=True`, generic-параметров 0;
- сигнатурный blob pending-fixture `000015123d0108`, шага 24 — `00001512390108`:
  различие ровно один байт кодированного индекса TypeDefOrRef (`0x3d` = TypeRef
  строка 15 против `0x39` = строка 14 — нумерация строк локальна сборке, а
  pending-fixture ссылается на больше типов). Разрешённая идентичность в обеих
  сборках одна: coded kind 1 (TypeRef), имя `Task\`1`, namespace
  `System.Threading.Tasks`, 1 generic-аргумент, элемент `0x08` (`System.Int32`).
  Сравнение записано в `logs/metadata-blob-compare.log`;
  pending `InteropProbe.dll` sha256
  `ed322d6358a3b6c4113be4e5bf0cfa7f657c9a1baa34c69429271293a2e2c67d`, 5120 байт
  (SDK `10.0.401`, `logs/env-dotnet-version.log`).

Компилятор не верит имени в тексте `.kolt`: для формы с вызовом обязателен
metadata-descriptor (`build/metadata-descriptor.json` sha256
`e878a9fd13955500d7efa027a1a1d5e48d58d0018a3655bb7eeaf0f8bc87ec7b`, построен
runner’ом из строки инспектора: assembly/type/method/isStatic/generic=0 +
структура blob + разрешённый TypeRef). Без descriptor’а или с поддельным
(пробы в §5) компиляция отклоняется exit 1 до эмиссии IR. Первая неудачная
попытка привязки к сырому blob байт-в-байт (row 14 против 15, затем длина
blob 14 hex-символов вместо ошибочно принятых 16) сохранена в
`logs/first-runner-failed/` и не заметается: идентичность — разрешённый тип,
а не номер строки.

## 3. Фактический .kolt, сгенерированный IR и native-объект (105-TASK-ONLY-1)

Источник `samples/obtain-task.kolt` (sha256
`c959fda8ed3fac76e150c6f85544381a6fec06be2b8cdef2794fb9d782808b73`, 111 байт):

```kolt
import InteropProbe.Reader

fun obtainTask(): OpaqueTask {
    val task = Reader.ReadAsync()
    return task
}
```

Компилятор `compiler/kolt_task_native.py` (sha256
`0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537`) — общий
parser/emitter документированного поднабора (формы A/B в docstring; прежний
компилятор шага 25 не тронут, его хеш hash-checked). Сгенерированный IR
`build/obtain-task.ll` (sha256
`e931b90b5296b8d0a25d4a99f1a7716387441966827f0b32d9d069ce9469cab1`):

```llvm
declare i64 @kolt_clr_reader_read_async()

define i64 @obtainTask() {
entry:
  %v1 = call i64 @kolt_clr_reader_read_async()
  ret i64 %v1
}
```

Цепочка каждой стадии записана отдельным логом с argv/exit
(`logs/compile-obtain-task.log`, `opt-verify-obtain-task.log`,
`llc-obtain-task.log`, `nm-obtain-task.log`, `objdump-obtain-task.log`,
`link-obtain-task.log`, `nm-lib-obtain-task.log`, все exit 0):
`opt -passes=verify` → `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -O0`
(target triple в IR тот же) → `llvm-nm`: `T obtainTask`,
`U kolt_clr_reader_read_async` → линковка моста в `build/libtask.so`
(sha256 `686c0422d40706da665206580e8b875eb91493154ba64a9e8ee8a00ed67ecbbf`),
экспорты `T obtainTask` и `T kolt_clr_reader_read_async` подтверждены
`llvm-nm -D`. В IR нет ни одного coroutine intrinsic (`llvm.coro.*` отсутствует —
verifier проверяет), функция обычная `define … ret`.

## 4. Порядок исполнения: вызов тела, возврат до completion, pending (105-TASK-ONLY-2)

Три свежих процесса host (`logs/run-task-001..003.log`, exit 0 каждый,
`logs/task-summary.log`) дают идентичную упорядоченную трассу; порядок событий
(индексы строк) machine-проверен verifier’ом на каждом прогоне:

```
HOST_BEFORE_GENERATED invocations=0
BRIDGE_CALLBACK_REGISTERED
HOST_CALLBACK_REGISTERED invocations_after_register=0
HOST_CALLING_GENERATED obtainTask
BRIDGE_ENTER calls=1 callback_set=1
CALLBACK_ENTER invocations_before=0
CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 pending=True sameAsLast=True
BRIDGE_EXIT handle=1 calls=1
HOST_AFTER_GENERATED_RETURN handle=1
HOST_STATE_AFTER_RETURN state=Pending taskId=1 lastTaskId=1 lastTaskPending=True
HOST_AFTER_GC state=Pending liveRoots=1 allocRoots=1
HOST_COMPLETING_GATE completePending_ret=1
HOST_STATE_AFTER_COMPLETION state=Completed result=35 observer=managed_only_not_native_await
```

- Тело fixture реально вызвано ровно один раз внутри native-вызова
  (`invocations 0→1` между `CALLBACK_ENTER` и `CALLBACK_AFTER_READER`), а
  task в этот момент `pending=True` и `ReferenceEquals` с `Reader.LastTask`.
- Generated-функция вернулась обычным `ret` до того, как completion вообще
  разрешён: `HOST_STATE_AFTER_RETURN state=Pending` зафиксирован строго до
  `HOST_COMPLETING_GATE`. Никакого ожидания между возвратом и проверкой нет —
  проверка читает уже возвращённый handle.
- На пути получения/возврата нет ни suspension (IR без coro intrinsics,
  функция не suspend), ни await continuation (никакой continuation на задачу
  не регистрируется — путь получения кончается возвратом handle), ни
  синхронного ожидания, ни polling (host не ждёт задачу нигде: completion
  инициируется host-контролем после проверок, а финальное чтение результата
  помечено `managed_only_not_native_await` и происходит после завершения).

Same-path чувствительность (урок шага 25 применён с первой пробы):
`sensitivity/work/task.kolt` по одному и тому же пути входа/выхода компилируется
в двух телах при байт-идентичных argv компиляции/линковки (verifier сравнивает
argv-строки логов), одинаковых сигнатуре, bridge и host-бинаре; меняется только
тело. Вариант вызова: `invocations=1 bridgeCalls=1 handle=1`, IR содержит
`call`. Вариант `return 0`: `invocations=0 bridgeCalls=0 handle=0`, `BRIDGE_ENTER`
в трассе отсутствует, IR без вызова (`ret i64 0`). Снимки сохранены в
`sensitivity/preserved/{call,nocall}/`, сводка — `logs/sensitivity-summary.log`
(первая misparse-версия сводки сохранена как
`logs/sensitivity-summary-first-misparse.log`).

## 5. Handle: удержание, использование, ровно один release (105-TASK-ONLY-3)

Адаптер (`host/Program.cs` sha256
`9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7`) на каждый
вызов: создаёт запись `GCHandle.Alloc(task, Normal)` в таблице по
последовательному id (handle, возвращаемый в native, — непрозрачный i64 id,
не сырой указатель на GCHandle). Сильный GCHandle + запись таблицы удерживают
тот же Task корнем, пока handle жив. Наблюдаемо в каждом из трёх прогонов:

- **Использование при живом handle:** `QueryState`/`QueryTaskId` по тому же id
  дают `Pending` и `taskId=1 == Reader.LastInvocationId`; после форсированного
  `GC.Collect(Forced)+WaitForPendingFinalizers` состояние того же handle —
  всё ещё `Pending` (`HOST_AFTER_GC`), т.е. сборщик не собрал задачу из-под
  живого handle. После разрешения gate тот же handle даёт `Completed` и
  результат 35 — та же задача, не пересозданная.
- **Ровно один release:** `HOST_RELEASE_FIRST ret=1 liveRoots=0 releaseCount=1`,
  повторный release того же id: `ret=0`, счётчик остаётся 1; запрос после
  release: `Missing`; release(0) также no-op без изменения счётчика.
- Delegate callback удерживается статическим полем на весь процесс
  (указатель в native сам по себе delegate не корневит — Context7
  `/dotnet/docs` по `Marshal.GetFunctionPointerForDelegate`).

Отклонения вне поднабора — явный exit 1 `unsupported` без выходного файла
(`logs/unsupported-summary.log`, 6/6): `suspend fun`, `task.await()`, чужой
член `Reader.OtherAsync()`, использование результата как Int member-доступом,
вызов без metadata-descriptor, вызов с поддельным descriptor’ом (generic-аргумент
`08→09`). Никакого тихого стаба.

## 6. Сохранённый целочисленный срез и совместимость

Новый компилятор теми же формами компилирует прежние образцы шага 25
(`samples/int-v1.kolt`/`int-v2.kolt` — копии тел шага 25 как новые файлы
step26; сам шаг 25 hash-checked неизменен): IR → opt verify → llc → native;
`(7,5)` даёт 19 (v1) / 51 (v2), `(0,0)` даёт −7 / 11 (`logs/int-summary.log`,
все exit 0). Compat: `logs/compat-step26.log` и
`logs/task-start-compat-step26.log` RESULT=PASS (backward-compatible;
tracked-дельта только под `.pdca/`; baseline `make verify-frontend` exit 0,
32 passed на task-start, этим изолированным экспериментом не перезаявляется).

## 7. Воспроизведение

Из worktree (`L=/home/alex/.local/llvm-14/usr/lib/llvm-14`,
`LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu` для
извлечённых LLVM-инструментов; dotnet-инструменты — `~/.dotnet/dotnet` 10.0.401):

```bash
python3 .pdca/issue-104-105/rv1/step26/run_step26.py       # exit 0; builds + 3 canonical runs + sensitivity + int + negatives
python3 .pdca/issue-104-105/rv1/step26/collect_compat26.py # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step26/verify_step26.py     # exit 0; 49/49 PASS (logs/verify-step26.log)
```

Context7 (`/dotnet/docs`) консультировался до кода по `NativeLibrary.Load`/
`GetExport`, `GetDelegateForFunctionPointer` и Cdecl unmanaged-delegate,
`Marshal.GetFunctionPointerForDelegate` с удержанием delegate;
codegraph MCP консультировался по существующему C# (`KoltFrontend` —
production frontend этим шагом не изменяется и как маршрут не используется).

## 8. Пределы и не-заявки

- Это изолированный прототипный маршрут (generated IR + native мост + managed
  адаптер), не production compiler/frontend/backend/stdlib; формы
  `import InteropProbe.Reader` / `OpaqueTask` / `return 0` — документированный
  экспериментальный поднабор шага, а не языковая норма.
- Handle — последовательный id в таблице адаптера, корневится сильным
  `GCHandle` + записью; наблюдался ровно один цикл выдачи/использования/release
  на процесс. Массовых churn/GC-стрессов, конкурентных release и утечек под
  нагрузкой не проверялось — claim только по наблюдённому exactly-once в
  трассе (§5).
- Pending в трассе удерживается gate’ом fixture; наблюдение результата 35 —
  managed-observer чтение после completion, не native await. Никакая
  continuation, suspension inference, миграция между потоками, fast-path
  completed task, failure/cancellation пути и гонки не проверялись и не
  засчитываются; все требования #105 за пределами Task-only среза сохранены.
- Первые неудачи сохранены, а не скрыты: привязка по сырому blob
  (`logs/first-runner-failed/`), misparse sensitivity-сводки и два дефекта
  verifier’а при первом проходе 47/49 (`logs/verify-step26-first-failed.log`;
  кандидат при исправлении verifier’а не менялся).
- Коммит только после независимого CHECK; внешнего refresh до аттестации
  freeze-пары нет.
