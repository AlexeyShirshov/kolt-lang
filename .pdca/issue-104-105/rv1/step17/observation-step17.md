# Observation — Step 17 (104-INDIRECT-MATRIX-1..4)

Статус: исправленный кандидат шага 17 при N=17/r=1/n=2/3 (корректирующий
DO по первому CHECK n=1), заморожен pending primary attestation +
recheck. Это DO-наблюдение, не вердикт.

## Лечение и среда

- Общий вход обеих оптических ветвей: `step17/ir/post-lowering.ll`
  sha256 `8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551`
  (настоящий lowering CoroEarly→CoroSplit→CoroElide→CoroCleanup,
  выполненный новым генератором шага 17 `src/gen17.cpp` sha256
  `8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638`;
  pre-lowering IR sha256 `a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a`).
- O0: `opt -passes=default<O0>` → `llc -O0`; O2: `opt -passes=default<O2>`
  → `llc -O2` (pic, `x86_64-pc-linux-gnu`). Хост идентичен в обоих
  вариантах (`src/host.cpp` sha256
  `bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d`,
  `g++ -std=c++20 -O2 -Wall -Wextra -Werror`), линковка с
  `-Wl,--wrap,malloc/-Wl,--wrap,free` одинакова; лечение — уровень
  оптимизации сгенерированного модуля целиком, включая entry callers.
