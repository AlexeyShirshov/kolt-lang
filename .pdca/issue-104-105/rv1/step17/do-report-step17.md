# DO report — Step 17 (104-INDIRECT-MATRIX-1..4)

Статус: исправленный кандидат заморожен при n=2 (pending primary
attestation + recheck CHECK). Это DO-результат, не вердикт (вердикт
принадлежит CHECK). Язык диалога — русский; критерии и PLAN — дословно
по `plan-step17-boundary.md` sha256
`e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588`.
Полное наблюдение: `observation-step17.md` (исправлено корректирующим
DO n=2; прежний снимок n=1 — `observation-step17-n1-superseded.md`
sha256 `43ee9334cf44c8d8641bb062d558340e7b977973a4726be35ed9781264d9d17c`).

## Что сделано

Одна воспроизводимая матрица 8 ячеек O0/O2 × прямой/косвенный вход ×
две ABI-совместимые сгенерированные цели на одном успешном чтении
(seed=67, offset 0, fixture 20 B), фактический coroutine lowering в
обоих вариантах.

- Новый генератор `step17/src/gen17.cpp` sha256 `8bed5904…638`
  (IRBuilder, две цели `suspend_read_small`/`suspend_read_large` с
  одним ABI `i8*(i32,i8*,i8*)`, entry callers
  `call_entry_direct_small/large` и `call_entry_indirect` в одном
  модуле; verify до/после; CoroEarly→Split→Elide→Cleanup).
  Small в исходном IR живёт через `%expected=seed+41`, но физически
  кадр сохраняет `seed`, а `+41` пересчитывается в `.resume` (O0 и O2);
  large в исходном IR держит 8 `live.acc = adapter_live_word(op,i)+seed`
  до suspend и проверяет их checksum после resume
  (`adapter_live_checksum`), но физически кадр сохраняет `seed` и
  восемь сырых результатов `adapter_live_word`, а `word+seed`
  пересчитывается в `.resume` (O0 и O2) — детали и привязка к строкам
  дизассемблирования в observation.
- Лечение: `opt -passes=default<O0|O2>` + `llc -O0|-O2` от общего
  post-lowering входа; хост `step17/src/host.cpp` sha256 `bdc19f54…29d`
  (последователь шага 16: тот же libuv-путь и `--wrap` учёт; runtime-
  выбор режима/цели из argv, indirect — через noinline
  `resolve_target()` в `call_entry_indirect`) идентичен в обоих
  вариантах при `g++ -O2` (фон, не лечение).
