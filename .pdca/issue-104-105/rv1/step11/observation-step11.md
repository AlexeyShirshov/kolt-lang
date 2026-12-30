# Observation — Step 11 candidate-bound (104-NATIVE-RUN-1..4)

Документ привязан к замороженному кандидату шага 11 и объясняет, что именно
показывает фактический запуск сгенерированной корутины с реальным libuv
чтением, а что в него не входит. Вердикт не выносится (принадлежит CHECK);
здесь — только наблюдаемые факты с привязкой к строкам принятого IR,
командам, выходам и хешам.

## Идентичность кандидата (перепроверено перед упаковкой)

- Принятый вход шага 10 (без изменений): `.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o`
  (3624 bytes) sha256 `c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9`;
  входной post-lowering IR шага 9 `step9/ir/post-lowering.ll` sha256
  `7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df`;
  исходный генератор `step9/src/gen.cpp` sha256
  `8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3` — не редактировался.
- Кандидат шага 11: `step11/src/host.cpp` sha256
  `fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59` —
  adapter/host: определения семи внешних `adapter_*` операций принятого
  объекта поверх реального libuv (`uv_fs_open`/`uv_fs_read`/`uv_fs_close`
  через `uv_run`), вызов сгенерированного `suspend_read` и сгенерированных
  хелперов `adapter_coro_done`/`adapter_resume_or_destroy`. Рукописной
  корутины, подмены callback или синтетической доставки исхода в кандидате нет.
- Формальные прогоны (build+run, каждый записан отдельно):
  - `step11-run-001` → `build/run-001/host` (30600 bytes, sha256
    `2682f319bdb6749057369bdc72a5503d9a551c691fd70e30c9781b82e62c0272`),
    checks 34/34 PASS — `logs/run-step11-run-001.log` sha256 `754ebced29532f45ac7d431d831e775166fe247d10df8634e50175112be4505e`.
  - `step11-run-002` → тот же sha256 executable, 34/34 PASS —
    `logs/run-step11-run-002.log` sha256 `4bc64d45801ef1cf6ba71befc1b2c8aa14bf184fa84a4a8cabb85bd4f3cc7ba7`.
  - `step11-run-003` → тот же sha256 executable, 34/34 PASS —
    `logs/run-step11-run-003.log` sha256 `6e190382096ea74d5ef269c183ccb85504aacfa73639160afc2f7e242018e1c1`.
  Все три executable побайтно идентичны (детерминированная линковка одних
  входов); fixture каждого прогона — `libuv-host-step2-ok\n` (20 bytes,
  первый байт 108), seed=67 передан сгенерированному ramp'у аргументом.
- Семантическая перепроверка кандидата: `verify_step11.py` **55/55 PASS** —
  `logs/verify-step11.log` sha256 `11432e071ffd0e25b94c545a2c187bd3ee9865ebf9cf1b217f120c324d1b21f3`
  (независимый повторный разбор сохранённых логов, хешей executable/fixture
  и якорей исходника/IR).
