# Observation — Step 14 candidate-bound (104-NATIVE-CANCEL-1..3)

Документ привязан к замороженному кандидату шага 14 и объясняет, что именно
показывает фактический запуск сгенерированной корутины с реальной отменой
принятого, ещё не начавшегося чтения, а что в него не входит.
Вердикт не выносится (принадлежит CHECK); здесь — только наблюдаемые факты
с привязкой к строкам принятого IR, командам, выходам и хешам.

## Идентичность кандидата (перепроверено перед упаковкой)

- Принятые входы без изменений: объект шага 10
  `.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o` (3624 bytes) sha256
  `c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9`;
  входной post-lowering IR шага 9 `step9/ir/post-lowering.ll` sha256
  `7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df`;
  исходный генератор `step9/src/gen.cpp` sha256
  `8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3`;
  принятый host шага 13 `step13/src/host.cpp` sha256
  `7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7` и
  принятый standalone host шага 5 `step5/src/host.cpp` sha256
  `d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169` —
  не редактировались (шаг 14 — successor-файл в `step14/src/host.cpp`).
- Кандидат шага 14: `step14/src/host.cpp` sha256
  `93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b` —
  successor принятого host шага 13 поверх принятого объекта шага 10:
  определения семи внешних `adapter_*` поверх реального libuv; сохранённые
  дословно пути шага 11 (success), шага 12 (инъецированный immediate
  submit-reject) и шага 13 (реальная async callback-ошибка UV_EISDIR)
  в том же бинаре как контроли; новый cancel-режим переиспользует
  принятый триггер standalone шага 5 на границе
  `adapter_submit_read`: при установленном `UV_THREADPOOL_SIZE=1`
  адаптер сначала ставит блокирующий `uv_queue_work` blocker и ждёт
  (loop-поток, mutex/cv) его фактического запуска на единственном
  потоке пула, только затем выполняет настоящий `uv_fs_read`.
  После того как сгенерированный ramp приостанавливается и возвращает
  управление хосту, хост на loop-потоке вызывает `uv_cancel` того же
  запроса, принимает отмену (rc=0 — принятие, не завершение: ни
  cleanup, ни переиспользования буфера, ни close в этой точке нет) и
  отпускает blocker. Рукописной корутины, подмены callback или
  синтетической доставки в кандидате нет: submit rc, cancel rc и
  callback result — настоящие значения libuv, записываются раздельно.
- Формальные прогоны (build+run, каждый записан отдельно):
  - `step14-run-001` → `build/run-001/host` (47912 bytes, sha256
    `b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8`),
    checks 54/54 PASS — `logs/run-step14-run-001.log` sha256
    `0a7f0161603b2dc4147825ac7bf7967eb35f4099b91bffdfdeb1c33005b4a093`.
  - `step14-run-002` → тот же sha256 executable, 54/54 PASS —
    `logs/run-step14-run-002.log` sha256
    `e114d62fbd3f3749cc1b0a21bd1870f3bb20d8c51d60f80fc059ae790c354620`.
  - `step14-run-003` → тот же sha256 executable, 54/54 PASS —
    `logs/run-step14-run-003.log` sha256
    `14d454ff0c881d952befebb9e8f610d87c449563744c2938cfa03405d3f7f474`.
  Все три executable побайтно идентичны; fixture каждого прогона —
  файл `input.txt` (`libuv-host-step2-ok\n`, 20 bytes, первый байт 108,
  seed=67) для cancel/success/reject и каталог `inputdir/` для
  async-контроля.
- Семантическая перепроверка кандидата: `verify_step14.py` **103/103 PASS** —
  `logs/verify-step14.log` sha256
  `5898c151c52f011f552c2f9250e526b75eb2bb4799cfe33f66ae48aec257864f`
  (независимый повторный разбор сохранённых логов всех четырёх режимов,
  хешей executable/fixture и якорей исходника/IR, включая якоря
  `validate.failure` принятого post-IR). Первая попытка верификатора —
  102/103 FAIL по одному якорю в самом верификаторе (пропущен пробел в
  шаблоне `uv_cancel(reinterpret_cast<uv_req_t *>`), сохранена как
  `logs/verify-step14-first-failed.log` sha256
  `3e21891ddf521850246b1c0de5ce46f9d270ab87967c41322bb91e8729f81911`;
  кандидат при исправлении верификатора не менялся, прогоны не повторялись.
- Пробы вне кандидата (сохранены, формальной приёмкой не являются):
  - `probe_asan.py` → `logs/probe-asan-step14.log` sha256
    `64b82b60a49b72036503f96630cd7492b1fa4b27328af5de89d4f8f2096c235b`:
    ASan+UBSan сборка того же хоста с тем же принятым объектом проходит
    ВСЕ ЧЕТЫРЕ режима без диагностик (13/13): cancel — exit 1
    expected-negative (`FAIL_READ_CANCELLED_FROM_GENERATED`, callback
    result=-125, cancel rc=0, resume 1, tag getter 1, blocker_after 1/0,
    destroy 1, cleanup 1), success — exit 0 `RESULT=OK`, reject — exit 1
    expected-negative (resume 0, callback 0, destroy 1), async — exit 1
    expected-negative (callback -21, resume 1). Проба не инструментирует
    принятый объект целиком и не даёт статической гарантии владения.
