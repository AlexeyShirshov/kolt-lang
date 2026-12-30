# DO report — Step 16 (104-DIRECT-OPT-1..3)

Статус: кандидат заморожен pending primary attestation + CHECK. Это DO-
результат, не вердикт (вердикт принадлежит CHECK). Язык диалога — русский;
критерии и PLAN — дословно по `plan-step16-boundary.md` sha256
`f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39`.

## Что сделано

Одна сопоставимая пара O0/O2 для прямого вызова уже работающей
сгенерированной корутины шага 9/10 на одном принятом post-lowering входе.
Лечение — уровень оптимизации сгенерированного модуля в обеих его
стадиях (IR `opt` + codegen `llc` на одном уровне внутри варианта); хост
идентичен в обоих вариантах и лечением не является. Предупреждение PLAN
соблюдено: пара «объект -O0 + хост -O2» сравнением не выдаётся.

- Общий вход: `step9/ir/post-lowering.ll` sha256 `7f7fbbc1…c50df`
  (lowering CoroEarly→Split→Elide→Cleanup принят от шага 9 и не
  повторялся; оба варианта стартуют из уже lowered модуля с outlined
  `.resume/.destroy/.cleanup`).
- O0: `opt -passes=default<O0>` → `llc -O0` (pic, x86_64-pc-linux-gnu).
- O2: `opt -passes=default<O2>` → `llc -O2` (pic, x86_64-pc-linux-gnu).
- Хост: `step16/src/host.cpp` sha256 `f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f` (successor только success-пути шага 15:
  прямой вызов того же объекта-lineage, реальный `uv_fs_read` offset 0,
  submit из ramp, suspend до callback, ровно один resume той же frame,
  generated validate по сохранённому seed, ровно один destroy) плюс
  повторные итерации и `--wrap,malloc/--wrap,free` учёт кадра.
