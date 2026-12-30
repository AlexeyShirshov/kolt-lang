# DO report — Step 36: перекрытие callback и teardown, оба порядка владения

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step36/`
  (компилятор `compiler/kolt_own_native.py` sha256 `72128018…626c1d`,
  мост `bridge/bridge.c` sha256 `b855b9cd…57490`, host
  `host/Program.cs` sha256 `1a372264…6a5ba7`, fixture-cancel неизменен).
  Production, штатная сборка и существующие тесты не изменялись
  (backward-compatible; compat от HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-TEARDOWN-RACE-1..3`: единый bridge ownership
  gate (mutex/cond control-реестр по pointer-value:
  `OPEN/RESUME_HELD/TEARDOWN_CLOSED/RESUME_DONE`); generated
  `@kolt_resume_token` первым вызывает gate до любого разыменования
  token, claimed-путь после stage-3 выпускает ownership
  (HELD→DONE+broadcast). После доказанного yield-ack и 3 loop-диспатчей
  teardown-attempt поток TD входит до completion gate; тот же Task
  завершается, фактический раннее зарегистрированный CLR continuation
  входит на pool-потоке с тем же Task-объектом/token/frame. Два
  детерминированных перекрывающихся сценария (гейты внутри попыток в
  стиле принятой гонки шага 33; решение — только атомарный gate):
  own-resume — continuation покупает OPEN→HELD и держится внутри
  исполняющейся frame (`OWN_RESUME_INSIDE`, state=1), пока TD close
  получает HELD ret=2 и ждёт на bridge cond; затем один прямой resume
  возвращает seed+35 (42/35), generated release wakes TD, A join'ит TD
  deferred до cleanup; own-teardown — continuation входит и держится
  до trampoline (`OWN_CALLBACK_ATTEMPT_ENTER`), TD close выигрывает
  OPEN→CLOSED ret=1, loop-owner A разрушает/release ровно один раз,
  только потом continuation вызывает trampoline и отклоняется gate'ом
  stage12 до любого freed-state доступа (без resume/second outcome/
  repeat destroy, ownershipState=2 сохраняется после free).
  Loop-affine destroy/release — только на A в обоих режимах.
- Контроли: живые регрессии на том же lib без own-кредита — gc шага 35,
  late шага 34 (stage10 none_retired), sequential cancel, fault,
  after (42/35), race-success/race-cancel шага 33; completed fast path
  (`claim=0`), Task-only obtain — отдельно; own-предикат принимает
  трассы только под своими режимами с seq/index-перекрытием и
  отклоняет кросс-режимные и контроли (13 accept / 21 reject);
  same-path чувствительность call/cancel против nocall; int-срез
  19/-7 и 51/11; 10 unsupported/binding проб exit 1.
- Прогоны: runner `run_step36.py` exit 0 `failures=[]` на финальном
  кандидате (2 own-resume, 2 own-teardown, 2 gc, 2 late, 2 cancel,
  2 faultreg, 2 after, race ×2 режима, fastcompleted, obtain — все
  exit 0, stderr пуст). Сохранённые неудачи: попытка runner 1 exit 1
  только predicate receipts own (wait-seq равен seq входа в wait;
  общий `HOST_LATE_OUTCOME_WAIT` print в own-teardown) — снимки
  `logs/first-failed/runner1/`, исправлено `fix_predicate36.py`
  (seq-форма + `HOST_OWN_OUTCOME_WAIT` print, протокол не менялся);
  попытка 2 exit 0 с `taskId=-1` в joined-печати — трассы в
  `logs/first-failed/runner2/`, исправлено печатание из снапшота,
  runner перезапущен; verifier первый проход 292/293 —
  preservation-снимок, сохранён в `logs/first-failed/`, кандидат не
  менялся. Verifier `verify_step36.py` 293/293 PASS exit 0.
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; новых .NET API вне
  уже использованных в принятом host-коде не вводилось (отдельный
  Context7 не требовался), codegraph — первым по production
  C#-символам (прототип `.pdca/` вне индекса). Точные argv/exit/
  версии/target — в `logs/`.
- Не заявляется: общая потокобезопасность реестра вне проверенных
  путей, ABA/переиспользование token, GC-перекрытие, миграция,
  concurrent completions независимых операций, одновременное
  исполнение внутренних CAS, гонка ack-entry, измерения, смешанный
  прототип — только два детерминированных случая перекрытия callback
  и teardown после подтверждённого yield. Полный #105 целиком не
  принят; вердикт принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
