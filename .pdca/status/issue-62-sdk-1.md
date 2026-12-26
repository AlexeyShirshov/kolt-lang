# Cycle status: issue-62-sdk / cycle 1

## Current state

- task: `issue-62-sdk` · form: `cycle` · specialized skill: `pdca-dotnet`
- mode: `autonomous` · Mechanics: manual
- cycle: `N=1` · revision: `r=1` · attempt: `n=1/3`
- scope: SDK, collection `issue-62` · status path: `.pdca/status/issue-62-sdk-1.md`
- goal: opt-in SDK-поставка stage-1 для существующего среза #61
- phase: `ACT` · record: `completed` · outcome: `accepted / EXIT` — только локальная сдача SDK
- feasibility: PERF‑62 принят владельцем для зафиксированного снимка; независимого доказательства паритета нет, порог не изменён, новых замеров не требуется. Исторические `unverified` и `not accepted` сохранены. Scoped CHECK принял LOCAL‑1 для локальной сдачи; SDK‑4 и CI‑62 подтверждены только локально. Полный SDK‑4, hosted full gate/requiredness и #46 остаются открыты. Ретроспектива закреплена, локальный ACT закрыт; дальнейших разрешённых локальных действий в этом объёме нет.
- handles: BDN `sh_2b23ef3f20017Ge2JXx0N0NBLL` закрыт, живых handles замера нет; benchmark PID 1042567 exit 0 (4/4), координатор exit 1 на чтении формата заголовков, офлайн-восстановление exit 0. Повтор не разрешён.
- source: исходный запрос через драйвер · context refs: `.pdca/issue-62/rv1/{entry-plan,sdk-reservation-r1,schedule-r1}.md`; `.pdca/status/collection-issue-62.md`
- criteria: SDK-1—SDK-5, CI-62, PERF-62, DOC-62, LOCAL-1 — §PLAN record r1

## Original task

`pdca 62 автономно автокомит в отдельном ворктри`

## PLAN record

### r1

plan_ref: `.pdca/issue-62/rv1/sdk-plan-r1.md` (SHA-256 `964e65089919b415049f879b771d9f1345509fe56fe781d69097ef4d0613a9b8`)

PLAN feasibility (`ses_d4e8758deffeZiJJYF6YBGCRaq`): полный оригинал `.pdca/issue-62/rv1/sdk/handoff.md` (SHA-256 `b5a59d5ba39cfade72cd3f3f9b1ba19200efbc869b63a0ba935e019631dcbc02`); маршрут evidence-only DO. Probe `ses_d4e83cbc0ffen2hW50ZIc9uJiY`. N=1, r=1, n=1/3 и бюджет проверок без изменений; дефектов CHECK нет.

Feasibility review 2 — `2026-12-26T10:19:58Z`, PLAN `ses_d4e8758deffeZiJJYF6YBGCRaq`: полный оригинал `.pdca/issue-62/rv1/sdk/plan-feasibility-review-2.md` (SHA-256 `f56608faf33c7719b31b8dcbbfb9bcdc6505d13507efbc323748eaed01324645`). Дефект критерия или стандарта доказательства не установлен; стандарт не изменён, ревизии нет (`r=1`). Capability-probe недостаточен и не устанавливает границу доступных средств. Переход в CHECK/DO/ACT не открыт. Возобновление требует нового факта: подтверждённого различающего наблюдения для штатного измеряемого исполнения либо конкретного ограничения, исключающего и новый сопоставимый замер, и точное эквивалентное доказательство. Исчерпанные действия не повторять.

Уточнение к r1, без ревизии: состоялась одна консультация эксперта (`ses_d4e1f93bdffe3sIpEYOWkUO7j8`), оригинал `.pdca/issue-62/rv1/sdk/perf-62-expert-consultation.md` (SHA-256 `755caba1d2e29c678056a8a378126f2e3f4e206d0c6d46995e3f615710f20d9b`). Заключение передано тому же PLAN (`ses_d4e8758deffeZiJJYF6YBGCRaq`); его решение — оригинал `.pdca/issue-62/rv1/sdk/perf-62-plan-resource-blocker.md` (SHA-256 `dbf5ec22d313559134a27b0d4820a17632f7268dfa89165870ab5711696709b1`).

Возобновление требует сопоставимого свидетельства, связывающего замер обоих путей с фактически исполненным кодом, разрешёнными целями и существенным состоянием runtime в измеряемых интервалах, либо подтверждённой возможности его получить в штатном сравнении без подмены диагностическим прогоном. Подходит также подтверждённый новый способ различить исходы прямым измерением тех же метрик на той же базе, не повтор исчерпанного протокола. Готовое свидетельство открывает независимый CHECK на r1; подтверждённая возможность сбора — evidence-only DO на r1. Сейчас переходов нет, терминальный ACT не обоснован; PLAN open/pending, N=1/r=1/n=1/3.

Последующий capability (`ses_d4dff8d45ffeCNdwBpSQTjb6Lh`): полный оригинал `.pdca/issue-62/rv1/sdk/sampled-interval/probe.md` (SHA-256 `22a7da452680ab06d4bfc16129b0f596eed8bcdb50d063bbe7860baad5d5c8db`). Разрешение PLAN (`ses_d4e8758deffeZiJJYF6YBGCRaq`, steering `делай замеры`): полный оригинал `.pdca/issue-62/rv1/sdk/sampled-interval/PLAN.md` (SHA-256 `f86f4f1f3c7672ceb98b049cb354eb04fb56847be42c8ac2b2684965abd2b265`).

Последнее решение PLAN (`ses_d4e8758deffeZiJJYF6YBGCRaq`, Return measured capability limits): полный оригинал `.pdca/issue-62/rv1/sdk/sampled-interval/PLAN-measured-limits.md` (SHA-256 `63f7d6a9f223ccf50e0c00ed748460689c700f2f1427b00c3f912ebf81e048b7`). Остановка на границе сопоставимости, запись `open`, PLAN `pending`, N=1/r=1/n=1/3. Для возобновления нужен новый факт, закрывающий оба разрыва, либо новое прямое сопоставимое свидетельство времени на той же базе без опоры на этот профиль. Старый пакет не пересылать, прежние действия не повторять.

