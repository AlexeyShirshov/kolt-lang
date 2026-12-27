# Observation — Step 20 (104-READ-ALLOC-1..3)

Статус: кандидат шага 20 при N=20/r=1/n=1/3, заморожен pending primary
attestation + CHECK. Это DO-наблюдение, не вердикт.

## Лечение, среда и привязка к артефактам

- Единственная конфигурация принятого шага 17: **O0 / direct / small**.
  Общий вход — принятый post-lowering IR шага 17
  `step17/ir/post-lowering.ll` sha256
  `8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551`
  (pre sha256 `a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a`,
  генератор `step17/src/gen17.cpp` sha256
  `8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638`,
  хост шага 17 sha256
  `bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d` —
  хеши перепроверены раннером). `opt -passes=default<O0>` + verify +
  `llc -O0` (pic, `x86_64-pc-linux-gnu`) в каждом прогоне дали IR/объект
  **байт-идентичные каноническим run-001 шага 17** (o0.ll sha256
  `7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88`,
  o0.o sha256
  `f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0`) —
  тот же сгенерированный вариант, что измерял frame в шаге 17.
- Хост шага 20 `step20/src/host20.cpp` sha256
  `3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7`
  (24136 B executable `host20` sha256
  `38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1`,
  идентичен по прогонам 001–003) — измерительный преемник хоста шага 17
  для единственной ячейки direct/small. Отличия от хоста шага 17 ровно
  измерительные, все объявлены в заголовке файла: (1) только
  direct/small (контракт шага); (2) `Op` — единственный **static**
  объект в BSS (`g_op`), переиспользуемый всеми итерациями; (3)
  по-итерационный printf/`std::string` из окна убран (он сам
  аллоцировал в окне шага 17), вместо него — marks интерпозера;
  (4) линковка без `--wrap`, с `-luv` как в шаге 17. Семантика чтения
  и условия успеха итерации — те же для small: реальный
  `adapter_submit_read` → `uv_fs_read` offset 0 source=LIBUV rc=0,
  callback result=20, ровно один resume той же frame с generated
  validate (`store=true`), ровно один destroy, cleanup запроса
  ровно один раз, live-вызовов 0.
- Интерпозер `step20/src/alloctrace.c` sha256
  `56683e64567fc107dabaee63a579168322c056e6c30ee9b85672466c062cb94a`
  (собран `gcc -O2 -g -fPIC -shared -fno-omit-frame-pointer`;
  `alloctrace.so` 47200 B sha256
  `bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4`,
  идентичен по прогонам) загружается через `LD_PRELOAD` только в
  измерительных запусках. Это проба (`probes/`-уровень средства
  учёта, §Semantic probes), не production-код и не часть штатной
  сборки.
