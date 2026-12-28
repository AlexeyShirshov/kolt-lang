# Observation — Step 65: миграция пути отмены A→B после подтверждённого yield (#105, срез 105-CANCEL-MIGRATION)

Fresh sole writer `ses_d44f6db35ffe7Q5aFap8lQxTcZ`; outgoing writer шага 64
`ses_d450434ffffe5coUOUilZrY2Om` idle/manual, no live handles. Root
`/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
`experiment/104-105-native-async`, HEAD до открытия
`e82220065b1afc6f9667056ace8cd3b929a48633`; boundary pair attested pre-open
sha256 `510878ef6b3f70fc8854fcdc461b2da99b92ca2075f35253aab4b0a76eed5811`
(cmp exit 0, 3158894/3158894; mtimes 2026-12-28 10:03:59 +0500 /
10:03:59 +0500; superseding c3da97c0… pair). Frozen PLAN
`plan-step65-boundary.md` sha256
`9ec6cdd1c1ab54ad0731c23f81c5f4809cb27f86176ff7649197b9a7b680f6e1`,
criteria `105-CANCEL-MIGRATION-1..4`. Counters `N=65/r=1/n=1/3`.
Evidence root: `.pdca/issue-104-105/rv1/step65/`. DO вердикт не
предрешает: кандидат заморожен pending primary attestation + CHECK.

## 1. Протокол без изменений + дельта шага (host: порядок `cancelmig`)

Компилятор и мост **байт-в-байт** приняты из шага 32:
`compiler/kolt_cancel_native.py` sha256
`0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232`,
`bridge/bridge.c` sha256
`0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101`;
pre-lowering IR `build/migrationawait.ll` sha256
`555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b`
и библиотека `build/libcancelawait.so` sha256
`75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de`
идентичны шагу 32 (lowered IR отличается только комментарием
ModuleID с путём шага). В протокол входят: единственный
синхронизированный claim (`@kolt_resume_token` outcome +32 /
`@kolt_token_ack_yield` ack +36, seq_cst store+fence, один cmpxchg
на +24, origin 1=completion/2=ack), cancel-ветка resume-сегмента
ДО fault-ветки и ДО любого извлечения результата
(`kolt_clr_task_is_canceled` → `kolt_clr_task_cancel_code`, без
`.Result`), и внутрикоровутинные пробы шага 29 (`probe_before`
непосредственно перед `coro.suspend`, `probe_after` первой
инструкцией resume-сегмента до `is_canceled`-запроса; verifier
проверяет обе позиции в IR).

Дельта шага 65 — только host и доказательный слой:

- `host/Program.cs` sha256
  `205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded`
  (из принятого host шага 32 адаптером `adapt_host65.py`): новый
  режим `cancelmig` на существующем CancelHost (fixture-cancel,
  TCS с `RunContinuationsAsynchronously` + CancellationTokenSource
  с зарегистрированным `TrySetCanceled(cts.Token)`,
  `RequestCancelPending()` код 32031). `cancelmig` идёт принятым
  cancel ack-first путём (`cancelMode` включает `cancelMig`), плюс:
  поле `_cancelExtractOsTid`, записываемое в cancel-code callback'е
  (вызывается из возобновлённого сегмента на B), явный
  cancelmig-`Expect` в probe_after-блоке (distinct continuation
  thread + `cancelExtractOsTid == probeAfterTid != A`) и RESULT-поля
  `cancelMig=1/0`, `cancelExtractOsTid`. Новых fixture/host-проектов
  не требуется: cancelmig переиспользует принятую cancel-организацию
  A (loop-owner) — это и есть проверяемый порядок (ack → loop
  Pending → отмена того же Task → continuation на B).
- `cancelmig_predicate65.py` sha256
  `82dc4e9dfd5f80565fc09cc72b2a245ae232cccf35a277ad1eee8094d87f511b`
  (из принятого предиката шага 32): главное отличие от
  предшественника — предикат шага 32 не требовал distinct
  probe_after TID как условия миграции на cancel-пути, не связывал
  `aTid`, `THREAD_A_ALIVE_AT_CONTINUATION_ENTER` поля, stage6
  osTid/token и gate handle, а поля `cancelMig/cancelExtractOsTid`
  в RESULT не существовали (поэтому шаг 32 миграцию не засчитывал).
  Предикат 65 в режиме `cancelmig` дополнительно требует:
  `afterTid != beforeTid` и `!= THREAD_A_ENTER osTid`
  (`distinct=1`, `match_a=1`), `RESULT aTid==beforeTid`,
  `cancelMig=1`, `cancelExtractOsTid==afterTid` и
  `TASK_CANCEL_EXTRACT osTid==afterTid`, A жив при входе в
  continuation (`THREAD_A_ALIVE_AT_CONTINUATION_ENTER
  aThreadAlive=True`, aOsTid==before, continuationOsTid==after) и
  при probe_after (`a_alive=1`), stage=6 claim-трасса на B для
  того же token, token/childframe/seqs 1/1 между пробами,
  handle/taskId-связку gate→continuation→extract для одного Task.
  До прогонов предикат проверен на принятой трассе шага 32:
  под режимом `cancel` PASS exit 0, под `cancelmig` FAIL exit 1
  (mode + отсутствующие cancelMig-поля) — исходные cancel-трассы
  миграцией не засчитываются.

## 2. Cancelmig-путь (105-CANCEL-MIGRATION-1..3)

Один воспроизводимый сценарий `after` (3 прогона: seed7×2, seed0;
все exit 0, stderr пуст, `logs/run-cancelmig-*.log`,
`logs/cancelmig-summary.log` sha256
`4b9d3e85d867cc9dc18a89cb0d7736b032f5a370121098f1be8141cf4b3acb84`):

1. Сгенерированная корутина на loop-owner A: `TASK_QUERY_COMPLETED
   completed=False status=WaitingForActivation` (реальный pending
   `Task<int>`), регистрация continuation ровно один раз,
   `CORO_PROBE_BEFORE tid=<A> seq=1 match_a=1` внутри сгенерированной
   корутины непосредственно перед suspend, suspension возвращает
   управление loop (`HOST_AFTER_YIELD_RETURN`, parentDone=0).
2. Нативный вызывающий подтверждает yield:
   `HOST_YIELD_ACK` → stage11 → stage5 deferred →
   `HOST_ACK_RETURN ack_result=-2147483647 outcome=0 acked=1 claim=0`
   (outcome ещё не опубликован — claim отложен протоколом).
3. Loop на A выполняет 3 диспатча (`LOOP_PROGRESS`×3,
   taskState=Pending/tokenDone=0/claim=0/bridgeRelease=0): fixture
   удерживает отмену, прогресс loop наблюдаем до запроса отмены.
4. Только теперь `HOST_CANCEL_REQUESTING`
   (`taskStatusBefore=WaitingForActivation acked=1 bridgeReleaseBefore=0`)
   → `RequestCancelPending()` (`CTS.Cancel()`, token-callback
   синхронно переводит тот же TCS в Canceled) →
   `HOST_CANCEL_REQUEST_RETURNED cancelRet=1 taskStatus=Canceled
   acked=1 outcome=0 claim=0` (тот же handle).
5. CLR continuation на **отличном** потоке B (TCS с RCA →
   continuation никогда не inline на completing-потоке;
   `TaskScheduler.Default`): `CLR_CONTINUATION_ENTER
   antecedentStatus=Canceled osTid=<B>`,
   `THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True`,
   stage1 → единственный claim stage6 (origin=1, тот же token,
   osTid=B), resume **той же frame** на B:
   `CORO_PROBE_AFTER tid=<B> a_tid=<A> a_alive=1 distinct=1
   procPath=/proc/<pid>/task/<A>` — первый resume-сегмент
   внутри той же сгенерированной корутины, тот же
   token/childframe, seqs 1/1. Пример run1: A=1605461, B=1605462.
6. Продолжение на B обрабатывает отмену **того же Task**:
   cancel-ветка без `.Result` →
   `TASK_CANCEL_EXTRACT status=Canceled isCanceled=True
   cancelCode=32031 osTid=<B>` ровно один раз, после probe_after;
   `RESULT=OK mode=cancelmig result=-987654322 outcomeKind=3
   outcomeCode=32031 cancelFlag=1 origin=1 cancelMig=1
   cancelExtractOsTid=<B>` — ровно один терминальный canceled
   нативному вызывающему, отличимый от fault
   (`-987654321`/kind 2/code 31031) и success (`seed+35`),
   без ложного целочисленного результата и managed unwinding
   через C ABI (trampoline вернул `-987654322` как значение;
   continuation после trampoline печатает
   `CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-987654322`
   и завершает работу штатно).

Отличие от completed path / ранней публикации / подставленного
статуса: единственный `is_completed`-запрос наблюдает
`completed=False` до suspend; отмена публикуется только после
`HOST_ACK_RETURN` с `outcome=0` (stage4 отсутствует, stage5 один);
`TASK_CANCEL_EXTRACT` привязан к `status=Canceled` того же
handle/taskId, а не к самому host'у; отмена только continuation
или закрытие native-операции без отмены Task предикатом не
засчитываются (требуются terminal Canceled того же Task в gate,
continuation и extract). Callback на B с resume на A предикатом
отклоняется по distinctness проб (§5).

## 3. Lifetime, claim, retired (105-CANCEL-MIGRATION-4)

- Один claim: stage6 ровно один (origin=1 на B), resume_count=1;
  живой reprobe на A после завершения — stage9 refused, claim и
  resume_count остаются 1; concurrent destroy в проверяемом
  порядке нет. Запрос отмены сам по себе ничего не освобождает:
  до gate `bridgeRelease=0`, первое `BRIDGE_ENTER op=release`
  строго после `TASK_CANCEL_EXTRACT`.
- Исключение ссылок на стек A: значения, живущие через точку
  suspend (seed, task handle), lowering спиллит в coro-frame;
  host на A после возврата suspend держит только opaque
  handle/token/frame-указатели как значения и frame не
  разыменовывает. Между suspend return и claim A трогает только
  token-флаги через bridge-входовые функции ack (token жив в
  bridge live registry; ack при outcome=0 возвращается deferred
  stage5, frame не resume'ится) и rooted Task handle через
  bridge getters/loop-пробы и `RequestCancelPending`.
  Доступ B к frame открывается единственным claim: seq_cst
  store/fence/load обоих флагов + один cmpxchg-winner дают
  happens-before для resume на B. После cancel gate A
  блокируется на done-событии bench'а; A возобновляет чтение
  token/frame и cleanup только после возврата trampoline на B
  (continuation set done event) — синхронизация через событие,
  loop-affine cleanup (destroy child/parent, token release,
  retired-пробы) на A.
- Валидность: Task handle rooted в host table до единственного
  generated release в cancel-ветке на B (второй host-release
  ret=0/Missing); token жив в bridge registry от create до
  host release после destroys на A (release 1/0, bridge ровно
  один); frame destroy ровно один раз на A после done;
  cancel данные извлечены до release; retired token отказывается
  bridge registry без разыменования (stage10×2, INT_MIN,
  retiredClaim 1 до/после).

## 4. Метаданные, capability, IR (статика)

Inspector (`Step65Inspector`) разрешает ту же сигнатуру
`Task<int> ReadAsync()` на completed/pending/fault/cancel/
step24 сборках (`logs/metadata-*.log`,
`build/metadata-descriptor.json` blob `00001512390108`,
`build/cancelawait-capability.json`: readValue directAwait=true,
caller canSuspend=true, obtainTask=false). IR: единственная
cmpxchg на token+24; success-ветка извлекает результат без
cancel/fault-кодов, cancel-ветка — cancel_code/release без
result/fault_code, fault-ветка сохранена; probe_before
непосредственно перед `coro.suspend`, probe_after первым в
resume-сегменте до `is_canceled` (verifier §3).

## 5. Контроли и чувствительность (без migration-кредита)

- Регрессии на той же библиотеке (все exit 0): cancel (шаг 32,
  seed7×2/seed0/seed10, без cancelMig-полей), faultreg (шаг 31,
  31031), after success 42/35 (outcomeKind=0; принятая
  success-проверка `7 + 35 = 42` не заменяется), fastcompleted
  (claim=0/register=0, без проб), obtain (Task-only).
- Предикат `cancelmig_predicate65.py`: **5 accept / 14 reject**
  (`logs/regression-cancelmig-summary.log` sha256
  `49f4620810b4f0d4bdbe5fe85ad7caf432dd2b167fe5235b20002c9611826aae`).
  Ключевые reject'ы: `cancelmig-on-cancel` отклонён (исходные
  трассы шага 32 без cancelMig-полей — миграция не засчитывается);
  `cancelmig-on-fault`/`cancelmig-on-after` — другие исходы;
  `cancel-on-cancelmig`/`fault-on-cancelmig`/`after-on-cancelmig`
  — кросс-режимные; fastcompleted/obtain отклонены.
- Чувствительность same-path: call (`cancelmig` на CancelHost)
  invocations=1/result=-987654322/outcomeKind=3/cancelMig=1 против
  nocall invocations=0 (`logs/sensitivity-summary.log` sha256
  `6b2ee74179c8c4b0e9638e3d4637c44365c2b805d28becd25c3307f628a635aa`,
  `sensitivity/preserved/`).
- Integer-срез 19/-7 (v1) и 51/11 (v2); 10 unsupported/binding
  проб exit 1 без выходного файла.

## 6. Сохранённые неудачи

- Runner первый полный проход exit 0, `failures=[]`.
- Адаптер runner общей заменой переименовал
  `regression-cancel-summary.log` → `regression-cancelmig-summary.log`;
  verifier до первого запуска исправлен на новое имя
  (`adapt_verify65.py` содержит эту замену; трассы/host/fixture/IR
  этим не менялись).
- Verifier первый проход 182/183: единственная FAIL —
  собственная preservation-проверка `first-verifier-pass-
  preserved` до существования снимка; снимок сохранён дословно
  `logs/first-failed/verify-step65-firstpass.log` sha256
  `4949a8083bdaa8fe3bc4dea8d14dd562b3451d64c5954b3814c5dce0d2206f1d`
  (скрипт `preserve_firstpass65.py`), кандидат (трассы/host/
  fixture/IR) между проходами verifier'а не менялся; финальный
  verifier **183/183 PASS** exit 0
  (`logs/verify-step65.log` sha256
  `259bd4d79c71ae05e7cc7a3cf848fb0b198413d5273cc1c8ad01d004dfe1fbc5`).

## 7. Среда, совместимость, границы

Pinned user-local LLVM 14.0.0 абсолютными путями
(`$HOME/.local/llvm-14/usr/lib/llvm-14/bin/{opt,llc,llvm-config}`)
с записанным `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
(где L выше) для извлечённых инструментов, rpath-caveat плана;
dotnet 10.0.401 (`$HOME/.dotnet/dotnet`), gcc 11.4.0; target
`x86_64-pc-linux-gnu`. Context7 (`/dotnet/runtime`:
TCS с RunContinuationsAsynchronously — continuations никогда
не выполняются inline на completing-потоке,
`canInlineContinuations=false`, планируются асинхронно;
`TrySetCanceled(token)` переводит Task в Canceled)
консультировался до изменения; codegraph первым по
production C# (production не тронут и не маршрут; `.pdca`-
прототип вне production-индекса, факты проверены чтением и
компилятором). Provisioning/downloads/sudo не выполнялись.
Compat: vs HEAD и cumulative vs task-start
`a35bd10c25993937e578e981adc92c2c908fc7a4` PASS
(backward-compatible; tracked-дельта только `.pdca/`).
Артефакты шагов 24–32/64 hash-checked неизменны
(runner pins + verifier §1). Не заявляется: миграция в
before/inline, гонка отмены с completion, concurrent ABA,
cleanup под forced GC, новые гарантии containment, миграция
при каждом await. Полный #105 остаётся открытым.

## 8. Воспроизведение

```
python3 .pdca/issue-104-105/rv1/step65/run_step65.py   # exit 0, failures=[]
python3 .pdca/issue-104-105/rv1/step65/collect_compat65.py  # exit 0, PASS
python3 .pdca/issue-104-105/rv1/step65/verify_step65.py  # exit 0, 183/183 PASS
```

Точные argv/exit/версии/target каждого этапа — в `logs/`
(runner пишет recorded UTC, argv, LD_LIBRARY_PATH, exit на
каждый запуск). Коммита до независимого CHECK нет;
push/PR/fetch/publication не выполнялись.
