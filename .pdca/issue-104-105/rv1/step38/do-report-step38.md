# DO report — Step 38 (await-cost срез #105)

DO-свидетельство (не вердикт) при `N=38/r=1/n=1/3`, overlay pdca-dotnet
(наследует pdca-coder). Полный отчёт: `observation-step38.md` в этом каталоге.

## Что сделано

- Один сгенерированный артефакт из фактического `.kolt`: компилятор
  `compiler/kolt_cost_native.py` и мост `bridge/bridge.c` —
  байт-в-байт принятые шаги 37; pre-IR байт-в-байт как у шага 37,
  библиотека `build/libcostawait.so` sha256
  `6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32`
  (тот же хэш, что у принятой библиотеки шага 37). Канонические
  однооперационные трассы на той же библиотеке (принятый хост шага 37):
  fastcompleted без suspension/регистрации (result 42, claim=0) и
  pending `after` с подтверждённым yield/ack, gate и прямым
  CLR→native resume ровно один раз (result 42, claim=1); obtain —
  только read_async.
- Тихий cost-хост (`costhost/Program.cs`): ноль `Console.*` в
  callback’ах и операциях. Замер managed-аллокаций — точный
  процессный `GC.GetTotalAllocatedBytes(true)` снимками до/после
  одной операции (Context7 `/dotnet/runtime` до кода). Граница —
  вход в generated-вызов → cleanup (destroy×2, token_release×1,
  таблица handles пуста); знаменатель — подтверждённые операции.
- Первая конструкция (повторы в одном процессе) сохранена как
  dev-неудача `logs/first-failed-loop/`: принятый мост — один
  token-цикл на процесс (500/1000 release в completed из-за
  `g_released_token`; исчерпание 128-записного ownership-реестра в
  pending). Финальная конструкция: одна измеренная операция на
  свежий процесс, прогрев без потребления token-цикла (30 obtain +
  прямые callback-вызовы + dummy ContinueWith + null-token проба),
  200 процессов на серию ×4 серии = 800 подтверждённых операций,
  все exit 0, failures=[].

## Ключевые числа (детали — observation §§3–5)

- Managed байт/операцию (медиана; среднее): await-completed
  120 (120.000), obtain-completed 120 (123.480), await-pending
  392 (392.920), obtain-pending 144 (146.080). Добавленный вклад:
  completed медиана 0 (среднее -3.480 — шум выбросов obtain),
  pending медиана 248 (среднее 246.840). Несопоставимые итоги не
  вычитаются.
- Native запрошено/операцию: await-серии token calloc 88 +
  child frame malloc 40 + parent frame malloc 32 = 160 байт;
  obtain — 0. Округление аллокатора и native рантайма не
  наблюдалось (не ноль — ненаблюдаемо).
- Rooted handles: 1 создан/операцию во всех сериях, пик живых 1,
  в конце пусто. Opaque token: 1/операцию в await, 0 в obtain,
  отдельно от handles.
- ABI/операцию: native→managed completed 4, pending 7, obtain 1;
  managed→native generated-путь completed 1, pending 2
  (host→caller + continuation→trampoline), obtain 1; протокол
  хоста completed 7, pending 9, obtain 0 (отдельно в таблице
  observation §4).
- Потоки: completed все callback’и на loop-потоке; pending
  read/is_completed/register на loop-owner A, resume-callback’и
  (×4) на pool-потоке продолжения, 200/200 процессов.
- Разброс: completed-константа 120×200; pending мода 392 (194/200);
  выбросы obtain — единичные значения до 472/560. Idle-дельта
  снимков: 0 в 778/800, до 4200 в 22 (фоновые аллокации рантайма).

## Прогоны и проверки

- Runner `run_step38.py` exit 0 `failures=[]`: env/tool-identity,
  metadata-инспекторы+descriptor, compile/opt-verify/lower/llc/
  nm/objdump/link (DT_TEXTREL неблокирующий), canonical
  fastcompleted/after/obtain, 800 cost-процессов, 2 binding-пробы
  exit 1 без выхода. Сводка: `logs/cost-summary.log`;
  per-process логи: `logs/cost-runs/`.