- Совместимость: `logs/compat-step14.log` sha256
  `0391aa245a22cc837da8d742d940cff33f770fa1ecedf6116ac2021fca848a43`
  PASS (vs HEAD `7c7e49ae…`, только status);
  `logs/task-start-compat-step14.log` sha256
  `ce03814478ed3d0bdd722bf7c57a3e82fe5b699f70833063f62ccf711ddc776c`
  PASS (от `a35bd10c…`, 13 коммитов, 512 tracked-путей только под `.pdca/`,
  ignored входы step14 на момент записи — 20).

## Точный рецепт (run-001..003, argv дословно в логах)

- Сборка executable (exit 0 во всех трёх прогонах):
  `g++ -std=c++20 -O2 -Wall -Wextra -Werror step14/src/host.cpp step10/obj/suspend_read_104.o -o build/run-00X/host -luv`
  (принятый объект шага 10 — прямо вход линковки; его sha256 проверяется
  runner'ом до и после каждого прогона). Инспекции закреплённым китом выполнены
  абсолютными путями с записанным
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (`L=$HOME/.local/llvm-14/usr/lib/llvm-14`): `llvm-nm -g --defined-only`
  показывает в executable определённые `suspend_read`,
  `adapter_coro_done`, `adapter_resume_or_destroy`, `adapter_submit_read`;
  `llvm-nm -u` — exit 0, `uv_fs_read`, `uv_cancel` и `uv_queue_work`
  остаются undefined до линковки с libuv (проверяется runner'ом).
- Четыре вызова одного бинаря на прогон, timeout 30s каждый:
  cancel — `UV_THREADPOOL_SIZE=1 host build/run-00X/input.txt 67 --cancel-accepted-read`,
  exit **1** (expected-negative, `RESULT=FAIL_READ_CANCELLED_FROM_GENERATED`);
  success-контроль — `host build/run-00X/input.txt 67`, exit 0 (`RESULT=OK`);
  reject-контроль — `host build/run-00X/input.txt 67 --inject-read-submit-failure`,
  exit **1** (expected-negative);
  async-контроль — `host build/run-00X/inputdir 67 --async-read-error`,
  exit **1** (expected-negative).
  Версии в логах: g++ 11.4.0, libuv 1.43.0 (HOST_START), `uname -m` = x86_64,
  закреплённый `llvm-config --version` = 14.0.0.
- Context7 перед использованием libuv в этом шаге: query-docs по
  `/libuv/libuv` подтвердил контракт `uv_cancel`: отменяет pending
  запрос, не выполнившийся и не завершённый; для `uv_fs_t` отмена
  сообщается в callback как `req->result=UV_ECANCELED`; callback
  приходит в будущем, и освобождать запрос до callback небезопасно.
  `UV_THREADPOOL_SIZE=1` выставляется и runner'ом, и самим хостом
  (`setenv` в cancel-режиме до любой threadpool-подачи), что записано
  в HOST_START (`threadpool_env=1`).

## Что наблюдаемо в трассе (seq — один loop-поток, run-001)

Cancel-режим, порядок ключевых событий: `open_callback →
open_cleanup → suspend_read_call_begin(seed=67) →
adapter_submit_read_begin → blocker_submit_returned(rc=0) →
blocker_started_observed → adapter_submit_read_returned(rc=0,
source=LIBUV, libuv_called=1) → suspend_read_returned(done=0) →
yield_confirmed → cancel_requested → cancel_returned(rc=0) →
blocker_released → read_callback(same req_ptr, result=-125) →
read_cleanup(count=1) → outcome_published(tag=2, error_rc=-125) →
resume_begin(same handle) → adapter_outcome_tag_call(value=2) →
adapter_store_result_valid(value=0) → resume_end(done=1) →
buffer_reusable_after_completion → destroy_begin/end(same handle) →
close_submit/callback/cleanup → LOOP_CLOSE_RC=0`.
Событие `blocker_after(status=0)` присутствует ровно один раз после
`cancel_returned` (его точная позиция относительно read_callback —
деталь расписания libuv и не утверждается). Сводка: ровно одна строка
`RESULT=FAIL_READ_CANCELLED_FROM_GENERATED`, `SUBMIT_SOURCE=LIBUV`,
`LIBUV_RC=0`, `CANCEL_RC=0`, `CANCEL_ACCEPTED=1`, `CANCEL_DETECTED=1`,
`READ_CALLBACK_RESULT=-125`, `OUTCOME_ERROR_RC=-125`,
`ASYNC_ERROR_NAME=ECANCELED`, `CANCEL_ERROR_NAME=ECANCELED`,
`BLOCKER_AFTER_COUNT=1`, `BLOCKER_AFTER_STATUS=0`, `RESUME_COUNT=1`,
`TAG_GETTER_CALLS=1`, `COUNT_GETTER_CALLS=0`, `FIRST_GETTER_CALLS=0`,
`STORE_VALID_COUNT=1`, `RESULT_VALID_STORED=0`, `ORDER_OK=1`,
`LOOP_CLOSE_RC=0`. Все ключевые события (включая cancel и
blocker_after) — на `loop_owner_tid`; blocker work callback на
потоке пула seq/printf не трогает. Тот же порядок, хендл и счётчики —
в run-002/003 и в ASan-пробе.

Привязка к критериям:

- `104-NATIVE-CANCEL-1` (submit → return → принятие отмены → callback
  того же запроса): подача принята настоящим libuv внутри
  сгенерированного ramp при работающем blocker на единственном
  потоке пула (blocker-события строго между submit_begin и
  submit_returned; `rc=0, source=LIBUV`), ramp вернул управление
  (done=0, yield_confirmed) строго до callback, и только после этого
  `cancel_requested → cancel_returned(rc=0)` на том же `req_ptr` и
  том же handle; терминальный callback того же запроса (совпадение
  req_ptr подачи/cancel/callback/cleanup и `read_req_ptr` из
  HOST_START) доставляет `UV_ECANCELED (-125)` на потоке-владельце
  loop. Этим отмена отличима от немедленного отказа (reject: нет
  callback), позднего отказа в отмене (здесь не проверяется и не
  заявляется) и синтетического callback (вызова on_read из хоста нет).
- `104-NATIVE-CANCEL-2` (ровно один resume того же кадра, сгенерированное
  действие неуспеха, без нового ABI): callback(-125) → cleanup →
  outcome_published(tag=2, error_rc=-125) → ровно один resume того же
  handle; внутри resume сгенерированный код принятого post-IR
  (`resume.after_suspend`: tag-вызов, тест `tag==1`, ветвь
  `validate.failure`) читает tag=2 и store-ит false, не вызывая
  геттеры count/first. Наблюдаемо: tag_call(value=2) → store(0) строго
  между resume_begin и resume_end(done=1), `RESUME_COUNT=1`. Путь
  отличим от начального false (до resume store_count=0), от
  submit.rejected (store до возврата ramp, без tag/resume) и от
  seed-провала на success-пути (tag=1, все геттеры). Новый ABI не
  требуется и не вводится: публикуется существующий tag-канал со
  значением 2 (неуспех); фактический код -125 дополнительно несёт
  поле адаптера `outcome_error_rc`.
- `104-NATIVE-CANCEL-3` (сохранение до фактического завершения,
  exactly-once cleanup/destroy, чистый close): принятие отмены
  (cancel_returned) строго раньше callback, cleanup строго после
  callback, а точка переиспользования буфера (memset за событием
  `buffer_reusable_after_completion`) — только после callback +
  cleanup + publish + resume. Между cancel_returned и read_callback
  нет ни cleanup, ни buffer-touch, ни close, ни resume. Frame живёт
  до destroy после resume (ровно один destroy того же handle);
  затем ровно один close/cleanup, `uv_loop_close` rc=0, loop не жив.
  Команды, exit codes, версии и target — в логах прогонов.

Контроли в том же бинаре (каждый прогон): success — exit 0 `RESULT=OK`,
tag=1, все геттеры 1/1/1, `CANCEL_RC=NOT_ATTEMPTED`; reject — exit 1,
rc=-22 INJECTED, `LIBUV_RC=NOT_CALLED`, callback 0, resume 0, без
cancel; async — exit 1, callback -21 UV_EISDIR, один resume, без
cancel. Все три контроля имеют `ORDER_OK=1` и чистый close.

## Разделение ответственности (явно)

| Забота | Сгенерированный объект (шаг 10) | Адаптер/host шага 14 |
|---|---|---|
| Ветвь неуспеха после resume, tag-тест, store false | есть: `resume.after_suspend` → `validate.failure`, финальный suspend | только определение `adapter_outcome_tag`, возвращающего опубликованный tag=2 |
| Подача и уступка | ramp подаёт (через `adapter_submit_read`) и приостанавливается (pending) | blocker на единственном потоке пула до подачи; настоящий `uv_fs_read` принят внутри ramp |
| Отмена | не знает об отмене (ABI не менялся) | после возврата ramp хост вызывает `uv_cancel` того же запроса; rc=0 принят; blocker отпущен только после отмены |
| Исход после callback | потребитель `%tag` | терминальный callback UV_ECANCELED; cleanup ровно один; публикация tag=2/error_rc=-125; один resume |
| Request/buffer/frame/close | frame malloc/destroy сгенерированы | владение Op (+blocker_req), сохранение request/buffer до callback, reuse-точка после resume, exactly-once cleanup/destroy/close, loop close |

Граница шага сохранена: это только принятая отмена ещё не начавшегося
чтения через сгенерированную корутину. Поздний отказ в отмене через
корутину, гонки, оба управляемых порядка handoff, cross-thread resume,
статическая гарантия владения, замеры, O0/O2, sync baseline #62,
полный гейт, остаток #104 (открыт) и весь #105 остаются вне шага и
шагом 14 не заявляются.
