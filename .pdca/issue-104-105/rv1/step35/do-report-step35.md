# DO report — Step 35: lifetime pending await при forced GC

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step35/`
  (компилятор `compiler/kolt_gc_native.py` — байт-в-байт принятый
  компилятор шагов 32–34, мост `bridge/bridge.c` неизменен, host
  `host/Program.cs` sha256 `b240f70a…082`, fixture-cancel).
  Production, штатная сборка и существующие тесты не изменялись
  (backward-compatible; compat от HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-GC-LIFETIME-1..3`: фактический Kolt `await`
  с реальным pending CLR Task; после доказанного yield acknowledgement
  (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 loop-диспатча при
  Pending) loop-owner A, пока тот же Task ещё `WaitingForActivation`,
  снапшотит идентичность/связи (taskObjectId, token/child/parent,
  `liveRoots=1`, `rootAllocated=True`, frames not done), аллоцирует
  8388608 байт недостижимого мусора, читает
  `GC.CollectionCount(0/1/2)`/`GetTotalMemory(false)` перед сборкой,
  выполняет ровно одну forced blocking compacting gen2
  `GC.Collect(2, Forced, true, true)` + `WaitForPendingFinalizers` и
  перечитывает счётчики после возврата: `gen2Delta=1` в обоих seed'ах
  (0→1) — сборка фактически завершилась внутри интервала, а не только
  вызвана в исходнике. В `HOST_GC_COLLECT_RETURNED` тот же объект Task
  по-прежнему pending, rooted handle жив (`liveRoots=1`,
  `rootAllocated=True`), suspended child/parent frames не done,
  `tokenChildSame=True`, `continuationEnter=0`, bridge release/result
  = 0 — gate/result/cleanup ещё не выполнялись. Только после
  `HOST_GC_COMPLETE_CONFIRMED` тот же Task завершается
  (`CompletePending(35)`), и ранее зарегистрированный continuation
  фактически вызывается на pool-потоке: тот же handle/taskId/token,
  antecedent — тот же объект Task (`sameAsGcSnapshot=True`), одна
  claim/resume пара того же frame (`CORO_PROBE_AFTER seq=1`, та же
  childframe), `TASK_RESULT_EXTRACT result=35`, `tokenResult=seed+35`
  (42/35), без потерянного пробуждения. Cleanup generic success-пути:
  destroys=2 по одному, `tokenRelease=1/0`, retired resume/ack =
  `-2147483648`, `HOST_RELEASE_PROBE liveRoots=0 releaseCount=1`
  до выхода процесса; ручных trampoline-проб как источника resume нет.
- Контроли: живые регрессии на том же lib без gc-кредита —
  последовательная cancel шага 32, fault шага 31, after success
  (42/35), race-success/race-cancel шага 33, late шага 34
  (none_retired); completed fast path (`claim=0`), Task-only obtain —
  отдельно; gc-предикат принимает gc-трассы только под mode=gc с
  ростом gen2-счётчика внутри интервала и отклоняет кросс-режимные и
  контроли (9 accept / 13 reject); same-path чувствительность
  call/cancel против nocall; int-срез 19/-7 и 51/11; 10
  unsupported/binding проб exit 1.
- Прогоны: runner `run_step35.py` exit 0 `failures=[]` на финальном
  кандидате (2 gc seed7/seed0, 2 late, 2 sequential cancel, 2 faultreg,
  2 after, race-success/cancel, fastcompleted, obtain — все exit 0,
  stderr пуст). Сохранённые неудачи: битая конкатенация gc-note в
  адаптации runner исправлена `fix_runner_note35.py` до первого
  запуска (SyntaxError при py_compile, кандидат не запускался);
  verifier первый проход 232/234 — preservation-снимок и очерчивание
  сегмента late-проверки (gc-блок между late-блоком и `bool signaled`),
  исправлено только очерчиванием verifier'а
  (`fix_verify35_late_scope.py`), снимок первого прохода в
  `logs/first-failed/`; кандидат (host/compiler/bridge/IR) при этом не
  менялся. Verifier `verify_step35.py` 234/234 PASS exit 0.
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; Context7
  консультировался до нового GC-кода (`GC.CollectionCount` —
  документированный способ определить, что сборка поколения произошла
  с предыдущего чтения; Forced blocking `Collect` возвращается по
  завершении, gen2 блокирующий вызов дожидается/запускает gen2-сборку),
  codegraph — первым по C#-символам. Точные argv/exit/версии/target —
  в `logs/`.
- Не заявляется: безопасность при перекрытии callback/release/destroy,
  ABA, миграция, concurrent completions, общая GC-нагрузка/стресс,
  немедленная сборка объекта Task, измерения, смешанный прототип —
  только фактическая сборка внутри проверенного suspension-интервала с
  последующим прямым resume. Полный #105 целиком не принят; вердикт
  принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
