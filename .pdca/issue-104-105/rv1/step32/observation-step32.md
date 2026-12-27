# Observation — Step 32: передача отмены CLR Task через native ABI (#105, cancel срез)

Статус документа: DO-свидетельство шага 32 для независимого CHECK
(`105-CANCEL-1..3`); вердикт не выносится. Это изолированный прототипный
путь по плану шага; production parser/binder и stage-0 `koltc` не используются
(план прямо разрешает DO выбрать способ управляемой отмены и представление
исхода на ABI).

Критерии — `.pdca/issue-104-105/rv1/plan-step32-boundary.md`
(sha256 `df09683732d95ecd4407b898089dc46482d45b4fbd1a14a8007369d74f379e93`):
`105-CANCEL-1` (фактический Kolt `await` приостанавливается на pending Task и
возвращает управление loop без ожидания/polling; после подтверждённого yield
управляемая отмена переводит тот же Task в `Canceled`; CLR continuation
напрямую вызывает native C ABI trampoline с opaque token, после единственного
синхронизированного claim возобновляется та же frame),
`105-CANCEL-2` (сгенерированное продолжение обрабатывает исход отмены;
native caller получает ровно один терминальный `canceled`, различимый от
`fault` и `success`, без успешного целочисленного результата и без managed
unwinding через C ABI), `105-CANCEL-3` (запрос отмены сам по себе не
освобождает Task handle, token или frame; ресурсы действительны до последнего
использования и освобождаются ровно один раз, без повторного resume/
concurrent destroy/использования retired token в проверенном сценарии;
команды/версии/target/exit codes записаны).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `531a2aa4e2dee710e9e758b7106fb40aabcd8e94`, ветка
`experiment/104-105-native-async`; шаг 31 закрыт (`N=31/r=1/n=1/3`) и принят
только как путь подтверждённый yield → Faulted → один native fault;
шаги 26/27 (контроли), 28 (pending direct path), 29 (миграция только для
success completion после yield), 30 (три порядка CLR handoff) и 31
не переоткрываются и не переписываются. Этот шаг **не засчитывает** миграцию
при отмене, гонки completion/cancellation/release/destroy, поздние callback
при teardown, ABA, GC-стресс, измерения или смешанный синхронный прототип.
Однократный release и отказ retired token шага 31 не выдаются за доказательство
общей race- или GC-безопасности. Полный #105 остаётся открытым.

## 1. Протокол cancel (что именно сгенерировано)

Компилятор `compiler/kolt_cancel_native.py` (sha256
`0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232`) —
наследник принятого компилятора шага 31 (`0f5554bc…af1b31a0`, hash-checked
неизменным в runner/verifier). Поддерживаемое подмножество Kolt, привязка
`Reader.ReadAsync(): Task<int>` по descriptor, capability-инференция и
корутинные рампы — как в шаге 31; добавлен ровно один выразительный шаг:
cancel-ветка в resume-сегменте перед fault-веткой и перед любым извлечением
результата. Fault-ветка шага 31 сохранена без изменений и перепроверена
регрессией на том же бинаре/библиотеке (§5).

Состояние token (88 байт, calloc моста; `bridge/bridge.c` sha256
`0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101`):
как в шаге 31 (+0 child, +8 parent, +16 result, +20 done, +24 claim,
+28 child-done, +32 outcome, +36 acked, +40 origin, +44 resume_count,
+48… probe-поля шага 29, +72, +76), плюс **+80 cancel_flag**
(0, кроме cancel-ветки). Поле +72 — outcome-kind: 0=success, 2=faulted,
3=canceled (в bridge trace/getters сохранено имя fault_kind для
success/fault полей; добавлены геттеры outcome_kind/outcome_code с тем же
смещением); +76 — outcome-code (31031 fault, 32031 canceled).

Представление исхода на ABI (выбор DO): терминальный canceled outcome —
`result=-987654322`, `outcome_kind=3`, `outcome_code=32031`,
`cancel_flag=1`; DEFERRED=`-2147483647` и RETIRED=`-2147483648` сохранены как
сентинелы протокола claim и от cancel отличимы по значению и по полям token.
Ни одно значение не совпадает с success-результатом (`seed+35`, напр. 42) и
не совпадает с fault-исходом (`-987654321`/kind 2/code 31031).

Сгенерированный resume-сегмент (pre-lowering IR `build/migrationawait.ll`
sha256 `555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b`;
lowered `dbc61260ee85534f1aa2080b1f028cef11d1731679fb0d2c68744a8e576a9174`;
обе — ровно один cmpxchg claim-протокола шага 30):

