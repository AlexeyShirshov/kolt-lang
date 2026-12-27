# Observation — Step 29: принудительная миграция той же Kolt-корутины A→B (#105, migration срез)

Статус документа: DO-свидетельство шага 29 для независимого CHECK
(`105-MIGRATION-1..4`); вердикт не выносится. Это изолированный прототипный
путь по плану шага; production parser/binder и stage-0 `koltc` не используются
(план прямо разрешает DO выбрать изолированный путь связывания и границу).

Критерии — `.pdca/issue-104-105/rv1/plan-step29-boundary.md`
(sha256 `707eaa86dab00aa238a8e5e14bae65c186f9533330b4dc7033d78b9c9e5e532c`):
`105-MIGRATION-1` (реальный `Task<int>` принудительно pending при входе в
`await` на A; completion только после подтверждения native caller'ом, что
корутина уступила управление; resume намеренно на отличном B, пока A жив),
`105-MIGRATION-2` (внутри той же сгенерированной корутины непосредственно до
и после `await` записаны фактические OS TIDs, различие подтверждено; обе
записи связаны с одним coroutine ID и той же frame),
`105-MIGRATION-3` (продолжение на B использует сохранённое `seed=7` и
результат того же Task `35`, нативному вызывающему ровно один результат `42`),
`105-MIGRATION-4` (передача владения синхронизирована: нет concurrent
resume/destroy, cleanup однократен; resume напрямую managed Task
continuation → native C ABI trampoline с opaque token без libuv wakeup для
этого await, выделенного ожидающего потока или Kolt scheduler; loop-affine
работа на владельце loop).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04`, ветка
`experiment/104-105-native-async`; шаг 28 закрыт (`N=28/r=1/n=2/3`, принят
только pending await + loop dispatch срез; отличающийся TID CLR continuation
и результат `42` там явно НЕ являлись доказательством миграции) и не
переоткрывается; шаги 24–27 не переоткрываются. Не засчитываются этим шагом:
раннее и inline completion, гонки completion/cancellation/release/destroy,
ошибки, отмена, GC-стресс, измерения и смешанный синхронный прототип. Полный
#105 остаётся открытым.

## 1. Маршрут (что именно исполняется)

Исходник Kolt — тот же текст, что принят в шагах 27/28
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`):
`readValue(seed)` получает `Reader.ReadAsync()`, делает `task.await()`,
возвращает `seed + value`; `caller(seed)` — whole-return tail call;
`obtainTask()` — Task-only форма. Компилятор
`compiler/kolt_migration_native.py` (sha256
`e15b1a75a5f163d9d3776e7bf9d90a9ac51ba8187132f74b944b104c599a9306`) —
наследник принятого компилятора шага 28 (`eec333fc…3387`, hash-checked
неизменным в runner/verifier) с двумя добавленными вызовами проб OS-потока
изнутри сгенерированной корутины; мост `bridge/bridge.c` (sha256
`522e6f07…9d9d`) расширяет opaque token полями проб и экспортирует
`kolt_clr_coro_probe_before/after`, `kolt_clr_set_a_tid` и геттеры.

