# Observation — Step 31: передача ошибки CLR Task через native ABI (#105, fault срез)

Статус документа: DO-свидетельство шага 31 для независимого CHECK
(`105-FAULT-1..3`); вердикт не выносится. Это изолированный прототипный
путь по плану шага; production parser/binder и stage-0 `koltc` не используются
(план прямо разрешает DO выбрать исключение fixture и его представление на ABI).

Критерии — `.pdca/issue-104-105/rv1/plan-step31-boundary.md`
(sha256 `bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63`):
`105-FAULT-1` (фактический Kolt `await` приостанавливается на pending Task и
возвращает управление loop без ожидания/polling; после подтверждения yield
fixture завершает тот же Task исключением; CLR continuation напрямую вызывает
native C ABI trampoline с opaque token, та же frame возобновляется ровно один
раз), `105-FAULT-2` (сгенерированное продолжение получает исход ошибки через
ABI; native caller наблюдает ровно один терминальный fault, отличимый от
success/cancellation, связанный с контролируемым исключением fixture; нет
необработанного managed-исключения через C ABI, падения процесса или ложного
целочисленного результата), `105-FAULT-3` (Task удерживается корнем, данные
ошибки/token/frame действительны до последнего использования; освобождение
ресурсов однократно, без повторного resume/concurrent destroy/использования
retired token; команды/версии/target/exit codes записаны).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `2b7842d99d3b11150af07331fc7fc73db97de8f4`, ветка
`experiment/104-105-native-async`; шаг 30 закрыт (`N=30/r=1/n=1/3`) и принят
только как три управляемых порядка CLR handoff (after/before/inline через
единую cmpxchg claim-точку); шаги 26/27 (контроли), 28 (pending direct path),
29 (миграция только для success completion после yield) и 30 не переоткрываются
и не переписываются. Этот шаг **не переносит доказательство миграции на
fault-путь** и не засчитывает fault при других порядках. Не засчитываются и не
заявляются: отмена, fault до ack/inline, гонки completion/cancellation/release/
destroy, ABA, GC-стресс, метрики, смешанный синхронный прототип. Полный #105
остаётся открытым.

## 1. Протокол fault (что именно сгенерировано)

Компилятор `compiler/kolt_fault_native.py` (sha256
`0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0`) —
наследник принятого компилятора шага 30 (`333996ac…860f786b`, hash-checked
неизменным в runner/verifier). Поддерживаемое подмножество Kolt, привязка
`Reader.ReadAsync(): Task<int>` по descriptor, capability-инференция и
корутинные рампы — как в шаге 30; добавлен ровно один выразительный шаг:
fault-ветка в resume-сегменте перед любым извлечением результата.

Состояние token (88 байт, calloc моста; `bridge/bridge.c` sha256
`e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5`):
как в шаге 30 (+0 child, +8 parent, +16 result, +20 done, +24 claim,
+28 child-done, +32 outcome, +36 acked, +40 origin, +44 resume_count,
+48… probe-поля шага 29), плюс **+72 fault_kind** (0=none/success, 2=faulted;
заменяет reserved-поля шага 30) и **+76 fault_code**.

Представление исхода на ABI (выбор DO): терминальный fault outcome —
`result=-987654321`, `fault_kind=2`, `fault_code=31031`; DEFERRED=`-2147483647`
и RETIRED=`-2147483648` сохранены как сентинелы протокола claim и от fault
отличимы по значению и по полям token. Ни одно значение не совпадает с
success-результатом (`seed+35`, напр. 42) и не является кодом отмены (отмена
в сценарий не входит и fault_kind=3 нигде не присваивается).

Сгенерированный resume-сегмент (pre-lowering IR `build/migrationawait.ll`
sha256 `5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad`;
lowered `a666527ba5e0377091e24697561611aa649bc8ad07d9ef951bd7f2e57f3a7bb4`;
обе — ровно один cmpxchg claim-протокола шага 30):

- `probe_after` (шаг 29: тот же token/childframe, первый в сегменте), затем
  `%isf = call kolt_clr_task_is_faulted(handle)`, ветвление `icmp ne 0`.
