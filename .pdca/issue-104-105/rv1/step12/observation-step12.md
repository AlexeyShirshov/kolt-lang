# Observation — Step 12 candidate-bound (104-NATIVE-REJECT-1..3)

Документ привязан к замороженному кандидату шага 12 и объясняет, что именно
показывает фактический запуск сгенерированной корутины с немедленным отказом
подачи внутри неё, а что в него не входит. Вердикт не выносится (принадлежит
CHECK); здесь — только наблюдаемые факты с привязкой к строкам принятого IR,
командам, выходам и хешам.

## Идентичность кандидата (перепроверено перед упаковкой)

- Принятые входы без изменений: объект шага 10
  `.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o` (3624 bytes) sha256
  `c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9`;
  входной post-lowering IR шага 9 `step9/ir/post-lowering.ll` sha256
  `7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df`;
  исходный генератор `step9/src/gen.cpp` sha256
  `8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3`;
  принятый host шага 11 `step11/src/host.cpp` sha256
  `fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59` —
  не редактировались (шаг 12 — successor-файл в `step12/src/host.cpp`).
- Кандидат шага 12: `step12/src/host.cpp` sha256
  `2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c` —
  successor принятого host шага 11: определения семи внешних `adapter_*`
  принятого объекта поверх реального libuv плюс единственная точка
  детерминированной инъекции внутри `adapter_submit_read` (флаг
  `--inject-read-submit-failure`): возвращает `UV_EINVAL` (-22) БЕЗ вызова
  `uv_fs_read`. Успешный путь того же бинаря — байт-в-байт логика шага 11.
  Рукописной корутины, подмены callback или синтетической доставки исхода
  в кандидате нет.
- Формальные прогоны (build+run, каждый записан отдельно):
  - `step12-run-001` → `build/run-001/host` (34800 bytes, sha256
    `45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9`),
    checks 38/38 PASS — `logs/run-step12-run-001.log` sha256
    `39659b5a1a37fa55e98f9dbcb323f49d5cae89809dddcdc1c0ab3bd457068b07`.
  - `step12-run-002` → тот же sha256 executable, 38/38 PASS —
    `logs/run-step12-run-002.log` sha256
    `ef864b6bdaf95795d11aefe3ed4ed2dd6d42f344a5bd148b7678c62bb4092ea5`.
  - `step12-run-003` → тот же sha256 executable, 38/38 PASS —
    `logs/run-step12-run-003.log` sha256
    `3b065f3bd221bec1f5269adb43071a3b1a8ec41c4fb3a34e4d6b8b5f0977be57`.
  Все три executable побайтно идентичны; fixture каждого прогона —
  `libuv-host-step2-ok\n` (20 bytes, первый байт 108), seed=67.
- Семантическая перепроверка кандидата: `verify_step12.py` **77/77 PASS** —
  `logs/verify-step12.log` sha256
  `f147a7b921c68e2eb8f2c7e9e74956613dbb9781271ca2f91d13fea75e970c04`
  (независимый повторный разбор сохранённых логов обоих режимов, хешей
  executable/fixture и якорей исходника/IR). Первый запуск верификатора
  75/76 (якорь `source=INJECTED` в самом верификаторе считал подстроку в
  двух событиях; кандидат не менялся) сохранён как
  `logs/verify-step12-first-failed.log` sha256
  `8a46bc66647046c59bceb79f093a0e8c960ba215df5bb59079997a704b39b23d`.
- Пробы вне кандидата (сохранены, формальной приёмкой не являются):
  - `probe_asan.py` → `logs/probe-asan-step12.log` sha256
    `bd7cf4212ec704c8085147a6757b0f9c159fe6b52bf43ee6db1b3ad56d46e525`:
    ASan+UBSan сборка того же хоста с тем же принятым объектом проходит ОБА
    режима без диагностик (7/7): reject — exit 1 expected-negative
    (`FAIL_SUBMIT_REJECTED_FROM_GENERATED`, resume 0, callback 0, destroy 1,
    cleanup 1), success — exit 0 `RESULT=OK`. ASan перехватывает libc
    malloc/free сгенерированных ramp/destroy, включая reject-путь
    (cleanup никогда не поданного запроса + destroy финальной frame).
  - Первые запуски формальных runner'ов 001–003 дали 37/38 (единственный
    FAIL — парсер runner'а считал подстроку `RESULT=` внутри
    `READ_CALLBACK_RESULT=`; трассы хоста во всех трёх были верны уже тогда)
    и сохранены как `logs/run-step12-run-001-first-failed.log` sha256
    `fad834f77307e29a56c8b959b218b5da9cf749ac54ffd76312e9411855f804ee`,
    `-002-first-failed.log` sha256
    `e9c59c80e7492272172cd2bee2d29dfff99b920bcb2a1b6e3f3a4551f082a154`,
    `-003-first-failed.log` sha256
    `416853c56da77596073375a3b4e71debea7815afd29834e2dd2a39bd40c30664`;
    кандидат при этом не менялся, финальные логи runs 001–003 выше — после
    правки только этого якоря парсера runner'а.