- Среда: закреплённый user-local LLVM 14 `1:14.0.0-1ubuntu1.1`
  (`L=$HOME/.local/llvm-14/usr/lib/llvm-14`), для извлечённых инструментов
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`,
  абсолютные пути инструментов; без provisioning/downloads/sudo и без
  системного `llvm-config`/`PATH`. Context7 (`/llvm/llvm-project`, v14)
  перед кодом — `opt`/`llc` формы; `ld --wrap` — локальный `ld --help`.

## Измерение кадра (определение)

Знаменатель — успешные чтения (все условия итерации, включая
сгенерированный `result_valid=true`) с индексом ≥ warmup в том же
процессе: warmup=20, measured=100 на запуск. Frame-аллокация =
wrapped malloc в синхронном окне `suspend_read`, чей указатель равен
handle этой итерации; запрошенные байты = его аргумент размера. Снапшот
при старте первой measured-итерации исключает startup/warmup; shared-
library internals не обёрнуты. Persistent layout приводится отдельно и
не подменяет runtime-метрику; native stack — вне scope.

## Результаты (3 прогона × 2 варианта, все одинаковы)

| Показатель | O0 | O2 |
|---|---|---|
| IR bytes | 17924 | 5784 |
| Объект bytes (sha256) | 3568 (`ea72e7f6…`) | 2120 (`b711a61c…`) |
| `.text` bytes | 1031 | 293 |
| Корутинные символы (sum) | 935 | 236 |
| Все функции модуля (sum) | 984 | 250 |
| Frame alloc / успешное чтение (measured) | 100/100 = 1.000000 | 100/100 = 1.000000 |
| Requested frame bytes / чтение | 4000/100 = 40.000000 | 4000/100 = 40.000000 |

- Layout кадра (оба варианта): смещения 0/8/16/24/32/36, размер 40,
  alignment 8; `malloc(40)` в обоих IR и объектах — allocation elision не
  наблюдался; retained spills (seed/op/buf в frame, reload в resume) — в
  обоих; в O2 `.cleanup` слит/устранён как отдельное тело (`.destroy` =
  5 bytes, один tail free), resumers/devirt убраны, ramp хранит
  указатели напрямую; хелперы остаются отдельными определениями
  (inlining в ramp нет и не заявляется).
- Трасса: 120/120 итераций на прогон/вариант успешны (20 warmup + 100
  measured), submit rc=0 LIBUV, callback result=20, ровно по одному
  resume/destroy/store=true на итерацию; caller malloc лежит внутри
  `suspend_read` (O0 offset 32/199; O2 offset 26/132).
- Wrong-seed проба (seed=0): обе исполняемые версии exit 1
  expected-negative, сгенерированный store=false, успешных чтений 0,
  frame-аллокация той итерации всё равно классифицирована matched=1/40B
  — знаменатель исключает неуспешные, успех не фабрикуется хостом.

## Свидетельства (exit + числа + логи)

- `run_compare.py` ×3: exit 0, **118/118 PASS** каждый —
  `logs/run-step16-run-001.log` sha256 `f186f1fd…503f` (803367 B),
  `run-002.log` `372bb67b…a3572`, `run-003.log` `dc5e372a…83fdbf6`;
  первые упавшие 116/118 (дефект ELF-парсера раннера) сохранены как
  `run-step16-run-00X-first-failed.log` ×3, кандидат при починке не менялся.
- `verify_step16.py`: exit 0, **45/45 PASS** — `logs/verify-step16.log`
  sha256 `25b5e664…5635` (первый 44/45 — токен-строка верификатора;
  `verify-step16-first-failed.log` сохранён).
- `probe_wrongseed.py`: exit 0, **20/20 PASS** — `logs/probe-wrongseed-step16.log`
  sha256 `82e814c1…3d760` (первый 18/20 — regex ключей `*_Q6`; сохранён).
- Пробы (не кандидат): `logs/probe-opt-llc-step16.log`,
  `logs/probe-smoke-step16.log` — recorded exit 0.
- Compat: `collect_compat.py` exit 0 PASS vs HEAD `978340b21…`;
  `collect_task_start_compat.py` exit 0 PASS vs task-start `a35bd10c…`
  (15 коммитов, 584 tracked-путей только под `.pdca/`, ignored step16 на
  момент записи — 61). Backward-compatible: production/normal-build/
  существующие тесты не тронуты; принятые генератор/IR шага 9, объект
  шага 10, хост шага 15 неизменны (хеши в логах).
- Наблюдение: `observation-step16.md` (исправлено корректирующим DO n=2,
  sha256 `d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0`;
  прежний снимок n=1 sha256 `0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf`
  сохранён как `observation-step16-n1-superseded.md`).

## Корректирующий DO (n=2, находка 104-DIRECT-OPT-2/free-path-attribution)

Первый CHECK (n=1/3) — `not accepted`: 104-DIRECT-OPT-2 `unmet` по
подтверждённой находке в сравнительном отчёте; уточнение checker'а
(`check-clarification-step16-r1.md` sha256
`0c510cc911f741e5d4ee75ce9b4eed930f567c0c575e9ffd4aa10531b1a49909`):
Q1 — нет, Q2 — да, это корректирующий DO обязательного результата, не
дополнение к свидетельствам; маршрут CHECK → корректирующий DO → новый
CHECK, попытка продвигается 1/3 → 2/3 при старте коррекции. Исправлена
только атрибуция освобождения кадра в `observation-step16.md:220–222`
(на измеренном успешном пути `.resume` обходит освобождение в обоих
вариантах, кадр освобождается последующим `.destroy` того же handle;
сверено с `run-step16-run-001.log:595–615,670–695,1155–1160`). В этом
файле ошибочная атрибуция не повторялась — здесь актуализирована только
привязка выше. Исходники/IR/объекты/бинарники/fixture/сырые логи не
менялись, новых прогонов нет; остальные критерии по уточнению Q4 без
изменений. Новый CHECK сверяет исправленный отчёт с сохранёнными
свидетельствами; автокоммит — только после принятия.

## Не заявляется / остаётся открытым

Время не изолировано от I/O (хост без часовых API); нет утверждения о
полной матрице #104, indirect call, native stack, двух целях с разным
live state, sync baseline #62, ABI-выводах для неизвестной цели; #105 не
открыт. ASan не применялся (конфликт `--wrap` с перехватом malloc;
объект не инструментирован) — обоснование в observation.

## Git

HEAD `978340b2195bb5cee1ff4d907aa5d6066cce2027` на
`experiment/104-105-native-async` не менялся; коммит до независимого
CHECK не выполнялся, push/PR/fetch/публикации нет. Изменён только status
(+ignored файлы шага 16 под `.pdca/`).