- Среда: закреплённый user-local LLVM 14 (`1:14.0.0-1ubuntu1.1`,
  абсолютные пути `$HOME/.local/llvm-14/usr/lib/llvm-14/bin/{llvm-config,opt,llc,llvm-nm,llvm-objdump}`;
  для извлечённых инструментов раннер задаёт
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`;
  хост и интерпозер собираются/запускаются без LD). Без provisioning/
  downloads/sudo, без системного `llvm-config`/`PATH`, без внешних
  новых инструментов. Context7 вызван перед кодом: glibc
  (`/websites/sourceware_glibc_manual_html_node`: `backtrace`,
  `backtrace_symbols_fd`, dladdr/dl_iterate_phdr, dlsym RTLD_NEXT
  interposition) и libuv (`/libuv/libuv`: `uv_fs_read`,
  `uv_fs_req_cleanup`, threadpool). libuv системы: версия хоста
  `1.43.0`, файл `/lib/x86_64-linux-gnu/libuv.so.1.0.0` sha256
  `553416c6997adcb8b61eb6a15747736f5deccc6a79e5dca0e7747ba96703c750`
  (записан в run-логах; дизассемблер uv_fs_read — ниже).
- Одинаковые условия всех процессов: seed=67 (первый байт фикстуры
  `libuv-host-step2-ok\n`, 20 байт, равен seed+41), warmup=20,
  measured=100, процессы строго последовательно, один executable.

## Граница учёта одной операции чтения (104-READ-ALLOC-1)

Граница одной итерации — marks интерпозера `ITER_BEGIN … ITER_COMPLETE`
в том же процессе (сырая трасса каждого прогона — `build/run-00X/trace.bin`,
136-байтные записи; порядок seq совпадает с порядком в файле):

1. **Подготовка**: `ITER_BEGIN` ставится первым оператором
   `start_iteration` (до сброса полей и `memset` буфера). Внутри
   границы далее: сброс per-iteration полей, обнуление буфера, вызов
   `call_entry_direct_small` (вход в сгенерированный объект).
2. **Entry/submit** (loop thread): ramp выделяет frame (malloc —
   см. ниже), `coro.begin/save`, `adapter_submit_read`: marks
   `SUBMIT_BEGIN`/`SUBMIT_END` вокруг `uv_buf_init` + `uv_fs_read`
   (rc в mark), `coro.suspend`, возврат handle (`RAMP_RETURN`,
   `done_before=0`), `YIELD` переводит глобальную стадию в INFLIGHT.
3. **In-flight wait**: loop thread внутри `uv_run`; работу выполняет
   libuv threadpool (fs-работа ставится в очередь в uv_fs_read —
   дизассемблер: queue-node по смещению `0x168` внутри запроса,
   inference по коду; worker-аллокации, если бы были, попали бы в
   трассу с worker-tid и стадией INFLIGHT — позитивный контроль ниже).
4. **Callback…cleanup** (loop thread): `CALLBACK_BEGIN` (result=20),
   `REQ_CLEANUP_BEGIN/END` вокруг `uv_fs_req_cleanup`,
   `OUTCOME` (tag=1, count=20), `RESUME_BEGIN/END` (ровно один resume
   той же frame, `done_after=1`, generated validate),
   `DESTROY_BEGIN/END` (ровно один destroy, frame освобождается),
   затем `ITER_COMPLETE` (ok=1, read_n=20 упакованы в mark).

Вне границы чтения (явно исключены и не входят в знаменатель):
компиляция `probe`/сборка, startup процесса, `uv_fs_open` перед
первой итерацией и `uv_fs_close` после последней (один раз на
процесс; их события лежат в whole-process трассе вне окон, но
ни в одну категорию не засчитываются), прогрев (итерации 0–19;
`SNAPSHOT`-mark при iteration=20 отделяет измеренную серию),
summary-`printf` хоста после `HOST_END`. Переиспользование между
чтениями: один static `Op` целиком — `open/read/close` запросы,
буфер, `uv_buf_t`, счётчики; открытый `file` живёт весь процесс.

Каждая из 120 итераций каждого прогона проходит ровно эту цепочку
marks в ровно этом порядке (раннер проверяет последовательность
14 marks на окно), каждый успешный шаг подтверждён: submit rc=0,
callback result=20, outcome tag=1/count=20, resume done=1,
`result_valid=true` (ok=1 в `ITER_COMPLETE` включает все per-iteration
счётчики адаптера шага 17 для small). Знаменатель —
`successful measured`: итерации ≥20 с ok=1 в том же процессе =
100/прогон (совпадает с хостовым `SUCCESSFUL_MEASURED_READS`).

## Средство учёта: интерпозер, охват по построению

- Интерпозер перехватывает PLT-точки `malloc, calloc, realloc, free,
  memalign, aligned_alloc, posix_memalign, valloc, pvalloc, strdup,
  strndup, reallocarray` **всех** загруженных библиотек процесса
  (executable, libuv.so loop thread и worker threads, libc, прочие):
  вызовы libuv внутри разделяемой библиотеки идут через PLT и потому
  наблюдаемы (в отличие от `--wrap` шага 17, который видит только
  ссылки executable). Каждая запись: seq, функция, запрошенный размер
  (аргумент аллокации; для calloc/reallocarray — произведение),
  возвращённый указатель, old_ptr для realloc, tid, iteration+stage
  (thread-local хоста; worker-поток наследует глобальные atomic
  iteration/stage), caller0/caller1/caller2, плюс MODULE-заголовки
  диапазонов загруженных модулей из `dl_iterate_phdr`.
- caller0 — точный return address вызывающего из обёртки
  (`__builtin_return_address(0)`): сгенерированный ramp без
  `.eh_frame` пропускается `backtrace()` (наблюдено в сохранённых
  first-failed пробах и исправлено этим приёмом). caller1/caller2 —
  из `backtrace()` и доверяются классификатором только когда
  caller0 — не executable (системные библиотеки с .eh_frame); для
  executable-вызывающего caller1 не используется.
- Записи эмитируются под спинлоком (seq-порядок = файловый),
  реентерабельность подавлена thread-local guard; пропуски считаются
  (`alloc_trace_dropped`): на SNAPSHOT-границе значение 10 (startup/
  прогрев, до измеренной серии), на HOST_END — те же 10: **прирост
  после snapshot равен нулю** во всех прогонах (раннер+верификатор),
  т.е. ни одна наблюдаемая аллокация в измеренных окнах (и в close
  после них) не потеряна из-за реентерабельности захвата.
- Влияние измерительного кода на аллокации: хост не аллоцирует heap
  в окне по построению (static Op, marks без аллокаций, нет
  printf/string/exceptions в цикле); интерпозер аллоцирует только
  через настоящие функции и пишет `write()`-системными вызовами,
  буферов не держит. Побочный эффект на время есть (backtrace+write
  на событие) — время в этом шаге не измеряется и не заявляется;
  размеры/успех операций при этом не меняются (все 360 итераций
  успешны при включённом интерпозере).

## Классификация: ровно одна категория на событие

Каждое alloc-событие в окне получает ровно одну категорию по
приоритету (free наследует категорию породившей аллокации по
указателю; realloc снимает старый указатель):

1. **frame**: caller0 в executable внутри символа `suspend_read_small`
   (ramp) и ptr == handle этой итерации;
2. **request**: caller0 в libuv по return-адресу heap-copy вызова
   буферов внутри `uv_fs_read` (ветка nbufs>4; см. ниже);
3. **buffer**: caller в executable и ptr == встроенный буфер Op;
4. **libuv**: caller0 в libuv, либо (caller0 не executable и)
   caller1 в libuv — с подметкой loop/worker по tid;
5. **adapter**: caller0 в executable в символах `adapter_*` или
   хост-функциях окна (start_iteration/on_read/cleanup/main);
6. **unattributed**: всё прочее (libc-внутренние без libuv-кадра,
   instrument, прочие модули, ramp без совпадения handle).

Общее хранилице считается один раз: frame-аллокация засчитывается
только frame (хост хранит handle в поле Op, но это не вторая
аллокация); копия `uv_buf_t`, которую libuv делает memcpy во
встроенное поле запроса, — не аллокация и не событие; вложенность
Op/request/buffer — одно переиспользуемое хранилище, его размеры
приводятся структурно ниже один раз и в байты аллокаций не входят.

## Встроенное storage отдельно от аллокаций (структурные факты)

Из `HOST_START` каждого прогона (static Op хоста шага 20):

| Объект | Размер/ёмкость | Размещение и переиспользование |
|---|---|---|
| `Op` целиком | 1704 B | static BSS, один на процесс |
| `read_req` (`uv_fs_t`) | 440 B @offset 480 | поле Op; тот же объект на всех 120 чтениях; open @40, close @920 — отдельные поля того же Op |
| read buffer | ёмкость 64 B @offset 1365 | поле Op (тот же массив, `memset` на итерацию) |
| `buf` (`uv_buf_t`) | 16 B @offset 1432 | поле Op; на submit `uv_buf_init(buffer,64)` перезаписывает дескриптор |
| payload чтения | 20 B/чтение | длина файла-фикстуры; **не** аллокация и не ёмкость буфера |

Внутри `uv_fs_read` (libuv.so.1.0.0, дизассемблер в run-логах):
при nbufs≤4 (`cmp $0x4,%r8d`) bufs копируются `memcpy` во встроенную
область запроса по смещению `0x178` (наш случай: nbufs=1);
heap-copy вызов — только в ветке nbufs>4 (callsite есть, return-адреса
записаны в логах). Очередь threadpool-работы — узел по смещению
`0x168` внутри того же запроса. Т.е. request и его буферное хранилище
для этого вызова встроены в переиспользуемый `uv_fs_t`; это
структурный факт о коде, а не вывод из счётчиков.

## Результаты по категориям (104-READ-ALLOC-2/3)

Measured, каждый прогон (идентично в 001/002/003), знаменатель 100:

| Категория | alloc / успешное чтение | Запрошенные байты / чтение | free / чтение |
|---|---|---|---|
| frame | 100/100 = 1.000000 | 4000/100 = 40.000000 | 100/100 = 1.000000 |
| request | 0/100 = 0.000000 | 0/100 = 0.000000 | 0 |
| buffer | 0/100 = 0.000000 | 0/100 = 0.000000 | 0 |
| adapter | 0/100 = 0.000000 | 0/100 = 0.000000 | 0 |
| libuv internals | 0/100 = 0.000000 | 0/100 = 0.000000 | 0 |
| unattributed (в окнах) | 0/100 = 0.000000 | 0/100 = 0.000000 | 0 |

- Пулинг трёх прогонов: 300 успешных измеренных чтений; те же
  отношения (frame 300 событий × 40 B; остальные категории 0).
  Разброс вырожден: каждая измеренная итерация каждого прогона —
  frame 1×40 B (caller `suspend_read_small+32`, фаза
  `entry_pre_submit`) и нули по остальным категориям; warmup-серия
  (20/прогон) показывает тот же паттерн (frame 20×40 B, нули) —
  приводится контекстом, в знаменатель не входит.
- Новых аллокаций, кроме frame, в окнах не записано ни одного — ни
  calloc/realloc/memalign/strdup-классов, ни от loop, ни от
  worker-потоков: **ни в одном из трёх whole-process трейсов нет ни
  одного события с tid ≠ loop** (верификатор по всем записям);
  все 120 frame-событий — на loop thread в entry-фазе до submit.
- Request/buffer/adapter нули — **измеренные нули в наблюдаемом
  охвате**, усиленные структурой: события с такими caller/ptr не
  наблюдались **и** хранилища встроены (static Op; nbufs=1 embedded
  ветка), т.е. heap-аллокация этих ресурсов для этого вызова
  невозможна по коду пути, а не просто не случилась. Frame 40 B —
  запрошенный размер аргумента malloc; usable chunk glibc,
  layout-структура кадра и пик памяти здесь не заявляются (layout
  принятого объекта — 40 B/align 8 по шагу 17 для байт-идентичного
  o0.o; он не подменяет запрошенные байты и наоборот).

## Сопоставление с frame-only шагом 17 (контекст, не эквивалентность)

Шаг 17 (O0/direct/small, seed=67, warmup=20, measured=100) дал frame
1 аллокацию/чтение, 40 запрашиваемых байт/чтение, caller-offset в
ramp 32. Условия совпадают по объекту (байт-идентичный o0.o),
фикстуре, seed и сериям; определение frame-события — другое
(`--wrap`-окно шага 17 против интерпозера+handle-указателя шага 20,
хост шага 20 аллокационно чист внутри окна). Совпадение чисел при
разных средствах учёта — контекст согласованности, а не контроль
эквивалентности; раздельный отчёт шага 20 стоит на собственных
трассах.

## Worker threads: охват и его граница

- Механизм покрывает worker-потоки: позитивный контроль
  (`probes/worker_probe.cpp`, 13/13 в `probe-semantics20.py`): поток,
  заспавненный вне loop, аллоцирует 1234 и 77 байт в стадии INFLIGHT
  итерации 0 — оба события наблюдаются с worker-tid ≠ loop-tid,
  stage=2, iter=0. Т.е. если бы libuv worker выделял память через
  PLT-аллокаторы во время чтения, события попали бы в трассу и в
  окно этой итерации.
- В реальных трейсах событий с worker-tid нет вообще (все записи —
  loop thread). Исполнение чтения worker-потоком само по себе
  трейсом не атрибутируется (tid выполняющего pread не записан);
  утверждение ограничено: «в наблюдаемом PLT-охвате worker-вклад
  в аллокации измеренных чтений равен нулю» + статика очереди
  threadpool в разборе uv_fs_read выше. Потоки пула создаются при
  первой fs-работе (open, до snapshot) — их создание вне окна.
- Wrong-seed проба: seed=0 → host exit 1 (expected-negative),
  успешных итераций 0, но frame-событие 40 B всё равно наблюдается.
- Без preload: тот же хост exit 0, RESULT OK, трейс отсутствует —
  отсутствие трейса = ненаблюдаемо, никогда не «измеренный ноль»
  (явный контрпример в логе проб).

## Пробелы атрибуции и ненаблюдаемое (явно; 104-READ-ALLOC-3)

- **Не-PLT аллокации ненаблюдаемы этим средством**: внутренние
  аллокации glibc (внутри функций libc через internal allocator,
  напр. рост stdio-буферов внутри libc), ld.so, pthread-внутренние
  (стеки потоков — mmap, не malloc), mmap-аллокации в общем.
  Libuv-аллокация через libc-функцию глубже одного промежуточного
  кадра (caller1 не libuv) легла бы в unattributed, а не в libuv —
  консервативный пробел. В измеренных окнах таких событий нет
  вообще (unattributed=0), поэтому пробел не влияет на числа, но
  ограничивает формулировку нуля: ноль — в PLT-охвате.
- caller1 из unwind доверяется только для не-executable caller0;
  глубже двух кадров (caller2 записан, классификатором не
  используется) атрибуция не строится.
- Пропуски при реентерабельности захвата: 10 до snapshot, 0 после
  (см. выше); сами пропущенные события (если были до snapshot) не
  атрибутируются — на измеренную серию это не распространяется
  доказуемо счётчиком.
- Whole-process трейсы содержат события вне окон (startup,
  open/close, summary) — они исключены границей по построению и
  наличие их не есть «ноль в процессе»: заявление шага — только
  про окна успешных чтений измеренной серии.
- Ветки отказа (submit<0 → generated cleanup/publish) на успешном
  пути не исполняются (счётчики generated-cleanup=0); их аллокации
  не измерены и не заявляются.
- Один процесс/последовательные чтения одной конфигурацией
  O0/direct/small на этом стенде (LLVM14 llc + g++ host + libuv
  1.43.0, x86_64-pc-linux-gnu). Параллельность, другие ячейки,
  sync-путь и timing не покрыты; время suspend/resume/wait не
  изолировано (интерпозер добавляет событиям работу — временные
  выводы не делаются).

## Не заявляется / пределы

Полная стоимость процесса (startup/open/close/threadpool-init),
usable heap chunk и пик RSS, аллокации вне PLT, другие конфигурации
матрицы, рукописная LOC, выводы об ABI и GO/NO-GO с оценкой
интеграции, синхронный baseline #62 остаются обязательством остатка
#104; #105 не открыт. Шаг 20 закрывает только раздельный учёт
аллокаций реального чтения в принятой конфигурации O0/direct/small
в пределах заявленного охвата.

## Свидетельства и сохранённые сбои

- `run_alloc20.py` ×3: exit 0, **73/73 PASS** каждый —
  `logs/run-step20-run-001.log` … `003.log` (contains opt/llc/nm/
  objdump exits, hashes, libuv disasm structure, host/build/run
  argv, parsed measured/warmup tables, phase split, spread,
  checks). Сохранённые предшествующие проходы (кандидат-инструмент
  тогда ещё не заморожен): `run-step20-run-001-first-failed.log`
  (сборка интерпозера: `atomic_int64_t` + отсутствие preload),
  `-first-failed-v2.log` (caller0 из backtrace указывал в
  интерпозер), `-first-failed-v3.log` (backtrace пропускает кадр
  ramp без .eh_frame) — финальный приём caller0 исправлен;
  финальные артефакты 001–003 байт-идентичны и PASS.
- `verify_step20.py`: exit 0, **58/58 PASS** —
  `logs/verify-step20.log` (независимый пересчёт с трейсов своим
  классификатором: пины, байт-идентичность exe/so/o/LL по прогонам,
  итоги по run-логам и analysis.json, dropped, worker-tids,
  libuv-структура; без перезапусков чтения).
- `probe_semantics20.py`: exit 0, **13/13 PASS** —
  `logs/probe-semantics-step20.log` (worker positive control,
  wrong-seed expected-negative, no-preload unobservable);
  первый проход с дефектом парсера пробы сохранён
  `probe-semantics-step20-first-failed.log`.
- Compat: `collect_compat20.py` exit 0 PASS по HEAD `931e353…` и
  кумулятивно от task-start `a35bd10c…` (19 коммитов, 814 tracked-
  путей только под `.pdca/`, violations=[]; ignored step20 — 43 на
  момент записи compat-лога). Backward-compatible: production/
  normal-build/существующие тесты не тронуты; существующие тесты не
  перезапускались (ни один не изменён; task-start baseline шага 1 —
  `make verify-frontend` exit 0 32/32 — сохранён как есть).
- Каталог шага на момент наблюдения ≈2.1 MB (три трейса по
  ~264 KB и run-логи с дизассемблерами).

## Воспроизведение

```
python3 .pdca/issue-104-105/rv1/step20/run_alloc20.py
python3 .pdca/issue-104-105/rv1/step20/probe_semantics20.py
python3 .pdca/issue-104-105/rv1/step20/collect_compat20.py
python3 .pdca/issue-104-105/rv1/step20/verify_step20.py
```

Точные argv/версии/выходы каждой команды — в логах прогонов.