- `probe_after` (шаг 29: тот же token/childframe, первый в сегменте), затем
  `%isc = call kolt_clr_task_is_canceled(handle)`, ветвление `icmp ne 0`
  в `resume.after_cancel`, иначе `resume.after_noncancel`.
- **Noncancel-ветка**: сохранённый шаг 31 — `kolt_clr_task_is_faulted`;
  success-ветка как в шаге 31 (`seed+value`, kind/code/flag = 0/0/0),
  fault-ветка как в шаге 31 (fault_code, release, kind=2/code/flag=2/<code>/0,
  result=-987654321, без seed+value и без result-вызова).
- **Cancel-ветка** (`resume.after_cancel`): `%codex = call
  kolt_clr_task_cancel_code(handle)`; release handle; store kind=3 (+72),
  outcome_code=%codex (+76), cancel_flag=1 (+80), result=-987654322 (+16);
  переход в final_suspend. Вычисления `seed+value` нет;
  `kolt_clr_task_result_i32`/`kolt_clr_task_fault_code` в ветке нет
  (verifier проверяет по блокам IR и в lowered IR).

Мост: две новые операции `kolt_clr_task_is_canceled`/`kolt_clr_task_cancel_code`
(форвард в managed callbacks, счётчики `bridgeIsCanceled`/`bridgeCancelCode`),
геттеры `kolt_clr_token_outcome_kind/outcome_code/cancel_flag/cancel_code`,
trace печатает outcome_kind/outcome_code/cancel_flag рядом с fault_kind/
fault_code. Claim-протокол шага 30 не изменён: обе entry сначала проверяют
retired-реестр по значению без разыменования, затем seq_cst store своего
флага, fence, единственная internal claim-функция (единственный cmpxchg).

Managed-сторона (`host/Program.cs` sha256
`057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9`):

- `OnIsCanceledCallback` читает только `Task.Status`/`Task.IsCanceled` и
  никогда не бросает (перехват внутри колбэка, возврат 0).
- `OnCancelCodeCallback` отображает **только** терминальное состояние
  `Status==Canceled && IsCanceled==True` в код `32031`; прочие статусы → `0`,
  missing/decode-error → `32039`. `.Result` и `.Exception` не читаются;
  колбэк никогда не бросает, поэтому managed-исключение не может
  unwind'иться через C-рамки моста.
- `OnResultCallback` дополнительно охраняется: при `Status==Canceled` печать
  `TASK_RESULT_CANCELED_GUARD` и возврат cancel-сентинела без доступа к
  `.Result` (faulted-guard шага 31 сохранён следом). В cancel-прогонах этот
  колбэк вообще не вызывается (`bridgeResult=0`, `resultExtracts=0` —
  наблюдаемо в трассах).
- Fixture `fixture-cancel/Reader.cs` (sha256
  `c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5`):
  тот же pending TCS (`RunContinuationsAsynchronously`) плюс
  `CancellationTokenSource`; на token зарегистрирован callback
  `tcs.TrySetCanceled(cts.Token)`. `RequestCancelPending()` вызывает
  `cts.Cancel()` и возвращает 1 **только если** тот же Task после этого
  наблюдается `IsCanceled`; сама отмена не делает cleanup (освобождение —
  исключительно сгенерированный cancel-сегмент после claim).
  `CompletePending(35)` и `FaultPending()` (тот же fixture-исключение/
  сообщение шага 31) сохранены как контроли того же бинаря.

Прямой путь: CLR continuation → `@kolt_resume_token`, host loop-owner →
`@kolt_token_ack_yield`; resume выполняет только claim-победитель.
Libuv wakeup, выделенный ожидающий поток для этого await, Kolt scheduler,
синхронное ожидание задачи и polling в маршруте отсутствуют.

## 2. Cancel-путь (105-CANCEL-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–31
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
Supervisor спавнит не-pool Thread A и join'ит его. На A generated-корутина
создаёт реальный Task внутри вызова, один запрос `is_completed`
(`completed=False`, queries=1), регистрирует continuation на opaque token,
`probe_before` (внутри корутины, OS TID A, тот же token/child frame) и
suspends; caller возвращает невыполненные handles.