- Пробы вне кандидата (сохранены, формальной приёмкой не являются):
  - `probe_wrong_seed.py` → `logs/probe-wrong-seed.log` sha256
    `aa9b9d8bd8302fd52d543ce98a5d6baa3d893ab118bda85a17de6fa82a63f3ce`:
    тот же рецепт с seed=68 даёт ровно один resume той же frame, но
    сгенерированное продолжение сохраняет `result_valid=false`
    (`RESULT=FAIL_GENERATED_VALIDATION`, host exit 1 expected-negative) —
    сохранённое локальное сравнение в сгенерированном коде различает
    байты, проверка не сводится к совпадению в хосте. Первый запуск пробы
    7/8 (ошибка парсера RESULT-суффикса в самом пробном скрипте, трасса
    хоста была верна) сохранён как `logs/probe-wrong-seed-first-failed.log`
    sha256 `67d189a52b16f3899996ce7769d7e8254bab7a2aa065a207e2`.
  - `probe_asan.py` → `logs/probe-asan-step11.log` sha256
    `044dfe825a397e37dd156c1463437197850a47229ed312cfe2b553a1e53cc549`:
    ASan+UBSan сборка того же хоста с тем же принятым объектом проходит
    успешный путь без диагностик (5/5); ASan перехватывает libc
    malloc/free сгенерированного ramp/destroy.
  - `run-000` (первый вызов runner'а) сохранён как
    `logs/run-step11-run-000-runner-crash.log` sha256
    `fd8e48c5da78cad50a467b440f97a05cc639dc1fc8ddce0843fc0cd6b6910be3`:
    runner упал при записи лога (не существовал каталог `logs/`), вывод
    хоста того вызова не сохранён и как свидетельство не используется;
    кандидат при этом не менялся, формальные прогоны выполнены после правки runner'а.
- Совместимость: `logs/compat-step11.log` sha256
  `0b8b4eb385ad4e2550794e94334bc39c3673ae72b879604f618e2e459aabc46c` PASS
  (vs HEAD `58bca482b…`); `logs/task-start-compat-step11.log` sha256
  `a06ecb093b724286bb19565ad9ac01d4400472902fa50ea94520dc08ea6c471a` PASS
  (от `a35bd10c…`, 10 коммитов, 401 tracked-путей только под `.pdca/`,
  ignored входы step11 на момент записи — 26).

## Точный рецепт (run-001..003, argv дословно в логах)

- Сборка executable (exit 0 во всех трёх прогонах):
  `g++ -std=c++20 -O2 -Wall -Wextra -Werror step11/src/host.cpp step10/obj/suspend_read_104.o -o build/run-00X/host -luv`
  (принятый объект шага 10 — прямо вход линковки; его sha256 проверяется
  runner'ом до и после каждого прогона). Линковка против libuv даёт
  исполняемый ELF для хоста `x86_64`; инспекции закреплённым китом
  выполнены абсолютными путями с записанным
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (`L=$HOME/.local/llvm-14/usr/lib/llvm-14`): `llvm-nm -g --defined-only`
  показывает в executable определённые `suspend_read`,
  `adapter_coro_done`, `adapter_resume_or_destroy` (сгенерированный код
  объекта) и определения всех `adapter_*` хоста; `llvm-nm -u` — exit 0.
- Запуск: `host build/run-00X/input.txt 67`, timeout 30s, exit 0; версии в
  логах: g++ 11.4.0, libuv 1.43.0 (макросы хоста в HOST_START),
  `uname -m` = x86_64, закреплённый `llvm-config --version` = 14.0.0.
- Context7 перед использованием libuv: resolve-library-id → `/libuv/libuv`;
  query-docs подтвердил `uv_fs_read` (async, результат в callback,
  <0 — ошибка), обязательность `uv_fs_req_cleanup` после завершения запроса,
  `uv_run`/`uv_loop_alive`/`uv_loop_close` семантику. Все фактически
  использованные вызовы — те же формы, что в принятых хостах шагов 2–8.

## Что наблюдаемо в трассе (seq — один loop-поток, run-001 дословно)

Порядок событий одного прогона: `open_submit_returned(1) → open_callback(3)
→ open_cleanup(4) → suspend_read_call_begin(5) → adapter_submit_read_begin(6)
→ adapter_submit_read_returned(7, rc=0, source=LIBUV) →
suspend_read_returned(8, handle, done=0) → yield_confirmed(9) →
read_callback(10, тот же req_ptr, result=20) → read_bytes_copied(11) →
read_cleanup(12) → outcome_published(13, tag=1, count=20, first=108) →
resume_begin(14, тот же handle) → adapter_outcome_tag_call(15)=1 →
adapter_outcome_count_call(16)=20 → adapter_copied_first_byte_call(17)=108 →
adapter_store_result_valid(18)=1 → resume_end(19, done=1) →
buffer_reusable_after_completion(20) → destroy_begin(21)/destroy_end(22,
тот же handle) → close_submit_returned(23) → close_callback(24) →
close_cleanup(25)`. Все ключевые события — на `loop_owner_tid`; тот же
порядок, хендл и счётчики — в run-002/003.

Привязка к сгенерированному коду принятого объекта (post IR):

- Подача внутри ramp: `suspend_read` вызывает `adapter_submit_read`
  (post:80) до возврата handle хосту; реальный `uv_fs_read` выполняется
  только в этой точке адаптера (единственный вызов в исходнике хоста), rc=0
  возвращается в ramp, который возвращается хосту с handle и
  `done=false` (yield подтверждён хостом событием 9 уже после возврата
  ramp'а, seq 8→9, и строго до callback seq 10). Callback не может
  опередить возврат: open callback ещё исполняется на loop-потоке, а
  `uv_run` продолжается только после того, как он вернёт управление.
- Ровно один resume той же frame: терминальный callback того же запроса
  (одинаковый `req_ptr` при submit и callback) публикует исход и один раз
  вызывает сгенерированный `adapter_resume_or_destroy(handle, false)`
  (события 14→19); внутри этого единственного resume сгенерированный код
  вызывает геттеры исхода (15–17), пересчитывает expected из сохранённого
  в frame seed (`%.reload` + 41, post:172–174; trunc post:177), сравнивает
  с первым байтом копии и сохраняет результат через
  `adapter_store_result_valid` (18, post:181); после resume
  `adapter_coro_done(handle)` даёт 1 (финальный suspend обнулил ResumeFn,
  post:188–189). Второй resume не выполняется (resume_count=1, claim
  выставлен до вызова).
- Проверка байтов именно сгенерированным продолжением, а не хостом:
  значение `result_valid=true` в трассе записывает только вызов
  `adapter_store_result_valid` из resume-ветки (seq 18 между resume_begin
  и resume_end); хост отдельно байты не сверяет (он публикует tag/count/
  first из копии и читает сохранённое значение только в сводке). Проба
  wrong-seed (seed=68) при тех же прочитанных байтах даёт из того же места
  `value=0` — сравнение в сгенерированном коде является несущим.
- Владение и освобождение (успешный путь): frame (malloc сгенерированным
  ramp'ом, 40 байт) живёт от возврата ramp'а до destroy; read request и
  буфер заимствованы libuv от принятой подачи до терминального callback,
  байты скопированы в запись операции до cleanup (11→12), cleanup ровно
  один (12), исход опубликован после cleanup (13); точка безопасного
  переиспользования буфера — после callback+cleanup+resume (20, memset);
  frame уничтожена ровно один раз сгенерированным destroy (21→22,
  `adapter_resume_or_destroy(handle, true)`; outlined destroy ведёт в
  cleanup с `free`, post:297–302), затем close (23→25) и `uv_loop_close` rc=0.
  Точный момент окончания I/O на worker-потоке libuv из трассы не выводится.

## Разделение ответственности (явно)

| Забота | Сгенерированный объект (шаг 10) | Адаптер/host шага 11 |
|---|---|---|
| Точки входа корутины, frame, spill/reload seed+41 | есть: `suspend_read`, outlined resume/destroy/cleanup, rematerialize expected в продолжении | вызовы `suspend_read` / `adapter_coro_done` / `adapter_resume_or_destroy` |
| Подача чтения | только вызов `adapter_submit_read` | реальный `uv_fs_read`, rc возвращается в ramp |
| Исход и проверка | вызовы геттеров и `adapter_store_result_valid` в продолжении | публикация tag/count/first из копии после callback+cleanup; хранение сохранённого флага |
| Request/buffer/close | нет | владение, копирование до cleanup, exactly-once cleanup, close, loop close |

Граница шага сохранена: это только успешный путь. Ветви отказа подачи
(`adapter_cleanup_request_once`/`adapter_publish_submit_rejected` из
сгенерированного кода) определены адаптером только потому, что принятый
объект ссылается на них при линковке, и на успешном пути не вызываются
(`GENERATED_CLEANUP_CALLS=0`, `PUBLISH_REJECTED_CALLS=0` во всех прогонах);
отказные/отменённые пути сгенерированной корутины, оба управляемых порядка
native handoff, измерения, оптимизации, синхронный baseline #62 и весь
#105 остаются остатком #104 и шагом 11 не заявляются.
