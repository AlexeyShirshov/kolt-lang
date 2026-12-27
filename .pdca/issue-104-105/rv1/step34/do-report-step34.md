# DO report — Step 34: безопасная обработка CLR callback после teardown

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step34/`
  (компилятор `compiler/kolt_late_native.py` — байт-в-байт принятый
  компилятор шагов 32–33, мост `bridge/bridge.c` неизменен, host
  `host/Program.cs` sha256 `3a633d03…e8421`, fixture-cancel).
  Production, штатная сборка и существующие тесты не изменялись
  (backward-compatible; compat от HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-LATE-CALLBACK-1..3`: фактический Kolt `await`
  с реальным pending CLR Task; после доказанного yield acknowledgement
  (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 loop-диспатча при
  Pending) loop-owner A выполняет teardown, пока тот же Task ещё
  `WaitingForActivation`: destroy child/parent frame ровно по одному,
  token release ровно один раз (bridge retire-снапшот ptr/claim/result
  в отдельном статичном реестре, затем `free` токена), handle release
  ровно один раз (`liveRoots=0`). Только после
  `HOST_LATE_TEARDOWN_COMPLETE` тот же Task завершается
  (`CompletePending(35)`), и ранее зарегистрированный continuation
  фактически вызывается на pool-потоке: тот же handle/taskId/token,
  antecedent — тот же объект Task (`sameAsLateSnapshot=True`), одна
  stage10 retired-отказная трасса (`entry=resume_token`,
  trampoline `-2147483648`) до любого разыменования token/frame
  (IR: `@kolt_resume_token` сначала `kolt_clr_token_is_retired`,
  без getelementptr/load; bridge retired-функции без `->`). Claim
  остаётся 0 (снапшоты до/после = 0/0), resume нет (stage1/6/9 и
  probe_after отсутствуют), второго исхода нет (extract/release
  bridge-счётов 0 после регистрации), повторного destroy нет
  (destroys=2 после callback; вторые token/handle release = 0/0).
  Данные callback отделены от освобождённой frame/token: bridge
  retired-реестр и managed-замыкание continuation с antecedent.
  Ручных trampoline-проб в late-трассе нет.
- Контроли: живые регрессии на том же lib без late-кредита —
  последовательная cancel шага 32, fault шага 31, after success
  (42/35), race-success/race-cancel шага 33; completed fast path
  (`claim=0`), Task-only obtain — отдельно; late-предикат принимает
  late-трассы только под mode=late и отклоняет кросс-режимные и
  контроли (7 accept / 8 reject); same-path чувствительность
  call/cancel против nocall; int-срез 19/-7 и 51/11; 10
  unsupported/binding проб exit 1.
- Прогоны: runner `run_step34.py` exit 0 `failures=[]` на финальном
  кандидате (2 late seed7/seed0, 2 sequential cancel, 2 faultreg,
  2 after, race-success/cancel, fastcompleted, obtain — все exit 0,
  stderr пуст). Сохранённые неудачи: попытка 1 — CS0103 в host
  (`logs/dev-failed-runner1/`); попытка 2 — только инструментирование
  регрессий (stdout-порядок gate-done vs pool ENTER; race-статус
  после handle-release continuation), исправлено причинными
  маркерами запроса и чтением статуса через `Reader.LastTask`
  (`logs/dev-failed-runner2/`), компилятор/мост/IR неизменны.
  Verifier `verify_step34.py` 202/202 PASS exit 0 (первый проход
  201/202 — только preservation-снимок, сохранён в
  `logs/first-failed/`; кандидат при этом не менялся).
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; Context7
  консультировался до interop-кода (continuation не планируется до
  завершения antecedent; `RunContinuationsAsynchronously` ставит
  continuation в асинхронную очередь), codegraph — первым по
  C#-символам. Точные argv/exit/версии/target — в `logs/`.
- Не заявляется: одновременность teardown/callback, гонки с
  release/destroy, ABA, forced GC, общая конкурентная безопасность,
  измерения, смешанный прототип — только упорядоченный late callback.
  Полный #105 целиком не принят; вердикт принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