```
supervisor main thread (MigrationPendingHost, C#)
  │  SUPERVISOR_START mode=migration; spawn Thread "loop-owner-A" (Thread A, не pool); Join(30s)
  ▼
loop-owner thread A (тот же процесс, Main рекурсивно на A)
  │  THREAD_A_ENTER osTid=<A>; HOST_A_TID_REGISTERED a_tid=<A>        (bridge g_a_tid)
  │  HOST_CALLING_GENERATED caller seed=7 (thread A)
  ▼
generated @caller.coro → @readValue.coro (A)
  │  coro.begin; store child frame -> token+0; read_async (pending, gate held);
  │  is_completed query == 0 (ровно один запрос)
  │  register_continuation(task, token)  ── managed ContinueWith(token, ExecuteSynchronously, TaskScheduler.Default)
  │  call @kolt_clr_coro_probe_before(token)          ← ВНУТРИ корутины, непосредственно перед suspend:
  │      CORO_PROBE_BEFORE token=… childframe=<F> tid=<A> seq=1 a_tid=<A> match_a=1
  │  coro.suspend → return handles на A (HOST_AFTER_YIELD_RETURN, parentDone=0, taskState=Pending)
  ▼
thread A: HOST_YIELD_OBSERVED (+ CORO_PROBE_BEFORE_OBSERVED: beforeTid=<A>, seq=1, tokenChild=<F>),
  HOST_YIELD_ACK, LOOP_DISPATCH_EXECUTED x3 + LOOP_PROGRESS x3 (taskState=Pending, tokenDone=0, claim=0, A)
  │  HOST_COMPLETING_GATE: Reader.CompletePending(35) — только после ack и loop work
  ▼
CLR continuation на существующем threadpool worker B (TCS RunContinuationsAsynchronously:
  completion никогда не выполняет continuation inline на вызывающем A; TaskScheduler.Default)
  │  CLR_CONTINUATION_ENTER osTid=<B>; THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True
  │  call exported @kolt_resume_token(token)          (прямой managed→native C ABI вызов)
  ▼
generated @kolt_resume_token (B): trace stage=1 (osTid=<B>); claim token+24: 0→1
  │  coro.resume(child frame <F>) → @readValue.coro.resume (B):
  │      call @kolt_clr_coro_probe_after(token)       ← ПЕРВОЕ действие после входа в resume:
  │        CORO_PROBE_AFTER token=… childframe=<F> tid=<B> seq=1 a_tid=<A> a_alive=1 distinct=1
  │          (a_alive: access("/proc/<pid>/task/<A>") в момент пробы, внутри resume)
  │      result_i32 (35, тот же rooted handle) → release → add seed.reload(frame),35 → store token+16 → final suspend
  │  trace stage=2; coro.resume(parent) → done=1; trace stage=3; return 42
  ▼
CLR_CONTINUATION_AFTER_TRAMPOLINE result=42; thread A просыпается (HOST_OUTCOME_WAIT signaled,
  A всё это время жив: блокировался в Wait до сигнала, продолжал loop до gate),
  HOST_RESUME_OBSERVED + CORO_PROBE_AFTER_OBSERVED (beforeTid=<A> afterTid=<B> distinct,
  afterTid==continuationOsTid, tokenChildNow=<F>), trampoline reprobe на A (stage=9 refused, claim=1),
  HOST_DESTROY_CHILD/PARENT ровно один раз на A, TOKEN_RELEASE 1 затем 0 на A,
  HOST_RELEASE_PROBE (handle освобождён generated-кодом в resume: second=0 Missing)
  → RESULT=OK mode=migration result=42 … aTid=<A> beforeTid=<A> afterTid=<B>
    probeBeforeSeq=1 probeAfterSeq=1 aAliveAtAfter=1 aAliveAtContinuationEnter=1
  ▼
SUPERVISOR_JOINED joined=True innerExit=0
```

Канонические числа второго (принятого к предъявлению) прогона: `seed=7` x3,
`seed=0`, `seed=10` — все exit 0; например run-001 (sha256
`a0cfe9ad…51c6`): A=384023, B=384024, frame и token одинаковы в обеих пробах,
`result=42`. Остальные прогоны: 384047→384055, 384071→384072, 384083→384084,
384095→384096 (`logs/migration-summary.log` sha256 `f339b53f…6c37`, все
`order_ok=True` в смысле runner `ok_order and ok_mig`, `loop_pending_ok=True`).

Ключевые анти-подстановочные свойства:

- **TID снят внутри той же корутины, а не в callback’е хоста.** Пробы —
  вызовы bridge из тела `@readValue.coro`: `probe_before` стоит в
  pre-lowering IR между `register_continuation` и `coro.suspend`
  (последний вызов перед suspend-точкой), `probe_after` — первой
  инструкцией сегмента `resume.after_suspend`, до извлечения результата.
  Обе пробы читают frame-указатель, который сама корутина записала в
  token+0 при `coro.begin`; совпадение `childframe` и `token` в обеих
  строках — корреляция по одной frame. Callback хоста на B
  (`CLR_CONTINUATION_ENTER`) лишь дополнительно сверяется с `afterTid`.
- **B отличен от A по построению, а не случайно.** Fixture Task создан с
  `TaskCreationOptions.RunContinuationsAsynchronously` (Context7
  `/dotnet/docs` консультировался до написания кода: такой TCS не запускает
  продолжения синхронно на потоке, завершающем задачу), continuation
  зарегистрирован на `TaskScheduler.Default`, A — выделенный `Thread`
  loop-owner (не threadpool worker), выполняющий loop work и затем
  блокирующийся в ожидании исхода. Inline на A невозможно; наблюдаемо
  `afterTid == continuation osTid != beforeTid == aTid` во всех 5 прогонах.
- **Completion удерживается до подтверждённого yield.** `Reader` вызывается
  только из generated-вызова (счётчик 0 до и после регистрации callback’ов,
  1 внутри); gate открывается строго после `HOST_YIELD_ACK` и трёх
  loop-диспатчей при `taskState=Pending, tokenDone=0, claim=0,
  continuationEnter=0`. До gate continuation не входит (`continuationEnter=0`
  во всех LOOP_PROGRESS).