- **Success-ветка** (`resume.after_success`): как в шаге 30 — extract результата,
  release handle, `seed+value`, store result (+16), store fault_kind=0 (+72),
  fault_code=0 (+76).
- **Fault-ветка** (`resume.after_fault`): `%code = call
  kolt_clr_task_fault_code(handle)`; release handle; store fault_kind=2 (+72),
  fault_code=%code (+76), result=-987654321 (+16); переход в final_suspend.
  Вычисления `seed+value` нет; `kolt_clr_task_result_i32` в ветке нет
  (verifier проверяет по блокам IR и в lowered IR).

Мост: две новые операции `kolt_clr_task_is_faulted`/`kolt_clr_task_fault_code`
(форвард в managed callbacks, счётчики `bridgeIsFaulted`/`bridgeFaultCode`),
геттеры `kolt_clr_token_fault_kind/fault_code`, trace печатает fault_kind/
fault_code. Claim-протокол шага 30 не изменён: обе entry сначала проверяют
retired-реестр по значению без разыменования, затем seq_cst store своего
флага, fence, единственная internal claim-функция (единственный cmpxchg).

Managed-сторона (`host/Program.cs` sha256
`042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a`):

- `OnFaultCodeCallback` читает только `Task.Status` и `Task.Exception`
  (безопасный геттер сохранённого AggregateException), берёт inner-исключение
  и отображает **только** пару (`System.InvalidOperationException`,
  сообщение содержит `kolt-step31-fixture-fault`) в код `31031`; прочие
  faulted-исключения → `31030`, не-faulted → `0`, missing/decode-error →
  `31039`. Колбэк никогда не бросает: любое исключение декодирования
  перехватывается внутри managed-кода и возвращается как код, поэтому
  managed-исключение не может unwind'иться через C-рамки моста.
- `OnResultCallback` дополнительно охраняется: при `Status==Faulted` печать
  `TASK_RESULT_FAULTED_GUARD` и возврат fault-сентинела без доступа к
  `.Result`; сам доступ к `.Result` обёрнут в try/catch с возвратом того же
  сентинела. В fault-прогонах этот колбэк вообще не вызывается
  (`bridgeResult=0`, `resultExtracts=0` — наблюдаемо в трассах).
- Fixture `fixture-fault/Reader.cs` (sha256
  `102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289`):
  тот же pending TCS (`RunContinuationsAsynchronously`), `FaultPending()`
  делает `TrySetException(new InvalidOperationException(
  "kolt-step31-fixture-fault"))` на **том же** удерживаемом TCS;
  `CompletePending(35)` сохранён для success-регрессии того же бинаря.

Прямой путь: CLR continuation → `@kolt_resume_token`, host loop-owner →
`@kolt_token_ack_yield`; resume выполняет только claim-победитель.
Libuv wakeup, выделенный ожидающий поток для этого await, Kolt scheduler,
синхронное ожидание задачи и polling в маршруте отсутствуют.

## 2. Fault-путь (105-FAULT-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–30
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
   → 3× LOOP_DISPATCH/PROGRESS при Pending/tokenDone=0/claim=0
   → HOST_FAULTING_GATE taskStatusBefore=WaitingForActivation acked=1
   → FaultPending() → HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1
B (pool worker; TCS RunContinuationsAsynchronously):
   CLR_CONTINUATION_ENTER antecedentStatus=Faulted (тот же handle/taskId/token)
   → stage1 → stage6 claim origin=1 → CORO_PROBE_AFTER (тот же frame/token,
     B≠A, A жив) → TASK_FAULT_QUERY status=Faulted
   → TASK_FAULT_EXTRACT innerType=System.InvalidOperationException
     innerMessage=kolt-step31-fixture-fault faultCode=31031
   → release handle → stage2/3, trampoline_result=-987654321
