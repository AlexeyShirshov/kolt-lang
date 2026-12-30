# DO report — Step 27 (fast-path await срез #105)

DO-свидетельство (не вердикт) при `N=27/r=1/n=1/3`, overlay pdca-dotnet
(наследует pdca-coder). Полный отчёт: `observation-step27.md` в этом каталоге.

## Что сделано

- Изолированный компилятор `compiler/kolt_fastawait_native.py` (sha256
  `b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1`):
  документированный поднабор с несколькими функциями; capability выводится из
  `await` (`readValue` directAwait=true) и распространяется по графу вызовов на
  прямого вызывающего (`caller` canSuspend=true при directAwait=false) без
  разметки — `suspend` в источнике отсутствует и как ключевое слово отклоняется;
  Task-only `obtainTask` остаётся canSuspend=false. Свидетельства: capability-JSON
  (`build/fastawait-capability.json`), capability-комментарии в IR и same-path
  nocall-контроль, где тот же caller при теле без await получает false.
- Сгенерированный native-код из фактического `samples/fastawait.kolt`:
  `build/fastawait.ll` → `opt -passes=verify` exit 0 → `llc -O0
  -mtriple=x86_64-pc-linux-gnu` exit 0 → `libfastawait.so` с мостом
  `bridge/bridge.c`. IR `readValue`: read_async → is_completed → (pending: trap |
  completed: result_i32 → release) → `add seed, value`; ни одного `llvm.coro`.
- Completed-fixture `fixture-completed/` (`Task.FromResult(35)` + инвентаризация):
  та же метаданная декларация, resolved-identity `Task`1/System.Threading.Tasks/I4`
  одна на completed/pending/step24 сборах (сырой blob completed = шагу 24 байт-в-байт).

## Прогоны (каждый — отдельный лог с argv/exit/UTC под `logs/`)

- Canonical fastawait ×3 (seed=7) + seed0/seed10: exit 0; задача создана внутри
  generated-вызова уже `completed=True status=RanToCompletion sameAsLast=True`;
  ровно один completed-запрос, ровно одно извлечение result=35 тем же handle,
  generated-release ret=1, повторная проба ret=0/`Missing`; thread id неизменен;
  результат 42/35/45 — сумма runtime-seed и 35 из **того же** Task, посчитана в native.
- Obtain-контроль того же модуля: мостовых query/extract/release generated-кодом нет
  (1/0/0/0/0), handle жив после форсированного GC.
- Pending-контроль: тот же caller на pending-fixture — `completed=False` → ветвь trap,
  `PENDING_UNSUPPORTED_BRIDGE … exit_code=87`, процесса завершён сразу, извлечения и
  возврата нет. Pending lowering не реализован и не подменён блокирующим ожиданием.
- Same-path чувствительность: тот же путь/argv, меняется только тело —
  вызов invocations=1/bridgeRead=1/result=42 против const-тела invocations=0/bridgeRead=0/result=42.
- Целочисленный срез новым компилятором: v1/v2 на (7,5),(0,0) = 19/−7 и 51/11.
- Negative ×8 exit 1 unsupported без выхода: suspend, task-как-Int, await на не-задаче,
  неизвестный вызов, await в return, чужой член, нет descriptor’а, поддельный descriptor.
- Verifier: 90/90 PASS exit 0 (`logs/verify-step27.log` sha256
  `2f9e3a916e77140757e19973ef3c043dcec2ac65302867489f99d511aa0f33ab`);
  первый проход 85/90 сохранён (дефект verifier’а, кандидат не менялся).
- Compat + task-start PASS (backward-compatible, tracked-дельта только `.pdca/`).
- Первые неудачи runner’а сохранены в `logs/first-runner-failed/`
  (эмиттер без типов аргументов в `opt`; argv-разбор obtain в host).

## Границы (не заявляется)

Нет pending-await lowering/continuation-регистрации, сохранения frame, миграции
между потоками, обоих порядков handoff, failure/cancel, гонок и смешанного
прототипа; handle-цикл наблюдался один на процесс без churn-стресса. Production
compiler/frontend/backend/stdlib, штатная сборка и существующие тесты не
изменялись; provisioning/downloads/sudo не выполнялись; коммита до CHECK нет.