```
A: HOST_YIELD_OBSERVED Pending/outcome=0/acked=0
A: HOST_YIELD_ACK → stage11 → stage5 (ack deferred, outcome ещё нет)
   → HOST_ACK_RETURN acked=1 outcome=0 claim=0
   → 3× LOOP_DISPATCH/PROGRESS при Pending/tokenDone=0/claim=0/bridgeRelease=0
   → HOST_CANCEL_REQUESTING taskStatusBefore=WaitingForActivation
     acked=1 bridgeReleaseBefore=0
   → RequestCancelPending(): CTS.Cancel() (callback синхронно переводит
     тот же TCS в Canceled) → HOST_CANCEL_REQUEST_RETURNED cancelRet=1
     taskStatus=Canceled acked=1 bridgeRelease=0
B (pool worker; TCS RunContinuationsAsynchronously):
   CLR_CONTINUATION_ENTER antecedentStatus=Canceled (тот же handle/taskId/token)
   → stage1 → stage6 claim origin=1 → CORO_PROBE_AFTER (тот же frame/token,
     B≠A, A жив) → TASK_CANCEL_QUERY status=Canceled isCanceled=1
   → TASK_CANCEL_EXTRACT status=Canceled cancelCode=32031
   → release handle → stage2/3, trampoline_result=-987654322
→ reprobe stage9 refused (result=-987654322, claim/resume_count=1)
→ destroys×1 → token release 1/0 → retired stage10×2 (INT_MIN)
→ RESULT=OK mode=cancel … exit процесса 0, stderr пуст
```

4 прогона exit 0 (`logs/run-cancel-001.log` sha256
`8142d41a135218d0b3c393f8f847311e9754c4ea8bf0ca061bc06848fbae1cfd`;
seed7×2, seed0, seed10 — cancel-результат от seed не зависит и ни в одном
прогоне не равен `seed+35`). Ключевые различения:

- **Ack до запроса наблюдаем, а не предполагаем:** `HOST_ACK_RETURN
  ack_result=DEFERRED acked=1 outcome=0 claim=0` стоит строго до
  `HOST_CANCEL_REQUESTING` (порядок проверяют runner, предикат и verifier по
  индексам маркеров); requesting печатает `acked=1`,
  `taskStatusBefore=WaitingForActivation`, `bridgeReleaseBefore=0`.
- **Запрос ≠ исход:** `RequestCancelPending` возвращает 1 только при
  наблюдаемом `IsCanceled` того же Task после `Cancel()` (token-callback
  выполняется синхронно внутри `Cancel()`, см. Context7 в §7);
  `HOST_CANCEL_REQUEST_RETURNED taskStatus=Canceled` — это статус самого
  Task, а не инъекция статуса в native host: отмена ставилась на тот TCS,
  чей Task вернул `ReadAsync`. Дополнительно continuation входит с
  `antecedentStatus=Canceled`, а `TASK_CANCEL_QUERY`/`TASK_CANCEL_EXTRACT`
  читают статус того же handle/taskId. Подтверждение запроса без
  терминального состояния в зачёт не идёт ни в host-Expect, ни в предикате,
  ни в verifier.
- **Исключение не пересекает C ABI:** continuation после возврата trampoline
  печатает `CLR_CONTINUATION_AFTER_TRAMPOLINE
  trampoline_result=-987654322` — managed-continuation получила обычное
  int-значение и продолжила работу; unhandled-исключения в stdout/stderr нет,
  процесс завершился exit 0 (exit 0 здесь — успех harness-наблюдения;
  терминальный cancel несёт token/ABI-значение, а не код завершения процесса
  и не сигнал падения).
- **Нет ложного int:** `result=-987654322`, `outcomeKind=3`,
  `outcomeCode=32031`, `cancelFlag=1`; `resultExtracts=0`, `bridgeResult=0`,
  `faultExtracts=0`, строки `TASK_RESULT_EXTRACT`/`TASK_FAULT_EXTRACT` в
  cancel-трассах нет. Один особый код сам по себе доказательством не является:
  привязка идёт через `TASK_CANCEL_EXTRACT` (status=Canceled +
  isCanceled=True + код) и outcome-поля token/IR.

Различимость на том же compiled-модуле/библиотеке:
fault-регрессия (`FaultHost`, fixture-fault, тот же `libcancelawait.so`):
2 прогона exit 0, `result=-987654321 faultKind=2 faultCode=31031
outcomeKind=2 cancelFlag=0 bridgeIsCanceled=1 bridgeCancelCode=0` —
cancel-запрос в resume-сегменте был отрицательным, fault-ветка сработала как
в шаге 31. Success-регрессия на том же cancel-исполняемом файле (режим
`after`, `CompletePending(35)`): 2 прогона exit 0, `result=42/35`,
`outcomeKind=0 cancelFlag=0 cancelExtracts=0 bridgeIsCanceled=1` — ветвление
success/fault/cancel в сгенерированном сегменте различаемо на одной
библиотеке, а не по разным сборкам.

## 3. Lifetime, claim, retired (105-CANCEL-3)