- Compat + task-start PASS (`logs/compat-step38.log`,
  `logs/task-start-compat-step38.log`, backward-compatible, только
  `.pdca/`).
- Verifier 71/71 PASS exit 0 (`logs/verify-step38.log` sha256
  `cadc9527d37307441998207207ad80db94d97dc4aee5abae7c3015dd3daf7194`);
  первый (66/71) и второй (66/70) проходы сохранены в
  `logs/first-failed/` — дефекты только verifier’а/отчёта,
  кандидат не менялся.
- Context7 по точным счётчикам аллокаций; codegraph первым по
  существующему C# (production не тронут, маршрут изолированный).

## Corrective n=2: вывод 105-E3 (осуществимость и оставшаяся работа)

CHECK `not accepted` (`check-report-step38-r1.md`, ключ
`step38-e3-feasibility-and-remaining-work`, первое подтверждение —
исправлений ранее не было): замеры 105-AWAIT-COST-1..3 подтверждены,
недостаёт обязательного вывода по `105-E3`. Коррекция только
отчётная (n=2, без новых прогонов; source/IR/сырой замер не тронуты;
снимки n=1 сохранены как `observation-step38-n1.md`/`do-report-step38-n1.md`).
Вывод — `observation-step38.md` §9; кратко:

- Оба пути осуществимы на стенде с малыми добавленными затратами:
  completed +0 медианных managed байт поверх obtain (120 vs 120)
  и 160 native запрошенных байт/операцию (token+frame’ы);
  pending +248 медианных managed байт (392 vs 144) и те же 160
  native байт, 7 native→managed входов и +1 managed→native вход
  continuation→trampoline на generated-пути.
- Пределы CHECK сохранены: +248 Б — разница процессных медиан,
  не отдельный замер continuation/resume-callback’ов (под-разнесение
  не наблюдалось); медиана 0 Б на completed не доказывает нулевые
  аллокации отдельных callback’ов на pending.
- Оставшаяся работа: (1) жизненный цикл токена при повторных
  операциях в процессе (`g_released_token`, реестры на 128);
  (2) лёгкая completed-форма без token/frame’ов (до 160 native
  байт и протокольных пересечений на операцию); (3) сегментарный
  замер и удешевление регистрации продолжения; (4) один статусный
  запрос вместо is_canceled+is_faulted в resume; (5) снятие
  протокольных пересечений хоста (7/9 на операцию); (6) неизмеренные
  обобщение/время/конкурентность/GC-overlap — не заявляются.

## Corrective n=3: §3 атрибуция pending resume-callback’ов

Recheck CHECK `not accepted` (`check-report-step38-r2.md`, новый
ключ `step38-await-cost-2/pending-callback-zero-attribution`,
первое подтверждение при n=2, не рецидив; предыдущий ключ E3
закрыт, §9 сохранён без изменений): §3 снимка n=2 называл pending
resume-callback’и «аллокационно бесплатными» по completed-серии.
Отозвано: в pending `is_completed` — до yield, после resume идут
`is_canceled`/`is_faulted`/`result`/`release` (другая группа,
7 native→managed входов против 4 у completed); процессный счётчик
её аллокации не выделяет, вклад остаётся ненаблюдаемым внутри
248 Б и не записывается нулём; completed-медиана 0 не доказывает
нулевые аллокации отдельных callback’ов. Правка только §3
observation (и эта привязка); source/IR/сырые замеры, §9 и
вывод 105-E3 не менялись, новых прогонов нет (снимки n=2 —
`observation-step38-n2.md`/`do-report-step38-n2.md`).

## Границы (не заявляется)

Нет претензий на скорость/экономию времени (время не измерялось),
ABA, перекрытие с forced GC, миграцию как свойство, смешанный
синхронный прототип, раннее/inline completion или конкурентные
операции; под-разнесение pending-вклада 248 и native-округление
явно ненаблюдаемы. Production compiler/frontend/backend/stdlib,
штатная сборка и существующие тесты не изменялись;
provisioning/downloads/sudo не выполнялись; коммита до CHECK нет.
