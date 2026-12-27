# DO report — Step 19 (104-STACK-1..3)

Статус: кандидат заморожен при n=1 (pending primary attestation +
CHECK). Это DO-результат, не вердикт (вердикт принадлежит CHECK).
Язык диалога — русский; критерии и PLAN — дословно по
`plan-step19-boundary.md` sha256
`b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8`.
Полное наблюдение: `observation-step19.md` sha256
`798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109`.

## Что сделано

Один сравнительный отчёт по native stack для entry, resume и destroy
на тех же восьми вариантах принятой матрицы шага 17 (O0/O2 ×
direct/runtime-indirect × small/large), с управляемым hook-
завершением после подтверждения yield, без файлового I/O и без
libuv. Генератор и IR не переиздавались: общий post-lowering вход
шага 17; объекты каждого прогона байт-идентичны каноническим
объектам шага 17, executable хостов идентичны по прогонам.

- Новый stack-хост `step19/src/host.cpp` sha256
  `42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721`:
  синхронный main-thread преемник хоста шага 18; сборка
  `g++ -std=c++20 -O2 -Wall -Wextra -Werror -mno-red-zone` +
  `-Wl,--wrap,malloc -Wl,--wrap,free`, без `-luv` (executable без
  undefined `uv_*`; `adapter_submit_read` — hook с возвратом 0).
  Канонические executable: host-o0 sha256 `0cbc6526…f41`
  (30632 B), host-o2 sha256 `42723b97…25a22` (30448 B).
- Динамический метод (выбран DO): baseline = RSP в `main`
  непосредственно перед вызовом фазы (entry/resume/destroy
  раздельно, тот же поток); именованные хост-функции на покрытом
  пути (`__wrap_malloc/free`, `adapter_*`) первым оператором
  сэмплируют RSP при активном флаге фазы; глубина =
  baseline − sampled_RSP, максимум по сэмплам фазы; окна фаз не
  включают reset/resolve, done-проверки, ack/publish между
  фазами, печать между итерациями, компиляцию/startup и чужие
  потоки; пики фаз не суммируются. В сгенерированном exe все
  точки имеют sample_alloc=0 и frame 0 — измерительный код глубины
  не добавляет (только инструкции; время не измеряется).
- Статический метод (привязан к тем же executable):
  `frame_alloc` по `llvm-objdump -d` exe (уменьшение RSP до первого
  call/jmp/ret) + скан `disp(%rsp)`; цепочка фазы = return address
  за call (tail-jmp 0) + кадры вызывающих по покрытому пути;
  собственный кадр и оценка цепочки показаны раздельно.
  Ниже-RSP обращений в перечисленных функциях нет (хост собран с
  `-mno-red-zone`).
- Среда: pinned user-local LLVM 14 `1:14.0.0-1ubuntu1.1` по
  абсолютным путям; `LD_LIBRARY_PATH` только для извлечённых
  инструментов раннера; без provisioning/downloads/sudo.
  Context7 (GCC extended asm) перед кодом.

## Ключевые наблюдаемые результаты

- Все 8 ячеек × 3 прогона × 2500 итераций: entry до
  приостановленного возврата, публикация после ack, ровно один
  resume той же frame с `result_valid=true`, ровно один destroy;
  lowering обоих уровней; indirect ENTRY — единственный
  `callq *%rax` в `call_entry_indirect` обоих exe при
  runtime-выбранной цели в каждой строке. Знаменатель measured —
  2000 подтверждённых итераций/ячейку; `LIBUV_CALLED_TOTAL=0`.
- Наблюдённые пики (min=median=max по всем 2000 measured, stdev 0)
  равны статическим глубинам до входа сэмплируемой функции:
  O0 direct small 88/72/72, O0 direct large 88/120/120,
  O0 indirect small 104/72/72, O0 indirect large 104/120/120,
  O2 direct small 72/56/8, O2 direct large 72/120/8,
  O2 indirect small 72/56/8, O2 indirect large 72/120/8 B
  (entry/resume/destroy; относительно baseline фазы).
- Неизвестные сегменты не обнулены: entry_total = таблица +
  UNKNOWN_malloc (внутри libc после `__wrap_malloc`),
  destroy_total = таблица + UNKNOWN_free; resume на покрытом
  пути завершён статически (leaf-адаптеры кадра 0 без вызовов).
  Точки без образцов (cleanup_once/publish_rejected на этом
  пути) максимумом не заявляются. Наблюдённый пик не назван
  worst case; непокрытые ветки (отказ подачи, O0 cleanup/free
  ветка resume, destroy до завершения) перечислены в наблюдении.
- Persistent frame отдельно: small 40 B / large 72 B, alignment
  8 B (heap, не stack), native frame ramp 56 (O0) / 40 (O2) B —
  разные величины, в таблицах не смешаны.

## Доказательства (все логи под evidence_root шага 19)

- `run_stack.py` ×3: exit 0, **437/437 PASS** каждый
  (`logs/run-step19-run-001/002/003.log`). Первый проход 433/437
  (парсер сэмпла `%r9`) сохранён `*-first-failed.log` ×3, exe не
  менялись.
- `verify_step19.py`: exit 0, **257/257 PASS**
  (`logs/verify-step19.log`); первый проход 257/259 (дефект
  верификатора) сохранён `verify-step19-first-failed.log`.
- `probe_wrongseed.py`: exit 0, **18/18 PASS** (expected-negative,
  глубины единственной итерации равны статическим).
- `collect_compat19.py`: exit 0 PASS vs HEAD `0cac535…` и
  кумулятивно от `a35bd10c…` (18 коммитов, 772 tracked-пути только
  под `.pdca/`); backward-compatible, существующие тесты не
  тронуты и не перезапускались. Первый compat FAIL (опечатка пина
  в скрипте) сохранён `*-first-failed.log`.

## Git и граница

HEAD `0cac535ee3db86f8ab8969e720f68cd8e31b8f04` на
`experiment/104-105-native-async` не менялся; коммита до
независимого CHECK нет, push/PR/fetch/публикации нет. Изменён
только status (+ignored файлы шага 19 под `.pdca/`). Кандидат
заморожен этим отчётом; после freeze-записи status копируется в
designated external path, пара возвращается драйверу для свежей
primary attestation, ready receipt до неё не выпускается.