Парный pre-JIT capability-pilot (steering `делай замеры`): разрешение `ses_d4e8758deffeZiJJYF6YBGCRaq`, полный оригинал `.pdca/issue-62/rv1/sdk/pre-jit-gate/PLAN.md` (SHA-256 `49e87ac534152955dd4251cb844e9da8f525f071c2041667aab299182cfee98e`); полный оригинал результата `.pdca/issue-62/rv1/sdk/pre-jit-gate/pilot-report.md` (SHA-256 `4aa59960fd4bbd649d245ab3f8971c92692e1d5717038ff76a7dd1285fe3d409`). Локально подтверждена наблюдаемость lifetime для одной пары Fib; сопоставимость времени не установлена. Возврат тому же PLAN, `open/pending`, без benchmark DO или CHECK, без изменения счётчиков и вердикта. Процессы пилота завершены, живых handles нет.

Решение PLAN «Return live JIT pilot evidence» (`ses_d4e8758deffeZiJJYF6YBGCRaq`, steering `делай замеры`): полный оригинал `.pdca/issue-62/rv1/sdk/pre-jit-gate/PLAN-live-jit-pilot-evidence.md` (SHA-256 `e76ef32d647c520ca81553dd5aefbf086eb5680c367f15ed5688db72589f62c8`), перечитан целиком и сверен с источником. Неизменённые свидетельства в той же папке: `pilot-report.md` (`4aa59960fd4bbd649d245ab3f8971c92692e1d5717038ff76a7dd1285fe3d409`), `pilot-commands.jsonl` (`67bf105aeb7ca5ac8b4aceaf301248c4d8417b8746175af8c64d40b77828bd9c`), `join.log` (`9c7eac92e91c601bdb45d3b5d6d08b237f7b183bd6fa2ad922bc0d08340f7932`). Наблюдаемость lifetime установлена только для этой пары Fib; по времени сохраняется блокер §PLAN. PLAN `pending`, PERF-62 `unverified`, кандидат `not accepted`; benchmark DO/CHECK/ACT не открыты, `N=1/r=1/n=1/3`, живых процессов пилота нет. Сбор не повторять.

Диагностика BDN Default: точный оригинал PLAN `ses_d4e8758deffeZiJJYF6YBGCRaq`, `.pdca/issue-62/rv1/sdk/bdn-default/PLAN.md` SHA-256 `4e681106ac5483d7c9ab0bd09542e23cc00988ef5106658457eba3af4717610e`; receipt `.pdca/issue-62/rv1/sdk/bdn-default/PLAN-receipt.json` SHA-256 `fb2bd7d1ea17b5366f06ea15da08bc78e62f3620ce4ed63cfd1256553173f39f`. Явное `давай default job`, один запуск, без новой ревизии.

Итоговое решение PLAN (`ses_d4e8758deffeZiJJYF6YBGCRaq`, `давай default job`): полный оригинал [PLAN-diagnostic-result.md](../issue-62/rv1/sdk/bdn-default/PLAN-diagnostic-result.md), SHA-256 `325a6777cc8880654334710386da84e1460bd8d7f2c9b737a8ec764cb11218bd`, перечитан целиком и сверен с источником. PLAN `open/pending`, N=1/r=1/n=1/3, порог и прежний CHECK без изменений.

## Approval record

Steering владельца дословно: `я не вижу регрессии, давай двигаться дальше`; уточнение `я же уже сказал, что данные цифры удовлетворительны`. Дословный PLAN `ses_d4e8758deffeZiJJYF6YBGCRaq`, «Record owner PERF disposition»: `.pdca/issue-62/rv1/sdk/PLAN-owner-perf-disposition.md` (SHA-256 `4b6de37362f0c31a14ff7741df7c4474608313f37724779d99662101f4d9ad88`). Решение владельца не меняет критерий, порог, счётчики или исторический независимый CHECK.

Исключение только для локального коммита шести SDK-путей: `я не вижу регрессии, давай двигаться дальше` в ответ на `локально закоммитить функционально проверенные правки SDK, оставив PERF‑62, CI и #46 открытыми`. Оригинал PLAN `ses_d4e8758deffeZiJJYF6YBGCRaq` («Route scoped local SDK commit»): `.pdca/issue-62/rv1/sdk/PLAN-scoped-local-commit.md`, SHA-256 `2e2ee121c4cccc06d9eb08c0a3d60cc034631454f516d5e5c3564e35ae36281f`. Это не приёмка или вывод по PERF‑62.

`not applicable: autonomous mode`

## DO result

Готовый пакет для driver, узкая локальная проверка: `.pdca/issue-62/rv1/sdk/check-ready-r1-n1-scoped-local.md` (SHA-256 `febf029f48018511a778f9d310c772a437fc9a0a22fdbed0d2121e253fa98758`). Dispatch не выполнялся. Следующее действие — driver направляет пакет независимому CHECK; только положительный scoped результат допускает локальный ACT.

Scoped local Git action (не новая попытка): `.pdca/issue-62/rv1/sdk/do-report-r1-n1-scoped-local-commit.md`; журнал `scoped-local-commit.log` exit 0, 6 путей, 5 пакетов, 0 staged после коммита. CHECK не запускался.

SDK: замороженный кандидат передаётся драйверу для независимого CHECK; predecessor `none`. Полный отчёт DO: `.pdca/issue-62/rv1/sdk/do-report-r1-n1.md` (SHA-256 `9e4dbbd2a81c45117f0cadba6d2aa2d625ad2b7d4071595a22d43121ec32f82e`). CHECK handoff: `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1.md` (SHA-256 `6ab9418146c0760026295804048cb4f03b69df7a68997769404b46574d8bc073`). Живых SDK handles нет. Следующее действие — независимый CHECK; LOCAL-1 после приёмки. Remote full gate и обязательность на хостинге не проверены; #46 не изменён, отдельный унаследованный красный release blocker.

