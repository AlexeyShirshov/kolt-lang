# Observation — Step 61: async fault сохраняется при сбое чтения диагностики (#105, срез 105-ASYNC-DIAG)

Статус документа: DO-свидетельство шага 61 для независимого CHECK
(`105-ASYNC-DIAG-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step61-boundary.md`
(sha256 `455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214`):
`105-ASYNC-DIAG-1` (фактический Kolt `await` приостанавливается на
pending Task; после подтверждённого yield тот же Task переходит в
`Faulted` с контролируемым исключением, чей accessor `Message`
выбрасывает; исходник, generated IR, fixture и события запуска
связывают Task, frame, yield и фактический `Faulted`),
`105-ASYNC-DIAG-2` (реальный managed continuation напрямую вызывает
native C ABI trampoline с opaque token; после единственного
синхронизированного claim та же сгенерированная frame возобновляется
один раз; native caller получает ровно один `fault`, относящийся к
исходному Task, без ложного success/cancellation/managed unwinding
через ABI; извлечение диагностики защищено или не зависит от
проблемного accessor; свидетельство различает перехваченный сбой
чтения `Message` и намеренный отказ читать его),
`105-ASYNC-DIAG-3` (Task handle, token, frame и удерживаемые данные
ошибки действительны до последнего использования; ресурсы
освобождаются однократно, без повторного resume или retired token в
этом порядке; команды/версии/target/exit codes записаны).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `0581d61c0bc48ada74bfc9733b536a8ae54c5013`, ветка
`experiment/104-105-native-async`; шаг 60 закрыт (`N=60/r=1/n=1/3`) и
принят только как teardown-wins при перекрытии с forced GC. Шаг 31
уже подтвердил один async-путь `yield → Faulted → native fault`, а
шаг 58 защитил чтение `Message` на синхронной границе — разные
свидетельства; ни одно не подтверждает async-доставку при сбое
диагностики, что и проверяется впервые здесь. Приёмка A→B остаётся
за порядком шага 29 после подтверждённого yield и не переносится на
`before` или `inline`. Не заявляются: другие async-порядки, миграция
на fault-пути, произвольные диагностические accessor
(`StackTrace`/`ToString` и т. п.), конкурентный ABA, общая
безопасность cleanup при forced GC, измерения и смешанный прототип.
Полный #105 остаётся открытым.

## 1. Протокол без изменений + дельта шага (fixture и защищённое чтение)

Компилятор `compiler/kolt_fault_native.py` (sha256
`0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0`) и
мост `bridge/bridge.c` (sha256
`e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5`) —
байт-в-байт принятые артефакты шага 31 (hash-checked в runner/verifier
пинами step31): тот же generated resume-сегмент (pre-lowering IR
`build/migrationawait.ll` sha256
`5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad`,
совпадает с шагом 31), fault-ветка перед извлечением результата,
терминальный fault `result=-987654321`, `fault_kind=2`, единственный
`cmpxchg` claim-протокола. Представление кода шага 61 — выбор
managed-стороны моста (как в шаге 31): нормальный fixture-fault →
31031; исключение с бросающим getter'ом `Message`, перехваченным при
защищённом чтении и привязанным по типу исходного исключения → 31061
(новый код именно этого среза, отличен от 31031/31030/31039).

Fixture `fixture-faultdiag/Reader.cs` (sha256
`92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a`,
дельта — `adapt_fixture61.py`): декларация
`Reader.ReadAsync(): Task<int>` и метаданные байт-в-байт как у
принятых fixture (resolved identity сверена runner/verifier);
`CompletePending(35)` и `FaultPending()` (обычный
`InvalidOperationException("kolt-step31-fixture-fault")`) сохранены;
добавлены `InteropProbe.BadMessageException` — обычное managed-
исключение с `override Message`, чей getter при фактическом чтении
печатает `DIAG_MESSAGE_GETTER_ATTEMPT secondThrowType=...` и бросает
второе обычное исключение `System.InvalidOperationException`
(`second-exception-from-Message-getter-step61-diag`) — и контроль
`FaultPendingBadMessage()` (`TrySetException(new BadMessageException())`
на том же удерживаемом TCS с `RunContinuationsAsynchronously`). Сама
fixture `Message` никогда не читает.

Host `host/Program.cs` (sha256
`76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d`,
дельта — `adapt_host61.py` на принятом host шага 31):

- Новый pending-режим `faultdiag`: тот же порядок (ack yield → loop
  диспатчи → gate), но gate вызывает `FaultPendingBadMessage()`.
- `OnFaultCodeCallback` читает `inner.Message` **только внутри
  локального try/catch**: при броске ставит
  `innerMessage="<message-getter-threw>"`, `messageDiag="caught-threw"`,
  сохраняет тип и (защищённо) сообщение второго исключения и маппит
  пару (тип `InteropProbe.BadMessageException` + `caught-threw`) в
  код 31061 по типу **исходного** исключения. Незащищённого чтения
  `Message` в колбэке нет (verifier проверяет регион метода и порядок
  try до `TASK_FAULT_EXTRACT`); внешний catch колбэка по-прежнему
  возвращает 31039 только при прочих сбоях декодирования и никогда не
  бросает через C-рамки моста. Нормальный путь не изменён: обычное
  исключение даёт `messageDiag=ok` и код 31031.
- Привязка «getter действительно выбросил на async-пути», а не
  «решили не читать»: строка `DIAG_MESSAGE_GETTER_ATTEMPT` печатается
  **изнутри** getter'а при его вызове (ровно один раз в faultdiag-
  трассах, на managed-потоке continuation; verifier сверяет `thread`
  с `CLR_CONTINUATION_ENTER` и порядок
  `CORO_PROBE_AFTER < DIAG_MESSAGE_GETTER_ATTEMPT < TASK_FAULT_EXTRACT`).