- **Запрос не освобождает ресурсы:** до gate (3 loop-диспатча при Pending)
  и в `HOST_CANCEL_REQUESTING` наблюдаемо `bridgeRelease=0`, `tokenDone=0`,
  `claim=0`; в трассе первое (и единственное) `BRIDGE_ENTER op=release`
  стоит строго после `TASK_CANCEL_EXTRACT` (indices-предикат runner/
  предиката/verifier), то есть release выполняется только сгенерированным
  cancel-сегментом после извлечения cancel-кода из терминально отменённого
  Task. Fixture-метод отмены не трогает handle/token/frame вообще.
- **Единая точка claim:** как в шаге 30 — обе entry вызывают только
  `@kolt_token_try_claim_resume`; в pre-lowering и lowered IR ровно один
  cmpxchg (verifier считает инструкции, не комментарии). В cancel-прогонах
  claim выигрывает completion-путь (origin=1); `resume_count=1`,
  `probe_after seq=1`, stage6 ровно один.
- **Нет повторного входа:** живой reprobe после cancel-resume уходит в stage 9
  и возвращает тот же терминальный canceled (`second_result=-987654322`),
  claim/resume_count остаются 1 — повторного терминального исхода нет.
- **Владение до последнего использования:** Task rooted `GCHandle` Normal от
  создания в `ReadAsync` до единственного release в cancel-сегменте (release
  ровно один раз generated-кодом; вторая проба из host даёт ret=0/Missing);
  cancel-данные извлекаются до release; token валиден до release после
  destroys; frame жив до destroy на A. Continuation захватывает только opaque
  heap token + значения handle/taskId — указателей в стек A в удерживаемом
  состоянии нет. Destroy child/parent ровно по одному на A после исхода
  (повторы guarded), token release ровно один раз (1 затем 0).
- **Retired token недоступен:** как в шаге 30 — после release обе entry с
  устаревшим указателем спрашивают bridge-реестр по значению без
  разыменования, печатают stage 10 и возвращают `-2147483648`; retired
  claim-снапшот 1 до/после; `CORO_PROBE_AFTER` после release не появляется.
  Предел как в шаге 30: адрес, переиспользованный новым live-token, удаляется
  из retired при создании; общий ABA вне проверенного пути не заявляется.
  Отмена не вводит второго release/destroy-пути: cancel-ветка использует тот
  же единственный release, что и fault/success.
- **Воспроизводимость:** фактические argv/cwd/exit/UTC — в каждом логе
  `logs/`; версии: dotnet 10.0.401, gcc 11.4.0, LLVM 14.0.0 pinned user-local
  абсолютными путями с записанным `LD_LIBRARY_PATH`; target
  `x86_64-pc-linux-gnu`. Вывод ограничен одним порядком (`ack → cancel`)
  на проверенной конфигурации.

## 4. Метаданные, capability, IR (статика)

