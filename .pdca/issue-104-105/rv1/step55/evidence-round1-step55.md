# Evidence round 1 — Step 55: сохранение handoff-порядков `before`/`inline` на новом ABI

Статус: evidence-only сбор свидетельств по `CHECK → DO` (`check-report-step55-r1.md`
sha256 `9ad69f435a631b869abba0b16faea4acdebea9bbe5e5fc396c77fe8b5cd1c6fc`,
вердикт `not accepted`, критерии `105-ASYNC-OUTCOME-1..3` met, не подтверждён
только п.17 boundary PLAN — сохранение принятых handoff-вариантов `before`
и `inline` шага 30 на изменённом ABI). Кандидат, библиотека, компилятор и
raw target-свидетельства не менялись; целевые extreme/fault/missing прогоны
не повторялись. Счётчики `N=55/r=1/n=1/3` неизменны. Вердикт не выносится.

## 1. Почему отдельный harness и как он привязан к кандидату

Принятый host шага 55 (`host/Program.cs`) режимов `before`/`inline` не
expose-ит: все pending-режимы там ack-first. Принятый host шага 30 эти
порядки имеет, но против прежнего односкалярного ABI и 5-аргументной
регистрации callbacks. Поэтому использован отдельный evidence-only harness
в этом каталоге раунда, без правок кандидата:

- `evidence-round1/host-handoff/Program.cs` sha256
  `bd6249c48fc800cf126f31c1a07fe01b81ea65ff86ce576546a780c7c3558caa` —
  копия принятого host шага 30 (sha256 `8ca39b83…02d0de5`), адаптированная
  скриптом `evidence-round1/transform_round1_55.py` (sha256
  `e175831dd51709654d04f58c332280aac5e6d51e7d796d8c83d0c1fd3863845e`)
  **только** в двух местах: (a) двухканальный ABI — делегат
  `void(IntPtr, out payload, out outcome)`, классификация только по
  outcome, ack/reprobe/retired-пробы как в кандидате; (b) регистрация
  9 callbacks с fault/cancel-запросами, отвечающими 0 (resume-сегмент
  кандидата запрашивает `is_canceled`/`is_faulted` до извлечения;
  harness-порядки — success-ветка). Логика порядков шага 30
  (before: gate до ack; inline: gate внутри registration callback)
  не менялась. Два последующих host-only фикса строк retired-проб
  (`fix_round1_first_attempt.py` sha256
  `b396870f423823d39e29a305c6f664eea5424376c4bdd975bd703627d1cd4d8b`,
  `fix_round1_first_attempt2.py` sha256
  `f1222caf7094187545b820be36e8ce95bc2ccaca40e5d621c77447facaacb016`)
  сохранили неудачные build-логи в `evidence-round1/logs/first-failed/`
  и `first-failed2/`; кандидат при этом не трогался.
- Фикстуры: `evidence-round1/fixture-pending/Reader.cs` sha256
  `534d95e8…7feb91` (байт-в-байт кандидатная pending-фикстура шага 55),
  `evidence-round1/fixture-inline/Reader.cs` sha256
  `f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27`
  (принятая inline-фикстура шага 30: TCS без
  `RunContinuationsAsynchronously`).
- Библиотека-кандидат запускалась без пересборки:
  `build/libasyncoutcome.so` sha256
  `c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a`
  и компилятор `compiler/kolt_async_outcome.py` sha256
  `4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf`
  сверены до и после прогонов (`evidence-round1/logs/candidate-binding*.log`,
  совпадение до и после).

Runner: `evidence-round1/run_round1_55.py` sha256
`7200011876763b14c4cce2bc7b9bc2e129cee2e6f390c88e534998dbffd078b4`,
exit 0, `failures=[]` (`evidence-round1/logs/summary.log`); dotnet 10.0.401,
pinned LLVM14 env записан в логах (`env-*.log`), target
`x86_64-pc-linux-gnu`, HEAD `340ee364e…` (`env-git-head.log`).

## 2. `step55-handoff-before-preservation` (публикация до ack)

Команда: `HandoffBeforeHost before <step55/build/libasyncoutcome.so> 7`,
exit 0, `RESULT=OK mode=before result=42 seed=7`
(`evidence-round1/logs/run-step55-handoff-before-preservation.log`):

- yield подтверждён до gate: `HOST_YIELD_OBSERVED … taskState=Pending
  outcome=0 acked=0 claim=0 tokenResult=0`, `CORO_PROBE_BEFORE` seq=1 на A;
- публикация исхода **до** ack: `HOST_GATE_COMPLETED_BEFORE_ACK
  completeRet=1 taskState=Completed outcome=0 acked=0 claim=0
  continuationEnter=0`, затем continuation на pool-потоке (osTid ≠ A):
  `RESUME_TRACE stage=4 … outcome=1 acked=0 claim=0 resume_count=0`
  (outcome опубликован, yield ещё не подтверждён → claim отложен),
  `CLR_CONTINUATION_AFTER_TRAMPOLINE … trampoline_result=0
  trampoline_outcome=1` — resume до подтверждённого yield нет:
  `HOST_DEFERRED_OBSERVED … outcome=1 acked=0 claim=0 tokenDone=0
  continuationOutcome=1`, extract отсутствует до ack;