- Окружение: закреплённый user-local LLVM 14 (`1:14.0.0-1ubuntu1.1`,
  `L=$HOME/.local/llvm-14/usr/lib/llvm-14`); для извлечённых
  `opt`/`llc`/`llvm-config` в раннере задан
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`;
  генератор собран с baked rpath и запускался с unset LD_LIBRARY_PATH
  (лог `logs/gen-run001.log`, exit 0). Без provisioning/downloads/sudo,
  без системного `llvm-config`/`PATH`. Context7 (`/llvm/llvm-project`,
  версия 14) вызван перед кодом по coroutine intrinsics/passes.

## Две цели и разное фактическое live state (104-INDIRECT-MATRIX-1)

Обе цели имеют тождественный ABI `i8* (i32 seed, i8* op, i8* buf)` и
выполняют то же реальное чтение (`adapter_submit_read` → `uv_fs_read`
offset 0, source=LIBUV).

- `suspend_read_small` (исходный IR): до suspend вычисляется только
  `%expected = seed+41`; после resume он нужен для проверки первого
  байта. **Фактические поля кадра:** кадр сохраняет `seed` (смещение
  32), а не `%expected`; `+41` выполняется заново в `.resume` при обоих
  уровнях оптимизации (O0: `addl $41` по загруженному seed; O2:
  `addb $41` по загруженному младшему байту) — `logs/run-step17-run-001.log:519–546,769–774,1625–1628,1795–1807`.
- `suspend_read_large` (исходный IR): дополнительно восемь значений
  `live.acc.0..7 = adapter_live_word(op,i) + seed` получаются до
  suspend (вызовы `adapter_live_word(op,i)` до первого
  `coro.suspend`) и реально используются после resume: взвешенная
  checksum из всех восьми сравнивается с непрозрачным
  `adapter_live_checksum(op)`; при несовпадении сгенерированный
  `result_valid=false`. **Фактические поля кадра:** кадр сохраняет
  `seed` (смещение 32) и восемь **необработанных** результатов
  `adapter_live_word` (смещения 36…64); сложения `word + seed`
  выполняются заново в `.resume` при обоих уровнях оптимизации
  (`logs/run-step17-run-001.log:598–655,1013–1041,1675–1717,1846–1870`).
  Производные `live.acc` в кадр не кладутся.

Первая проба генератора показала, что чисто seed-выводимые значения
CoroSplit рематериализует в resume (кадры обеих целей совпали) — именно
поэтому слова берутся из внешнего вызова: каждый результат внешнего
вызова занимает отдельное поле кадра (рематериализуется не он, а
дешёвые производные от сохранённых seed/слов), и кадр large физически
шире (ниже).
Фактический lowering выполнен в обоих вариантах: pre IR содержит
coroutine intrinsics и `%live.term.*` только после suspend-точки;
post/opt IR содержит отдельные `.resume`/`.destroy` обеих целей,
`coro_body_calls=0` по подсчёту тел раннера и verify exit 0 на всех
стадиях.

## Косвенный входной вызов и storage неизвестной цели (104-INDIRECT-MATRIX-2)

- Runtime-выбор: хост получает режим/цель из argv, для indirect —
  `resolve_target()` (noinline в хосте) возвращает указатель цели;
  `call_entry_indirect(fn, seed, op, buf)` живёт в сгенерированном
  объекте (без LTO), поэтому для него `fn` непрозрачен.
- Машинный код (llvm-objdump -dr объектов обеих ветвей, полный текст в
  логах прогонов): `call_entry_indirect` содержит `callq *%rax`
  (O0: объект run-001, секция функции; O2: аналогично) и не содержит
  прямых relocation на цели; `call_entry_direct_small/large` содержат
  `callq` с `R_X86_64_PLT32 suspend_read_<t>`. Entry-вызовы помечены
  `notail` в генераторе, чтобы tail-конверсия не маскировала прямой/
  косвенный характер передачи. Это именно входной вызов выбранной
  цели, а не косвенный `.resume` coroutine ABI: resume идёт отдельным
  путём через helper `adapter_resume_or_destroy` и здесь не
  засчитывается. Трасса каждой итерации indirect-ячеек фиксирует
  `selected_target`, `selected_fn_ptr` (совпадает с runtime-адресом
  выбранной цели из HOST_START) и `indirect_call=1`.
- Storage: ABI несёт только `(seed, op, buf)` — ни буфера кадра, ни
  размера, ни выравнивания от вызывающего. Каждый ramp сам выделяет
  свой persistent frame: `coro.alloc` → `coro.size` (размер именно
  этой цели) → `malloc`. Вызывающему при неизвестной цели нужен лишь
  тип указателя функции; непрозрачный handle возвращается обратно.
  Выравнивание кадра — 8 B (структурный layout ниже), `malloc`
  возвращает пригодно выровненную память glibc.

## Код по ячейкам, spills/inlining/elision (104-INDIRECT-MATRIX-3)

Сопоставимая область ячейки (явно): caller
(`call_entry_direct_<t>` при direct, общий `call_entry_indirect` при
indirect) + ramp цели + её `.resume` + `.destroy` (+ `.cleanup`, когда
отдельное тело существует: O0 да; при O2 отдельного тела `.cleanup`
не наблюдается по символам — механизм этого отсутствия само по себе
не устанавливается и слияние не заявляется). Хелперы
`adapter_coro_done`/`adapter_resume_or_destroy` (общий dispatch/resume
glue), хост и прочие функции модуля в область не входят и показываются
отдельно общими размерами (.text/IR/объект целиком).

| Ветвь | IR bytes | Объект bytes | .text bytes | Код ячейки direct/small | direct/large | indirect/small | indirect/large |
|---|---|---|---|---|---|---|---|
| O0 | 46589 | 7200 | 2835 | 943 | 1699 | 980 | 1736 |
| O2 | 16070 | 3960 | 917 | 244 | 562 | 252 | 570 |

- Spills сохранены в обоих вариантах: ramp large — 15 store (O0 и O2),
  resume large — 33–37 load; ramp small — 7 store, resume small —
  8–12 load; `adapter_live_checksum` вызывается только в
  `suspend_read_large.resume` (1 на успешную итерацию трассы).
  Сохраняемые значения (фактические поля, не исходные SSA): аргументы
  (`seed`/`op`/`buf`) и, для large, сырые результаты
  `adapter_live_word`; производные (`seed+41`, `word+seed`, checksum
  terms) пересчитываются в `.resume` (см. раздел live state выше,
  привязка к строкам дизассемблирования run-001).
- Inlining не наблюдался и не заявляется сверх наблюдаемого: ramp'ы
  помечены `noinline` и остаются отдельными определениями в opt IR;
  direct callers содержат вызов ramp'а, а не его тело; indirect caller
  содержит один indirect call. Отдельная `.cleanup` в O2 отсутствует
  как тело (наблюдаемо по символам), что зафиксировано членами области.
- Elision не наблюдался: `malloc` сохранён в обоих ramp'ах обоих
  вариантов (O2 — литералы 40/72; O0 — размер через `coro.size`,
  разрешён раннером в 40/72), объект имеет undefined `malloc`,
  а runtime-классификация находит ровно одну alloc'ацию кадра на
  каждое успешное чтение во всех ячейках.

## Frame allocations/bytes по ячейкам (104-INDIRECT-MATRIX-4)

Определение как в принятом шаге 16: успешные чтения с индексом ≥
warmup в том же процессе (warmup=20, measured=100 на ячейку);
frame-аллокация = wrapped malloc (`--wrap`) в синхронном окне entry,
указатель равен handle этой итерации; запрошенные байты = аргумент
размера. Снапшот на первой measured-итерации исключает startup/warmup;
внутренности libuv/libc не обёрнуты и в счёт не входят. Persistent
layout приводится отдельно и не подменяет runtime-метрику.

| Метрика (measured, каждая ячейка) | small (direct и indirect, O0 и O2) | large (direct и indirect, O0 и O2) |
|---|---|---|
| Frame allocations / успешное чтение | 100/100 = 1.000000 | 100/100 = 1.000000 |
| Requested frame bytes / чтение | 4000/100 = 40.000000 | 7200/100 = 72.000000 |
| Frame free matched (resume/destroy окна) | 100 (1/чтение) | 100 (1/чтение) |

Layout persistent frame (оба варианта одинаковы, тип кадра из IR):
small `{ptr, ptr, i8*, i8*, i32, i1}` — размер 40 B, alignment 8 B
(поля: resume/destroy указатели, op, buf, `seed` @32, флаг @36);
large `{ptr, ptr, i8*, i8*, i32 ×9, i1}` — размер 72 B, alignment 8 B
(поля: те же + `seed` @32 и восемь сырых `adapter_live_word` @36…64,
флаг @68; `dereferenceable(40)`/`(72)` в сигнатурах outlined-функций).
Ни `%expected`, ни производные `live.acc` полями кадра не являются.
Разброс по трём прогонам нулевой: все 24 исполнения ячеек (3 прогона ×
8) дали идентичные числа, байт-идентичные IR/объекты/executable по
прогонам (проверено `verify_step17.py`).

Каждая итерация всех ячеек: реальный `uv_fs_read` rc=0 LIBUV, callback
result=20, ровно один resume той же frame с generated validate
(`store=true`; для large — также 8×`adapter_live_word` до suspend и
1×`adapter_live_checksum` после resume), ровно один destroy, cleanup
чтения ровно один раз; offset malloc-caller внутри ramp выбранной
цели (O0: 32; O2: 25–26 по цели).

## Семантическая проба и контроль шага 16

- Wrong-seed проба (`probe_wrongseed.py`, 15/15 PASS, exit 0 протокола):
  seed=0 для O0/direct/large, O2/indirect/small, O2/indirect/large —
  exit 1 expected-negative, generated `store=false`, успешных чтений 0,
  но аллокация кадра всё равно классифицирована matched=1 с ожидаемым
  размером цели (72/40/72 B), live-вызовы large присутствуют и на
  неуспешной итерации. Успех хостом не фабрикуется.
- Шаг 16 как численный контроль не используется: условия не совпадают
  (новый генератор/модуль с двумя целями и entry callers, словарь
  live-слов адаптера, хост-последователь с режимом/целью из argv;
  входом был не принятый post-lowering IR шага 9). Совпадение small-
  ячеек с принятыми значениями шага 16 (1 аллокация, 40 B) — контекст,
  а не контроль эквивалентности; сравнение опирается на прямые
  контроли внутри новой матрицы.

## Свидетельства и сохранённые сбои

- `run_matrix.py` ×3 прогона: exit 0, **321/321 PASS** каждый —
  `logs/run-step17-run-001.log` … `003.log`. Первый проход 307/321
  (дефект парсера раннера: i1/i32 в layout и ключ `*_Q6` в KV) сохранён
  как `run-step17-run-00X-first-failed.log` ×3; кандидат при починке
  не менялся (хеши объектов до/после совпадают и записаны в DO-логе
  сессии).
- `verify_step17.py`: exit 0, **37/37 PASS** — `logs/verify-step17.log`
  (пересчёт с артефактов: пины хешей, байт-идентичность по прогонам,
  дизассемблер indirect/direct, dereferenceable 40/72, zero-variance).
- `probe_wrongseed.py`: exit 0, **15/15 PASS** —
  `logs/probe-wrongseed-step17.log`.
- Генератор: `logs/gen-run001.log` exit 0 (обе верификации);
  переходные пробы `logs/gen-probe001…004*.log` сохранены, включая
  рематериализационную пробу, изменившую дизайн.
- Compat: `collect_compat17.py` exit 0 PASS по HEAD `708961da5…` и
  кумулятивно от task-start `a35bd10c…` (16 коммитов, 640 tracked-
  путей только под `.pdca/`, ignored step17 — 52 на момент записи;
  production/normal-build/существующие тесты не тронуты, принятые
  артефакты шагов 9/10/16 хеш-неизменны). Backward-compatible.

## Не заявляется / пределы

Время suspend/resume не изолировано от I/O (часовых замеров нет);
native stack (entry/resume/destroy) не измерялся — размер кадра не
есть stack. Нет выводов о calling convention сверх использованного
ABI, о полном учёте затрат на чтение (request/buffer/adapter/libuv
internals вне frame-счётчиков), о sync baseline #62; #105 не открыт.
ASan не применялся (учёт построен на `--wrap` malloc/free).
Машинный код — только для этой пары целей/ABI/toolchain на
`x86_64-pc-linux-gnu`.

## Корректирующий DO (n=2, находка 104-INDIRECT-MATRIX-3/retained-state-attribution)

Первый CHECK (n=1/3, `check-report-step17-r1.md` sha256
`014c4e7805fe30fab9fb13f6401f5d87edde04bbb592e2860fcfc2fd30ce5392`) —
`not accepted`: MATRIX-1/2/4 `met`, MATRIX-3 `unmet` только по
атрибуции сохранённого состояния (и языку слияния cleanup). Маршрут
CHECK → корректирующий DO → новый CHECK; попытка продвинулась
1/3 → 2/3 при старте коррекции. Исправлены только этот отчёт и
привязка в do-report: исходные значения IR (`%expected`, `live.acc =
word+seed`) явно отделены от фактических полей кадра (`seed`; для
large — сырые `adapter_live_word`) и от рематериализации производных
в `.resume` при O0 и O2 (привязка к строкам дизассемблирования
run-001 в разделах выше); утверждение о слиянии `.cleanup` заменено
наблюдаемым отсутствием отдельного тела при O2 без заявления
механизма. Исходники/IR/объекты/бинарники/fixture/сырые логи не
менялись, новых прогонов нет; прежние снимки n=1 сохранены
(`observation-step17-n1-superseded.md` sha256 `43ee9334…d17c`,
`do-report-step17-n1-superseded.md` sha256 `77c23faf…6970`, ready
receipt n=1 и pending-пакет — без изменений). Новый CHECK сверяет
исправленный отчёт с сохранёнными свидетельствами.

## Воспроизведение

```
python3 .pdca/issue-104-105/rv1/step17/run_gen.py 001 \
  .pdca/issue-104-105/rv1/step17/src/gen17.cpp \
  .pdca/issue-104-105/rv1/step17/ir \
  .pdca/issue-104-105/rv1/step17/logs/gen-run001.log
python3 .pdca/issue-104-105/rv1/step17/run_matrix.py
python3 .pdca/issue-104-105/rv1/step17/probe_wrongseed.py
python3 .pdca/issue-104-105/rv1/step17/collect_compat17.py
python3 .pdca/issue-104-105/rv1/step17/verify_step17.py
```
Точные argv/версии/выходы каждой команды — в логах прогонов.
