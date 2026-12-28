# PLAN — открыть шаг 66: доставить отмену, опубликованную до yield acknowledgement

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 65 закрыт (`N=65/r=1/n=1/3`), чистый HEAD `62a382e34a12277bc9cb7db3db72636b308337cc`. Принята миграция при отмене **после** подтверждённого yield. Шаги 56 и 62 показали раннюю публикацию success и fault соответственно, но не отмену в этом порядке. Ни один из этих результатов не доказывает миграцию в `before` или `inline`.

## Результат и приёмка шага 66

**Один воспроизводимый сценарий `before`:** реальный CLR Task переходит в `Canceled`, и его continuation публикует отмену **после возврата native ramp, но до yield acknowledgement**. Протокол сохраняет исход, а после acknowledgement та же сгенерированная Kolt-корутина возобновляется один раз и доставляет `canceled`.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-EARLY-CANCEL-1` — из `105-P1..3`, `105-E2`, `105-D1..2` | Фактический Kolt `await` приостанавливается на реальном pending Task. После возврата ramp, пока acknowledgement ещё не дано, отмена переводит **тот же Task** в `Canceled`. Зарегистрированный CLR continuation публикует исход через native C ABI trampoline с opaque operation token **до acknowledgement**. | Исходник, generated IR и события запуска связывают Task, token и frame с возвратом ramp, терминальным состоянием Task, публикацией и acknowledgement. Это отличает `before` от `after`, inline-регистрации и отмены только continuation или native-ожидания. |
| `105-EARLY-CANCEL-2` — из `105-P3`, `105-E2`, `105-D2` | До acknowledgement отмена остаётся отложенным исходом и не даёт права на resume. После acknowledgement единый синхронизированный claim приводит к ровно одному resume той же frame. Нативный вызывающий получает один `canceled`, отличимый от `fault` и `success`, без managed unwinding через C ABI. | Трасса `Canceled → публикация → defer → acknowledgement → claim → resume → native canceled` показывает доставку реального исхода. Она отличает её от преждевременного resume, потерянного пробуждения или завершения только в хосте. |
| `105-EARLY-CANCEL-3` — из `105-P4`, `105-E2`, `105-D2` | Ранний исход сам по себе не освобождает Task handle, token или frame. Ресурсы действительны до последнего использования и освобождаются однократно, без повторного resume, concurrent destroy или использования retired token в проверенном сценарии. | События владения и освобождения связаны с той же операцией и наблюдаются до выхода процесса. Рецепт фиксирует фактические команды, версии, target и exit codes. |

DO выбирает способ управляемой отмены и публикации, CHECK — доказательство. Сохраняется прямой путь без libuv wakeup, синхронного ожидания, polling, выделенного ожидающего потока или Kolt scheduler.

**Шаг не засчитывает** inline cancellation, миграцию в `before`/`inline`, новую гонку completion/cancellation, concurrent ABA или cleanup под forced GC. Приёмка A→B остаётся за отдельно проверенными сценариями `after`; исходная задача не требует переключения потока при каждом await. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=65 → N=66` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 66 с `pdca-dotnet`.**
