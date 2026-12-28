# Observation — Step 64: миграция fault-пути A→B после подтверждённого yield (#105, срез 105-FAULT-MIGRATION)

Fresh sole writer `ses_d450434ffffe5coUOUilZrY2Om`; outgoing writer шага 63
`ses_d4510a62affeLNiIN1fpKCd5qn` idle/manual, no live handles. Root
`/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
`experiment/104-105-native-async`, HEAD до открытия
`0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816`; boundary pair attested pre-open
sha256 `844476e0f1d4e1d93eb0d1aa1bf171504b2ce6cb5ec90943147b269d3d68757e`
(cmp exit 0, 3099068/3099068; mtimes 2026-12-28 09:49:18 +0500 /
09:49:23 +0500; superseding ee701919… pair). Frozen PLAN
`plan-step64-boundary.md` sha256
`f5781a50372afa82428e30e20e4ce61cbcc7acfc91fc3e418bca9611511971d2`,
criteria `105-FAULT-MIGRATION-1..4`. Counters `N=64/r=1/n=1/3`.
Evidence root: `.pdca/issue-104-105/rv1/step64/`. DO выносит вердикт не
предрешает: кандидат заморожен pending primary attestation + CHECK.

## 1. Протокол без изменений + дельта шага (host: порядок `faultmig`)

Компилятор и мост **байт-в-байт** приняты из шагов 31/61/62/63:
`compiler/kolt_fault_native.py` sha256
`0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0`,
`bridge/bridge.c` sha256
`e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5`;
pre-lowering IR `build/migrationawait.ll` sha256
`5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad` и
библиотека `build/libfaultawait.so` sha256
`e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1`
идентичны шагам 31/61/62/63. В протокол входят: единственный
синхронизированный claim (`@kolt_resume_token` outcome +32 /
`@kolt_token_ack_yield` ack +36, seq_cst store+fence, один cmpxchg
на +24, origin 1=completion/2=ack), fault-ветка resume-сегмента до
любого извлечения результата (`kolt_clr_task_is_faulted` →
`kolt_clr_task_fault_code`, без `.Result`), и внутрикоровутинные
пробы шага 29 (`probe_before` непосредственно перед `coro.suspend`,
`probe_after` первой инструкцией resume-сегмента до
`is_faulted`-запроса; verifier проверяет обе позиции в IR).

Дельта шага 64 — только host и доказательный слой:

- `host/Program.cs` sha256
  `924626a8dbf5b08278b10066238843154ec131a1a5b9bf811a31720d56116ff5`
  (из принятого host шага 63 адаптером `adapt_host64.py`): новый
  режим `faultmig` на существующем FaultHost (fixture-faultdiag,
  TCS с `RunContinuationsAsynchronously`, plain `FaultPending()`
  → `InvalidOperationException("kolt-step31-fixture-fault")`,
  код 31031). `faultmig` идёт принятым plain-fault ack-first
  путём (`faultMode` включает `faultMig`), плюс: поле
  `_faultExtractOsTid`, записываемое в fault-code callback'е
  (вызывается из возобновлённого сегмента на B), явный
  faultmig-`Expect` в probe_after-блоке (distinct continuation
  thread + `faultExtractOsTid == probeAfterTid != A`) и RESULT-поля
  `faultMig=1/0`, `faultExtractOsTid`. Новых fixture/host-проектов
  не требуется: faultmig переиспользует принятую plain-fault
  организацию A (loop-owner) — это и есть проверяемый порядок
  (ack → loop Pending → fault того же Task → continuation на B).
- `faultmig_predicate64.py` sha256
  `c2160860bd2dec8f6bab51791b0b3f6fd6c61bbaab3973d04ba4d5847b863a98`
  (из принятого предиката шага 63): главное отличие от
  предшественников — предикаты шагов 31/61/62/63 принимали
  fault-трассы без требования distinct probe_after TID на
  fault-пути (миграция потому и не засчитывалась). Предикат 64 в
  режиме `faultmig` дополнительно требует: `afterTid != beforeTid`
  и `!= THREAD_A_ENTER osTid` (`distinct=1`, `match_a=1`),
  `RESULT aTid==beforeTid`, `faultMig=1` при
  `earlyFault=inlineFault=0`, `faultExtractOsTid==afterTid` и
  `TASK_FAULT_EXTRACT osTid==afterTid`, A жив при входе в
  continuation (`THREAD_A_ALIVE_AT_CONTINUATION_ENTER
  aThreadAlive=True`, aOsTid==before, continuationOsTid==after) и
  при probe_after (`a_alive=1`), stage=6 claim-трасса на B для
  того же token, token/childframe/seqs 1/1 между пробами,
  handle/taskId-связку gate→continuation→extract для одного Task.

## 2. Faultmig-путь (105-FAULT-MIGRATION-1..3)

Один воспроизводимый сценарий `after` (3 прогона: seed7×2, seed0;
все exit 0, stderr пуст, `logs/run-faultmig-*.log`,
`logs/fault-summary.log` sha256
`4aa8e1b58e44fb7e65ea9727c2785d0d276192f0adede6f518bf737103fe386a`):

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
   taskState=Pending/tokenDone=0/claim=0): fixture удерживает
   fault, прогресс loop наблюдаем до fault'а.
4. Только теперь `HOST_FAULTING_GATE` → тот же Task переходит в
   `Faulted` (`HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted
   acked=1 outcome=0 claim=0`, тот же handle).
5. CLR continuation на **отличном** потоке B (TCS с RCA →
   continuation никогда не inline на completing-потоке;
   `TaskScheduler.Default`): `CLR_CONTINUATION_ENTER
   antecedentStatus=Faulted osTid=<B>`,
   `THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True`,
   stage1 → единственный claim stage6 (origin=1, тот же token,
   osTid=B), resume **той же frame** на B:
   `CORO_PROBE_AFTER tid=<B> a_tid=<A> a_alive=1 distinct=1
   procPath=/proc/<pid>/task/<A>` — первый resume-сегмент
   внутри той же сгенерированной корутины, тот же
   token/childframe, seqs 1/1. Пример run1: A=1580390, B=1580407.
6. Продолжение на B обрабатывает fault **того же Task**:
   fault-ветка без `.Result` →
   `TASK_FAULT_EXTRACT status=Faulted
   innerType=System.InvalidOperationException
   innerMessage=kolt-step31-fixture-fault faultCode=31031
   osTid=<B>` ровно один раз, после probe_after;
   `RESULT=OK mode=faultmig result=-987654321 faultKind=2
   faultCode=31031 origin=1 faultMig=1 faultExtractOsTid=<B>`
   — ровно один терминальный fault нативному вызывающему, без
   success (не seed+35), cancellation и managed unwinding через
   C ABI (trampoline вернул `-987654321` как значение).

Отличие от completed path / ранней публикации / подставленного
статуса: единственный `is_completed`-запрос наблюдает
`completed=False` до suspend; fault публикуется только после
`HOST_ACK_RETURN` с `outcome=0` (stage4 отсутствует, stage5 один);
`TASK_FAULT_EXTRACT` привязан к `status=Faulted` того же
handle/taskId и к коду конкретного fixture-исключения, а не к
самому host'у; inline/before same-thread трассы предикатом
faultmig отклоняются (см. §5).

## 3. Lifetime, claim, retired (105-FAULT-MIGRATION-4)

- Один claim: stage6 ровно один (origin=1 на B), resume_count=1;
  живой reprobe на A после завершения — stage9 refused, claim и
  resume_count остаются 1; concurrent destroy в проверяемом
  порядке нет.
- Исключение ссылок на стек A: значения, живущие через точку
  suspend (seed, task handle), lowering спиллит в coro-frame;
  host на A после возврата suspend держит только opaque
  handle/token/frame-указатели как значения и frame не
  разыменовывает. Между suspend return и claim A трогает только
  token-флаги через bridge-входовые функции ack (token жив в
  bridge live registry; ack при outcome=0 возвращается deferred
  stage5, frame не resume'ится) и rooted Task handle через
  bridge getters/loop-пробы. Доступ B к frame открывается
  единственным claim: seq_cst store/fence/load обоих флагов +
  один cmpxchg-winner дают happens-before для resume на B.
  После fault gate A блокируется на done-событии bench'а;
  A возобновляет чтение token/frame и cleanup только после
  возврата trampoline на B (continuation set done event) —
  синхронизация через событие, loop-affine cleanup
  (destroy child/parent, token release, retired-пробы) на A.
- Валидность: Task handle rooted в host table до единственного
  generated release в fault-ветке на B (второй host-release
  ret=0/Missing); token жив в bridge registry от create до
  host release после destroys на A (release 1/0, bridge ровно
  один); frame destroy ровно один раз на A после done;
  diagnostic/fault данные извлечены до release;
  retired token отказывается bridge registry без разыменования
  (stage10×2, INT_MIN, retiredClaim 1 до/после).

## 4. Метаданные, capability, IR (статика)

Inspector (`Step64Inspector`) разрешает ту же сигнатуру
`Task<int> ReadAsync()` на completed/pending/faultdiag/
faultinline/step24 сборках (`logs/metadata-*.log`,
`build/metadata-descriptor.json` blob `00001512390108`,
`build/faultawait-capability.json`: readValue directAwait=true,
caller canSuspend=true, obtainTask=false). IR: единственная
cmpxchg на token+24; success-ветка извлекает результат без
fault_code, fault-ветка — fault_code/release без result;
probe_before непосредственно перед `coro.suspend`, probe_after
первым в resume-сегменте до `is_faulted` (verifier §3).

## 5. Контроли и чувствительность (без migration-кредита)

- Регрессии на той же библиотеке (все exit 0): faultinline
  (шаг 63, origin=2, same-thread A), faultbefore (шаг 62,
  origin=2), faultdiag (шаг 61, origin=1, 31061), plain fault
  (31031), after success 42/35 (faultKind=0; принятая
  success-проверка `7 + 35 = 42` не заменяется), fastcompleted
  (claim=0/register=0, без проб), obtain (Task-only).
- Предикат `faultmig_predicate64.py`: **8 accept / 31 reject**
  (`logs/regression-fault-summary.log` sha256
  `06df8de81186f5a6e315c2a725acc5afc6770eac77af3f070b41e868a1ce48e9`).
  Ключевые reject'ы: `faultmig-on-faultinline` и
  `faultmig-on-faultbefore` отклонены в т.ч. по
  distinctness/origin/stage5 (same-thread fault не засчитывается
  как миграция); `faultmig-on-after` — success без fault;
  `faultmig-on-faultdiag` — другой код/режим;
  `faultmig-on-faultreg` — plain fault без faultmig-полей;
  обратные кросс-режимные и fastcompleted/obtain отклонены.
- Чувствительность same-path: call (`faultmig` на FaultHost)
  invocations=1/result=-987654321/faultCode=31031 против nocall
  invocations=0 (`logs/sensitivity-summary.log`,
  `sensitivity/preserved/`).
- Integer-срез 19/-7 (v1) и 51/11 (v2); 10 unsupported/binding
  проб exit 1 без выходного файла.

## 6. Сохранённые неудачи

- `adapt_runner64.py` первый запуск остановился на assert якоря
  fault-summary note до любой записи (якорь в адаптере исправлен
  на короткий уникальный; кандидат runner'а попыткой не менялся).
- Runner первый полный проход exit 0, `failures=[]`.
- Verifier первый проход 223/224: единственная FAIL —
  собственная preservation-проверка `first-verifier-pass-
  preserved` до существования снимка; снимок сохранён дословно
  `logs/first-failed/verify-step64-firstpass.log` sha256
  `903f86d6c16dbb8e450d05de3504ff8210d215467a4fb1deb38b5a88ac7e14e5`
  (скрипт `preserve_firstpass64.py`), кандидат (трассы/host/
  fixture/IR) между проходами verifier'а не менялся; финальный
  verifier **224/224 PASS** exit 0
  (`logs/verify-step64.log` sha256
  `46caa72c7684fe06a044394192242559ca0e220f22e692a8cbdc93896d66564d`).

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
ContinueWithCore + TaskScheduler.Default → thread pool)
консультировался до изменения; codegraph первым по
production C# (production не тронут и не маршрут; `.pdca`-
прототип вне production-индекса, факты проверены чтением и
компилятором). Provisioning/downloads/sudo не выполнялись.
Compat: vs HEAD и cumulative vs task-start
`a35bd10c25993937e578e981adc92c2c908fc7a4` PASS
(backward-compatible; tracked-дельта только `.pdca/`).
Артефакты шагов 24–31/56/61/62/63 hash-checked неизменны
(runner pins + verifier §1). Не заявляется: миграция в
before/inline (same-thread трассы шагами 62/63 приняты только
как свои порядки), отмена на B и её различение, другие
диагностические accessor, конкурентный ABA, cleanup под
forced GC, измерения, миграция при каждом await. Полный #105
остаётся открытым.

## 8. Воспроизведение

```
python3 .pdca/issue-104-105/rv1/step64/run_step64.py   # exit 0, failures=[]
python3 .pdca/issue-104-105/rv1/step64/collect_compat64.py  # exit 0, PASS
python3 .pdca/issue-104-105/rv1/step64/verify_step64.py  # exit 0, 224/224 PASS
```

Точные argv/exit/версии/target каждого этапа — в `logs/`
(runner пишет recorded UTC, argv, LD_LIBRARY_PATH, exit на
каждый запуск). Коммита до независимого CHECK нет;
push/PR/fetch/publication не выполнялись.