- **A жив в момент resume — двумя независимыми наблюдениями.** (1)
  `probe_after` внутри resume на B проверяет `/proc/<pid>/task/<A>` в тот же
  момент и печатает `a_alive=1`. (2) Managed continuation на B до вызова
  trampoline печатает `THREAD_A_ALIVE_AT_CONTINUATION_ENTER … True`
  (`Thread.IsAlive` объекта A). A завершается только после сигнала исхода и
  cleanup, supervisor join — после этого.

## 2. Выходные данные и lifetime (105-MIGRATION-3, 105-MIGRATION-4)

- `seed=7` сохранён до suspension в frame (lowered IR: spill/reload слота
  seed в `@readValue.coro.resume`; verifier проверяет `add i32 %seed` в обоих
  сегментах), результат извлечён из того же rooted handle после completion
  (ровно один `TASK_RESULT_EXTRACT … result=35`, `completed_before_extract=True`),
  сумма на B записана в token+16 тем же generated-кодом, trampoline вернул
  `42` managed continuation, native caller (host на A) наблюдал
  `tokenResult=42` ровно один раз. `seed=0 → 35`, `seed=10 → 45` теми же
  прогонами.
- **Claim ровно один:** token+24 claim 0→1 в trampoline; повторный вход
  (`HOST_TRAMPOLINE_REPROBE` на A) уходит в stage 9 refused, claim остаётся
  1, resume повторно не выполняется (counts resume-сегмента не растут).
- **Нет concurrent resume/destroy:** destroy выполняется только на A после
  `HOST_OUTCOME_WAIT signaled` и после того, как continuation вернул
  trampoline под сигналом; повторы destroy guarded (`second=guarded`).
  Token отпускается на A ровно один раз (`ret=1` затем `0`), handle Task —
  ровно один раз generated-кодом внутри resume (probe второго release:
  `ret=0/Missing`). Frame и token: frame в malloc-памяти coro-alloc, token
  в `calloc` bridge; оба прочитаны/записаны последний раз до destroys/release
  на A.
- **A-stack/thread-affine указатели исключены из удерживаемого состояния:**
  через suspend живут только (a) значения, спуленные lowering’ом в heap
  frame корутины (seed, task handle id), (b) heap token (calloc),
  (c) managed rooted `GCHandle` в host-таблице под тем же handle id.
  Managed continuation захватывает только opaque `IntPtr token` (heap),
  `long handle`, `int taskId` — никаких ссылок на стек A, локальных
  переменных A или affine-ресурсов loop. Loop-affine операции (yield ack,
  loop-диспатчи, gate, destroys, token release, reprobe) остаются на A;
  на B выполняется только продолжение самой корутины (извлечение результата
  Task законно: задача уже завершена, чтение результата не требует loop owner).
- **Resume-путь прямой:** managed `ContinueWith` → вызов экспортированного
  `@kolt_resume_token` (C ABI) → `coro.resume`. Libuv wakeup, выделенный
  ожидающий поток и Kolt scheduler в маршруте отсутствуют (supervisor —
  только join A после исхода; B — существующий CLR threadpool worker,
  исполняющий зарегистрированное продолжение, не поток, ожидающий этот await;
  A блокируется только как loop owner, наблюдающий исход после gate).
  Bridge не содержит CLR-вызовов и логики тела корутины (проверено verifier’ом).

## 3. Метаданные, capability, IR (статика)