Gather round 1: `.pdca/issue-62/rv1/sdk/do-report-r1-n1-gather1.md` (SHA-256 `f049ae84f2a4d80a777d78e81a8e567b0c0a65dca19b639c520cbc7636fd1884`). Повторный CHECK готов к передаче: `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-gather1.md` (SHA-256 `65f673ec198c94d64e90a0b6de6b10d6d37c6528257516c9f6118f89907ab382`). Ни продукт, ни HEAD, ни индекс не изменены; живых handles нет.

Gather round 2 завершён: `.pdca/issue-62/rv1/sdk/do-report-r1-n1-gather2.md` (SHA-256 `a205b4396823216f810668e9822b52fa8da3e5d1fb96c02309a65d046dc43184`), готовый CHECK handoff `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-gather2.md` (SHA-256 `4b5d3faad62f3b05b28bd550ec38bd9e5fe3b7a9e8bb96be340f7e9e8f8cb744`). Замороженный снимок, HEAD и индекс неизменны. Следующее действие — независимый CHECK, не запускался. Живых handles нет.

Feasibility evidence-only DO: полный `.pdca/issue-62/rv1/sdk/do-report-r1-n1-perf-capture.md` (SHA-256 `bd49398116c0b4f148bff24a88ce0d3f0e6dbb002775c8f5dcd7359c15196180`); готовый `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-perf-capture.md` (SHA-256 `4af1c3b50ea3b33e4d493d9fb7c805cd4fa853e1ae4e6ca9da2ba0034d27cce2`). Fib/SumSquares × default/DotNet: 4/4 измерения exit 0, копии исполненных образов, хеши, runtime config/host trace, 4/4 IL-дампа. PE различаются; пять сопутствующих артефактов совпали. Внутреннее JIT-состояние, полный список загруженных зависимостей и достаточность для вывода по времени не установлены. Freeze/HEAD/индекс прежние; scratch убран, живых handles нет. Новый CHECK не запускался; PERF-62 `unverified`, hosted gate/#46 открыты.

Runtime-раунд 2: `.pdca/issue-62/rv1/sdk/do-report-r1-n1-perf-runtime.md` (SHA-256 `9d4a6e130a20576617fdfe8c3eff42e70c39560392d7d0b062e19a8db57608b5`). 4/4 процессов exit 0 на сверенных образах; одинаковые условия входа и контрольные суммы. 21 файловое отображение на процесс; только Workload.dll различается. По 4 FullOpts JIT-блока, включая Program:Main с циклом измерения, и их именованные цели совпали после нормализации. Косвенные цели, адресное размещение и состояния runtime/JIT не установлены полностью; PERF-62 остаётся неразрешённым. Freeze и Git-снимки совпали, scratch удалён, живых handles нет. Новый CHECK не запускался; hosted/#46 открыты.

Sampled-interval evidence-only DO завершён на замороженном кандидате: полный оригинал `.pdca/issue-62/rv1/sdk/sampled-interval/do-report.md` (SHA-256 `add0867d421f0970d931c7adac94b383462f79c5ff3bec07571519257dc2ff49`). 16/16 процессов измерения и 8/8 декодирований exit 0; 128/128 измеряемых окон с выборками в том же PID/TID, Δalloc 0 байт/вызов во всех 128 парах. Живых handles по отчёту нет. Нативные диапазоны двух образов не связаны с IP выборок; оценка различного влияния профилирования не отделена от разброса. PERF-62 открыт; пакет не передан на CHECK.

BDN Default evidence-only DO: полный отчёт `.pdca/issue-62/rv1/sdk/bdn-default/do-report.md` SHA-256 `6f81c753cd3e1b62bb521726eb80af81dbf6752508c045099b8dea6cba1c755c`; снимок r1, N=1/r=1/n=1/3, без изменения критерия или попытки.

Исходный [DO](../issue-62/rv1/sdk/bdn-default/do-report.md) и полный [DO-отчёт офлайн-восстановления](../issue-62/rv1/sdk/bdn-default/do-report-offline-recovery.md). Свидетельства: [полный JSON с сырыми `Benchmarks[].Measurements` (419 строк, 105 Result)](../issue-62/rv1/sdk/bdn-default/report-full.json), [stdout](../issue-62/rv1/sdk/bdn-default/benchmark.log), [argv/UTC/PID/exit](../issue-62/rv1/sdk/bdn-default/commands.jsonl), [effective config, PID и привязки](../issue-62/rv1/sdk/bdn-default/effective-config.json) ([уточнение runtime/GC по stdout](../issue-62/rv1/sdk/bdn-default/summary.json)), [журнал офлайн-восстановления](../issue-62/rv1/sdk/bdn-default/recovery.log). Прежние аллокации отдельно: [sampled-interval DO](../issue-62/rv1/sdk/sampled-interval/do-report.md).

## CHECK record

Scoped CHECK локальной сдачи `ses_d4da1f527ffe6is9PTfTij9Kb2`: дословный оригинал `.pdca/issue-62/rv1/sdk/check-report-r1-n1-scoped-local.md` (SHA-256 `e9f2dfc2b1472e17644c7208de57e14bc456b9339f6c64b143ff723b2e2a7915`), вход `check-ready-r1-n1-scoped-local.md`. Фактические bindings `openai/gpt-6.2-sol`, producers `low`, judge `medium`. `accepted` только локально: SDK‑1/2/3/5, DOC‑62 `met`, SDK‑4 и CI‑62 `met` локально, LOCAL‑1 `met` для локальной сдачи. Полный SDK‑4 `unverified`, hosted full gate/requiredness и #46 открыты. PERF‑62 отдельно принят владельцем, не доказан независимо. Маршрут CHECK → локальный ACT без изменения исторических записей.

Восстановлен дословный исторический runtime recheck «Recheck PERF runtime r2», `ses_d4e2da825ffed6QTKiTcoVDROG`: `.pdca/issue-62/rv1/sdk/check-report-r1-n1-perf-runtime.md` (SHA-256 `664fb330370035c931e71855b5270e95f5b6b01e4959ca41c32db43e6cc1d60d`), перечитан целиком. Вход — `check-handoff-r1-n1-perf-runtime.md` (SHA-256 `7a5d6c44444fe49ded4ac81f4d8c28942e8c01e390dbdb31d375aa931d0443c4`), предшественник — `check-report-r1-n1-perf-capture.md`. Маршрут исторического CHECK → PLAN feasibility, `not accepted`; исходный запрет автокоммита оставлен в оригинале. Последующее исключение только для Git — §Approval record; нового CHECK нет.