- Ожидания faultdiag-режима в host: kind=2/code=31061, extracts=1,
  type/message/diag/second поля как в §2, result extracts 0.

Прямой путь: CLR continuation → `@kolt_resume_token`, host loop-owner
→ `@kolt_token_ack_yield`; resume выполняет только claim-победитель.
Libuv wakeup, выделенный ожидающий поток для await, Kolt scheduler,
синхронное ожидание и polling в маршруте отсутствуют.

## 2. Faultdiag-путь (105-ASYNC-DIAG-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–31
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
Supervisor спавнит не-pool Thread A и join'ит его. На A generated-
корутина создаёт реальный Task, один запрос `is_completed`
(`completed=False`, queries=1), регистрирует continuation на opaque
token, `probe_before` (внутри корутины, OS TID A, тот же
token/child frame) и suspends; caller возвращает невыполненные handles.

```
A: HOST_YIELD_OBSERVED Pending/outcome=0/acked=0
A: HOST_YIELD_ACK → stage11 → stage5 (ack deferred, outcome ещё нет)
   → HOST_ACK_RETURN acked=1 outcome=0 claim=0
   → 3× LOOP_DISPATCH/PROGRESS при Pending/tokenDone=0/claim=0
   → HOST_FAULTING_GATE taskStatusBefore=WaitingForActivation acked=1
   → FaultPendingBadMessage() → HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1
B (pool worker; TCS RunContinuationsAsynchronously):
   CLR_CONTINUATION_ENTER antecedentStatus=Faulted (тот же handle/taskId/token)
   → stage1 → stage6 claim origin=1 → CORO_PROBE_AFTER (тот же frame/token, B≠A, A жив)
   → TASK_FAULT_QUERY status=Faulted
   → DIAG_MESSAGE_GETTER_ATTEMPT (getter вызван на B и бросил второе исключение)
   → TASK_FAULT_EXTRACT status=Faulted innerType=InteropProbe.BadMessageException
     innerMessage=<message-getter-threw> messageDiag=caught-threw
     secondType=System.InvalidOperationException
     secondMessage=second-exception-from-Message-getter-step61-diag faultCode=31061
   → release handle → stage2/3, trampoline_result=-987654321
→ reprobe stage9 refused (result=-987654321, claim/resume_count=1)
→ destroys×1 → token release 1/0 → retired stage10×2 (INT_MIN)
→ RESULT=OK mode=faultdiag … exit процесса 0, stderr пуст
```

3 прогона exit 0: `logs/run-faultdiag-001.log` (sha256
`1a0b73423433841a01979a05254d27bb7f413606fac5efea954d2fee0543b328`,
seed7), `run-faultdiag-002.log` (sha256
`53f7c3a1308fc5db3f384cabc21729fb8bd11f80a15785ba8d5161c156929d46`,
seed7), `run-faultdiag-seed0.log` (sha256
`e557e0d7ec81c3b81c7bef40145dbd5f89207e0fae60b931363dfb0d088ec48c`) —
результат fault от seed не зависит. Ключевые различения:

- **Ack до fault наблюдаем:** `HOST_ACK_RETURN ack_result=DEFERRED
  acked=1 outcome=0 claim=0` строго до `HOST_FAULTING_GATE`; gate
  печатает `acked=1`, `taskStatusBefore=WaitingForActivation`, а после
  — `faultRet=1 taskStatus=Faulted` того же handle (порядок проверяют
  runner, предикат и verifier по индексам маркеров).
- **Тот же Task, фактический Faulted:** один handle/taskId во всех
  событиях; `CLR_CONTINUATION_ENTER antecedentStatus=Faulted` — статус
  самого antecedent-Task; fault ставился fixture-методом на том TCS,
  чей Task вернул `ReadAsync`. Никакой инъекции native-статуса нет:
  ветка fault в generated IR выбирается по `TASK_FAULT_QUERY
  status=Faulted` реального Task.
- **Getter выбросил именно на async-пути и был перехвачен:**
  `DIAG_MESSAGE_GETTER_ATTEMPT` ровно один раз, между
  `CORO_PROBE_AFTER` и `TASK_FAULT_EXTRACT`, на потоке continuation;
  `TASK_FAULT_EXTRACT` несёт `messageDiag=caught-threw`,
  `innerMessage=<message-getter-threw>` и идентичность второго
  исключения. Это отличает перехваченный сбой чтения от намеренного
  решения не читать (в этом случае маркера попытки не было бы).
- **Сбой диагностики не подменил исход:** ровно один терминальный
  `fault` — `result=-987654321 faultKind=2 faultCode=31061`,
  faultExtracts=1, resultExtracts=0 (`bridgeResult=0`, строки
  `TASK_RESULT_EXTRACT` нет), claim/resume_count=1, один stage6.
  Код 31061 связан с типом исходного исключения и фактом перехвата, а
  не с чтением его сообщения и не с кодом успеха/отмены.
- **Исключение не пересекает C ABI:** после возврата trampoline
  continuation печатает `CLR_CONTINUATION_AFTER_TRAMPOLINE
  trampoline_result=-987654321` и завершается штатно; unhandled-
  исключений в stdout/stderr нет, процесс exit 0 (успех наблюдения;
  терминальный fault несёт token/ABI-значение).

Plain-fault регрессия на том же исполняемом файле и той же библиотеке
(режим `fault`, `FaultPending()`): 2 прогона exit 0, code 31031,
`faultMessageDiag=ok`, строки getter-попытки нет — ветвление
диагностики различимо на одном бинаре. Success-регрессия (режим
`after`): 2 прогона exit 0, `result=42/35`, `faultKind=0`.

## 3. Lifetime, claim, retired (105-ASYNC-DIAG-3)

