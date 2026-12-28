# Observation — Step 66: отмена, опубликованная до yield acknowledgement (#105, срез 105-EARLY-CANCEL)

Статус документа: DO-свидетельство шага 66 для независимого CHECK
(`105-EARLY-CANCEL-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder и stage-0
`koltc` не используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step66-boundary.md`
(sha256 `1f7609b53a135a16b475835f666181ff7e9e0fcc8f9e44169ecc3735e8500dfb`):
`105-EARLY-CANCEL-1` (фактический Kolt `await` приостанавливается на
реальном pending Task; после возврата native ramp, пока acknowledgement
ещё не дано, отмена переводит тот же Task в `Canceled`;
зарегистрированный CLR continuation публикует исход через native C ABI
trampoline с opaque operation token до acknowledgement; исходник,
generated IR и события запуска связывают Task, token и frame с
возвратом ramp, терминальным состоянием Task, публикацией и
acknowledgement, отличая `before` от `after`, inline-регистрации и
отмены только continuation или native-ожидания),
`105-EARLY-CANCEL-2` (до acknowledgement отмена остаётся отложенным
исходом без права на resume; после acknowledgement единый
синхронизированный claim приводит к ровно одному resume той же frame;
нативный вызывающий получает один `canceled`, отличимый от `fault` и
`success`, без managed unwinding через C ABI; трасса
`Canceled → публикация → defer → acknowledgement → claim → resume →
native canceled` отличает доставку от преждевременного resume,
потерянного пробуждения или завершения только в хосте),
`105-EARLY-CANCEL-3` (ранний исход сам по себе не освобождает Task
handle, token или frame; ресурсы действительны до последнего
использования и освобождаются однократно, без повторного resume,
concurrent destroy или использования retired token в проверенном
сценарии; команды/версии/target/exit codes записаны).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `62a382e34a12277bc9cb7db3db72636b308337cc`, ветка
`experiment/104-105-native-async`; шаг 65 закрыт (`N=65/r=1/n=1/3`) и
принят только как миграция при отмене **после** подтверждённого yield.
Шаги 56 и 62 показали раннюю публикацию success и fault
соответственно, но не отмену в этом порядке. Не заявляются: inline
cancellation, миграция в `before`/`inline`, новая гонка
completion/cancellation, concurrent ABA, cleanup под forced GC.
Приёмка A→B остаётся за отдельно проверенными сценариями `after`.
Полный #105 остаётся открытым.

## 1. Протокол без изменений + дельта шага (host: порядок `cancelbefore`)

Компилятор `compiler/kolt_cancel_native.py` (sha256
`0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232`) и
мост `bridge/bridge.c` (sha256
`0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101`) —
байт-в-байт принятые артефакты шагов 32/65: тот же generated
resume-сегмент (pre-lowering IR `build/migrationawait.ll` sha256
`555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b`,
совпадает с шагом 32), cancel-ветка перед fault-веткой и перед
извлечением результата, терминальный canceled `result=-987654322`,
`outcome_kind=3`, `outcome_code=32031`, `cancel_flag=1`, единственный
`cmpxchg` claim-протокола с двумя флагами (outcome-ready + yield-acked)
и deferred-трассами stage=4 (completion path) / stage=5 (ack path).
Библиотека `build/libcancelawait.so` sha256
`75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de`
(пересобрана раннером из тех же исходников; pre-lowering IR неизменен).

Fixture `fixture-cancel/Reader.cs` (sha256
`c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5`) —
байт-в-байт принятая fixture шагов 32/65 без изменений: pending TCS с
`RunContinuationsAsynchronously` плюс `CancellationTokenSource`; на
token зарегистрирован callback `tcs.TrySetCanceled(cts.Token)`;
`RequestCancelPending()` вызывает `cts.Cancel()` и возвращает 1 только
если тот же Task после этого наблюдается `IsCanceled`. Сама отмена не
делает cleanup.

Host `host/Program.cs` (sha256
`6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3`,
дельта — `adapt_host66.py` + `adapt_host66b.py` + `adapt_host66c.py` на
принятом host шага 65): только новый pending-режим `cancelbefore` и
его ожидания/RESULT-поля (`earlyCancel`, `deferredBeforeAck`,
`continuationResult`), зеркалящий принятый host-блок `faultbefore`
шага 62 на cancel-пути:

- после возврата ramp (`HOST_YIELD_OBSERVED` Pending/outcome=0/acked=0)
  хост на потоке A вызывает `RequestCancelPending()` **до** ack
  (`HOST_CANCEL_REQUESTING_BEFORE_ACK`, acked=0, bridgeReleaseBefore=0);
- ждёт bench-события deferred-возврата continuation-trampoline
  (только упорядочивание наблюдения в контролируемом сценарии;
  доставка исхода — ack claim/resume, а не это ожидание и не ожидание
  awaited Task) и печатает `HOST_CANCEL_GATE_DONE_BEFORE_ACK` +
  `HOST_DEFERRED_OBSERVED_BEFORE_ACK` (continuationResult=DEFERRED,
  cancelExtracts=0, bridgeCancelCode=0, bridgeRelease=0);
- затем `HOST_YIELD_ACK` → `@kolt_token_ack_yield`: единственный claim
  origin=2 возобновляет ту же frame на потоке A; cancel-ветка
  извлекает терминальный Canceled ровно один раз на A
  (`cancelExtractOsTid` == probe_after TID == A);
- режимы `cancel`/`cancelmig` (ack-first, шаги 32/65), `fault` и
  `after` сохранены на том же исполняемом файле и той же библиотеке;
  для completed-сборки вызов gate защищён `#if COMPLETED_FIXTURE` /
  `#elif CANCEL_FIXTURE` (см. §6 — наблюдения ack-first gate).

Прямой путь: CLR continuation → `@kolt_resume_token`, host loop-owner
→ `@kolt_token_ack_yield`; resume выполняет только claim-победитель.
Libuv wakeup для await, выделенный ожидающий поток для await, Kolt
scheduler, синхронное ожидание awaited Task и polling в маршруте
отсутствуют (ожидание `_deferredEvent` — bench-синхронизация на
deferred-возврат trampoline, как в принятом шаге 62, не доставка).

## 2. Cancelbefore-путь (105-EARLY-CANCEL-1..2)

Исходник Kolt — тот же текст, что принят в шагах 27–32/56/62/65
(`samples/migrationawait.kolt` sha256
`40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4`).
Supervisor спавнит не-pool Thread A и join'ит его. На A generated-
корутина создаёт реальный Task, один запрос `is_completed`
(`completed=False`, queries=1), регистрирует continuation на opaque
token, `probe_before` (внутри корутины, OS TID A, тот же token/child
frame) и suspends; caller (ramp) возвращает невыполненные handles.

```
A: HOST_AFTER_YIELD_RETURN → HOST_YIELD_OBSERVED Pending/outcome=0/acked=0/claim=0 (handle=1 taskId=1)
A: HOST_CANCEL_REQUESTING_BEFORE_ACK taskStatusBefore=WaitingForActivation acked=0 outcome=0 claim=0 bridgeReleaseBefore=0
A: RequestCancelPending() (CTS.Cancel → token callback синхронно TrySetCanceled того же Task)
B (pool worker; TCS RunContinuationsAsynchronously):
   CLR_CONTINUATION_ENTER antecedentStatus=Canceled (тот же handle=1/taskId=1/token, B≠A, A жив)
   → stage1 outcome=0 acked=0 → stage4 outcome=1 acked=0 claim=0 resume_count=0 (deferred, без resume)
   → CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483647 → CLR_CONTINUATION_DEFERRED
A: HOST_CANCEL_GATE_DONE_BEFORE_ACK cancelRet=1 taskStatus=Canceled acked=0 outcome=1 claim=0 resume_count=0 cancelExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0
A: HOST_DEFERRED_OBSERVED_BEFORE_ACK deferredSignaled=True outcome=1 acked=0 claim=0 resume_count=0 continuationResult=-2147483647 cancelExtracts=0 resultExtracts=0 faultExtracts=0 antecedentStatus=Canceled
A: HOST_YIELD_ACK → stage11 (outcome=1 acked=0) → stage6 claim=1 origin=2 resume_count=1 (osTid=A, тот же token)
   → CORO_PROBE_AFTER (тот же frame/token, tid=A, distinct=0, a_alive=1)
   → TASK_CANCEL_QUERY status=Canceled → TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031 (osTid=A)
   → release handle → stage2/3 → HOST_ACK_RETURN ack_result=-987654322 acked=1 outcome=1 claim=1
→ reprobe stage9 refused (result=-987654322, claim/resume_count=1)
→ destroys×1 → token release 1/0 → retired stage10×2 (INT_MIN)
→ RESULT=OK mode=cancelbefore … exit процесса 0, stderr пуст
```

3 прогона exit 0: `logs/run-cancelbefore-001.log` (sha256
`688d95ef12c3c676a4be105b58b3d4c7846f58648a3d34b56dbc1d7ea24b3ee1`,
seed7), `run-cancelbefore-002.log` (sha256
`0330bb79d2450111fb46c6850493797cb210473b91c4df7bbdc99229cf1d5de3`,
seed7), `run-cancelbefore-seed0.log` (sha256
`0b64c57183fa50722c87fff9469c10844a4d386f7b32235e6f941262d1de7c3e`,
seed0) — результат canceled от seed не зависит и ни в одном прогоне не
равен `seed+35`. Ключевые различения:

- **Публикация после ramp return, до ack наблюдаема:** `HOST_YIELD_OBSERVED`
  (Pending/outcome=0/acked=0) строго раньше
  `HOST_CANCEL_REQUESTING_BEFORE_ACK`; тот же Task переходит в Canceled
  (`HOST_CANCEL_GATE_DONE_BEFORE_ACK cancelRet=1 taskStatus=Canceled
  acked=0`, antecedent читает сам continuation:
  `CLR_CONTINUATION_ENTER antecedentStatus=Canceled`, тот же
  handle/taskId/token), а ack (`HOST_YIELD_ACK`) печатается только после
  `HOST_DEFERRED_OBSERVED_BEFORE_ACK`. Stage4-трасса моста несёт
  `outcome=1 acked=0 claim=0 resume_count=0`. Это отличает `before` от
  `after` (там stage5 + origin=1 + ack_result=DEFERRED до gate), от
  inline (continuation не на A и не внутри registration; здесь
  continuation — pool-поток B после возврата ramp, TCS с
  `RunContinuationsAsynchronously`) и от отмены только continuation или
  native-ожидания (терминальный статус читает antecedent того же Task:
  `antecedentStatus=Canceled`, а ветка cancel в generated IR выбирается
  по `TASK_CANCEL_QUERY status=Canceled` реального Task; запрос без
  наблюдаемого терминального Canceled не засчитывается).
- **Отложенность без преждевременного resume:** до ack
  `claim=0 resume_count=0`, probe_after отсутствует, извлечений нет
  (`cancelExtracts=0 resultExtracts=0 faultExtracts=0 bridgeCancelCode=0
  bridgeIsCanceled=0 bridgeRelease=0` в
  HOST_DEFERRED_OBSERVED_BEFORE_ACK); continuation-trampoline возвращает
  DEFERRED-значение и завершается штатно (`CLR_CONTINUATION_DEFERRED`).
  Frame повторно не входила: отложенный исход не даёт права на resume.
- **Ack claim доставляет ровно один resume той же frame:** после ack
  единственный stage6 (origin=2), `CORO_PROBE_AFTER` тот же token/
  childframe (tid=A, seq=1), `TASK_CANCEL_EXTRACT` ровно один раз на A
  (`cancelExtractOsTid` == probe_after == beforeTid == A, continuation
  TID B отличен), `HOST_ACK_RETURN ack_result=-987654322`. Трасса
  `Canceled → публикация (stage4) → defer → acknowledgement (stage11) →
  claim (stage6) → resume (probe_after) → native canceled` показывает
  реальную доставку: без преждевременного resume (probe_after только
  после ack), без потерянного пробуждения (deferred исход сохранён в
  token и забран ack-claim'ом), без завершения только в хосте
  (извлечение и терминальный исход производит generated cancel-сегмент
  той же frame).
- **Один терминальный canceled, отличимый от fault и success:**
  `result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1`,
  `cancelExtracts=1`, `resultExtracts=0` (`bridgeResult=0`, строки
  `TASK_RESULT_EXTRACT` нет), `faultExtracts=0`
  (`bridgeIsFaulted=0`/`bridgeFaultCode=0`); fault-исход
  `-987654321`/kind2/31031 и success `seed+35` той же библиотекой
  различаются регрессиями (§5).
- **Исключение не пересекает C ABI:** continuation после deferred-
  возврата и ack/host после canceled-возврата завершаются штатно;
  unhandled-исключений в stdout/stderr нет, процесс exit 0 (`Task.Result`
  на отменённом Task не читается: cancel-колбэки читают только
  `Status`/`IsCanceled`).

Ack-first регрессии на том же исполняемом файле и той же библиотеке:
`cancelmig` (шаг 65, migration на B): грабли §6, финально exit 0;
`cancel` (шаг 32): exit 0 ×4; `fault` (шаг 31): exit 0, kind2/31031;
`after` (success): exit 0, `result=42/35`. Ранняя публикация различима
на одном бинаре по stage4/stage5 и origin.

## 3. Lifetime, claim, retired (105-EARLY-CANCEL-3)

Как в принятых шагах 32/62/65, без изменений протокола: единая
claim-точка (один `cmpxchg` в pre-lowering и lowered IR — verifier
считает инструкции), `resume_count=1`, `probe_after seq=1`, stage6
ровно один; живой reprobe уходит в stage 9 с тем же терминальным
canceled, claim/resume_count остаются 1; Task rooted `GCHandle` до
единственного release в cancel-сегменте (cancel-код извлекается до
release; вторая проба из host даёт ret=0/Missing); token валиден до
release после destroys на A; destroy child/parent ровно по одному
(повторы guarded), token release ровно один раз (1 затем 0); после
release обе entry по устаревшему указателю отказываются
retired-реестром моста по значению (stage10×2, `retiredClaim=1` до/после,
INT_MIN). Ранний исход сам по себе ничего не освобождает: в
`HOST_DEFERRED_OBSERVED_BEFORE_ACK` наблюдаемо `bridgeRelease=0`, а
первое (и единственное) `BRIDGE_ENTER op=release` стоит строго после
`TASK_CANCEL_EXTRACT` (indices-предикат runner/predicate/verifier);
запрос отмены и deferred-публикация handle/token/frame не трогают.
В cancelbefore-трассах все счётчики RESULT связаны с той же операцией
(handle/taskId/token/child/parent, TID'ы A/B), cleanup наблюдается до
выхода процесса (`SUPERVISOR_JOINED`).

## 4. Метаданные, capability, IR (статика)

Четыре fixture-сборки (completed, pending, fault, cancel — тело
`ReadAsync` идентично по декларации) и шаг 24 дают одну разрешённую
идентичность `InteropProbe.Reader.ReadAsync(): Task<int>` (TypeRef
`Task`1`/`System.Threading.Tasks`, generic arg I4, static, 0 generic
params; `logs/metadata-blob-compare.log` sha256
`209e856d19d4241a1a8cab8c87f59c861aa56f56cf532dffba956a224aa90463`,
`all_resolved_equal=True`). Descriptor без него или поддельный →
компиляция отклоняется exit 1. Capability из исходника как в шагах
32/65 (`build/cancelawait-capability.json` sha256
`e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b`:
`readValue directAwait/canSuspend=true`, `caller` propagated,
`obtainTask` без suspension). Cancel-ветка видна в pre-lowering и
lowered IR (§1): `probe_after` первый в resume-сегменте, затем
`kolt_clr_task_is_canceled` перед fault-запросом и перед любым
извлечением результата; в cancel-блоке нет
`kolt_clr_task_result_i32`/`kolt_clr_task_fault_code` (verifier
проверяет по блокам IR и в lowered IR).

## 5. Контроли и чувствительность (без early-cancel кредита)

- **Предикат** (`earlycancel_predicate66.py` sha256
  `3f7c2aba6a864c8e4ff81a807f445de95658f39472132bda8b1dc346f69f7e49`):
  cancelbefore-трассы приняты exit 0 только под режимом cancelbefore;
  cancelmig — только под cancelmig; cancel — только под cancel;
  faultreg — только под fault; after — только под after; кросс-режимные
  трассы (включая cancelbefore↔cancel/cancelmig, различаемые
  stage4/stage5 и origin=2/1) и fastcompleted/obtain отклонены exit 1
  (7 accept / 23 reject; `logs/regression-earlycancel-summary.log`
  sha256 `571686ea906d42ae5c55f224437a6558d8b6b599115a94a9114300a919545625`).
- **Body sensitivity** (`logs/sensitivity-summary.log` sha256
  `cd56ede114de3cd3eb05089ca6ee3b615f878cfb1ccf5cb6b21b96790a96ac22`):
  одинаковые argv-пути и host, меняется только тело `.kolt`:
  call-вариант (режим cancelbefore) `invocations=1 result=-987654322
  outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelMig=0
  earlyCancel=1 deferredBeforeAck=1`, nocall — `invocations=0
  bridgeRead=0`.
- **Ack-first регрессии того же бинаря** (exit 0): cancelmig (шаг 65),
  cancel ×4 (шаг 32), faultreg (шаг 31, kind2/31031, cancel-запрос
  отрицателен), after 42/35 (outcomeKind=0). Без early-cancel кредита;
  доказывают различимость порядков на одном исполняемом файле.
- **Completed fast path / Task-only obtain** (exit 0) — без
  cancel/fault-кредита, как в шагах 32/65.
- **Integer slice**: v1 `(7,5)/(0,0)=19/-7`, v2 `51/11`.
  **10 unsupported/binding проб** exit 1 без вывода.

## 6. Сохранённые неудачи

- **Runner, первый проход**: exit 1, failures
  `[run-cancelbefore-seed7-run1, run-cancelbefore-seed7-run2,
  run-cancelbefore-seed0, run-cancelmig-seed7-run1,
  run-cancelmig-seed7-run2, run-cancel-seed0, run-faultreg-seed7,
  run-after-seed7, predicate-cancelbefore-001,
  predicate-cancelbefore-seed0, predicate-cancelmig-001,
  predicate-faultreg-seed7, predicate-after-seed7]`. Credited
  cancelbefore-трассы при этом были `RESULT=OK` с exit процесса 0.
  Причины — наблюдательные гонки/порядки помощников, не протокол:
  (a) в списках порядка predicate/runner `HOST_CANCEL_GATE_DONE_BEFORE_ACK`
  стоял до `CLR_CONTINUATION_ENTER`, тогда как хост печатает его после
  deferred-ожидания (как в принятом `faultbefore` шага 62);
  (b) в ack-first режимах continuation на B может извлечь исход и
  освободить handle до того, как A напечатает gate-статус
  (`taskStatus=Missing`), а печати gate-done на A гоняются с
  continuation-enter на B. Снимки сохранены в `logs/first-failed-runner/`
  (`earlycancel-summary.log` sha256
  `1419033dfd69abf7b67fe13c6a582b9882832f5343bb0573a5ad836430b7ba1e`,
  `run-cancelbefore-001.log` sha256
  `e66f34fa3789a9fe45dcd8f772932d640503923130c09d66de98ac19de046c80`,
  `run-cancelmig-001.log` sha256
  `74577128a69d453f6f8eeb4e5d9fa52a7b29d94934b564a0afb9116de129b7f7`).
  Исправления только наблюдательные (`adapt_host66b.py`,
  `adapt_predicate66b.py`, `adapt_runner66b.py`, `adapt_verify66b.py`):
  статус gate захватывается один раз и принимает
  Canceled/Faulted-or-Missing (Missing — только после release;
  терминальная привязка по-прежнему fixture-return +
  antecedentStatus + extract, все проверяются), порядки
  gate-done/continuation-enter заменены частичными (оба после gate-
  запроса). Credited cancelbefore-блок хоста не менялся.
- **Runner, второй проход**: exit 1 — новые сообщения gate содержали
  подстроки `TASK_CANCEL_EXTRACT`/`TASK_FAULT_EXTRACT`, которые
  predicate/runner считают extract-строками (count=2). Снимки в
  `logs/first-failed-runner-pass2/` (`earlycancel-summary.log` sha256
  `cf7cbf9186d89abd30c38bc19f59b4f55e85b96ac0a3ac0980275149cc76cee4`).
  Исправление — только перефразирование двух сообщений хоста
  (`adapt_host66c.py`). Финальный раннер exit 0, `failures=[]`
  (`logs/earlycancel-summary.log` sha256
  `d740ddd01f6a472e313e365e8ef89e2d8672d54a6d842aa2eb77686ee68ef155`).
- **Verifier, первый проход**: exit 1, 224/225. Единственный отказ —
  `first-verifier-pass-preserved` (снимок первого прохода ещё не
  существовал до этого прогона). Снимок сохранён дословно:
  `logs/first-failed/verify-step66-firstpass.log` sha256
  `f165999c27983af11dfaf85cd1bdb14fa6b4b0fb321b965b2b00b624e58a9068`.
  Исправлений verifier не потребовалось: финальный verifier (sha256
  `fed6a12bfd1741bc2cea337f12b4296fc0428b31c2c881728ec6ad444f595262`) —
  та же версия, что дала первый проход, а кандидат между проходами не
  менялся. Финал: 225/225 PASS exit 0 (`logs/verify-step66.log` sha256
  `fe0723c7fe93bffdbd80c80de19fe96d0408c10a9eb791aa3df71f5c9d7d4ed1`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями с
`LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(точные argv/cwd/exit/UTC/target в каждом логе `logs/`; caveat плана
сохранён), dotnet 10.0.401, gcc 11.4.0, python3; target
`x86_64-pc-linux-gnu`. Context7 (`/dotnet/runtime`:
`RunContinuationsAsynchronously` — continuation никогда не исполняется
inline на завершающем потоке, а планируется асинхронно; `TrySetCanceled`
переводит underlying Task в Canceled) консультировался до изменения
async/cancellation harness; codegraph консультировался первым по
существующим C#-символам (production frontend не тронут и не является
маршрутом; прототипный код под `.pdca/` в индекс production не входит —
факты сверены чтением и компилятором). Compatibility:
`logs/compat-step66.log` (sha256
`2fa98cd5a0cae3c6790f09d46350aa965eef0769b9f9c45ca59611be27dfe205`) +
`logs/task-start-compat-step66.log` (sha256
`807ee6f2f4d973f3a86fef7de2d54cc50cff33f9ffdcc10f27be79a66da2cddf`) PASS
(backward-compatible; cumulative delta от task-start `a35bd10c…` —
все пути под `.pdca/`). Артефакты шагов 24–32/64/65 hash-checked
неизменны (runner pins + verifier §1). Новых внешних зависимостей,
provisioning, загрузок и sudo нет; production/normal-build/existing-tests
не изменялись.

**Не заявляется:** inline cancellation; миграция корутины в
`before`/`inline` (resume на потоке A при ack-claim — наблюдаемое
следствие claim-протокола, не миграционное доказательство шага 66;
A→B остаётся за отдельно проверенными сценариями `after`); новая гонка
completion/cancellation; concurrent ABA; cleanup под forced GC;
измерения; смешанный прототип. Полный #105 остаётся открытым.