BDN Default: диагностический пакет 4/4, 1 независимый процесс на случай, новый CHECK не запускался: межпроцессная неопределённость Δ не установлена, отдельное evidence аллокаций неизменно. Полный оригинал офлайн-отчёта `.pdca/issue-62/rv1/sdk/bdn-default/do-report-offline-recovery.md` SHA-256 `2055a0bc10a4f512090069cfb6ba360ad7de9ecd46063fb94b30d4edd7c7ac56`.

Evidence-only DO sampled-interval не открывает новый CHECK: пробелы PERF-62 сохранены, предыдущая оценка и история ниже неизменны.

CHECK 1: `not accepted`; все критерии `unverified`, подтверждённых дефектов продукта нет. Оригинал `ses_d4ec1393bffeJ5WudCBTLiu4at`: `.pdca/issue-62/rv1/sdk/check-report-r1-n1-round1.md`. Маршрут CHECK → DO, gather round 1 на прежнем снимке `sdk/freeze.log`. По пяти ключам пробелов нет подтверждённых дефектов и применённых правок; recurrence gate не срабатывает.

Gather round 1, пути относительно `.pdca/issue-62/rv1/sdk/`:
- `sdk-consumer-proof`: старый `sdk-test-05` дополнен `gather1b-{consumer,restore,assets,package-path,app,valid-unsupported}` и `gather1c-final-observe.log`: 3 restore-проекта, вывод 42, 1 ожидаемый отказ KSE0002, точный CLR ref открыт ядром, 0 наблюдаемых JVM/KLIB вызовов.
- `sdk-ci-gate-wiring`: `gather1-static.log` и прежние квитанции `parser`, `sdk-test-05`; обязательность на хостинге и окончательный full CI `unverified`, самостоятельный #46 не изменён и остаётся красным.
- `sdk-perf-paired-analysis`: `gather1-paired.log` (24 пары) и `gather1-precise-analysis.log` (60 пар); аллокации равны, интервалы времени пересекают ноль, PERF-62 по времени `unverified`.
- `sdk-legacy-baseline`: `gather1-base-{checkout,pack,legacy}.{argv,exit,log}`, 7 этапов в `gather1-base-legacy-steps/`, прежний `legacy-ref` на кандидате. Собственный scratch удалён после сохранения логов.
- `sdk-doc-observation`: `gather1-static.log`, SHA-256 и точные строки документа, привязка `gather1-freeze.log`. LOCAL-1 до независимой приёмки `unverified`; следующий CHECK ещё не запускался.

CHECK 2: `not accepted`; SDK-1/2 `met`, остальные критерии `unverified`. Оригинал `ses_d4e93cfbaffeRbsMzDS5Ht604m`: `.pdca/issue-62/rv1/sdk/check-report-r1-n1-round2.md`. CHECK → DO, gather round 2 (CI, PERF, DOC; границы слоёв — round 1). По четырём ключам подтверждённых дефектов нет, применённых фиксов нет; recurrence gate не срабатывает. N/r/n неизменны.

Gather round 2, пути относительно `.pdca/issue-62/rv1/sdk/`:
- `sdk-ci-gate-wiring` (CI-62/SDK-4, раунд 2): `gather2-ci.log` exit 0, 8 jobs, 31 локальный сценарий, 0 пропусков; hosted-обязательность и финальный full CI `unverified`; #46 остаётся отдельным красным блокером.
- `sdk-perf-paired-analysis` (PERF-62/SDK-4, раунд 2): `gather2-perf.log`, `gather2-perf-diagnose.log`, `gather2-perf-raw/`, exit 0, 384 пары, нулевые Δalloc; интервалы времени по-прежнему допускают замедление, `unverified`. Следующая проверка применяет feasibility review; без автоматического повтора протокола.
- `sdk-doc-observation` (DOC-62/SDK-5, раунд 2): `gather2-doc.log` exit 0, семь адресных наблюдений по тексту с SHA freeze.
- `sdk-layer-boundaries` (SDK-3, раунд 1): `gather2-layers.log` exit 0, 13 semantic файлов, границы task/argv/adapter/backend и манифесты; не повторялся пакетный E2E. Новые наблюдения CI, DOC и слоёв переданы на суд CHECK, без присвоения `met`.
- Привязка производителей: `openai/gpt-6.2-sol` effort `low`; CHECK — та же модель effort `medium`, по dispatch. LOCAL-1 `unverified` до разрешённого коммита после приёмки.

CHECK после perf-capture (`ses_d4e33de4affe0brgc5ftVqU4m0`): `not accepted`; полный оригинал `.pdca/issue-62/rv1/sdk/check-report-r1-n1-perf-capture.md`. CHECK → DO, `sdk-perf-executed-image-equivalence`, раунд 2, только сбор свидетельств. N=1, r=1, n=1/3 без изменений; новых дефектов и повторов нет.

Текущий вердикт CHECK сохранён: `not accepted`; PERF-62, SDK-4, LOCAL-1 — `unverified`; SDK-1, SDK-2, SDK-3, SDK-5, CI-62, DOC-62 — `met` в объёме отчёта `.pdca/issue-62/rv1/sdk/check-report-r1-n1-perf-capture.md` (SHA-256 `900d2cbc6c2c9e255780696a686da6eed925922435019e65493827f89f55574d`; независимость по dispatch: `openai/gpt-6.2-sol`, DO `low`, CHECK `medium`). Последний пакет `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-perf-runtime.md` (SHA-256 `7a5d6c44444fe49ded4ac81f4d8c28942e8c01e390dbdb31d375aa931d0443c4`) не является новым вердиктом. Hosted full gate и #46 открыты независимо.

## ACT record