- Среда: pinned user-local LLVM 14 `1:14.0.0-1ubuntu1.1`
  (абсолютные пути, `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  для извлечённых инструментов; генератор — baked rpath, запуск с unset
  LD). Context7 (`/llvm/llvm-project` v14) перед кодом.

## Ключевые наблюдаемые результаты

- Кадры: small 40 B / align 8, large 72 B / align 8 в обоих вариантах
  (layout persistent frame отдельно от runtime-метрики).
- Машинный код: direct callers — `callq` + `R_X86_64_PLT32` на ramp
  цели; `call_entry_indirect` — `callq *%rax` при O0 и O2 (не tail
  `jmp *`, entry-вызовы `notail`); это входной вызов выбранной цели,
  не coroutine `.resume`. `malloc(40)`/`malloc(72)` сохранены,
  allocation elision не наблюдался; ramp'ы отдельными определениями
  (`noinline`), inlining не наблюдался.
- Код по ячейкам (caller + цель; O0/O2): direct/small 943/244 B,
  direct/large 1699/562 B, indirect/small 980/252 B, indirect/large
  1736/570 B. IR 46589→16070 B; объект 7200→3960 B; `.text` 2835→917 B.
- Runtime (каждая из 8 ячеек, 3 прогона идентичны): 1.000000 frame
  allocations и 40.000000 (small) / 72.000000 (large) requested bytes
  на успешное measured-чтение (100/100, 4000/7200 B); ровно один resume
  и destroy той же frame на чтение; large — 8 live-word до suspend и
  1 live-checksum после resume на итерацию, small — ноль вызовов.
- Wrong-seed проба: три случая exit 1 expected-negative,
  generated store=false, успешных 0, frame matched с размером цели.

## Свидетельства (exit + числа + логи)

- `run_gen.py 001`: exit 0, VERIFY_PRE/POST_OK — `logs/gen-run001.log`
  sha256 `ac922e62…601b`. Пробы gen-probe001…004 сохранены (первые —
  compile/verify падения генератора, 004 — рематериализация, изменившая
  дизайн; кандидат после заморозки не менялся).
- `run_matrix.py` ×3: exit 0, **321/321 PASS** каждый —
  `logs/run-step17-run-001.log` sha256 `028963f0…589` (3904157 B),
  `002.log` `3583562e…27c`, `003.log` `0c81eccd…6022`; первые проходы
  307/321 (парсер раннера) — `run-step17-run-00X-first-failed.log` ×3,
  объекты до/после починки раннера байт-идентичны (o0 `f47d59bb…`,
  o2 `63145f93…`).
- `verify_step17.py`: exit 0, **37/37 PASS** — `logs/verify-step17.log`.
- `probe_wrongseed.py`: exit 0, **15/15 PASS** —
  `logs/probe-wrongseed-step17.log`.
- Compat: `logs/compat-step17.log` и `logs/task-start-compat-step17.log`
  exit 0 PASS (HEAD `708961da5…`; кумулятивно от `a35bd10c…`: 16 коммитов,
  640 tracked-путей только под `.pdca/`, ignored step17 на момент записи —
  52). Backward-compatible: production/normal-build/существующие тесты
  не тронуты; принятые артефакты шагов 9/10/16 неизменны (хеши в логах).
- Канонические артефакты run-001: `o0.ll` 46589 B `7bb0bb54…f88`,
  `o2.ll` 16070 B `6a9f22d5…b4d`, `o0.o` 7200 B `f47d59bb…2e0`,
  `o2.o` 3960 B `63145f93…925`, executable `host-o0` `90cb61b4…03f`,
  `host-o2` `bae6e95d…7cc` (байт-идентичны по прогонам 001–003).

## Корректирующий DO (n=2, находка 104-INDIRECT-MATRIX-3/retained-state-attribution)

Первый CHECK (n=1/3, `check-report-step17-r1.md` sha256
`014c4e78…5392`) — `not accepted`: MATRIX-1/2/4 `met`, MATRIX-3
`unmet` по подтверждённой находке в сравнительном описании; маршрут
CHECK → корректирующий DO → новый CHECK, попытка продвинута 1/3 → 2/3
при старте коррекции. Исправлена только атрибуция сохранённого
состояния в observation/do-report (исходные `%expected`/`live.acc` ≠
поля кадра: сохраняются `seed` и сырые `adapter_live_word`,
производные рематериализуются в `.resume` при O0 и O2; привязка —
`logs/run-step17-run-001.log:519–546,598–655,769–774,1013–1041,1625–1628,1675–1717,1795–1807,1846–1870`)
и убрано необоснованное «слияние» `.cleanup` (наблюдается только
отсутствие отдельного тела при O2). Прежние снимки n=1 сохранены
(`observation-step17-n1-superseded.md`, `do-report-step17-n1-superseded.md`);
pending-пакет и ready receipt n=1 не менялись. Исходники/IR/объекты/
бинарники/fixture/сырые логи не менялись, новых прогонов нет.
Исправленный кандидат заморожен corrective freeze-записью status;
новый CHECK сверяет исправленный отчёт с сохранёнными свидетельствами;
автокоммит — только после принятия.

## Не заявляется / остаётся открытым

Время suspend/resume не изолировано от I/O; native stack не измерялся
(размер кадра ≠ stack); нет полной матрицы затрат на чтение, sync
baseline #62, ABI-выводов для неизвестной цели сверх storage-обязанности
выше; #105 не открыт. Шаг 16 численным контролем не является (условия
не совпадают — см. observation); сравнение — по прямым контролам новой
матрицы. ASan не применялся (`--wrap` учёт).

## Git и граница

HEAD `708961da585d796a4e87c955e0f006bb785ff450` на
`experiment/104-105-native-async` не менялся; коммит до независимого
CHECK не выполнялся, push/PR/fetch/публикации нет. Изменён только status
(+ignored файлы шага 17 под `.pdca/`). Кандидат заморожен этим отчётом;
после freeze-записи status копируется в designated external path,
готовая attestation-пара возвращается драйверу, ready receipt до
аттестации не выпускается.