→ reprobe stage9 refused (result=-987654321, claim/resume_count=1)
→ destroys×1 → token release 1/0 → retired stage10×2 (INT_MIN)
→ RESULT=OK mode=fault … exit процесса 0, stderr пуст
```

4 прогона exit 0 (`logs/run-fault-001.log` sha256
`ec43faf43d67d4077a118fd488bca94eb954f6fda57207e288f0164e29c90a26`;
seed7×2, seed0, seed10 — результат fault от seed не зависит и ни в одном
прогоне не равен `seed+35`). Ключевые различения:

- **Ack до fault наблюдаем, а не предполагаем:** `HOST_ACK_RETURN
  ack_result=DEFERRED acked=1 outcome=0 claim=0` стоит строго до
  `HOST_FAULTING_GATE` (порядок проверяют runner, предикат и verifier по
  индексам маркеров); gate печатает `acked=1` и `taskStatusBefore=
  WaitingForActivation`.
- **Тот же Task:** один handle/taskId во всех событиях; continuation входит с
  `antecedentStatus=Faulted` — это статус самого antecedent-Task, а не
  инъекция статуса в native host: fault ставился fixture-методом на том TCS,
  чей Task вернул `ReadAsync` (faultRet=1 — `TrySetException` удался).
- **Исключение не пересекает C ABI:** continuation после возврата trampoline
  печатает `CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-987654321`
  — managed-continuation получила обычное int-значение и продолжила работу;
  unhandled-исключения в stdout/stderr нет, процесс завершился exit 0
  (exit 0 здесь — успех harness-наблюдения; терминальный fault несёт token/
  ABI-значение, а не код завершения процесса и не сигнал падения).
- **Нет ложного int:** `result=-987654321`, `faultKind=2`, `faultCode=31031`;
  `resultExtracts=0`, `bridgeResult=0`, строки `TASK_RESULT_EXTRACT` в
  fault-трассах нет. Один ненулевой/особый код сам по себе доказательством не
  является: привязка идёт через `TASK_FAULT_EXTRACT` (status Faulted +
  innerType/innerMessage fixture-исключения + код) и fault-поля token/IR.

Success-регрессия на том же исполняемом файле и той же библиотеке (режим
`after`, `CompletePending(35)`): 2 прогона exit 0, `result=42/35`,
`faultKind=0 faultCode=0 faultExtracts=0 resultExtracts=1 bridgeFaultCode=0`
— ветвление success/fault в сгенерированном сегменте различаемо на одном
бинаре, а не по разным сборкам.

## 3. Lifetime, claim, retired (105-FAULT-3)

- **Единая точка claim:** как в шаге 30 — обе entry вызывают только
  `@kolt_token_try_claim_resume`; в pre-lowering и lowered IR ровно один
  cmpxchg (verifier считает инструкции, не комментарии). В fault-прогонах
  claim выигрывает completion-путь (origin=1); `resume_count=1`,
  `probe_after seq=1`, stage6 ровно один.
- **Нет повторного входа:** живой reprobe после fault-resume уходит в stage 9
  и возвращает тот же терминальный fault (`second_result=-987654321`), claim/
  resume_count остаются 1 — повторного терминального исхода нет.
- **Владение до последнего использования:** Task rooted `GCHandle` Normal от
  создания в `ReadAsync` до единственного release в fault-сегменте (release
  ровно один раз generated-кодом; вторая проба из host даёт ret=0/Missing);
  fault-данные извлекаются до release; token валиден до release после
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
- **Воспроизводимость:** фактические argv/cwd/exit/UTC — в каждом логе
  `logs/`; версии: dotnet 10.0.401, gcc 11.4.0, LLVM 14.0.0 pinned user-local
  абсолютными путями с записанным `LD_LIBRARY_PATH`; target
  `x86_64-pc-linux-gnu`. Вывод ограничен одним порядком (`ack → fault`)
  на проверенной конфигурации.

## 4. Метаданные, capability, IR (статика)

Три fixture-сборки (completed, pending, fault — тело `ReadAsync` байт-в-байт
то же) и шаг 24 дают одну разрешённую идентичность
`InteropProbe.Reader.ReadAsync(): Task<int>` (TypeRef `Task`1`/
`System.Threading.Tasks`, generic arg I4, static, 0 generic params;
`logs/metadata-blob-compare.log` sha256
`f329b2943ba5650fdc7a61a66af3a4faf212123f44059ced949fb85f4dc7cbce`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шаге 30:
`readValue directAwait/canSuspend=true`, `caller` propagated, `obtainTask`
без suspension. Fault-ветка видна и в pre-lowering, и в lowered IR (§1);
в completed fast-path ветке того же модуля fault-запроса нет
(`fastcompleted faultKind/code/queries=0/0/0/0`), в `obtainTask` его тоже нет.