`completed / EXIT` — только локальная сдача SDK #62 по принятому scoped CHECK и отдельной завершённой ретроспективе, `N=1/r=1/n=1/3`. Worktree `/home/alex/sources/kolt-lang-worktrees/issue-62`, `issue/62-dotnet-sdk`, HEAD `37317c2f0acebb9021810c2fde70a21d3517e598`, tree `b3c80fac2f94a91bd8d2522055b8a24afa35a2c2`, base/parent `933537dd8ff69958d6f922f71699c9767766869b`; #62 без PR. Приняты ровно шесть путей из `do-report-r1-n1-scoped-local-commit.md:7–13`, сверка `scoped-local-commit.log` exit 0. По сохранённым квитанциям индекс и продуктовая область чисты, baseline-тесты неизменны, живых SDK handles нет. LOCAL‑1 закрыт только как критерий локальной сдачи; полный SDK‑4, hosted full gate/requiredness и #46 открыты. PERF‑62 принят владельцем без независимого доказательства паритета. Дальше — передача драйверу; дополнительных разрешённых локальных действий в этом объёме нет. Родительская запись не изменена; полного PASS SDK или коллекции нет.

## Lessons learned

Дословный полный отчёт `pdca-check` retrospective, исходная сессия `ses_d4d9e96a1ffevMF9IrNRKtFUKj`: `.pdca/issue-62/rv1/sdk/act-retrospective-report-r1-n1-local.md` (SHA‑256 `01aaa04222ce1bbe00bdbf7f4b0b3a17fe4f27a12364f760cf5f2d37ad33314c`). Оригинал перечитан целиком до закрытия. Вход: `.pdca/issue-62/rv1/sdk/act-retrospective-ready-r1-n1-local.md`.

## Revision history

`none`

## Defect history

`sdk-dotnet-bir-format` — N/r/n 1/1/1, наблюдалось в `sdk-test-03`, `sdk-test-04`, `package-probe`; правка рабочего каталога восстановила BIR, но не разрешила повтор; целевая правка формата (1) подтверждена `sdk-test-05`. Независимых CHECK-находок и экспертного заключения нет.

## Changed files

- `.github/workflows/verify.yml` (modified) → зависимость агрегата от новой полосы.
- `packaging/Kolt.Toolchain/build/Kolt.Toolchain.targets` (modified) → выбор frontend, incremental запуск, JSON BIR для опции DotNet.
- `src/compiler/msbuild/CompileDotNetFrontend.cs` (untracked) → вызов stage-1 без shell.
- `scripts/pack-nuget.sh` (modified) → сборка и упаковка семантического компонента.
- `tests/packaged-sdk/dotnet-frontend.sh` (untracked) → сценарии изолированного восстановления, исполнения и отказов.
- `docs/kolt/dotnet-sdk-frontend.md` (untracked) → использование и пределы stage-1.

## Git state

status path: `.pdca/status/issue-62-sdk-1.md` — created · untracked. Worktree `/home/alex/sources/kolt-lang-worktrees/issue-62`, branch `issue/62-dotnet-sdk`, base/parent `933537dd8ff69958d6f922f71699c9767766869b`, HEAD `37317c2f0acebb9021810c2fde70a21d3517e598`, tree `b3c80fac2f94a91bd8d2522055b8a24afa35a2c2`; #62, без PR. Режим `backward-compatible`; baseline-тесты неизменны. Полномочия: §PLAN record r1 и отдельное узкое исключение в §Approval record.

Checkpoint scoped commit: шесть путей из §Changed files закоммичены (M: workflow `100644`, targets `100644`, pack script `100755`; A: docs, MSBuild task, SDK test `100644`). Индекс и продуктовая область чисты, посторонние статусы сохранены untracked. Свидетельства: §DO result и §CHECK record. PLAN open/pending, N=1/r=1/n=1/3; общего принятия нет. PERF‑62, SDK‑4, LOCAL‑1, hosted full CI/обязательность и #46 открыты; живых SDK handles нет. Следующее действие — решение драйвера по оставшимся требованиям, без нового запуска или публикации в рамках этого checkpoint.

Read-only сверка: индекс без изменений (`git diff --cached --quiet`, exit 0), коммита нет, status untracked, tracked diff baseline-тестов пуст. Кандидат заморожен: 6 продуктовых входов и 5 пакетов совпадают с `.pdca/issue-62/rv1/sdk/freeze.log`; тот же SHA-256 у `gather1-freeze.log`, `gather2-freeze.log`, `gather2-post-freeze.log`, `perf-capture-retry/freeze-{before,after}.log` и `runtime-round2-retry/{before,after}-freeze.log` под тем же evidence root.

## Progress log