Fixture-ы байт-в-байт преемники шагов 27/28 (pending `534d95e8…bf91`, completed
`7220b2e2…90c3`); инспектор на `System.Reflection.Metadata` подтверждает одну
разрешённую идентичность `InteropProbe.Reader.ReadAsync(): Task<int>`
(TypeRef `Task`1`/`System.Threading.Tasks`, generic arg I4, static, 0 generic
params) во всех трёх сборках (`logs/metadata-blob-compare.log` sha256
`213ae578…4520`, `all_resolved_equal=True`). Descriptor — тот же, что в шаге 28
(`222b103a…1308`); без него или с поддельным компиляция отклоняется exit 1.

Capability из исходника: `readValue directAwait/canSuspend=true`, `caller`
propagated, `obtainTask` без suspension. Pre-lowering IR
`build/migrationawait.ll` (sha256 `f536acce…b5f6`): пробы объявлены и стоят
в `@readValue.coro` в позициях §1 (verifier `ir-step29-probes-inside-coroutine`);
lowered IR (sha256 `5f3fefb2…e958`) сохраняет оба вызова и извлекает outlined
`.resume/.destroy/.cleanup` обеих фреймов. В completed fast-path ветке того же
модуля проб нет (вызываются только в pending-ветке и resume-сегменте), в
`obtainTask` проб нет.

## 4. Контроли и чувствительность (без миграционного кредита)

- **Completed fast path** (`run-fastcompleted-001.log` sha256 `c6d2ce36…51c6`,
  exit 0): тот же модуль, completed fixture — `result=42`, `claim=0`,
  `bridgeRegister=0`, ни одного `CORO_PROBE`. По построению без миграции.
- **Task-only obtain** (exit 0): только `read_async`, без query/extract/token
  и без проб; после return+GC задача всё ещё pending и rooted, release ровно
  один раз. Без миграционного кредита.
- **Same-executable предикат** (`migration_predicate29.py` sha256
  `d850d31b…ed6`, evidence helper, не поставка): один предикат без флага
  режима применяется неизменным к трассам — миграционные x5 exit 0 PASS
  (с привязкой A→B TID, frame, token), fastcompleted/obtain/nocall exit 1 FAIL
  именно `missing required in-coroutine probes: before=0 after=0`, хотя
  fastcompleted печатает тот же `42` (`logs/regression-migration-summary.log`
  sha256 `5a9872e9…20b4`, покейсовые логи `logs/regression-*.log` с argv/UTC/
  exit/хешами). Это закрывает урок шага 28: вывод миграции не следует из
  результата или TID одного continuation.
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256 `64be8914…c920`):
  одинаковые argv-пути и host-бинарник, меняется только тело `.kolt`:
  call-вариант `migration invocations=1 bridgeRead=1 result=42`, nocall —
  `RESULT=OK_NO_CALL invocations=0 bridgeRead=0`, без bridge-входов.
  Оговорка: режим хоста различается (`migration` сопровождается корутинным
  входом, `nocall` — обычным `caller`), как в принятых шагах 27/28; это не
  runtime-контроль с единственной переменной, а проверка, что без Reader-вызова
  в теле bridge недостижим.
- **Целочисленный срез** тем же компилятором: v1 `(7,5)/(0,0)=19/-7`,
  v2 `51/11` (`logs/int-summary.log` sha256 `27eb9bdd…7d1b`). **10
  unsupported/binding проб** exit 1 без вывода (`logs/unsupported-summary.log`
  sha256 `e406acc7…5c4`).

## 5. Сохранённые неудачи

Первый полный прогон runner завершился exit 1: все 5 миграционных прогонов
были exit 0 с верными A→B TID и `42`, но runner `order_ok=False` из-за
неверного порядка двух маркеров в самом runner (`CORO_PROBE_BEFORE_OBSERVED`
перед `HOST_YIELD_OBSERVED` в списке меток, а в трассе — наоборот); кандидат
(compiler/bridge/host/lib) при этом не менялся. Снимок первого прогона —
`logs/first-failed/migration-summary-firstpass.log` + `run-migration-001.log`.
Первые проходы verifier (exit 1) фиксировали только дефекты verifier’а
(`NameError` порядка определений; неверная строка payload loop-work —
хост по-прежнему печатает `kolt-step28-unrelated-work`; порядок маркеров
`parentDone`) — кандидат неизменён; снимки — `logs/first-failed/verify-*`.
Финальные числа получены перезапуском runner (exit 0, failures=[]) и verifier
(149/149 PASS, `logs/verify-step29.log` sha256 `49228ed9…96b6`) без изменения
кандидата после первого запуска.

## 6. Среда и совместимость

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(протокол в логах runner), dotnet SDK 10.0.401, gcc 11.4.0, python3; точные
argv/cwd/exit/UTC — в каждом логе `logs/`. Context7 (`/dotnet/docs`:
`RunContinuationsAsynchronously`, `TaskScheduler.Default`) консультировался до
interop-кода; codegraph консультировался по существующим C#-символам
(production frontend не тронут и не является маршрутом). Compatibility:
`logs/compat-step29.log` + `logs/task-start-compat-step29.log` PASS
(backward-compatible, изменения только под `.pdca/`; cumulative delta от
task-start `a35bd10c…` не выходит за `.pdca/`). Артефакты шагов 24–28
hash-checked неизменны (runner pins + verifier §1). Новых внешних зависимостей,
provisioning, sudo, загрузок нет; production/normal-build/existing-tests не
изменялись.

## 7. Границы (не заявляется)

Проверен ровно один сценарий принудительной миграции: completion удерживается
gate’ом до подтверждённого yield, continuation асинхронна по построению TCS.
Раннее/inline completion (регистрация на уже завершённой или завершающейся
задаче), гонки completion/cancellation/release/destroy, отмена/ошибки задачи,
GC-поведение во время suspend, повторное использование фреймов после миграции,
потоковая безопасность вне этого сценария и любые измерения не проверялись и
не заявляются. Утверждение «B отличен от A» опирается на наблюдаемые OS TID в
пробах и на свойство `RunContinuationsAsynchronously` + не-pool потоки A;
произвольный планировщик CLR вне этого сценария не доказывается. Полный #105
остаётся открытым.
