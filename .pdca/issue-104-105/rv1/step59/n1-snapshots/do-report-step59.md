# DO report — Step 59: forced GC при перекрытии callback и teardown, callback выигрывает

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step59/`
  (компилятор `compiler/kolt_own_native.py` и мост `bridge/bridge.c` —
  байт-в-байт принятые артефакты шага 36, sha256 `72128018…626c1d` /
  `b855b9cd…57490`; host `host/Program.cs` sha256
  `fcbf4afb…2cfe7`, производный от host шага 36 только режимом
  `gc-own-resume`; IR canonical lib совпадает с шагом 36).
  Production, штатная сборка и существующие тесты не изменялись
  (backward-compatible; compat от HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-GC-OVERLAP-1..3`: один воспроизводимый сценарий
  из фактического Kolt `await` — после доказанного yield (`HOST_ACK_RETURN
  acked=1 outcome=0 claim=0`, 3 loop-диспатча при Pending) teardown-поток
  входит в попытку до completion gate; тот же Task завершается,
  фактический ранее зарегистрированный CLR continuation на pool-потоке
  покупает bridge ownership `OPEN→HELD` и держится внутри исполняющейся
  frame (`OWN_RESUME_INSIDE_ENTER`), пока TD close получает `HELD ret=2`
  и входит в bridge wait (seq=3). В этом интервале loop-owner A снапшотит
  обе активные попытки (`ownershipState=1`, `continuationEnter=1`,
  `continuationAfter=0`, `teardownReturned=0`, TD жив, `liveRoots=1`,
  `rootAllocated=True`, claim=1, frames not done, тот же Task/token/
  child/parent), аллоцирует 8388608 байт недостижимого мусора, читает
  `GC.CollectionCount(0/1/2)`/`GetTotalMemory(false)`, выполняет ровно
  одну forced blocking compacting gen2 `GC.Collect(2, Forced, true, true)`
  + `WaitForPendingFinalizers` и перечитывает счётчики: `gen2Delta=1`
  в обоих seed'ах (0→1, память 658720→208328 на seed7) при неизменном
  retention-снапшоте. Только после `HOST_GCOVERLAP_CONFIRMED` A
  освобождает callback: та же frame возобновляется ровно один раз
  (`TASK_RESULT_EXTRACT result=35`, `tokenResult=seed+35` 42/35),
  generated release `HELD→DONE` будит TD, teardown присоединяется
  deferred до cleanup; generic cleanup уничтожает/освобождает ровно
  один раз (`destroys=2`, `tokenRelease=1/0`, retired probes
  `-2147483648`, `HOST_RELEASE_PROBE liveRoots=0 releaseCount=1` до
  выхода). Прямой путь без libuv wakeup/polling/ожидания Task; ручных
  trampoline-проб как источника resume нет.
- Контроли: живые регрессии на том же lib без gc-overlap кредита —
  own-resume/own-teardown шага 36, gc шага 35, late шага 34,
  sequential cancel, fault, after (42/35), race-success/race-cancel
  шага 33; completed fast path (`claim=0`), Task-only obtain —
  отдельно; предикат принимает gc-own-трассы только под
  `mode=gc-own-resume` с ростом gen2-счётчика строго внутри overlap и
  отклоняет кросс-режимные и контроли (15 accept / 27 reject);
  same-path чувствительность call/cancel против nocall; int-срез
  19/-7 и 51/11; 10 unsupported/binding проб exit 1.
- Прогоны: runner `run_step59.py` exit 0 `failures=[]` с первого
  прохода на финальном кандидате (2 gc-own-resume seed7/seed0, 2
  own-resume, 2 own-teardown, 2 gc, 2 late, 2 cancel, 2 faultreg,
  2 after, race ×2 режима, fastcompleted, obtain — все exit 0,
  stderr пуст). Сохранённая неудача только verifier'а: первый проход
  319/323 — три хрупкости якорей verifier'а (глобальный поиск
  `GC.Collect` нашёл overlap-вызов шага 59 раньше блока шага 35;
  счётчик Collect==3 с предсуществующим obtain-вызовом; подсчёт
  `run=gc-` стал матчить `run=gc-own-resume-`) плюс собственная
  preservation-проверка; снимок первого прохода в
  `logs/first-failed/`, исправления только в verifier
  (`fix_verify59_firstpass.py`), кандидат (host/compiler/bridge/IR)
  при этом не менялся. Verifier `verify_step59.py` 323/323 PASS exit 0.
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; новых .NET API не
  вводилось — GC-вызовы переиспользованы дословно из принятого host
  шага 35, семантика переподтверждена по Microsoft Learn до кода
  (Context7/MS Learn), codegraph — первым по production C#-символам
  (прототип `.pdca/` вне индекса). Точные argv/exit/версии/target —
  в `logs/`.
- Не заявляется: второй порядок (teardown выигрывает) под forced GC,
  конкурентный ABA, другие межпоточные комбинации, одновременное
  исполнение resume и destroy, общая GC-нагрузка/стресс, немедленная
  сборка объекта Task, миграция, измерения, смешанный прототип —
  только фактическая сборка внутри проверенного overlap-интервала с
  последующим единственным прямым resume. Полный #105 целиком не
  принят; вердикт принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