2026-12-26T04:05:34Z | PLAN | revision 1 | attempt 0 | plan ready | `.pdca/issue-62/rv1/sdk-plan-r1.md`
2026-12-26T04:05:54Z | DO | revision 1 | attempt 1 | DO started | `.pdca/issue-62/rv1/sdk/`
2026-12-26T04:09:52Z | DO | revision 1 | attempt 1 | SDK в работе; запущены stage-0 и локальный pack/SDK runner, статические команды exit 0 | `.pdca/issue-62/rv1/sdk/`
2026-12-26T04:27:29Z | DO | revision 1 | attempt 1 | Stage-0 завершён, exit 0, 17 BIR; pack ожидает общий lock; подготовлен парный замер | `.pdca/issue-62/rv1/sdk/`
2026-12-26T05:40:47Z | DO | revision 1 | attempt 1 | Прерывания транспорта: `Timed out waiting for response headers`, затем `ECONNRESET`. Handle `sh_2b08a47a0001rQfXYVcSJgHcKC` завершён, exit 1 по host notification; PID и argv не живы, lock без наблюдаемых держателей | `.pdca/issue-62/rv1/sdk/run-local.sh`
2026-12-26T05:40:47Z | DO | revision 1 | attempt 1 | Сверка: pack exit 0, 5 пакетов; parser exit 0, 32/32, 0 skipped; sdk-test exit 1, 0 исполненных сценариев, 7 NU1101 на restore. SDK 10 выбран до cd; вне checkout не было global.json, локально установлены SDK 10 и 11. Повтор только потребительского шага с закреплённым SDK 10; CHECK не запускался | `.pdca/issue-62/rv1/sdk/{pack,parser,sdk-test}.log`
2026-12-26T05:44:04Z | DO | revision 1 | attempt 1 | Изолированный restore исправлен, 3 проекта; новый запуск exit 1 на frontend App после сборки KoltLib, 0 завершённых сценариев. Подключён вывод дочернего процесса к MSBuild; запущены точечная пересборка, Toolchain pack и сценарий | `.pdca/issue-62/rv1/sdk/sdk-test-02.log`; handle `sh_2b0e03deb001XhToENUF8lI5AF`
2026-12-26T05:54:29Z | DO | revision 1 | attempt 1 | `sh_2b0e03deb001XhToENUF8lI5AF`: task build exit 0, Toolchain pack exit 0, SDK exit 1, завершено 0 сценариев, две source-located ошибки KSE0007/KSE0008 для `lib.answer`. Относительный BIR output дочернего процесса привязан к каталогу проекта вместо каталога запуска MSBuild | `.pdca/issue-62/rv1/sdk/{task-build-02,toolchain-pack-02,sdk-test-03}.log`
2026-12-26T05:57:50Z | DO | revision 1 | attempt 1 | Запущены task build, Toolchain pack, изолированный SDK и затем парный замер (только при успешном SDK) | `.pdca/issue-62/rv1/sdk/run-recovery.sh`; handle `sh_2b0ec684e0014FwPMqJR0liB5Y`, PID 602666
2026-12-26T06:28:20Z | DO | revision 1 | attempt 1 | Назначение `ses_d4f7ba2c5ffeMbyxI1kFUhQcTP` прервано транспортом timeout/ECONNRESET; продолжено без нового старта. PID 602666 и run-recovery не обнаружены; повтор SDK снова exit 1, 0 сценариев, KSE0007/8, замер не запущен | `.pdca/issue-62/rv1/sdk/sdk-test-04.log`
2026-12-26T06:39:36Z | DO | revision 1 | attempt 1 | Диагностика локализовала потерю BIR на границе frontend → lowering; установлен JSON-формат в opt-in, запущена точечная цепочка | `.pdca/issue-62/rv1/sdk/{package-probe.log,run-targeted.sh}`; handle `sh_2b1105daf001CSWNn13Wzxe6NO`
2026-12-26T07:21:39Z | DO | revision 1 | attempt 1 | После ECONNRESET `run-targeted` завершён, PID 648067 и runner не обнаружены. Восстановлены квитанции: Toolchain pack exit 0, SDK exit 0 (3/3, 0 пропусков), PERF exit 0 (48 измерений, 4 прогрева, 0 пропусков); указанные шаги не повторять | `.pdca/issue-62/rv1/sdk/{toolchain-pack-04,sdk-test-05,perf-01}.exit`
2026-12-26T07:25:56Z | DO | revision 1 | attempt 1 | Legacy reference assembly exit 0, 1 сценарий; freeze exit 0, 6 файлов, 5 пакетов, baseline-тесты неизменны. Кандидат подготовлен для DO → CHECK | `.pdca/issue-62/rv1/sdk/{legacy-ref.log,freeze.log,check-handoff-r1-n1.md}`
2026-12-26T07:30:29Z | CHECK | revision 1 | attempt 1 | CHECK 1: not accepted; все критерии unverified | `.pdca/issue-62/rv1/sdk/check-report-r1-n1-round1.md`
2026-12-26T07:30:29Z | DO | revision 1 | attempt 1 | CHECK → DO, gather round 1; снимок и счётчики неизменны, recurrence gate не срабатывает | `.pdca/issue-62/rv1/sdk/check-report-r1-n1-round1.md`
2026-12-26T08:12:34Z | DO | revision 1 | attempt 1 | Transport `Timed out waiting for response headers`; сверены mtime, `.exit` и PID 713136/714941/717022/719514: завершены, повтор не нужен. Detached checkout снят, остался свой каталог потребителя для фиксации логов | `.pdca/issue-62/rv1/sdk/gather1*`
2026-12-26T08:15:19Z | DO | revision 1 | attempt 1 | Gather round 1: собраны доказательства по пяти ключам, снимок совпадает с freeze; время не отделяется от нулевой разности, удалённые проверки открыты. Документ CHECK подготовлен, независимый повторный CHECK не запущен | `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-gather1.md`
2026-12-26T08:19:57Z | CHECK | revision 1 | attempt 1 | CHECK 2: not accepted; маршрут CHECK → DO, только gather round 2 | `.pdca/issue-62/rv1/sdk/check-report-r1-n1-round2.md`
2026-12-26T08:26:04Z | DO | revision 1 | attempt 1 | Gather 2 завершён; PERF по времени unverified; freeze до и после совпал, handles закрыты, CHECK handoff готов | `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-gather2.md`
2026-12-26T08:37:02Z | PLAN → DO | revision 1 | attempt 1 | Feasibility: evidence-only DO, без новой попытки; кандидат не принят | `.pdca/issue-62/rv1/sdk/handoff.md`
2026-12-26T10:00:47Z | DO | revision 1 | attempt 1 | Захват PERF-62: 4/4 нагрузок exit 0, 4/4 IL-дампа после отдельного восстановления инструмента, freeze совпал; CHECK handoff готов, CHECK не запускался | `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-perf-capture.md`
2026-12-26T10:04:11Z | CHECK → DO | revision 1 | attempt 1 | not accepted; начат runtime-раунд 2 на прежнем снимке | `.pdca/issue-62/rv1/sdk/check-report-r1-n1-perf-capture.md`
2026-12-26T10:07:15Z | DO | revision 1 | attempt 1 | Runtime-раунд 2: сбор завершён, границы PERF открыты; независимый CHECK готов к передаче | `.pdca/issue-62/rv1/sdk/check-handoff-r1-n1-perf-runtime.md` SHA-256 `7a5d6c44444fe49ded4ac81f4d8c28942e8c01e390dbdb31d375aa931d0443c4`
2026-12-26T10:19:58Z | PLAN | revision 1 | attempt 1 | feasibility-recorded, N/r/n=1/1/1: доступные средства для PERF-62 не установлены; not accepted сохранён; переход не открыт | `.pdca/issue-62/rv1/sdk/plan-feasibility-review-2.md`
2026-12-26T10:40:50Z | PLAN | revision 1 | attempt 1 | Зафиксирована единственная экспертная консультация; заключение о границе сохранённого пакета передано тому же PLAN | `.pdca/issue-62/rv1/sdk/perf-62-expert-consultation.md`
2026-12-26T10:40:50Z | PLAN | revision 1 | attempt 1 | Зафиксирован ресурсный блокер PERF-62 и условия возобновления; PLAN open/pending, CHECK not accepted, N=1/r=1/n=1/3; без нового DO, CHECK, ACT или рабочего handle | `.pdca/issue-62/rv1/sdk/perf-62-plan-resource-blocker.md`
2026-12-26T11:13:01Z | PLAN | revision 1 | attempt 1 | Закреплены оригиналы capability и разрешения на evidence-only DO по steering «делай замеры», без изменения ревизии или попытки | `.pdca/issue-62/rv1/sdk/sampled-interval/{probe,PLAN}.md`
2026-12-26T11:13:01Z | DO | revision 1 | attempt 1 | Записан завершённый сбор: измерения 16/16, декодирования 8/8 exit 0, 128/128 окон с выборками в том же PID/TID, живых handles нет по отчёту | `.pdca/issue-62/rv1/sdk/sampled-interval/do-report.md`
2026-12-26T11:13:01Z | PLAN | revision 1 | attempt 1 | Записана остановка сбора на границе сопоставимости; PLAN open/pending, PERF-62 unverified, последний CHECK not accepted; новый DO, CHECK и терминальный ACT не открыты | `.pdca/issue-62/rv1/sdk/sampled-interval/PLAN-measured-limits.md`
2026-12-26T11:16:09Z | PLAN | revision 1 | attempt 1 | Notice: только офлайн, exit 0: из 8 сохранённых .nettrace извлечены 16 workload-диапазонов, 128/128 окон и 128907/128907 целевых кадров согласуются с route; lifetime и влияние профилировщика не установлены; PLAN pending, N=1/r=1/n=1/3, без нового замера или вердикта | `.pdca/issue-62/rv1/sdk/sampled-interval/raw-range-inspection.md`, `raw-range-inspection.log` рядом
2026-12-26T11:22:44Z | PLAN | revision 1 | attempt 1 | Notice: закреплён оригинал маршрута ses_d4e8758deffeZiJJYF6YBGCRaq; офлайн exit 0, 8 traces, 21796 времён выборок, 16 послесэмпловых rundown, lifetime кода 0/128 подтверждённых; проверены 8 clean и 8 trace процессов, чистые блочные медианы меняют знак; PLAN pending, PERF-62 unverified, без CHECK или новых замеров | `.pdca/issue-62/rv1/sdk/sampled-interval/{PLAN-lifetime-control.md,lifetime-control.md,lifetime-control.log}`
2026-12-26T11:24:31Z | PLAN | revision 1 | attempt 1 | Notice: закреплён оригинал решения «Route offline control findings» от `ses_d4e8758deffeZiJJYF6YBGCRaq`, SHA-256 `0f2d509f7a6629f8f1cae61d7475bac02462df058e4cb4489d66651100ac069f`; PLAN pending, N=1/r=1/n=1/3, PERF-62 unverified, кандидат not accepted; DO, CHECK и терминальный ACT не открыты. Возобновление — сопоставимое свидетельство на единицу той же работы, различающее Δt ≤ 0 и Δt > 0 с учётом разброса без предположения нейтральности профиля, либо подтверждённый способ его получить в текущем бюджете. Отдельный запрос пользователя на scout-проверку прежней pre-JIT возможности не открывает DO; результат scout не предоставлен | `.pdca/issue-62/rv1/sdk/sampled-interval/PLAN-offline-control-findings.md`; неизменённые офлайн-свидетельства: `lifetime-control.md` и `lifetime-control.log` в той же папке
2026-12-26T11:29:48Z | PLAN | revision 1 | attempt 1 | Notice: закреплён оригинал разрешения одного парного capability-pilot от `ses_d4e8758deffeZiJJYF6YBGCRaq`; сборка оснастки и офлайн-калибровка декодера завершены, парный процесс ещё не запускался; benchmark DO/CHECK не открыты | `.pdca/issue-62/rv1/sdk/pre-jit-gate/{PLAN.md,prepare-commands.jsonl}`
2026-12-26T11:31:25Z | PLAN | revision 1 | attempt 1 | Notice: один парный capability-pilot exit 0, живые load/JIT обоих образов после gate, 197/197 выборок в парных окнах привязаны к соответствующим live-диапазонам; результат тому же pending PLAN, без повторов, benchmark DO/CHECK/ACT, коммита или живых handles | `.pdca/issue-62/rv1/sdk/pre-jit-gate/{pilot-report.md,pilot-commands.jsonl,join.log}`
2026-12-26T11:33:16Z | PLAN | revision 1 | attempt 1 | Notice: закреплён и перечитан оригинал «Return live JIT pilot evidence»; блокер сопоставимости времени сохраняется; PLAN pending, N=1/r=1/n=1/3, без новых запусков или переходов | `.pdca/issue-62/rv1/sdk/pre-jit-gate/PLAN-live-jit-pilot-evidence.md`
2026-12-26T11:38:13Z | PLAN | revision 1 | attempt 1 | Notice: закреплены дословные оригиналы «Recover timing design receipts» из непосредственно предыдущего ответа этой сессии (SHA-256 `ae7820d1a79164c37717f928f2e9b3e1646650924217a143b9354a2e1e8a63ce`) и «Assess calibrated direct timing» от `ses_d4e8758deffeZiJJYF6YBGCRaq` (SHA-256 `91eabab220ee0a087f0af59afc0d342a0011dd87c54e37635d5355202d6ab93a`). PLAN pending, PERF-62 unverified, N=1/r=1/n=1/3 и бюджет без изменений; новый DO, CHECK и ACT не открыты. Недостаёт количественного обоснования разрешающей способности прямого A/B без профиля с учётом независимых процессов | `.pdca/issue-62/rv1/sdk/recover-timing-design-receipts.md`; `.pdca/issue-62/rv1/sdk/PLAN-calibrated-direct-timing.md`
2026-12-26T11:48:17Z | PLAN | revision 1 | attempt 1 | Notice: по «делай» закреплён офлайн-вход того же PLAN, exit 0, 24 процесса/448 пар/39 хешей, заморозка совпала, известные handles закрыты. Серии не объединены; подтверждённого нового способа уменьшить неопределённость обеих нагрузок не установлено. N=1/r=1/n=1/3, PLAN pending, PERF-62 unverified, без нового замера, DO, CHECK или ACT | `.pdca/issue-62/rv1/sdk/timing-variance-offline/report.md` SHA-256 `ca0850957732493e156c136895dd1f9883a20848783844e5b079ae865f53c8c9`; `run.log`, `results.json`, `decoded.json`, `input-sha256.json` рядом
2026-12-26T11:50:25Z | PLAN | revision 1 | attempt 1 | Notice: закреплён оригинал «Decide from variance evidence» от `ses_d4e8758deffeZiJJYF6YBGCRaq`; ресурсный блокер, PLAN pending, PERF-62 unverified, последний CHECK not accepted, N=1/r=1/n=1/3. Для возобновления нужна количественно обоснованная остаточная неопределённость отличного от исчерпанных схем прямого A/B без профиля либо готовое независимое сопоставимое свидетельство. По сохранённым квитанциям живых handles замера нет; новых запусков, DO/CHECK/ACT нет, родительский статус не затронут | `.pdca/issue-62/rv1/sdk/timing-variance-offline/PLAN-decide-from-variance-evidence.md` SHA-256 `b7b4435482c48e76910ad30e9b67fc5a17de3ae5152135a954cd72ec80b01d92`; там же `report.md` SHA-256 `ca0850957732493e156c136895dd1f9883a20848783844e5b079ae865f53c8c9`, `analyze.py` SHA-256 `ac10f716ff0b7b60c97e301a83bdde5df7169a5ccd46f1c1dd02637a947831a7`, `results.json` SHA-256 `85245acebcb2b00cfc1d339959979016750de34ceb33df75d01cfe075e52caf6`, `run.log` (argv/UTC/exit) SHA-256 `19efb90191bbb0e3c367b022c954574a18031ab57938b6c54fb4d668dc3afe80`
2026-12-26T12:06:40Z | PLAN | revision 1 | attempt 1 | plan ready: evidence-only Default | `.pdca/issue-62/rv1/sdk/bdn-default/PLAN.md` SHA-256 `4e681106ac5483d7c9ab0bd09542e23cc00988ef5106658457eba3af4717610e`
2026-12-26T12:06:40Z | DO | revision 1 | attempt 1 | DO started: одна диагностика, без расхода попытки, coordinator PID 1042356 | `.pdca/issue-62/rv1/sdk/bdn-default/commands.jsonl`
2026-12-26T12:08:34Z | DO | revision 1 | attempt 1 | диагностика не завершена, benchmark exit 0; CHECK не запущен: отсутствует достаточный пакет PERF-62, PLAN open/pending | `.pdca/issue-62/rv1/sdk/bdn-default/do-report.md` SHA-256 `6f81c753cd3e1b62bb521726eb80af81dbf6752508c045099b8dea6cba1c755c`
2026-12-26T12:09:34Z | DO | revision 1 | attempt 1 | Офлайн-восстановление exit 0: 4/4, 4 PID, 419 сырых строк, 105 Result; benchmark exit 0; повтор и CHECK не запускались | `.pdca/issue-62/rv1/sdk/bdn-default/do-report-offline-recovery.md`
2026-12-26T12:10:53Z | PLAN | revision 1 | attempt 1 | Notice: итоговый оригинал закреплён и перечитан, N=1/r=1/n=1/3; BDN exit 0, координатор exit 1, офлайн-восстановление exit 0; живых handles замера нет. PLAN pending; PERF-62 unverified, кандидат not accepted, CHECK и повтор не открыты | `.pdca/issue-62/rv1/sdk/bdn-default/PLAN-diagnostic-result.md` SHA-256 `325a6777cc8880654334710386da84e1460bd8d7f2c9b737a8ec764cb11218bd`
2026-12-26T12:23:20Z | PLAN | revision 1 | attempt 1 | plan ready: исключение для локального Git-действия, без смены критериев; до staging нужен первичный runtime recheck | `.pdca/issue-62/rv1/sdk/PLAN-scoped-local-commit.md`
2026-12-26T12:25:16Z | PLAN | revision 1 | attempt 1 | Notice: первичный runtime recheck закреплён; восстановление отчёта не меняет вердикт и счётчики | `.pdca/issue-62/rv1/sdk/check-report-r1-n1-perf-runtime.md`
2026-12-26T12:25:53Z | PLAN | revision 1 | attempt 1 | Notice: scoped local Git checkpoint выполнен, exit 0, шесть путей; общий CHECK not accepted, PLAN pending | `.pdca/issue-62/rv1/sdk/do-report-r1-n1-scoped-local-commit.md`
2026-12-26T12:40:03Z | PLAN | revision 1 | attempt 1 | plan ready: принятие PERF‑62 владельцем на этом снимке, без доказательства паритета или нового замера; scoped CHECK packet ready, не отправлен | `.pdca/issue-62/rv1/sdk/check-ready-r1-n1-scoped-local.md`
2026-12-26T12:43:35Z | CHECK | revision 1 | attempt 1 | accepted: только локальная сдача SDK, LOCAL‑1 met в этом объёме; полный SDK не принят | `.pdca/issue-62/rv1/sdk/check-report-r1-n1-scoped-local.md`
2026-12-26T12:43:35Z | ACT | revision 1 | attempt 1 | ACT opened: постприёмочный checkpoint записан; закрытие ожидает отдельный отчёт ретроспективы | `.pdca/issue-62/rv1/sdk/act-retrospective-ready-r1-n1-local.md`
2026-12-26T12:45:53Z | ACT | revision 1 | attempt 1 | ACT closed: accepted / EXIT только локальной сдачи; LOCAL‑1 met локально; полный SDK‑4, hosted full gate/requiredness и #46 открыты | `.pdca/issue-62/rv1/sdk/act-retrospective-report-r1-n1-local.md`
