# PLAN — открыть шаг 67: доставить отмену при inline completion

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 66 закрыт (`N=66/r=1/n=1/3`), чистый HEAD `fe57954d0e035feb68ee924eb078132fcbfe22a4`. Принята отмена после возврата ramp, но до acknowledgement: callback на B опубликовал исход, а frame возобновилась на A. Это не inline cancellation и не миграция. Шаги 56 и 63 подтвердили inline-тайминг для success и fault соответственно; готовый контроль inline cancellation не подтверждён.

## Результат и приёмка шага 67

**Один воспроизводимый inline-cancellation сценарий:** реальный `Task<int>`, первоначально pending в Kolt `await`, переходит в `Canceled` внутри ещё не вернувшегося вызова регистрации. Его continuation публикует отмену inline; сгенерированная frame возобновляется ровно один раз только после подтверждённого yield.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-INLINE-CANCEL-1` — из `105-P1..2`, `105-D1..2` | Фактический Kolt-исходник компилируется в исполняемую native-корутину. Тот же Task, который наблюдался pending при выборе пути `await`, становится `Canceled` в активном вызове регистрации. Его реальный CLR continuation **вложенно, на потоке регистрации** вызывает native C ABI trampoline с opaque operation token до возврата из регистрации. | Исходник, generated IR и записанные при запуске состояние Task, границы регистрации, OS TID и вложенный вызов отличают этот случай от уже отменённого Task, callback другого потока между метками регистрации и `before` после возврата ramp. |
| `105-INLINE-CANCEL-2` — из `105-P3`, `105-E2`, `105-D1..2` | Inline-публикация откладывается: до acknowledgement нет claim, resume или терминальной доставки. После фактического yield и его подтверждения единственный синхронизированный claim приводит к одному resume той же сгенерированной frame. Native caller получает ровно один `canceled`, не `fault` или `success`; нет re-entry, потерянного исхода или managed unwinding через C ABI. | Последовательность `Canceled → inline publication → defer → yield/ack → claim → resume → native canceled`, связанная с тем же Task, token и frame, показывает реальную доставку, а не отмену только continuation или статус, подставленный хостом. |
| `105-INLINE-CANCEL-3` — из `105-P4`, `105-E2`, `105-D2` | Task handle, token и frame остаются действительными до последнего использования, включая активную регистрацию. Cleanup однократен; нет обращения через retired token в проверенном сценарии. | События владения и освобождения наблюдаются до выхода процесса. Рецепт фиксирует фактические команды, версии, target и exit codes. |

DO выбирает способ получить управляемую inline cancellation, CHECK — доказательство. Сохраняются прямой CLR → native путь без libuv wakeup, синхронного ожидания, polling, выделенного ожидающего потока или Kolt scheduler и loop affinity для соответствующих операций.

**Не засчитывать** миграцию в `before` или `inline`, прогресс loop в `before`, гонку completion/cancellation, concurrent ABA или cleanup под forced GC. Inline TID доказывает порядок регистрации, не перенос корутины. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=66 → N=67` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 67 с `pdca-dotnet`.**
