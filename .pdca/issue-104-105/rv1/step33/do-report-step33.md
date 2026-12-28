# DO report — Step 33: гонка успешного завершения и отмены одного CLR Task

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step33/`
  (компилятор `compiler/kolt_race_native.py` — байт-в-байт принятый
  компилятор шага 32, мост `bridge/bridge.c` неизменен, host
  `host/Program.cs`, fixture-race, samples). Production, штатная сборка
  и существующие тесты не изменялись (backward-compatible; compat от
  HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-CANCEL-RACE-1..3`: фактический Kolt `await` с
  реальным pending CLR Task через native C ABI trampoline и opaque
  token; принятый claim-протокол шага 30 и cancel/fault/success ветки
  шага 32 сохранены без изменений. Дельта шага — fixture-race +
  host-ветка гонки: после доказанного yield acknowledgement
  (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 loop-диспатча при
  Pending) два выделенных OS-потока входят в перекрывающиеся попытки
  терминального перехода одного и того же Task — `RaceCompletePending`
  (`TrySetResult(35)`) и `RaceCancelPending` (`cts.Cancel()` →
  синхронный callback `TrySetCanceled`). Детерминированность даёт
  гейт внутри попытки проигравшего: в race-success cancel-callback
  блокируется внутри `Cancel()` до `TrySetCanceled`, пока success
  выигрывает; в race-cancel success-поток блокируется внутри
  `RaceCompletePending` до `TrySetResult`, пока cancel выигрывает.
  Перекрытие интервалов попыток доказывается seq/TID-событиями:
  оба ENTER seq < winner TRY_RETURN seq < loser TRY_RETURN seq,
  TIDs попыток попарно различны и отличны от loop-owner A; ровно один
  TrySet возвращает true, второй (уже вошедший, не начавшийся после
  терминального состояния) возвращает false и ничего не меняет.
  Та же frame возобновляется ровно один раз после единственного
  claim; исход — success `seed+35` (42/35, result extraction ровно
  один раз) в race-success и чистый canceled `-987654322`/kind3/
  code32031 без result/fault extraction в race-cancel; reprobe
  stage9 refused, destroys по одному, token release 1/0, retired-пробы
  обеих entry `INT_MIN`.
- Контроли: последовательная cancel-регрессия шага 32 на том же lib
  (mode=cancel, без race-событий), fault-регрессия шага 31 на том же
  lib (`-987654321`/kind2/31031), success-регрессия `after` на том же
  cancel-бинаре (42/35), completed fast path (`claim=0`), Task-only
  obtain — отдельно, без race-кредита; race-предикат принимает
  race/последовательные трассы под своими режимами и отклоняет
  кросс-режимные и контроли (5 accept / 8 reject); same-path
  чувствительность call/cancel против nocall; int-срез 19/-7 и 51/11;
  10 unsupported/binding проб exit 1.
- Прогоны: runner `run_step33.py` exit 0 с первого полного запуска,
  `failures=[]` (2 race-success seed7/0, 2 race-cancel seed7/10,
  2 sequential cancel, 2 faultreg, 2 after, fastcompleted, obtain —
  все exit 0, stderr пуст, unhandled-текста нет). Verifier
  `verify_step33.py` 167/167 PASS exit 0 (первый проход 166/167 —
  только собственная preservation-проверка снимка первого прохода,
  снимок сохранён в `logs/first-failed/`; кандидат при этом не менялся).
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; Context7
  консультировался до interop-кода (`TrySetResult`/`TrySetCanceled`
  возвращают false на финальном Task — первый completion выигрывает;
  `Cancel()` не возвращается до завершения callback'ов, callbackи
  синхронны на вызывающем потоке), codegraph — первым по C#-символам.
  Точные argv/exit/версии/target — в `logs/`.
- Не заявляется: одновременное исполнение обеих CAS-инструкций внутри
  TCS (перекрываются интервалы попыток), гонки с release/destroy,
  поздний teardown, ABA, forced GC, общая race-безопасность реестра,
  миграция корутины по TID участников, измерения, смешанный прототип.
  Полный #105 целиком не принят; вердикт принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