- ack на A забирает claim ровно один раз: `HOST_ACK_RETURN …
  ack_outcome=0 ack_payload=42 acked=1 claim=1 origin=2 resume_count=1`;
  внутри resume-сегмента `TASK_RESULT_EXTRACT … result=35` (тот же
  handle), `RESUME_TRACE stage=2 … result=42 claim=1 resume_count=1
  origin=2`, `CORO_PROBE_AFTER … tid=A seq=1` (ack-path resume на A той же
  frame; порядок stage=6-claim → extract → stage=2 — claim-трейс пишется
  до `coro.resume`, см. §4);
- cleanup ровно один раз: destroys=2, tokenRelease=1/0, handle release
  один раз; retired-пробы после закрытия: outcome=2, dummy payload 0
  (`HOST_RETIRED_PROBE`, stage=13 ×2);
- мост-дельты 1/1/1/1/1 (read/isCompleted/result/release/register по
  `HOST_AFTER_RESUME_COUNTS`), continuationEnter ровно 1.

## 3. `step55-handoff-inline-preservation` (continuation внутри регистрации)

Команда: `HandoffInlineHost inline <step55/build/libasyncoutcome.so> 7`,
exit 0, `RESULT=OK mode=inline result=42 seed=7`
(`evidence-round1/logs/run-step55-handoff-inline-preservation.log`):

- gate выполняется внутри ещё не вернувшегося registration callback на A:
  `REGISTER_INLINE_GATE_BEFORE … taskCompletedBeforeGate=False` →
  `REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True`
  (тот же поток A), TCP без `RunContinuationsAsynchronously` →
  `ExecuteSynchronously`-continuation выполняется inline во время
  `ContinueWith`-регистрации, строго до `CONTINUATION_REGISTERED` и до
  фактической приостановки сгенерированного кода;
- публикация до ack и до suspend: `RESUME_TRACE stage=4 … outcome=1
  acked=0 claim=0 resume_count=0 osTid=A`,
  `CLR_CONTINUATION_AFTER_TRAMPOLINE … trampoline_result=0
  trampoline_outcome=1` на A; resume в ещё работающую корутину нет;
- после настоящего yield: `HOST_YIELD_OBSERVED … taskState=Completed
  outcome=1 acked=0 claim=0`, `HOST_DEFERRED_OBSERVED inlineAlready=True
  … continuationOutcome=1`;
- ack на A: ровно один claim/resume —
  `HOST_ACK_RETURN … ack_outcome=0 ack_payload=42 claim=1 origin=2
  resume_count=1`; `TASK_RESULT_EXTRACT … result=35`,
  `stage=2 result=42`, `CORO_PROBE_AFTER tid=A seq=1`, та же child-frame;
- cleanup ровно один раз (destroys=2, tokenRelease=1/0), retired-пробы
  outcome=2/dummy 0 (stage=13 ×2), continuationEnter ровно 1.

В обоих порядках успешный `42` проходит по новому ABI: deferred-ответ
continuation — outcome=1 с dummy payload 0 на отдельном канале,
публикация результата — ack-путь с outcome=0 и payload=42; значение 42
нигде не классифицируется по совпадению.

## 4. Claim-order уточнение и снапшоты

CHECK отметил неточность сводки DO: в целевых трассах claim (`stage=6`)
предшествует извлечению результата, а не следует за ним (claim пишется
до `coro.resume` в сгенерированном claim; extract/calculate выполняет
уже resume-сегмент). Формулировка в `do-report-step55.md` исправлена
только в этой фразе (новый sha256 `5253bd648680862e4ee1e012620d46e8170424fa1b581e18c9831eb352efad6e`);
проза observation шага 55 не переписывалась — её исходные байты сохранены
как снапшот кандидата, а трассы и настоящий отчёт фиксируют фактический
порядок stage=6 → extract → stage=2. Снапшоты до round-1 правок:
`n1-snapshots/` (status `87b9dc9d…`, do-report `b4ce1fd3…`, packet
`1319d694…`, receipt `78f4ada6…`, manifest.log).

## 5. Воспроизведение и границы

```bash
python3 .pdca/issue-104-105/rv1/step55/evidence-round1/run_round1_55.py   # exit 0 failures=[]
python3 .pdca/issue-104-105/rv1/step55/evidence-round1/verify_round1_55.py # exit 0
```

Вывод ограничен exercised порядками `before`/`inline` на неизменной
библиотеке с success-результатом 42; другие порядки с payload, миграция,
конкурентный ABA и forced GC не заявляются (как в исходном CHECK).
Целевые extreme-прогоны не повторялись; вердикт — за recheck CHECK.
