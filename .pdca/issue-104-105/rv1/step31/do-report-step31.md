# DO report — Step 31: передача ошибки CLR Task через native ABI

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step31/`
  (компилятор `compiler/kolt_fault_native.py`, мост `bridge/bridge.c`,
  host `host/Program.cs`, fixture-fault, samples).
  Production, штатная сборка и существующие тесты не изменялись
  (backward-compatible; compat от HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-FAULT-1..3`: фактический Kolt `await` с реальным
  CLR Task через native C ABI trampoline и opaque token; принятый
  claim-протокол шага 30 (`@kolt_resume_token`/`@kolt_token_ack_yield` →
  единственная internal claim-функция, один cmpxchg) сохранён; host
  сначала доказывает yield acknowledgement (stage11→stage5,
  `HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 loop-диспатча при
  Pending), и только затем fixture `FaultPending()` завершает тот же
  Task контролируемым `InvalidOperationException
  ("kolt-step31-fixture-fault")`. CLR continuation напрямую вызывает
  trampoline; resume-сегмент ветвится по `kolt_clr_task_is_faulted`
  до любого извлечения результата: fault-ветка маппит сохранённое
  исключение в код 31031 без доступа к `.Result` и без бросков через
  reverse-PInvoke, отпускает handle один раз и сохраняет терминальный
  исход `result=-987654321 fault_kind=2 fault_code=31031` — без
  вычисления `seed+value` и без результата 42. Та же frame
  возобновляется ровно один раз, reprobe stage9 refused, destroys по
  одному, token release 1/0, retired-пробы обеих entry `INT_MIN`.
- Контроли: success-регрессия `after` на том же бинаре/библиотеке
  (`result=42/35 faultKind=0`, extract ровно один) и completed fast
  path (`result=42 claim=0`, fault-запросов 0), Task-only obtain
  (`bridges 1/0/0/0/0`) отдельно, без fault-кредита; fault-предикат
  принимает fault(success)-трассы под своими режимами и отклоняет
  кросс-режимные и контроли; same-path чувствительность call/fault
  против nocall; int-срез 19/-7 и 51/11; 10 unsupported/binding проб
  exit 1.
- Прогоны: runner `run_step31.py` exit 0 с первого полного запуска,
  `failures=[]` (4 fault-прогона seed7×2/0/10, 2 after, fastcompleted,
  obtain — все exit 0, stderr пуст, unhandled-текста нет; процесс
  завершается нормально, терминальный fault несёт token/ABI-значение).
  Verifier `verify_step31.py` 91/91 PASS exit 0 (первый проход 89/91 и
  второй 90/91 — дефекты срезов областей в самом verifier, снимки
  сохранены в `logs/first-failed/`; кандидат при этом не менялся).
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; Context7
  консультировался до interop-кода (`TrySetException` → Faulted;
  `.Result` на faulted бросает AggregateException), codegraph —
  первым по C#-символам. Точные argv/exit/версии/target — в `logs/`.
- Не заявляется: fault при других порядках, отмена, миграция на
  fault-пути, общая атомарность вне сценария ack→fault,
  гонки/cancel-release-destroy/ABA/GC-стресс, измерения, смешанный
  прототип. Полный #105 целиком не принят; вердикт принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
