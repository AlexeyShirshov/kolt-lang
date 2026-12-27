# Observation — Step 13 candidate-bound (104-NATIVE-ASYNC-1..3)

Документ привязан к замороженному кандидату шага 13 и объясняет, что именно
показывает фактический запуск сгенерированной корутины с реальной
асинхронной ошибкой libuv после принятой подачи, а что в него не входит.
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
  принятый host шага 12 `step12/src/host.cpp` sha256
  `2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c` —
  не редактировались (шаг 13 — successor-файл в `step13/src/host.cpp`).
- Кандидат шага 13: `step13/src/host.cpp` sha256
  `7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7` —
  successor принятого host шага 12 поверх принятого объекта шага 10:
  определения семи внешних `adapter_*` поверх реального libuv, единственная
  существовавшая инъекция шага 12 внутри `adapter_submit_read` сохранена
  дословно, а `on_read` теперь публикует и реальную callback-ошибку:
  при `req->result<0` адаптер после exactly-once cleanup публикует
  `outcome_tag=2` и `outcome_error_rc=req->result` и резюмирует тот же
  кадр ровно один раз (та же единственная точка
  `adapter_resume_or_destroy(handle, false)`, host.cpp:455). Рукописной
  корутины, подмены callback или синтетической доставки ошибки в
  кандидате нет: в async-режиме отрицательный результат рождается в
  libuv/OS (worker `pread` на дескрипторе каталога), хост его только
  наблюдает и публикует.
- Формальные прогоны (build+run, каждый записан отдельно):
  - `step13-run-001` → `build/run-001/host` (34840 bytes, sha256
    `4fdb7c94227696871c5bad93f0ab7072c755866cdc145881f1b631aba3e066ba`),
    checks 42/42 PASS — `logs/run-step13-run-001.log` sha256
    `721c03f1f8f94f1c35273389e2610fa79b269fc9a108079dd538530d6832e71e`.
  - `step13-run-002` → тот же sha256 executable, 42/42 PASS —
    `logs/run-step13-run-002.log` sha256
    `7647d41a0f9d89c5f0648b5011c16d5a1c8984a0964f74ac9061031f6baa3843`.
  - `step13-run-003` → тот же sha256 executable, 42/42 PASS —
    `logs/run-step13-run-003.log` sha256
    `0bb4d692f2a953d463b6756160ccb85f5f492186f691aa225c63520efa1dd736`.
  Все три executable побайтно идентичны; fixture каждого прогона —
  файл `input.txt` (`libuv-host-step2-ok\n`, 20 bytes, первый байт 108,
  seed=67) для success/reject-контролей и каталог `inputdir/` для
  async-режима.
- Семантическая перепроверка кандидата: `verify_step13.py` **87/87 PASS** —
  `logs/verify-step13.log` sha256
  `092f67db506e20b0bff2c5166e9941c989123260650239b4fd62c98fa82db7e1`
  (независимый повторный разбор сохранённых логов всех трёх режимов,
  хешей executable/fixture и якорей исходника/IR, включая якоря
  `validate.failure` принятого post-IR).
- Пробы вне кандидата (сохранены, формальной приёмкой не являются):
  - `probe_asan.py` → `logs/probe-asan-step13.log` sha256
    `3478fefd13298aee1e022326a66e35726296212997886955965b45b56824465e`:
    ASan+UBSan сборка того же хоста с тем же принятым объектом проходит
    ВСЕ ТРИ режима без диагностик (10/10): async — exit 1 expected-negative
    (`FAIL_ASYNC_READ_ERROR_FROM_GENERATED`, callback result=-21, resume 1,
    tag getter 1, destroy 1, cleanup 1), success — exit 0 `RESULT=OK`,
    reject — exit 1 expected-negative (resume 0, callback 0, destroy 1).
- Совместимость: `logs/compat-step13.log` sha256
  `7bbc63569c76556bd2c2f598d1132ebfc11726abb3cee83b7ecfd1c672998f9d`
  PASS (vs HEAD `e06c06e0…`, только status); `logs/task-start-compat-step13.log`
  sha256 `e1de700d32b1e511cfcd1097dfe8feef41c2ab5ac0cdc10698c7369f5ae0356e`
  PASS (от `a35bd10c…`, 12 коммитов, 476 tracked-путей только под `.pdca/`,
  ignored входы step13 на момент записи — 20).

## Точный рецепт (run-001..003, argv дословно в логах)

