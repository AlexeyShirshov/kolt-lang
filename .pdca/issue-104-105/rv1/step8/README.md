# Step 8 — изолированный late-cancel сценарий libuv host (#104)

Successor принятого host шага 5 (`step5/src/host.cpp` sha256 `d354f915…3169`); файлы шагов 2–7 не изменяются. Один новый сценарий плюс четыре сохранённых пути; без LLVM, корутин, production/normal-build изменений и #105.

## Новый сценарий: `--late-cancel-read`

Хост подаёт реальный `uv_fs_read` (принята, rc=0), затем — всё ещё внутри open callback на loop-потоке, то есть до доставки reader callback, — ждёт управляемую задержку 100 мс (`kLateCancelDelayUs`) и вызывает `uv_cancel` того же запроса. Libuv отказывает: `CANCEL_RC=-16` (`UV_EBUSY`, запрос исполняется или уже завершил исполнение), `CANCEL_ACCEPTED=0`. Отказ не инъецирован и не является терминальным исходом: между отказом и callback хост не чистит request, не трогает buffer и не подаёт close. Ровно один реальный callback доставляет исход исходного чтения (успех, `READ_CALLBACK_RESULT=20`, байты равны fixture), после callback+exactly-once cleanup — `memset` как точка безопасного переиспользования, затем close и чистый `uv_loop_close`. Host exit 0 — исход чтения, не отмены.

Задержка только разделяет submit и cancel attempt в наблюдаемом порядке loop-потока; момент окончания I/O на worker из событий не выводится и не заявляется. Детерминированность обеспечивается тем, что callback не может быть доставлен, пока loop-поток находится внутри open callback.

## Сохранённые пути (без изменений поведения)

- success (без флага): реальный async read, как шаг 2.
- `--inject-read-submit-failure`: step 3, `UV_EINVAL` без вызова libuv (`LIBUV_RC=NOT_CALLED`), exit 1.
- `--async-read-error`: step 4, каталог → `UV_EISDIR` через callback, exit 1.
- `--cancel-accepted-read`: step 5, blocker на единственном pool-потоке, принятая отмена queued-not-started чтения, `UV_ECANCELED`, exit 1.

## Запуск

`python3 run_host.py --run-id run-001` (и run-002/run-003) — свежая сборка и отдельный лог на сценарий: success 23, reject 24, async 26, cancel 27, late 24 проверок. Вспомогательно: `probe_asan.py` (40/40), `collect_compat.py` и `collect_task_start_compat.py` (оба PASS, от HEAD шага 7 и от task-start `a35bd10c…`). Пробы выбора сценария: `probe_blocking.py` (pread на FIFO/PTY — ESPIPE, не блокирует), `probe_late_repeat.py` (5/5 повторов EBUSY+успех) — не формальные сценарии.

Остаток #104 (LLVM IRBuilder, lowering, сгенерированная корутина, handoff, измерения, sync baseline) и #105 не открываются этим шагом.
