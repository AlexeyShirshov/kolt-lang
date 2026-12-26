# Статус коллекции: issue-62

## Current state

- collection-id: `issue-62`; form: `collection`; mode: `autonomous`; phase: `DO` (координация линий); record: `open`; outcome: `pending`.
- `plan_cap: 4`; `lane_cap: 4`; механика: ручная. У родительской коллекции нет отдельного счётчика циклов/попыток.
- Контроллер: `ses_d4f931005ffeDCqzQRpEei3f7O`; начальные item PLAN и дополнение SDK о reservation сохранены.
- Статус: `.pdca/status/collection-issue-62.md`; evidence root: `.pdca/issue-62/rv1/`.
- Задача: [#62](https://github.com/AlexeyShirshov/kolt-lang/issues/62); PR в текущем запуске не создаётся.

## Original task

`pdca 62 автономно автокомит в отдельном ворктри`

Источник требований для `SDK` и `GC`: issue #62; точные критерии и общие ограничения закреплены в общем PLAN ниже. `SDK` и `GC` — устойчивые идентификаторы входных целей, не утверждение о готовности их PLAN. `LOCAL-1` — общая привязка локальной сдачи и checkpoint.

## PLAN record

### r1

`.pdca/issue-62/rv1/entry-plan.md` · SHA-256 `4709c5ba0be2d9b93789a1bbdbe9751a88b81cb18f7a5be5be637bc31b7c618a` · исходное завершённое сообщение `pdca-planner`, сессия `ses_d4f92d80effeDKN4Ja2l17sloN`, последняя текстовая часть с заголовком `# PLAN #62 — ready, autonomous`.

Общее решение: `collection`, `pdca-dotnet` с наследованием `pdca-coder`; временный BIR adapter #61 и существующие `bir2cir` → `ilemit`, не direct CIL. Совместимость `backward-compatible`; основание и границы в неизменном PLAN. Это не отдельный item PLAN.

| ID | Группа | Ветка | status | plan_state | Форма / контракт | cycle_id (N) | Попытки | Статус item | plan_revision | База | Требования | Footprint / prerequisites | disposition | Причина / patch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SDK | group-1 | `issue/62-dotnet-sdk` | in-progress | ready | `cycle` / `pdca-dotnet` | SDK (1) | 1 | `.pdca/status/issue-62-sdk-1.md` | r1 | `933537dd8ff69958d6f922f71699c9767766869b` | SDK `plan_handoff` ниже, §Приёмка | `sdk-reservation-r1.md` ниже; предшественники `none` | paused | локальный объём done / ACT EXIT; полный SDK ожидает открытых gates |
| GC | group-2 | — | done | ready | `cycle` / без overlay | GC (1) | 1 | `.pdca/status/issue-62-gc-1.md` | r1 | `933537dd8ff69958d6f922f71699c9767766869b` | GC `plan_handoff` ниже, §Приёмка | только изолированные артефакты; предшественники `none` | finalized | локальный ACT EXIT; публикация GC-A1 открыта |

- SDK `plan_handoff`: `.pdca/issue-62/rv1/sdk-plan-r1.md` · SHA-256 `964e65089919b415049f879b771d9f1345509fe56fe781d69097ef4d0613a9b8` · оригинал из `ses_d4f8a151affe5h60gkZYEloLu0`.
- Дополнение SDK reservation: `.pdca/issue-62/rv1/sdk-reservation-r1.md` · SHA-256 `e4abe7d16e37f18a886a699f9c07b4fe97924b9995e337212ef3fc92a2882fbe` · оригинал из той же сессии SDK PLAN. Предшественники `none`; точный перечень файлов и возможное пересечение с GC не установлены. Ревизия и попытки не изменились.
- GC `plan_handoff`: `.pdca/issue-62/rv1/gc-plan-r1.md` · SHA-256 `f4da91641789e43ffc8675c5e6a185cbabde15fd4994967c32936151df73be33` · оригинал из `ses_d4f8a14c9ffengdLT098PQ57LY`. Изолированные артефакты GC; отдельные отслеживаемые файлы только при необходимости воспроизведения, без изменений SDK, установки, CI, #34 или продуктового кода.
- Подготовка / ALL-barrier: `ready`, 2/2 item PLAN сохранены; дополнение SDK reservation закреплено для scheduler. Runtime и preparation refs нет.
- Scheduler PLAN: `ready`, сессия `ses_d4f833b5dffeD07m3TKo9t2755`, оригинал `.pdca/issue-62/rv1/schedule-r1.md`, SHA-256 `8f57287db49b0fabc179d93ed37da606e21013ed82177b8588212640c782a457`. Вектор `(SDK r1, GC r1)`, режим интеграции `Git`, рёбер между пунктами нет; `lane_cap: 4`. Прежний отчёт `pending` сохранён: `.pdca/issue-62/rv1/schedule-pending-r1.md`, SHA-256 `cfa87922cb5dc4396b0df1467097b54225731ed9a0a2185def59127c084b226c`.
- Ограниченный запрос факта о GC: ответ получен из `ses_d4f80177affebhNXYpnKAaJGc2` и дословно передан тому же планировщику `ses_d4f833b5dffeD07m3TKo9t2755`. Оригинал `.pdca/issue-62/rv1/gc-artifact-footprint-fact.md`, SHA-256 `703cf9dbe377193660991d7cc6969ccd84056c9c11d71f967d8f0bc02498745e`.

### Конфигурация передачи линий

| Группа | Очередь | Тип | Worktree / ref | evidence_root | Статус |
| --- | --- | --- | --- | --- | --- |
| group-1 | SDK | Git | `/home/alex/sources/kolt-lang-worktrees/issue-62` / `issue/62-dotnet-sdk` | `.pdca/issue-62/rv1/sdk/` | in-progress |
| group-2 | GC | только артефакты | не применимо для Git; область `gc/` ниже общего evidence root | `.pdca/issue-62/rv1/gc/` | done |

- Обе линии независимо выделены и запущены на `(SDK r1, GC r1)`. Передачи привязаны к точным `plan_handoff` выше, общему entry PLAN и подготовленным N=1, r1, 0 попыток. Фактическую попытку DO подтвердят дочерние записи; этот checkpoint их не изменял. Назначенные исполнители ведут только свои дочерние записи через executor; родительскую запись обновляет только её single writer.
- Единственный общий эксклюзивный ресурс линий: `/tmp/opencode/issue-62-heavy.lock` для тяжёлых сборок и измерений; остальная работа параллельна.
- SDK: локальный автокоммит только принятых отслеживаемых изменений SDK после положительной независимой приёмки. GC: никаких Git-операций, отслеживаемых правок или пустого коммита. Без дополнительных веток, merge и remote-записей. После терминальных состояний обеих линий в интеграции учитывать только `done`.
- Далее: дополнительных локальных действий SDK нет; полная приёмка ждёт SDK-4, hosted full gate на зафиксированном HEAD, подтверждения обязательности проверок и #46. Интеграция не открыта. Публикация требует отдельного одобрения.

## Approval record

`not applicable`: автономный режим; внешних разрешений не добавлено.

Узкое исключение только для локального коммита: `я не вижу регрессии, давай двигаться дальше` в ответ на предложение локально закоммитить функционально проверенные правки SDK, оставив PERF‑62, CI и #46 открытыми. Источник: `.pdca/status/issue-62-sdk-1.md` и `.pdca/issue-62/rv1/sdk/PLAN-scoped-local-commit.md`. Не является приёмкой, выводом о регрессии или разрешением публикации. Публикация требует предварительного показа точного содержимого и назначения (для push — точных коммитов и diff), затем явного одобрения именно этого содержимого и назначения.

## DO result

SDK остаётся `in-progress`; GC завершён локально (N=1/r=1/n=1), независимый CHECK принят, ACT EXIT с ретроспективой `.pdca/issue-62/rv1/gc/retrospective-report-r1-n1.md` и записью закрытия в дочернем статусе. Оригинал финального отчёта контроллера из `ses_d4f7c02b8ffe60T48OcqIpfzKd`: `.pdca/issue-62/rv1/gc-controller-final.md`, SHA-256 `4a734ff19789df112c8211c69f73e3152671c64977f83ddb382315efb0fc0b0d`.

- Принятый GC-комплект: `.pdca/issue-62/rv1/gc/report.md`, трассы и метрики `.pdca/issue-62/rv1/gc/attempts/1/`, 60/60 запусков (exit 0 по исходному отчёту). Замороженный `.pdca/issue-62/rv1/gc/SHA256SUMS`: `ca14fcaa7562e697161e8ae883f13a610cee5f01152b6ba19d117c22725bd836`, 495 записей. Новых прогонов не было.
- По принятому отчёту: native-прогресс наблюдался внутри подтверждённых пауз при batch 4 096, 65 536 и 1 048 576; для 256 данных о перекрытии с пробой прогресса недостаточно, batch 0 — калибровка. 65 536 дал устойчивый выигрыш throughput в парных повторах обоих режимов, но измеренный интервал возврата в managed иногда достигал миллисекунд и не равен чистому ожиданию GC. Универсального порога или вывода о Tracked allocator нет.

- SDK: неизменённый отчёт контроллера `.pdca/issue-62/rv1/sdk-controller-paused-r1-n1.md`, SHA-256 `897a161c39d5c0beab37df19b4178e1c9011020de4e2a2e48d7341fa55e56e5a`. По дочерней записи: PLAN открыт, N=1/r=1/n=1, HEAD `933537dd8ff69958d6f922f71699c9767766869b`, индекс без изменений. Freeze `.pdca/issue-62/rv1/sdk/freeze.log` (6 входов, 5 пакетов); последний CHECK `not accepted`, пакет `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-perf-runtime.md`; pending PLAN `.pdca/issue-62/rv1/sdk/plan-feasibility-review-2.md`. Для PERF-62: `.pdca/issue-62/rv1/sdk/gather2-perf.log` и `gather2-perf-diagnose.log`; 384 пары, нулевые Δalloc, интервалы допускают замедление. По отчёту локальных живых SDK handles на checkpoint нет; новое назначение контроллера относится только к экспертной оценке.

## CHECK record

SDK checkpoint: `.pdca/issue-62/rv1/sdk-controller-resource-paused-r1-n1.md` (дословный отчёт `ses_d4f7c02d4ffe7Pnk0DNE8hgX8D`, SHA-256 `cb847fe5b7fee72038bd12702f2fab279185a31478164c685c3b21f0ae94b8e3`). Заключение `.pdca/issue-62/rv1/sdk/perf-62-expert-consultation.md` передано тому же PLAN; решение `.pdca/issue-62/rv1/sdk/perf-62-plan-resource-blocker.md`. CHECK `not accepted`, PLAN `open/pending`, N=1/r=1/n=1, без нового кандидата, замеров, коммита и живых SDK handles. Freeze сохранён в task worktree; по дочернему статусу base и HEAD `933537dd8ff69958d6f922f71699c9767766869b`.

Минимальный ресурс для возобновления: сопоставимое свидетельство, связывающее замеры обоих путей с фактически исполненным кодом, разрешёнными целями и существенным состоянием runtime в тех же измеряемых интервалах, либо подтверждённая возможность получить такое свидетельство в штатном сравнении. Также допустим подтверждённый новый способ различить исходы прямым измерением тех же метрик на той же базе без изменения порога и без повтора исчерпанного протокола. Готовое свидетельство открывает независимый CHECK, подтверждённая возможность его собрать — evidence-only DO на r1. Hosted full CI и #46 открыты.

Последний SDK checkpoint после указания пользователя `делай замеры` (без изменения исходных требований): дословный отчёт контроллера `.pdca/issue-62/rv1/sdk-controller-calibrated-paused.md`, SHA-256 `8b5676dab0aaa046158cfb0cafc221ed501cef10ded27d74fdc5b513c57d6304`. По `.pdca/status/issue-62-sdk-1.md` PLAN `open/pending`, N=1/r=1/n=1, base = HEAD `933537dd8ff69958d6f922f71699c9767766869b`; кандидат не принят и не закоммичен.

- Фактически выполнены 128 пар: `.pdca/issue-62/rv1/sdk/sampled-interval/do-report.md`, Δalloc 0 байт/вызов в каждой паре; наблюдения не доказывают паритет времени. Отдельный JIT-пилот `.pdca/issue-62/rv1/sdk/pre-jit-gate/pilot-report.md`: 197/197 выборок привязаны к live-диапазонам соответствующего пути в одной паре Fib; это подтверждает наблюдаемость пути, а не сопоставимость времени.
- Последнюю предложенную серию **не запускали**. Точное решение `.pdca/issue-62/rv1/sdk/PLAN-calibrated-direct-timing.md` (SHA-256 `91eabab220ee0a087f0af59afc0d342a0011dd87c54e37635d5355202d6ab93a`): количественно обосновать на сопоставимой базе, какой существенный источник прежней неопределённости устранит схема и какой разброс останется у Δt = DotNet−legacy с учётом независимых процессов в действующем бюджете. Нужна оценка разрешающей способности прямого A/B без профилировщика, а не только A/A или калибровки таймера. Порог PERF-62 не изменён; новый CHECK не запускался.

Родительский CHECK `not run`: интеграция `blocked`, пока SDK не достиг терминального состояния. GC принят только локально; публикация GC-A1 открыта, whole-goal PASS нет.

После указания `делай` выполнен только ранее предложенный офлайн-анализ; исходная задача `pdca 62 автономно автокомит в отдельном ворктри` и предыдущее указание `делай замеры` не изменены. Дословный отчёт контроллера: `.pdca/issue-62/rv1/sdk-controller-variance-paused.md`, SHA-256 `5cd14cd30cfd7bf0898e102b3708474d5c668b8cb94f336a090d80051041f79d`. По `.pdca/status/issue-62-sdk-1.md`: SDK `paused`, PLAN `pending`, N=1/r=1/n=1; заморозка сохранена, base = HEAD `933537dd8ff69958d6f922f71699c9767766869b`, кандидат `not accepted`.

- Офлайн-анализ: 448 ранее измеренных пар в 24 процессах, exit 0; серии не объединялись. `.pdca/issue-62/rv1/sdk/timing-variance-offline/report.md` (`ca0850957732493e156c136895dd1f9883a20848783844e5b079ae865f53c8c9`), `.pdca/issue-62/rv1/sdk/timing-variance-offline/results.json` (`85245acebcb2b00cfc1d339959979016750de34ceb33df75d01cfe075e52caf6`). Это не новая серия и не отменяет запись о ранее выполненных 128 парах и JIT-пилоте.
- `.pdca/issue-62/rv1/sdk/timing-variance-offline/PLAN-decide-from-variance-evidence.md` (`b7b4435482c48e76910ad30e9b67fc5a17de3ae5152135a954cd72ec80b01d92`): даже условное устранение всего внутрипроцессного разброса сужает полуширину для `clean` Fib лишь на 2,6–8,1%. Для возобновления нужна количественно подтверждённая оценка остаточной неопределённости нового прямого A/B без профилировщика: за счёт какого снижения межпроцессного разброса в разрешённом бюджете различимы Δt ≤ 0 и Δt > 0 на обеих нагрузках; либо готовое независимое сопоставимое свидетельство на той же базе. Повтор исчерпанной схемы не подходит, порог неизменен. Новых замеров, CHECK, коммита или интеграции нет.

По указанию `давай default job` завершена диагностика BenchmarkDotNet Default на том же замороженном кандидате SDK (N=1/r=1/n=1). BDN: exit 0, 4/4 сценария, один процесс на сценарий. Точечные оценки DotNet относительно legacy: Fib +0,52%, SumSquares −0,93%; межпроцессный разброс и аллокации в этом прогоне не измерены. Ошибка разбора в координаторе устранена офлайн по сохранённым данным, без повторного запуска. Это не подтверждает ни паритет, ни регрессию.

Оригинал контроллера `ses_d4f7c02d4ffe7Pnk0DNE8hgX8D`: `.pdca/issue-62/rv1/sdk-controller-bdn-default-paused.md`, SHA-256 `ba07099ded27f752b2f62bbf1cbdff820cd07c1b99740ceeda727f07d025eefb`. Источники: `.pdca/issue-62/rv1/sdk/bdn-default/report-full.json`, `.pdca/issue-62/rv1/sdk/bdn-default/do-report-offline-recovery.md`, `.pdca/issue-62/rv1/sdk/bdn-default/PLAN-diagnostic-result.md`. По дочернему статусу PLAN остаётся `open/pending`, SDK `paused`, PERF-62 `unverified`, кандидат `not accepted`; нового CHECK, коммита или интеграции нет.

На момент локального коммита перечисленные в отчёте критерии и gates оставались открытыми. Оригинал отчёта контроллера `ses_d4f7c02d4ffe7Pnk0DNE8hgX8D`: `.pdca/issue-62/rv1/sdk-controller-scoped-commit.md`, SHA-256 `2ca724df1fdbfde82775540f1113af374877eb3cc70dfdf8ed710aa23e1ede8a`. Дочерний статус `.pdca/status/issue-62-sdk-1.md`, журнал `.pdca/issue-62/rv1/sdk/scoped-local-commit.log`.

Последний исход SDK: независимый CHECK принял **только локальную сдачу** коммита `37317c2`, дочерний ACT `accepted / EXIT`, LOCAL-1 `met` в локальном объёме. Дословное решение владельца `я же уже сказал, что данные цифры удовлетворительны` закреплено в `.pdca/issue-62/rv1/sdk/PLAN-owner-perf-disposition.md`: PERF-62 не блокирует этот снимок и не требует дальнейших замеров для локальной сдачи; это не независимое доказательство паритета. SDK-4, hosted full gate, свидетельство обязательности проверок и #46 открыты; полного PASS и интеграции нет.

Дословный терминальный отчёт SDK `.pdca/issue-62/rv1/sdk-controller-local-exit.md` (SHA-256 `77a32a86f1d407868a1049eb0161900a01766edeb8f57478bd83f32608219719`); дочерний статус `.pdca/status/issue-62-sdk-1.md`, CHECK `.pdca/issue-62/rv1/sdk/check-report-r1-n1-scoped-local.md`, ретроспектива `.pdca/issue-62/rv1/sdk/act-retrospective-report-r1-n1-local.md`.

## ACT record

`pending`: родительский ACT не закрыт. SDK и GC приняты только в локальном объёме; полный SDK и публикация GC-A1 остаются открытыми. Родительского вердикта нет.

## Lessons learned

`pending`: ретроспектива не проводилась.

## Revision history

Нет.

## Defect history

Нет; применённых исправлений 0, связанных corrective cycles нет.

## Changed files

Только эта запись статуса и неизменные файлы входного PLAN, SDK PLAN, GC PLAN, дополнения SDK reservation, обоих отчётов scheduler PLAN и ответа scout о footprint GC. Продуктовых изменений нет.

## Git state

- Текущий worktree: `/home/alex/sources/kolt-lang-worktrees/issue-62`; ветка `issue/62-dotnet-sdk`. По дочерней сверке baseline/parent `933537dd8ff69958d6f922f71699c9767766869b`, HEAD `37317c2f0acebb9021810c2fde70a21d3517e598`, tree `b3c80fac2f94a91bd8d2522055b8a24afa35a2c2`; индекс и продуктовая часть рабочего дерева чисты. Коммит содержит ровно шесть путей с содержимым и режимами проверенного снимка: `.github/workflows/verify.yml`, `docs/kolt/dotnet-sdk-frontend.md`, `packaging/Kolt.Toolchain/build/Kolt.Toolchain.targets`, `scripts/pack-nuget.sh`, `src/compiler/msbuild/CompileDotNetFrontend.cs`, `tests/packaged-sdk/dotnet-frontend.sh`.
- Статус создан на диске и виден Git как `untracked`; файлы PLAN игнорируются. Ни один не закоммичен.
- Локальный автокоммит разрешён только для независимо проверенных deliverables по входному PLAN; статус/свидетельства не включены. Remote-записи не разрешены. Многогрупповая Git-интеграция не утверждена этой записью.

## Progress log

2026-12-26T03:45:34Z | PLAN | revision r1 | attempt 0 | plan ready: только общий входной PLAN; item PLAN ожидаются | `.pdca/issue-62/rv1/entry-plan.md`
2026-12-26T03:45:34Z | PLAN | revision r1 | attempt 0 | Notice: worktree перенесён из `/home/alex/.local/share/opencode/worktree/950670/issue-62` в `/home/alex/sources/kolt-lang-worktrees/issue-62`; исторический путь в оригинале не изменён | `issue/62-dotnet-sdk` @ `933537dd8ff69958d6f922f71699c9767766869b`
2026-12-26T03:47:41Z | PLAN | revision r1 | attempt 0 | SDK: отправлен начальный item PLAN; исполнение pending | `ses_d4f8a151affe5h60gkZYEloLu0`
2026-12-26T03:47:41Z | PLAN | revision r1 | attempt 0 | GC: отправлен начальный item PLAN; исполнение pending | `ses_d4f8a14c9ffengdLT098PQ57LY`
2026-12-26T03:52:06Z | PLAN | revision r1 | attempt 0 | SDK: plan ready; исполнение pending; ALL-barrier 1/2 | `.pdca/issue-62/rv1/sdk-plan-r1.md`
2026-12-26T03:52:51Z | PLAN | revision r1 | attempt 0 | GC: plan ready; исполнение pending; ALL-barrier 2/2; уточнение SDK reservation запрошено, не записано | `.pdca/issue-62/rv1/gc-plan-r1.md`
2026-12-26T03:53:40Z | PLAN | revision r1 | attempt 0 | SDK reservation закреплена; предшественники none; ALL-barrier 2/2; следующий шаг — отдельный scheduler PLAN | `.pdca/issue-62/rv1/sdk-reservation-r1.md`
2026-12-26T03:58:46Z | PLAN | revision r1 | attempt 0 | scheduler PLAN сохранён как pending; ALL-barrier 2/2 | `.pdca/issue-62/rv1/schedule-pending-r1.md`
2026-12-26T03:58:46Z | PLAN | revision r1 | attempt 0 | отправлен ограниченный запрос факта о воспроизводимости GC без отслеживаемых правок; ответ вернуть тому же scheduler PLAN | `ses_d4f80177affebhNXYpnKAaJGc2` → `ses_d4f833b5dffeD07m3TKo9t2755`
2026-12-26T03:59:43Z | PLAN | revision r1 | attempt 0 | ответ scout получен и дословно передан тому же планировщику `ses_d4f833b5dffeD07m3TKo9t2755`; окончательное решение ожидается, lanes не выделены | `.pdca/issue-62/rv1/gc-artifact-footprint-fact.md`
2026-12-26T04:01:13Z | PLAN | revision r1 | attempt 0 | scheduler plan ready; вектор SDK r1, GC r1; две линии запланированы, ещё не выделены | `.pdca/issue-62/rv1/schedule-r1.md`
2026-12-26T04:02:58Z | DO | revision r1 | attempt 0 | group-1 SDK: линия выделена, драйвер запущен; попытка дочернего DO ждёт readback | `ses_d4f7c02d4ffe7Pnk0DNE8hgX8D` · `.pdca/status/issue-62-sdk-1.md`
2026-12-26T04:02:58Z | DO | revision r1 | attempt 0 | group-2 GC: линия выделена, драйвер запущен; попытка дочернего DO ждёт readback | `ses_d4f7c02b8ffe60T48OcqIpfzKd` · `.pdca/status/issue-62-gc-1.md`
2026-12-26T04:33:47Z | DO | revision r1 | attempt 0 | group-2 done только локально; дочерний ACT EXIT N=1/r=1/n=1 с ретроспективой; публикация GC-A1 открыта; SDK ещё in-progress | `.pdca/issue-62/rv1/gc-controller-final.md`
2026-12-26T10:21:21Z | DO | revision r1 | attempt 0 | group-1 остаётся in-progress; SDK paused / PLAN pending N=1/r=1/n=1; тому же контроллеру назначена экспертная оценка feasibility, без нового кандидата или попытки; интеграция закрыта | `.pdca/issue-62/rv1/sdk-controller-paused-r1-n1.md`
2026-12-26T10:41:57Z | DO | revision r1 | attempt 0 | SDK PLAN подтвердил ресурсный блокер PERF-62; SDK paused N=1/r=1/n=1, group-1 in-progress, без живых handles; не ACT, интеграция не открыта | `.pdca/issue-62/rv1/sdk-controller-resource-paused-r1-n1.md`
2026-12-26T11:39:40Z | DO | revision r1 | attempt 0 | после `делай замеры` сверены выполненные 128 пар и JIT-пилот 197/197; новую предложенную серию не запускали; SDK paused, N=1/r=1/n=1, ждёт количественного обоснования для PLAN | `.pdca/issue-62/rv1/sdk-controller-calibrated-paused.md`
2026-12-26T11:51:34Z | DO | revision r1 | attempt 0 | по `делай` закреплён офлайн-анализ 448 прежних пар в 24 процессах; SDK paused, PLAN pending N=1/r=1/n=1, без нового замера или CHECK; интеграция не открыта | `.pdca/issue-62/rv1/sdk-controller-variance-paused.md`
2026-12-26T12:12:03Z | DO | revision r1 | attempt 0 | по `давай default job` закреплена диагностика BDN 4/4, exit 0; разбор координатора восстановлен офлайн без повтора; SDK paused N=1/r=1/n=1, PERF-62 открыт | `.pdca/issue-62/rv1/sdk-controller-bdn-default-paused.md`
2026-12-26T12:27:22Z | DO | revision r1 | attempt 0 | зафиксирован узкий локальный коммит SDK 37317c2f0acebb9021810c2fde70a21d3517e598; приёмки всего SDK, интеграции и публикации нет | `.pdca/issue-62/rv1/sdk-controller-scoped-commit.md`
2026-12-26T12:47:01Z | DO | revision r1 | attempt 0 | SDK: дочерний CHECK accepted и ACT EXIT только локально, LOCAL-1 met локально; PERF-62 принят владельцем для локальной сдачи; полные gates и интеграция не закрыты | `.pdca/issue-62/rv1/sdk-controller-local-exit.md`