- Совместимость: `logs/compat-step12.log` sha256
  `b0f95beb55ebbb06ac97ccddccdcb7eeaaeaeeb1bdc5d040437f740c37a9f033` PASS
  (vs HEAD `f6abf62f…`, только status); `logs/task-start-compat-step12.log`
  sha256 `afc465f0a3be91566f3371b0f612790ad3a19b7336f18e97cb441925180e774a`
  PASS (от `a35bd10c…`, 11 коммитов, 438 tracked-путей только под `.pdca/`,
  ignored входы step12 на момент записи — 23).

## Точный рецепт (run-001..003, argv дословно в логах)

- Сборка executable (exit 0 во всех трёх прогонах):
  `g++ -std=c++20 -O2 -Wall -Wextra -Werror step12/src/host.cpp step10/obj/suspend_read_104.o -o build/run-00X/host -luv`
  (принятый объект шага 10 — прямо вход линковки; его sha256 проверяется
  runner'ом до и после каждого прогона). Линковка против libuv даёт
  исполняемый ELF для хоста `x86_64`; инспекции закреплённым китом выполнены
  абсолютными путями с записанным
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (`L=$HOME/.local/llvm-14/usr/lib/llvm-14`): `llvm-nm -g --defined-only`
  показывает в executable определённые `suspend_read`,
  `adapter_coro_done`, `adapter_resume_or_destroy`, `adapter_submit_read`;
  `llvm-nm -u` — exit 0, `uv_fs_read` остаётся undefined до линковки с libuv.
- Два вызова одного бинаря на прогон, timeout 30s каждый:
  reject — `host build/run-00X/input.txt 67 --inject-read-submit-failure`,
  exit **1** (expected-negative, `RESULT=FAIL_SUBMIT_REJECTED_FROM_GENERATED`);
  success-контроль — `host build/run-00X/input.txt 67`, exit 0 (`RESULT=OK`).
  Версии в логах: g++ 11.4.0, libuv 1.43.0 (макросы хоста в HOST_START),
  `uname -m` = x86_64, закреплённый `llvm-config --version` = 14.0.0.
- Context7 перед использованием libuv в этом шаге: resolve-library-id →
  `/libuv/libuv` + `/websites/libuv_en`; query-docs подтвердил контракт
  шага 3: отрицательный возврат функции с callback ⇒ callback никогда не
  будет вызван; ошибки в libuv — отрицательные числа;
  `uv_fs_req_cleanup` обязателен после завершения запроса. Инъекция
  эмулирует именно эту finished-failed-submission форму, не вызывая libuv.

## Что наблюдаемо в трассе (seq — один loop-поток, run-001 дословно)

Reject-режим, порядок событий одного прогона: `open_submit_returned(1) →
before_uv_run(2) → open_callback(3) → open_cleanup(4) →
suspend_read_call_begin(5, seed=67) → adapter_submit_read_begin(6) →
adapter_submit_read_returned(7, rc=-22, source=INJECTED, libuv_called=0) →
adapter_cleanup_request_once_from_generated(8, call_count=1) →
read_cleanup(9, count=1) →
adapter_publish_submit_rejected_from_generated(10, rc=-22, call_count=1) →
adapter_store_result_valid(11, value=0) → suspend_read_returned(12, handle,
done=1) → terminal_submit_rejected_detected(13, done=1, yield_confirmed=0,
resume_count=0, read_callback_count=0) → destroy_begin(14, тот же handle,
done=1)/destroy_end(15) → buffer_reusable_after_completion(16) →
close_submit_returned(17, rc=0) → close_callback(18) → close_cleanup(19)`.
Сводка: ровно одна строка `RESULT=FAIL_SUBMIT_REJECTED_FROM_GENERATED`,
`SUBMIT_SOURCE=INJECTED`, `INJECTED_RC=-22`, `LIBUV_RC=NOT_CALLED`,
`READ_CALLBACK_COUNT=0`, `RESUME_COUNT=0`, геттеры исхода 0/0/0,
`FRAME_DONE_AT_RAMP_RETURN=1`, `YIELD_CONFIRMED=0`, `ORDER_OK=1`,
`LOOP_CLOSE_RC=0`. Все ключевые события — на `loop_owner_tid`; тот же
порядок, хендл и счётчики — в run-002/003 и в ASan-пробе.

Привязка к сгенерированному коду принятого объекта (post IR / генератор):

- Отрицательный статус входит в сгенерированный код до pending: ramp
  вызывает `adapter_submit_read` (post:80; генератор `gen.cpp:153`), тест
  `icmp slt rc, 0` (post:81) ведёт в `submit.rejected` (post:84). События
  8–11 лежат строго между возвратом подачи (7) и возвратом ramp хосту (12):
  их исполняет именно сгенерированная ветвь внутри `suspend_read` —
  `adapter_cleanup_request_once` (post:87), `adapter_publish_submit_rejected`
  с тем же `%rc` (post:88), `adapter_store_result_valid(false)` (post:89;
  генератор `gen.cpp:157-161`). Ни pending-suspend чтения, ни resume-ветки
  на этом пути нет.
- Статус отделён от libuv точно: источник события 7 — `INJECTED`,
  `libuv_called=0`; сводка печатает `LIBUV_RC=NOT_CALLED`. Единственный
  вызов `uv_fs_read` в исходнике находится в success-ветви того же
  адаптера после проверки флага инъекции (верификатор: count=1, позиция
  после `adapter_submit_read` и до следующего адаптера). Инъекция
  допустима по плану шага 12 (детерминированная), и её статус нигде не
  выдаётся за ошибку, возвращённую libuv.
- Финальный suspend отделён от pending наблюдением, а не названием:
  reject даёт `done=1` уже при возврате ramp (12; в post IR ветвь
  `submit.rejected` обнуляет ResumeFn, post:90-91 — финальный suspend),
  без события `yield_confirmed`; success-контроль того же бинаря даёт
  `done=0` + `yield_confirmed` (seq 8→9) и ровно один resume после
  callback. Хост различает формы этой одной проверкой `adapter_coro_done`
  при возврате ramp и фиксирует `terminal_submit_rejected_detected` (13)
  только при полном наборе условий сгенерированной ветви.
- Ровно один терминальный исход, без callback/resume: `read_callback` и
  `resume_begin` отсутствуют как события; счётчики 0/0; геттеры исхода не
  вызывались (resume-ветка не исполнялась); байты успеха не публиковались
  (`OUTCOME_TAG=0`, `COPIED_COUNT=0`, `READ_N=-1`, пустой `READ_HEX`);
  сохранён ровно один `result_valid=false` из сгенерированной ветви (11),
  а не из resume-проверки seed (success-контроль с seed=68 шага 11 здесь
  не используется и не заявляется). Loop завершается через close callback
  (17–19) при живом процессе без timeout и без `uv_stop`: наблюдаемое
  отсутствие read callback — следствие того, что запрос никогда не был
  принят libuv, а не следствие остановки loop.
- Владение и освобождение (reject): read request инициализирован адаптером
  (buf view + data) как finished-failed-submission форма, но libuv его не
  принимал; cleanup выполняет сгенерированная ветвь ровно один раз (8→9,
  `uv_fs_req_cleanup` внутри адаптера). Frame (malloc сгенерированного
  ramp) живёт до destroy после терминального обнаружения (13→14→15,
  сгенерированный destroy slot освобождает её); позднего доступа к frame
  после destroy нет (handle хоста обнулён, значение сохранено только для
  сводки). Буфер: байты никогда не передавались libuv и не читались;
  точка переиспользования — после cleanup+publish+terminal+destroy (16,
  memset). Затем ровно один close/cleanup (17–19) и `uv_loop_close` rc=0.
  ASan-проба подтверждает отсутствие double-free/UAF на обоих путях.

## Разделение ответственности (явно)

| Забота | Сгенерированный объект (шаг 10) | Адаптер/host шага 12 |
|---|---|---|
| Ветвь отказа подачи, cleanup/publish/store-вызовы, финальный suspend | есть: тест `rc<0`, `submit.rejected`, обнуление ResumeFn (post:80–95) | только определения `adapter_*`, включая единственную инъекцию источника статуса |
| Источник отрицательного статуса | только потребитель `%rc` | reject: INJECTED `UV_EINVAL` без вызова libuv; success: реальный `uv_fs_read` |
| Read callback / resume | resume только через сгенерированный helper по требованию хоста | reject: никогда не запрашивает; success: ровно один из терминального callback |
| Request/buffer/frame/close | frame malloc/destroy сгенерированы | владение Op, exactly-once cleanup/destroy/close, loop close |

Граница шага сохранена: это только немедленный отказ подачи в сгенерированной
корутине. Реальный libuv submit-rejection (не инъекция), async error и
отмена через сгенерированную корутину, оба порядка handoff, cross-thread
resume, замеры/elision/O0-O2, sync baseline #62, полный гейт, остаток #104
и весь #105 остаются вне шага и шагом 12 не заявляются.
