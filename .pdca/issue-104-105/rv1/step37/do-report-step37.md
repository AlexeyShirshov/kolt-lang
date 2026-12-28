# DO report — Step 37: конкурентное завершение двух независимых CLR Task

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step37/`
  (компилятор `compiler/kolt_multi_native.py` sha256 `72128018…626c1d` —
  байт-в-байт принятый шаг 36; мост `bridge/bridge.c` sha256
  `b855b9cd…57490` — байт-в-байт принятый шаг 36; host
  `host/Program.cs` sha256 `00eb8e60…72ea0`; новый
  `fixture-multi/Reader.cs` sha256 `1d890039…5841`). Production,
  штатная сборка и существующие тесты не изменялись
  (backward-compatible; compat от HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-MULTI-COMPLETE-1..3`: в одном процессе на
  общем экземпляре адаптера две сгенерированные из Kolt корутины
  одновременно pending на двух различных реальных `Task<int>`
  (fixture-multi слоты 0/1, invoked-order). Loop-owner A вызывает
  обе корутины, подтверждает оба yield (`HOST_MULTI_ACK1/2`), ведёт
  3 loop-диспатча при обеих pending, затем завершает оба Task
  различимыми значениями 111/222. Обе фактические CLR-continuation
  входят в trampoline/ownership-протокол на разных OS-потоках и
  перекрываются внутри своих frame (multi-hold в `OnIsCanceled`:
  первый прибывший внутри кадра ждёт второго, второй — возврата
  trampoline первого; сериализация внутри защищённого участка).
  Каждый continuation через native C ABI trampoline и свой opaque
  token покупает единственный synchronized claim только своей
  frame: extract своего Task (111/222), seed+значение своей frame
  (seed и seed+893), ровно один resume; перестановка наблюдаема
  (118/1122 при seed=7; 111/1115 при seed=0). Cleanup на A по
  операциям ровно однократно (destroy child+parent ×2, tokenRelease
  1/0 на операцию, retired INT_MIN×4), снимок op2 неизменен после
  cleanup op1; каждый handle освобождён generated-сегментом ровно
  один раз; прямой путь без libuv wakeup/polling/синхронного
  ожидания/выделенного потока/Kolt scheduler.
- Контроли: живые регрессии на том же lib без multi-кредита —
  own-resume/own-teardown шага 36, gc шага 35, late шага 34,
  sequential cancel шага 32, fault шага 31, after (42/35),
  race-success/race-cancel шага 33; completed fast path (`claim=0`),
  Task-only obtain — отдельно; multi-предикат принимает трассы
  только под mode=multi с seq/index-перекрытием обеих попыток и
  per-op привязкой Task/token/frame/TID и отклоняет кросс-режимные
  и контроли (15 accept / 28 reject); same-path чувствительность
  call/cancel против nocall; int-срез 19/-7 и 51/11; 10
  unsupported/binding проб exit 1.
- Прогоны: runner `run_step37.py` exit 0 `failures=[]` на финальном
  кандидате (2 multi seed7/seed0, 2 own-resume, 2 own-teardown,
  2 gc, 2 late, 2 cancel, 2 faultreg, 2 after, race ×2 режима,
  fastcompleted, obtain — все exit 0, stderr пуст). Сохранённые
  неудачи: целевой вызов 1 (каталога logs для stdout ещё не было;
  кандидат не запускался, повтор с mkdir); pre-run smoke
  multi-предиката (два instrument-якоря: префикс BEGIN_COMPLETIONS,
  REFUSED-строки в фильтре destroys — исправлены до формального
  runner); verifier первый проход 314/316 — preservation-снимок +
  `host-gc-source-order` якорь verifier (multi LOOP_DISPATCH
  раньше ack в глобальном find; исправлен только якорь поиска),
  снимок в `logs/first-failed/verify-step37-firstpass.log`, кандидат
  не менялся. Verifier `verify_step37.py` 316/316 PASS exit 0.
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; новых .NET API вне
  уже использованных в принятом host-коде не вводилось (отдельный
  Context7 не требовался), codegraph — первым по production
  C#-символам (прототип `.pdca/` вне индекса). Точные argv/exit/
  версии/target — в `logs/`.
- Не заявляется: одновременное исполнение внутренних CAS за
  Task-источники, миграция по TIDs участников, общая
  потокобезопасность реестра, ABA, GC-перекрытие, измерения,
  смешанный прототип — только перекрывающиеся попытки доставки
  двух проверенных успешных завершений. Полный #105 целиком не
  принят; вердикт принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
