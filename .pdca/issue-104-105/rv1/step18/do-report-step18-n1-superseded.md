# DO report — Step 18 (104-ISO-TIME-1..3)

Статус: кандидат заморожен при n=1 (pending primary attestation +
CHECK). Это DO-результат, не вердикт (вердикт принадлежит CHECK).
Язык диалога — русский; критерии и PLAN — дословно по
`plan-step18-boundary.md` sha256
`a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3`.
Полное наблюдение: `observation-step18.md`.

## Что сделано

Одна сопоставимая серия измерений suspend/resume на тех же восьми
вариантах принятой матрицы шага 17 (O0/O2 × direct/runtime-indirect
× small/large), с управляемым завершением после подтверждения
yield вместо файлового I/O. Генератор и IR не переиздавались:
общий post-lowering вход шага 17 (sha256 `8603e0bd…`) — нового
генератора шага 18 нет; объекты каждого прогона байт-идентичны
каноническим объектам шага 17.

- Новый тайминг-хост `step18/src/host.cpp` sha256
  `8f073ba8…9eb9`: синхронный main-thread, без файла и **без libuv
  вообще** (линковка без `-luv`: executable не имеет ни одного
  undefined `uv_*`; `adapter_submit_read` — молчаливая hook-ветвь
  с возвратом 0, `uv_fs_read` не вызывается, worker pool не
  ожидается). Адаптеры молчаливые (счётчики/арифметика, без
  printf внутри интервалов); единственная построчная печать —
  TIMING после обоих интервалов и destroy, между итерациями.
- Сценарий пары: reset+resolve вне интервалов → t0 → entry
  (direct/indirect как в шаге 17) → t1 → pending-проверка +
  acknowledgement yield → публикация hook-исхода
  (`tag=1,count=15,first='h'`, payload в записи операции) →
  t2 → resume той же frame ровно один раз → t3 → done-проверка →
  отдельный destroy. Seed=63 (`(63+41)&0xff=104='h'`).
- Границы (детально в observation): entry_ns=t1−t0 включает
  обёртку→ramp вызов (direct PLT / indirect `callq *%rax`),
  malloc кадра, для large 8 `adapter_live_word`, hook-submit и
  suspend-возврат; resume_ns=t3−t2 включает helper/dispatch
  через таблицу кадра, getters, валидацию, для large checksum и
  store; gap (ack+publish) и destroy вне pair_ns, печатаются
  отдельно как gap_ns/destroy_ns. Часы —
  `steady_clock::now()` в нс (Context7 перед кодом).
- Среда: pinned user-local LLVM 14 `1:14.0.0-1ubuntu1.1` по
  абсолютным путям; `LD_LIBRARY_PATH=$L/lib:…/x86_64-linux-gnu`
  только для извлечённых opt/llc/inspectors у раннера, хост —
  без LD; без provisioning/downloads/sudo.

## Ключевые наблюдаемые результаты

- Все 8 ячеек × 3 прогона × 2500 итераций: pending yield,
  публикация после ack, ровно один resume той же frame с
  `result_valid=true`, ровно один destroy; знаменатель
  подтверждённых пар measured = 2000/2000 в каждой ячейке;
  `LIBUV_CALLED_TOTAL=0`, read callback 0, hook submit/publish
  по 2500 на процесс.
- Косвенный вход в измеряемом коде: `call_entry_indirect` —
  `callq *%rax` при O0 и O2 (objdump обоих объектов); runtime
  `selected_fn_ptr` в каждой TIMING-строке indirect-ячеек равен
  адресу выбранного ramp. Resume-диispatch через таблицу кадра —
  отдельный путь, в entry-интервал не засчитывается.
- Медианы пар (прогоны 001/002/003, нс): small-ячейки 54–65,
  large-ячейки 75–97; entry медианы small 32 / large 43,
  resume small 32–33 / large 32–64. Единственный выброс —
  процесс run-003 O0/direct/large целиком (pair median 152 нс),
  сохранён без исключения: межпроцессный шум превышает ячеечные
  эффекты.
- Предел различимости: калибровка `now()` медиана 22/32 нс на
  процесс, квант значений ≈11 нс, минимум 21 нс. Различия
  direct/indirect и O0/O2 — в пределах ≤1–2 квантов с
  перекрывающимися распределениями: **не различимы** на этом
  средстве и так отмечены; порога ускорения нет, ничего не
  заявлено за этой границей. Полные таблицы медиан/квантилей —
  в observation.
- Wrong-seed проба: 15/15 PASS expected-negative (generated
  `result_valid=false`, exit 1, подтверждённых пар 0).

## Свидетельства (exit + числа + логи)

- `run_timing.py` ×3: exit 0, **190/190 PASS** каждый —
  `logs/run-step18-run-001.log` sha256 `862da960…8dd8`,
  `002.log` `1fc24d09…c08d`, `003.log` `84e10698…cd3a`.
  Smoke-проба перед раннером — `probes/smoke/` (кандидат после
  неё не менялся; o2.o совпал с каноническим хешем шага 17).
- `verify_step18.py`: exit 0, **278/278 PASS** —
  `logs/verify-step18.log`; первый проход 277/278 (ложный FAIL
  проверки верификатора на тексте probe-лога) —
  `logs/verify-step18-first-failed.log`, кандидат не менялся.
- `probe_wrongseed.py`: exit 0, **15/15 PASS** —
  `logs/probe-wrongseed-step18.log` sha256 `3b8e56b2…`.
- Compat: `logs/compat-step18.log` и
  `logs/task-start-compat-step18.log` exit 0 PASS (HEAD
  `89882b0c5…`; кумулятивно от `a35bd10c…`: 17 коммитов, 709
  tracked-путей только под `.pdca/`, ignored step18 — 30).
  Backward-compatible: production/normal-build/существующие
  тесты не тронуты; принятые артефакты шагов 9/10/15/17
  неизменны (хеши в логах).
- Канонические артефакты run-001: `o0.o`/`o2.o` байт-идентичны
  шагу 17 (`f47d59bb…`/`63145f93…`), executable `host-o0`
  `f654e9da…`, `host-o2` `f36ebd96…` (по прогонам идентичны,
  проверено верификатором).

## Не заявляется / остаётся открытым

Native stack entry/resume/destroy — не измерялся (отдельный
остаток #104); полные затраты на чтение, handwritten LOC и
оговорка о libuv worker pool, ABI-выводы/рекомендация/оценка
интеграции и синхронный baseline #62 — обязательный остаток
#104; #105 не открыт. Времена не выдаются за задержку реального
чтения: файлового I/O в измеряемом пути нет по построению.
Различия на уровне ≤~1–2 квантов часов не заявляются
различимыми. ASan не применялся (нет `--wrap`-учёта в этом
хосте; аллокация кадра видна в IR/объекте).

## Git и граница

HEAD `89882b0c507611050b570f3dcdaafe3db48c3c90` на
`experiment/104-105-native-async` не менялся; коммит до
независимого CHECK не выполнялся, push/PR/fetch/публикации нет.
Изменён только status (+ignored файлы шага 18 под `.pdca/`).
Кандидат заморожен этим отчётом; после freeze-записи status
копируется в designated external path, готовая attestation-пара
возвращается драйверу, ready receipt до аттестации не
выпускается.