## 5. Контроли и чувствительность (без fault-кредита)

- **Completed fast path** (exit 0): тот же модуль, completed fixture —
  `result=42`, `claim=0`, `outcome=0`, `acked=0`, `bridgeRegister=0`,
  fault-запросов 0, stage-трасс claim нет (только retired stage10×2 после
  release). По построению без fault-кредита.
- **Task-only obtain** (exit 0): только `read_async`, без
  query/extract/fault/token/claim; после return+GC задача всё ещё pending и
  rooted, release ровно один раз. Без fault-кредита.
- **Fault-предикат** (`fault_predicate31.py` sha256
  `98ff5de9f3130a4ccff52b90e0574abb9fdc4484483967d826c5fa96595659ee`,
  evidence helper): fault-трассы приняты exit 0 под режимом fault;
  after-трасса принята под режимом after; кросс-режимные трассы и
  fastcompleted/obtain отклонены exit 1 (`logs/regression-fault-summary.log`
  sha256 `e9495238828bd8a47c9326aab95a6556d830926cfd8fa00e2fa60362b227e187`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `d3ad2c1520c7ecafeb5e754be77081439e874a0dfda4f0edcc1a2a188a4bf87c`):
  одинаковые argv-пути и fault host, меняется только тело `.kolt`:
  call-вариант (режим fault) `invocations=1 result=-987654321 faultKind=2
  faultCode=31031`, nocall — `invocations=0 bridgeRead=0`, без bridge-входов.
- **Целочисленный срез**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода.

## 6. Сохранённые неудачи

Первый полный прогон runner завершился exit 0 `failures=[]` — сохранённых
неудач runner нет. Первый проход verifier завершился exit 1 (89/91): две
проверки областей host искали методы по имени символа и попадали в объявления
делегатов, а область fault-кодбэка была срезана до метода с
`TASK_FAULT_EXTRACT`; кандидат при этом не менялся. Снимки —
`logs/first-failed/verify-step31-firstpass.log` (89/91) и
`verify-step31-secondpass.log` (90/91). Verifier исправлен (поиск по сигнатуре
метода; область — до следующего метода): финально 91/91 PASS exit 0
(`logs/verify-step31.log` sha256
`d3a207820a3a18d18d72e9c206cc80870f54efbeb26e0d1c7b57640ea2c7ea75`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(протокол в логах runner; caveat из плана сохранён), dotnet SDK 10.0.401,
gcc 11.4.0, python3; точные argv/cwd/exit/UTC — в каждом логе `logs/`.
Context7 (`/websites/learn_microsoft_en-us_dotnet`: `TrySetException`
переводит Task в Faulted; `.Result` на faulted бросает AggregateException)
консультировался до interop-кода; fault-сегмент поэтому не обращается к
`.Result`, а managed-колбэки fault-пути не бросают вообще. Codegraph
консультировался первым по существующим C#-символам (production frontend не
тронут и не является маршрутом; прототипный код под `.pdca/` в индекс не
входит — факты сверены чтением и компилятором). Compatibility:
`logs/compat-step31.log` + `logs/task-start-compat-step31.log` PASS
(backward-compatible; cumulative delta от task-start `a35bd10c…` не выходит
за `.pdca/`). Артефакты шагов 24–30 hash-checked неизменны (runner pins +
verifier §1). Новых внешних зависимостей, provisioning, sudo, загрузок нет;
production/normal-build/existing-tests не изменялись.

**Не заявляется:** fault при порядках до ack или inline; отмена (fault_kind
для отмены не определён и не проверяется); миграция корутины на fault-пути
(continuation-поток B — наблюдаемое следствие claim-протокола шага 30, а не
миграционное доказательство шага 31); гонки completion/cancellation/release/
destroy при конкурентном release; ABA при переиспользовании адреса token вне
описанного предела реестра; GC-поведение во время suspend; произвольный
планировщик CLR вне сценария ack→fault; измерения; смешанный прототип.
Полный #105 остаётся открытым.
