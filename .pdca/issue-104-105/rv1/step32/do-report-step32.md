# DO report — Step 32: передача отмены CLR Task через native ABI

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step32/`
  (компилятор `compiler/kolt_cancel_native.py`, мост `bridge/bridge.c`,
  host `host/Program.cs`, fixture-cancel, samples).
  Production, штатная сборка и существующие тесты не изменялись
  (backward-compatible; compat от HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-CANCEL-1..3`: фактический Kolt `await` с реальным
  pending CLR Task через native C ABI trampoline и opaque token; принятый
  claim-протокол шага 30 (`@kolt_resume_token`/`@kolt_token_ack_yield` →
  единственная internal claim-функция, один cmpxchg) и fault-ветка шага 31
  сохранены; добавлен ровно один cancel-шаг: resume-сегмент сначала
  запрашивает `kolt_clr_task_is_canceled` ДО fault-запроса и ДО любого
  извлечения результата. Host сначала доказывает yield acknowledgement
  (stage11→stage5, `HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 loop-диспатча
  при Pending с `bridgeRelease=0`), и только затем запрашивает отмену того
  же Task (`HOST_CANCEL_REQUESTING taskStatusBefore=WaitingForActivation
  bridgeReleaseBefore=0` → `RequestCancelPending()` → `CTS.Cancel()` →
  `HOST_CANCEL_REQUEST_RETURNED cancelRet=1 taskStatus=Canceled`); запрос сам
  по себе в зачёт не идёт — требуется наблюдаемый терминальный `Canceled`
  того же Task (gate, `antecedentStatus=Canceled` continuation,
  `TASK_CANCEL_QUERY/EXTRACT`). CLR continuation напрямую вызывает trampoline;
  cancel-ветка маппит терминальное состояние в код 32031 без доступа к
  `.Result`/`.Exception` и без бросков через reverse-PInvoke, отпускает handle
  один раз строго после extract и сохраняет терминальный исход
  `result=-987654322 outcome_kind=3 outcome_code=32031 cancel_flag=1` — без
  вычисления `seed+value` и без результата 42. Та же frame возобновляется ровно
  один раз, reprobe stage9 refused с тем же canceled-результатом, destroys по
  одному, token release 1/0, retired-пробы обеих entry `INT_MIN`.
- Контроли: fault-регрессия шага 31 на том же lib (`result=-987654321
  faultKind=2 faultCode=31031`, cancel-запрос отрицателен) и success-регрессия
  `after` на том же cancel-бинаре (`result=42/35 outcomeKind=0`), completed
  fast path (`result=42 claim=0`, fault/cancel-запросов 0), Task-only obtain
  (`bridges 1/0/0/0/0/0`) отдельно, без cancel-кредита; cancel-предикат
  принимает cancel/fault/after-трассы под своими режимами и отклоняет
  кросс-режимные и контроли (3 accept / 6 reject); same-path чувствительность
  call/cancel против nocall; int-срез 19/-7 и 51/11; 10 unsupported/binding
  проб exit 1.
- Прогоны: runner `run_step32.py` exit 0 с первого полного запуска,
  `failures=[]` (4 cancel-прогона seed7×2/0/10, 2 faultreg, 2 after,
  fastcompleted, obtain — все exit 0, stderr пуст, unhandled-текста нет;
  процесс завершается нормально, терминальный cancel несёт token/ABI-значение).
  Verifier `verify_step32.py` 132/132 PASS exit 0 (первый проход 131/132 —
  только собственная preservation-проверка снимка первого прохода, снимок
  сохранён в `logs/first-failed/`; кандидат при этом не менялся).
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; Context7
  консультировался до interop-кода (`TrySetCanceled(token)` → Canceled;
  token-callback'и синхронны внутри `Cancel()`; cancel-extraction читает
  только Status/IsCanceled и никогда не бросает), codegraph — первым по
  C#-символам. Точные argv/exit/версии/target — в `logs/`.
- Не заявляется: миграция при отмене, cancel при других порядках,
  гонки completion/cancellation/release/destroy, поздний teardown, ABA,
  GC-стресс, общая атомарность вне сценария ack→cancel, измерения,
  смешанный прототип. Полный #105 целиком не принят; вердикт принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