Как в принятом шаге 31, без изменений протокола: единая
claim-точка (один `cmpxchg` в pre-lowering и lowered IR — verifier
считает инструкции), `resume_count=1`, `probe_after seq=1`, stage6
ровно один; живой reprobe уходит в stage 9 с тем же терминальным
fault, claim/resume_count остаются 1; Task rooted `GCHandle` до
единственного release в fault-сегменте (данные ошибки извлекаются до
release; вторая проба из host даёт ret=0/Missing); faultdiag-данные
(тип исходного исключения, diag-статус, второе исключение) извлечены
callback'ом до release handle и до возврата кода в generated сегмент;
token валиден до release после destroys на A; destroy child/parent
ровно по одному (повторы guarded), token release ровно один раз
(1 затем 0); после release обе entry по устаревшему указателю
отказываются retired-реестром моста по значению (stage10×2,
`retiredClaim=1` до/после, INT_MIN). В faultdiag-трассах все счётчики
RESULT связаны с той же операцией (handle/taskId/token/child/parent
и TID'ы A/B), cleanup наблюдается до выхода процесса
(`SUPERVISOR_JOINED`).

## 4. Метаданные, capability, IR (статика)

Три fixture-сборки (completed, pending, faultdiag — тело `ReadAsync`
байт-в-байт то же) и шаг 24 дают одну разрешённую идентичность
`InteropProbe.Reader.ReadAsync(): Task<int>` (TypeRef
`Task`1`/`System.Threading.Tasks`, generic arg I4, static, 0 generic
params; `logs/metadata-blob-compare.log` sha256
`0b359475ea88188c67580ad3346809b3c7a0bec0521f1a79d67cefbfdc3d36a5`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шаге 31
(`build/faultawait-capability.json` sha256
`e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b`).
Fault-ветка видна в pre-lowering и lowered IR (§1), в completed
fast-path того же модуля fault-запроса нет, в `obtainTask` его тоже нет.

## 5. Контроли и чувствительность (без diag-кредита)

- **Faultdiag-предикат** (`diag_predicate61.py` sha256
  `c8a4fb2c68d3f87245c8633ce5a803051aca0e487d622754a41c85838f6db3ec`):
  faultdiag-трассы приняты exit 0 только под режимом faultdiag;
  plain-fault — только под fault; after — только под after;
  кросс-режимные трассы и fastcompleted/obtain отклонены exit 1
  (4 accept / 6 reject;
  `logs/regression-fault-summary.log` sha256
  `0fe35b30f5e2ac2d20834de1d32fedb5056a1f7a4dbec7a74062c5df2bd94316`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `f815eff8783eba9b6f73e71f223828a5b4f3f84b3f99340ccc31661f0552bd4a`):
  одинаковые argv-пути и host, меняется только тело `.kolt`:
  call-вариант (режим faultdiag) `invocations=1 result=-987654321
  faultKind=2 faultCode=31061`, nocall — `invocations=0 bridgeRead=0`.
- **Completed fast path / Task-only obtain** (exit 0) — без
  diag/fault-кредита, как в шаге 31.
- **Integer slice**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода.

## 6. Сохранённые неудачи

- **Runner**: первый и единственный проход exit 0, `failures=[]`.
- **Verifier, первый проход**: exit 1, 98/99. Единственный отказ —
  `first-verifier-pass-preserved` (снимок первого прохода ещё не
  существовал до этого прогона) — тот же паттерн сохранения, что в
  шагах 59/60; содержательных отказов кандидата нет. Снимок сохранён
  дословно: `logs/first-failed/verify-step61-firstpass.log` sha256
  `e2079ecd5b2826cbb16e8e51095283d0b255e368954082386f4903b40d3e3806`.
  Исправлений verifier не потребовалось: финальный verifier (sha256
  `7a3af1cd…317e61`) — та же версия, что дала первый проход, а
  кандидат host/fixture/IR между проходами не менялся. Финал: 99/99 PASS exit 0
  (`logs/verify-step61.log` sha256
  `08506f1c254020124862a6a50f491bd147d30a08701e24426977d3a944dac1f8`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC/target в каждом логе `logs/`; caveat плана
сохранён), dotnet 10.0.401, gcc 11.4.0, python3; target
`x86_64-pc-linux-gnu`. Context7 (`/websites/learn_microsoft_en-us_dotnet`:
`TrySetException` пытается перевести underlying `Task<TResult>` в
`Faulted` и привязать исключение; `Exception.Message` виртуально и
переопределяется производными классами) консультировался до изменения
fixture/host; codegraph консультировался первым по существующим C#-символам
(production frontend не тронут и не является маршрутом; прототипный
код под `.pdca/` в индекс production не входит — факты сверены
чтением и компилятором). Compatibility:
`logs/compat-step61.log` (sha256 `67176ad6…662522`) +
`logs/task-start-compat-step61.log` (sha256 `c5942225…72ba0d53`) PASS
(backward-compatible; cumulative delta от task-start `a35bd10c…` —
все 8114 путей под `.pdca/`). Артефакты шагов 24–31 и 59–60
hash-checked неизменны (runner pins + verifier §1). Новых внешних
зависимостей, provisioning, загрузок и sudo нет;
production/normal-build/existing-tests не изменялись.

**Не заявляется:** fault при порядках до ack или inline; миграция
корутины на fault-пути (continuation-поток B — наблюдаемое следствие
claim-протокола шага 31, не миграционное доказательство шага 61);
отмена на этом пути; прочие бросающие diagnostic-аксессоры
(`StackTrace`, `ToString`, InnerException и т. п. — защищено только
чтение `Message`); гонки completion/cancellation/release/destroy;
ABA при переиспользовании адреса token; общая безопасность cleanup
при forced GC; произвольный планировщик CLR вне сценария
ack→faultdiag; измерения; смешанный прототип. Полный #105 остаётся
открытым.