- Сборка executable (exit 0 во всех трёх прогонах):
  `g++ -std=c++20 -O2 -Wall -Wextra -Werror step13/src/host.cpp step10/obj/suspend_read_104.o -o build/run-00X/host -luv`
  (принятый объект шага 10 — прямо вход линковки; его sha256 проверяется
  runner'ом до и после каждого прогона). Линковка против libuv даёт
  исполняемый ELF для хоста `x86_64`; инспекции закреплённым китом выполнены
  абсолютными путями с записанным
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (`L=$HOME/.local/llvm-14/usr/lib/llvm-14`): `llvm-nm -g --defined-only`
  показывает в executable определённые `suspend_read`,
  `adapter_coro_done`, `adapter_resume_or_destroy`, `adapter_submit_read`;
  `llvm-nm -u` — exit 0, `uv_fs_read` остаётся undefined до линковки с libuv.
- Три вызова одного бинаря на прогон, timeout 30s каждый:
  async — `host build/run-00X/inputdir 67 --async-read-error`, exit **1**
  (expected-negative, `RESULT=FAIL_ASYNC_READ_ERROR_FROM_GENERATED`);
  success-контроль — `host build/run-00X/input.txt 67`, exit 0 (`RESULT=OK`);
  reject-контроль — `host build/run-00X/input.txt 67 --inject-read-submit-failure`,
  exit **1** (expected-negative, `RESULT=FAIL_SUBMIT_REJECTED_FROM_GENERATED`).
  Версии в логах: g++ 11.4.0, libuv 1.43.0 (макросы хоста в HOST_START),
  `uname -m` = x86_64, закреплённый `llvm-config --version` = 14.0.0.
- Context7 перед использованием libuv в этом шаге: resolve-library-id →
  `/libuv/libuv` + `/websites/libuv_en`; query-docs подтвердил:
  `uv_fs_t.result < 0` означает ошибку (для `uv_fs_read` — иначе число
  прочитанных байт); `uv_fs_req_cleanup` обязателен после завершения
  запроса. Триггер async-ошибки — тот же, что в принятом standalone
  шаге 4: каталог открывается `uv_fs_open(O_RDONLY)` успешно, а
  `pread` воркера на дескрипторе каталога завершается `EISDIR`,
  доставляемым асинхронно как `req->result = UV_EISDIR (-21)` в callback.

## Что наблюдаемо в трассе (seq — один loop-поток, run-001 дословно)

Async-режим, порядок событий одного прогона: `open_submit_returned(1) →
before_uv_run(2) → open_callback(3, result=9) → open_cleanup(4) →
suspend_read_call_begin(5, seed=67, file=9) → adapter_submit_read_begin(6) →
adapter_submit_read_returned(7, rc=0, source=LIBUV, libuv_called=1) →
suspend_read_returned(8, handle, done=0) → yield_confirmed(9) →
read_callback(10, result=-21) → read_cleanup(11, count=1) →
outcome_published(12, tag=2, error_rc=-21) → resume_begin(13, тот же handle) →
adapter_outcome_tag_call(14, value=2) → adapter_store_result_valid(15, value=0) →
resume_end(16, done=1) → buffer_reusable_after_completion(17) →
destroy_begin(18)/destroy_end(19) → close_submit_returned(20, rc=0) →
close_callback(21) → close_cleanup(22)`.
Сводка: ровно одна строка `RESULT=FAIL_ASYNC_READ_ERROR_FROM_GENERATED`,
`SUBMIT_SOURCE=LIBUV`, `LIBUV_RC=0`, `INJECTED_RC=NOT_INJECTED`,
`READ_CALLBACK_COUNT=1`, `READ_CALLBACK_RESULT=-21`, `READ_CALLBACK_ERROR=1`,
`OUTCOME_TAG=2`, `OUTCOME_ERROR_RC=-21`, `ASYNC_ERROR_NAME=EISDIR`,
`RESUME_COUNT=1`, `TAG_GETTER_CALLS=1`, `COUNT_GETTER_CALLS=0`,
`FIRST_GETTER_CALLS=0`, `STORE_VALID_COUNT=1`, `RESULT_VALID_STORED=0`,
`FRAME_DONE_AT_RAMP_RETURN=0`, `FRAME_DONE_AFTER_RESUME=1`, `ORDER_OK=1`,
`LOOP_CLOSE_RC=0`. Все ключевые события — на `loop_owner_tid`; тот же
порядок, хендл и счётчики — в run-002/003 и в ASan-пробе.

Привязка к сгенерированному коду принятого объекта (post IR / генератор):

- Подача принята настоящим libuv внутри сгенерированного ramp:
  единственный вызов `uv_fs_read` в исходнике — в
  `adapter_submit_read` (host.cpp:663), вызываемом из ramp
  (`%rc = call i32 @adapter_submit_read`, post:80); событие 7 фиксирует
  `rc=0, source=LIBUV, libuv_called=1`. Тест `icmp slt rc, 0` (post:81)
  ложен, ветвь `submit.rejected` не берётся, вызовов
  `adapter_cleanup_request_once`/`adapter_publish_submit_rejected` со
  стороны сгенерированного кода на этом пути нет
  (`GENERATED_CLEANUP_CALLS=0`, `PUBLISH_REJECTED_CALLS=0`).
- Возврат хосту до callback: событие 8 (`suspend_read_returned`, done=0)
  и `yield_confirmed` (9) строго раньше `read_callback` (10) — ramp
  именно приостановился в pending, а не завершился; тот же handle
  (`HANDLE_PTR`) проходит через `resume_begin/end` и `destroy_begin`.
- Настоящая callback-ошибка того же запроса: событие 10 получает
  `result=-21` на `req_ptr`, совпадающий с `req_ptr` подачи (7) и с
  `read_req_ptr` из HOST_START; это не отмена (флага/вызова отмены в
  режиме нет) и не инъекция (`INJECTED_RC=NOT_INJECTED`, `LIBUV_RC=0`).
  Конкретный код связан с продолжением seq-цепочкой: callback(-21) →
  cleanup(11) → outcome_published(tag=2, error_rc=-21, 12) → resume(13).
- Наблюдаемое сгенерированное действие неуспеха после resume (не только
  конечный `false`): внутри единственного resume сгенерированный код
  читает `%tag = call i32 @adapter_outcome_tag` (post:159), тест
  `icmp eq %tag, 1` (post:160) ложен при tag=2, управление уходит в
  `validate.failure` (post:163–167), которая вызывает
  `adapter_store_result_valid(false)` и НЕ вызывает геттеры count/first.
  Наблюдаемо это события 14 (`value=2, call_count=1`) → 15 (`value=0`)
  строго между resume_begin(13) и resume_end(16, done=1). Этим путь
  отличим от всех соседей: начальное значение (до resume store_count=0),
  submit.rejected шага 12 (store до возврата ramp, без tag-вызова и без
  resume) и провал проверки seed на success-пути (tag=1, все три геттера,
  store после них). События 14–15 исполняет именно сгенерированное
  продолжение принятого объекта; хост до resume только публикует tag.
  Новый формат ABI не вводился: хост публикует в существующий
  `adapter_outcome_*` канал значение tag=2, а сгенерированный код
  неизменен и проверяет лишь `tag==1`.
- Ровно один терминальный неуспех без успешного результата:
  `OUTCOME_TAG=2`, `COPIED_COUNT=0`, `READ_N=-1`, пустой `READ_HEX`,
  события `read_bytes_copied` нет; одна строка RESULT с идентичностью
  `FAIL_ASYNC_READ_ERROR_FROM_GENERATED`, exit 1 expected-negative.
  Loop завершается через close callback (20–22) при живом процессе без
  timeout и без `uv_stop`.
- Владение и освобождение (async): request и буфер действительны от
  принятой подачи до терминального callback; libuv заимствует их,
  воркер никогда не трогает Op/кадр. Cleanup запроса — ровно один раз
  после callback и до публикации (11, `uv_fs_req_cleanup` внутри
  адаптера). Буфер: байты ошибки не копируются; точка переиспользования —
  после callback+cleanup+publish+resume (17, memset). Frame (malloc
  сгенерированного ramp) живёт до destroy после resume (16→18→19,
  сгенерированный destroy slot освобождает её); позднего доступа к frame
  после destroy нет (handle хоста обнулён, значение сохранено только для
  сводки). Затем ровно один close/cleanup (20–22) и `uv_loop_close` rc=0.
  ASan-проба подтверждает отсутствие double-free/UAF на всех трёх путях.

Контроли в том же бинаре (каждый прогон): success — exit 0 `RESULT=OK`,
tag=1, все геттеры 1/1/1, `RESULT_VALID_STORED=1`, полный путь шага 11;
reject — exit 1 `FAIL_SUBMIT_REJECTED_FROM_GENERATED`, rc=-22 INJECTED,
`LIBUV_RC=NOT_CALLED`, done=1 при возврате ramp, callback 0, resume 0,
геттеры 0/0/0, cleanup/destroy по одному — путь шага 12 без изменений.

## Разделение ответственности (явно)

| Забота | Сгенерированный объект (шаг 10) | Адаптер/host шага 13 |
|---|---|---|
| Ветвь неуспеха после resume, tag-тест, store false | есть: `resume.after_suspend` → `validate.failure` (post:156–167), финальный suspend | только определение `adapter_outcome_tag`, возвращающего опубликованный tag=2 |
| Источник ошибки | только потребитель `%tag` | реальный libuv callback `req->result=-21` (каталог); публикация tag=2/error_rc после cleanup |
| Подача/return/callback/resume | ramp подаёт и приостанавливается (pending) | успешная подача rc=0, возврат хосту до callback, один resume того же handle из callback |
| Request/buffer/frame/close | frame malloc/destroy сгенерированы | владение Op, exactly-once cleanup/destroy/close, loop close |

Граница шага сохранена: это только реальная асинхронная ошибка после
принятой подачи в сгенерированной корутине. Отмена через сгенерированную
корутину, гонки и оба управляемых порядка handoff, статическая гарантия
владения, замеры, O0/O2, direct/indirect, sync baseline #62, полный гейт,
остаток #104 (открыт) и весь #105 остаются вне шага и шагом 13 не
заявляются.
