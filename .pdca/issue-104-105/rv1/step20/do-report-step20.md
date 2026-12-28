# DO report — Step 20 (104-READ-ALLOC-1..3)

Статус: кандидат заморожен при n=1 (pending primary attestation +
CHECK). Это DO-результат, не вердикт (вердикт принадлежит CHECK).
Язык диалога — русский; критерии и PLAN — дословно по
`plan-step20-boundary.md` sha256
`450ec4408de0f14ffbfe70f5c56db45f7bb3cb4a8224073d85206a0c22792f2f`.
Полное наблюдение: `observation-step20.md` sha256
`0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f`.

## Что сделано

Один воспроизводимый раздельный отчёт по аллокациям успешного
реального `uv_fs_read` через сгенерированную корутину в единственной
принятой конфигурации шага 17 **O0/direct/small** (остальные ячейки
для этого критерия не повторялись). Генератор и IR не
перегенератировались: принятый post-lowering шага 17; объект каждого
прогона байт-идентичен каноническому o0.o шага 17.

- Новый хост `step20/src/host20.cpp` sha256
  `3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7`:
  direct/small-приёмник хоста шага 17 (тот же реальный libuv-путь и
  условия успеха для small); static `Op` (request/buffer/descriptor
  встроены и переиспользуются), по-итерационных printf/string в окне
  нет, marks интерпозера вместо трассировки. Сборка
  `g++ -std=c++20 -O2 -Wall -Wextra -Werror host20.cpp <o0.o> -o host20 -luv`
  (без `--wrap`). Executable sha256
  `38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1`
  (24136 B), идентичен по прогонам.
- Средство учёта (выбор DO): LD_PRELOAD-интерпозер
  `step20/src/alloctrace.c` sha256
  `56683e64567fc107dabaee63a579168322c056e6c30ee9b85672466c062cb94a`
  (PLT malloc/calloc/realloc/free/memalign/aligned_alloc/
  posix_memalign/valloc/pvalloc/strdup/strndup/reallocarray во всём
  процессе, включая libuv worker threads; caller0 — точный return
  address обёртки, caller1 — unwind только для не-executable;
  module headers; dropped-счётчик). Граница чтения — marks
  ITER_BEGIN..ITER_COMPLETE на итерацию (подготовка → entry/submit →
  in-flight → callback/cleanup/resume/destroy); open/close один раз
  на процесс вне границы; знаменатель — успешные итерации ≥warmup.
- Классификатор ровно одной категорией на событие: frame (ramp+
  ptr==handle) > request (uv_fs_read bufs heap-copy) > buffer
  (ptr==встроенный буфер) > libuv (loop/worker) > adapter (exe
  adapter/host) > unattributed; free наследует категорию аллокации.
  Структурное встроение request/buffer подтверждено дизассемблером
  системного libuv 1.43.0 (nbufs=1 ≤4 — embedded bufs @req+0x178).
- Среда: pinned user-local LLVM 14 `1:14.0.0-1ubuntu1.1` по
  абсолютным путям; `LD_LIBRARY_PATH` только для извлечённых
  инструментов раннера; без provisioning/downloads/sudo/новых
  внешних инструментов. Context7 (glibc interposition/backtrace,
  libuv fs/threadpool) перед кодом.

## Ключевые наблюдаемые результаты

- Все 3 прогона × 120 итераций: реальный `uv_fs_read` rc=0 LIBUV,
  callback result=20, один resume той же frame с валидацией, один
  destroy, один cleanup; знаменатель measured — 100 успешных
  чтений/прогон (300 пулингом).
- Measured на успешное чтение (каждый прогон и пулинг идентичны):
  **frame 1.000000 аллокаций, 40.000000 запрашиваемых байт** (caller
  `suspend_read_small+32`, фаза entry до submit; free 1/чтение);
  **request 0/0, buffer 0/0, adapter 0/0, libuv 0/0, unattributed
  0/0** — измеренные нули в PLT-охвате, для request/buffer усиленные
  встроенным переиспользуемым storage (uv_fs_t 440 B в static Op;
  буфер 64 B ёмкости в том же Op; payload 20 B — не аллокация).
  Разброс вырожден по всем категориям и итерациям; warmup тот же
  паттерн (контекст). Общее хранилище не двойной счёт: frame-событие
  одно, descriptor-копии — memcpy, не аллокации.
- Worker threads: ни одного события с tid ≠ loop ни в одном трейсе;
  позитивный контроль пробы показывает, что механизм worker-
  аллокации в стадии INFLIGHT видит. Не-PLT (glibc-internal/ld/
  pthread/mmap) ненаблюдаемо — перечислено пробелом, нулём не
  записано. Dropped после snapshot = 0 (10 до snapshot — startup/
  прогрев). Совпадение frame с шагом 17 (1×40, offset 32) —
  контекст при совпадающих объекте/условиях и другом средстве
  учёта, не контроль эквивалентности.

## Доказательства (все логи под evidence_root шага 20)

- `run_alloc20.py` ×3: exit 0, **73/73 PASS** каждый
  (`logs/run-step20-run-001/002/003.log`; трейсы
  `build/run-00X/trace.bin`). Предшествующие проходы сохранены:
  `run-001-first-failed.log` (сборка интерпозера),
  `-first-failed-v2.log` (caller0 из backtrace),
  `-first-failed-v3.log` (backtrace пропускает ramp без .eh_frame).
- `verify_step20.py`: exit 0, **58/58 PASS**
  (`logs/verify-step20.log` — независимый пересчёт с трейсов своим
  классификатором, пины, байт-идентичность по прогонам).
- `probe_semantics20.py`: exit 0, **13/13 PASS** (worker positive
  control; wrong-seed expected-negative с наблюдаемым frame 40 B;
  без preload трейс отсутствует = ненаблюдаемо, не ноль). Первый
  проход (парсер пробы) сохранён `probe-semantics-step20-first-failed.log`.
- `collect_compat20.py`: exit 0 PASS vs HEAD `931e353…` и
  кумулятивно от `a35bd10c…` (19 коммитов, 814 tracked-пути только
  под `.pdca/`); backward-compatible, существующие тесты не тронуты
  и не перезапускались.

## Git и граница

HEAD `931e353f53a6879b3202f5ff6c87d1bf0952717e` на
`experiment/104-105-native-async` не менялся; коммита до
независимого CHECK нет, push/PR/fetch/публикации нет. Изменён только
status (+ignored файлы шага 20 под `.pdca/`). Кандидат заморожен
этим отчётом; после freeze-записи status копируется в designated
external path, пара возвращается драйверу для свежей primary
attestation, ready receipt до неё не выпускается.