Четыре fixture-сборки (completed, pending, fault, cancel — тело `ReadAsync`
идентично по декларации) и шаг 24 дают одну разрешённую идентичность
`InteropProbe.Reader.ReadAsync(): Task<int>` (TypeRef `Task`1`/
`System.Threading.Tasks`, generic arg I4, static, 0 generic params;
`logs/metadata-blob-compare.log` sha256
`79596f46c2d26ffed982520c116aee9f19e4d101eeaa7b324b3d42695efc661b`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шаге 31:
`readValue directAwait/canSuspend=true`, `caller` propagated, `obtainTask`
без suspension. Cancel-ветка видна и в pre-lowering, и в lowered IR (§1);
в completed fast-path ветке того же модуля cancel/fault-запросов нет
(`fastcompleted faultKind/code/queries=0/0/0/0 cancelFlag/code/queries=0/0/0/0`),
в `obtainTask` их тоже нет.

## 5. Контроли и чувствительность (без cancel-кредита)

- **Fault-регрессия (тот же lib)** (exit 0 ×2): faultKind=2/code=31031,
  cancel-запрос отрицателен (`bridgeIsCanceled=1`, `bridgeCancelCode=0`),
  ровно один fault-extract. Без cancel-кредита; доказывает различимость и
  сохранность принятого пути шага 31.
- **Success-регрессия (тот же cancel-бинарь)** (exit 0 ×2): `result=42/35`,
  outcomeKind=0, cancelExtracts=0, ровно один result-extract. Без
  cancel-кредита.
- **Completed fast path** (exit 0): тот же модуль, completed fixture —
  `result=42`, `claim=0`, `outcome=0`, `acked=0`, `bridgeRegister=0`,
  fault/cancel-запросов 0, stage-трасс claim нет (только retired stage10×2
  после release). По построению без cancel-кредита.
- **Task-only obtain** (exit 0): только `read_async`, без
  query/extract/fault/cancel/token/claim; после return+GC задача всё ещё
  pending и rooted, release ровно один раз. Без cancel-кредита.
- **Cancel-предикат** (`cancel_predicate32.py` sha256
  `473a12053616e94883dea7f7af5d2dbc1a5061778124c928cbf86d776ebd65c9`,
  evidence helper): cancel-трассы приняты exit 0 под режимом cancel;
  faultreg-трасса принята под fault; after-трасса принята под after;
  кросс-режимные трассы (cancel на after/fault, fault на cancel, after на
  cancel) и fastcompleted/obtain отклонены exit 1
  (`logs/regression-cancel-summary.log` sha256
  `c0ecddec1b7573d23d49c0048aa63b56956da67a10e563457d2670ba95b5dd05`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `8e09511e7913170f00f5f93fd89aa97004905c413aaecdf4ef50dbde01c56b85`):
  одинаковые argv-пути и cancel host, меняется только тело `.kolt`:
  call-вариант (режим cancel) `invocations=1 result=-987654322 outcomeKind=3
  outcomeCode=32031 cancelFlag=1`, nocall — `invocations=0 bridgeRead=0`,
  без bridge-входов.
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода.

## 6. Сохранённые неудачи

Первый полный прогон runner завершился exit 0 `failures=[]` — сохранённых
неудач runner нет. Первый проход verifier завершился exit 1 (131/132):
единственная FAIL — собственная preservation-проверка verifier
(`first-verifier-pass-preserved`: снимка первого прохода ещё не существовало
в момент проверки); кандидат при этом не менялся, все runtime/IR-проверки
первого прохода прошли. Снимок — `logs/first-failed/verify-step32-firstpass.log`
(sha256 `34f7dd092ee07f5ea568f6fb3d4b60b143416085f78b1e2ed12e6396a9c7c575`).
После сохранения снимка verifier перезапущен без изменения кандидата:
финально 132/132 PASS exit 0 (`logs/verify-step32.log` sha256
`86bcaacc624839abe6b393f172c254e75056fce09961929ce772d538137f588e`).
Дополнительно: derivation-адаптеры runner/verifier падали assert'ами на
предварительных текстовых заменах до первого запуска кандидата (неверный
кортеж resolved-тегов, подстрока sensitivity-текста, одиночный `\n` в
генерируемых extra-строках); исправления внесены в сами адаптеры
(`adapt_runner32.py`, `adapt_verify32.py`, `fix_adapt32.py`), runner/verifier
перевыведены из pristine-копий шага 31 — исполняемого кандидата эти падения
не касались, сохранённых run-логгов они не производят.

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(протокол в логах runner; caveat из плана сохранён), dotnet SDK 10.0.401,
gcc 11.4.0, python3; точные argv/cwd/exit/UTC — в каждом логе `logs/`.
Context7 (`/websites/learn_microsoft_en-us_dotnet`: `TrySetCanceled(token)`
переводит Task в Canceled; callback'и CancellationToken выполняются
синхронно — `Cancel()` не возвращается, пока callback не завершился;
`IsCanceled`/`Status` отражают терминальное canceled-состояние)
консультировался до interop-кода; cancel-сегмент поэтому не обращается к
`.Result`, а managed-колбэки cancel-пути не бросают вообще. Codegraph
консультировался первым по существующим C#-символам (production frontend не
тронут и не является маршрутом; прототипный код под `.pdca/` в индекс не
входит — факты сверены чтением и компилятором). Compatibility:
`logs/compat-step32.log` + `logs/task-start-compat-step32.log` PASS
(backward-compatible; cumulative delta от task-start `a35bd10c…` не выходит
за `.pdca/`). Артефакты шагов 24–31 hash-checked неизменны (runner pins +
verifier §1). Новых внешних зависимостей, provisioning, sudo, загрузок нет;
production/normal-build/existing-tests не изменялись.

**Не заявляется:** миграция корутины при отмене (continuation-поток B —
наблюдаемое следствие claim-протокола шага 30, а не миграционное
доказательство шага 32); cancel до ack или inline; гонки completion/
cancellation/release/destroy при конкурентном release; поздние callback при
teardown; ABA при переиспользовании адреса token вне описанного предела
реестра; GC-поведение во время suspend (root только `GCHandle` Normal, как
в шагах 28–31); произвольный планировщик CLR вне сценария ack→cancel;
измерения; смешанный прототип. Полный #105 остаётся открытым.
