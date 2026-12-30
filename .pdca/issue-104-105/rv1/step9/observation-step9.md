# Observation — Step 9 candidate-bound (104-LLVM-IR-1..3)

Документ привязан к замороженному кандидату шага 9 и объясняет, что именно
показывают фактические IR-снимки генератора, а что в них не входит. Вердикт не
выносится (принадлежит CHECK); здесь — только наблюдаемые факты с привязкой к
строкам, командам, выходам и хешам.

## Идентичность кандидата (перепроверено перед упаковкой)

- Generator: `.pdca/issue-104-105/rv1/step9/src/gen.cpp`
  sha256 `8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3`.
- IR до lowering: `step9/ir/pre-lowering.ll` (5046 bytes)
  sha256 `9981efbd43798b5a5d0e2ff35f37c20dde65b3de3b289cc117e6356c803ea18e`.
- IR после lowering: `step9/ir/post-lowering.ll` (17868 bytes)
  sha256 `7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df`.
- Формальные прогоны кандидата (одинаковые IR, повтор подтверждён cmp):
  - `step9-run-005`: build exit 0, generator exit 0, `VERIFY_PRE_OK` +
    `VERIFY_POST_OK`, RESULT=PASS —
    `logs/run-step9-run-005.log` sha256 `26d8b4f378c97d155aa10078764e83220463ddb197ae2e60eaa09a0c5e48e99b`.
  - `step9-run-006`: то же, RESULT=PASS —
    `logs/run-step9-run-006.log` sha256 `f9f074eb81832adcb0692a12d3a9cfc1aca77b22c59ab2026b22fe1f15908ec6`;
    `cmp` pre/post с run-005: exit 0/0.
- Семантическая проверка кандидата: `verify_step9.py` **49/49 PASS** —
  `logs/verify-step9.log` sha256 `65f7cc3af8fcc9fab43e50ccf7e6e4d7001ec0a14917ecd1f8afbd6a4dea7623`
  (первый запуск 47/49 из-за двух ошибочных проверок самого скрипта, не
  кандидата, сохранён как `logs/verify-step9-first-failed.log`
  sha256 `0dd70e81094ae79a9680a55e4d31b4d2e8d4adf835f5e5d4e7f03d8bcada7bea`).
- Внешний `opt -passes=verify` (абсолютный opt кита, `LD_LIBRARY_PATH`
  зафиксирован в логах): pre exit 0 (`logs/probe-optverify-pre.log`
  sha256 `7602501c07500759dcef42e9303fef5d0cc21bd79480a4d9b2caf09fe8b83749`),
  post exit 0 (`logs/probe-optverify-post.log`
  sha256 `bcbb31bbd8f7694d4ec724b3ddbdf53cb20def5c95abc6dc643d61889803febd`).
- Совместимость: `logs/compat-step9.log` PASS (vs HEAD `23aae832…`),
  `logs/task-start-compat-step9.log` PASS (от `a35bd10c…`, 8 коммитов,
  291 tracked-путей только под `.pdca/`, ignored входы step9 — 61).

## Точные команды (run-005/006, argv дословно в логах)

- Извлечённые инструменты кита (без PATH/`llvm-config` системы):
  `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu $HOME/.local/llvm-14/usr/lib/llvm-14/bin/llvm-config …`
  (version `14.0.0`, includedir/libdir под `~/.local/llvm-14/usr/lib/llvm-14`).
- Сборка: `/usr/bin/g++ -O0 -g0 <cxxflags без -std> -std=c++20 -I<includedir>
  src/gen.cpp -o <binary> -L<libdir> -lLLVM-14 -Wl,-rpath,<L/lib>:<…/x86_64-linux-gnu>`
  (полный argv — в каждом run-логе, секция command records).
- Запуск генератора: `<binary> ir/pre-lowering.ll ir/post-lowering.ll`
  при **unset** `LD_LIBRARY_PATH` (rpath baked; в логе отмечено отдельно).
  Генератор сам делает `verifyModule` до/после и печатает маркеры в stdout.
- Target/version в снимках: `target triple = "x86_64-pc-linux-gnu"`,
  datalayout x86_64 (pre:3-4, post:3-4); g++ 11.4.0 (run-логи).

## Что построил генератор (pre-lowering, наблюдаемо)

В `src/gen.cpp` нет `co_await/co_yield/co_return`, нет входа Clang-IR и нет
рукописного автомата: тело одной функции `@suspend_read(i32 %0, i8* %1, i8* %2)`
собирается вызовами IRBuilder (`CreateCall` intrinsics и adapter-вызовов,
`createCoro*LegacyPass` для lowering). В pre-снимке:

- ABI — switched-resume: `coro.id` (pre:55), протокол `coro.alloc` (pre:56)
  с ветвлением alloc/begin, `coro.size.i32` (pre:60), `@malloc` (pre:62),
  `coro.begin(token %id, %mem.phi)` (pre:67) возвращает handle `%hdl`.
- Значение через suspend: `%expected = add i32 %0, 41` (pre:68) вычислено
  **до** `coro.save` (pre:69), подачи `@adapter_submit_read(%1,%2)` (pre:70)
  и `coro.suspend(token %save, i1 false)` (pre:81); после resume-ветви
  `resume.after_suspend` (pre:87) оно используется как
  `%expected.byte = trunc i32 %expected to i8` (pre:99) в сравнении с
  первой скопированной байтой из записи операции (pre:98-100).
- Ветви suspend: default → `suspend.exit`, `0` → resume, `1` → cleanup
  (pre:82-85); финальный suspend `token none, i1 true` (pre:107) с
  trap на resume-ветви; submit-rejected путь отдельно вызывает adapter
  cleanup/publish/store-false и идёт сразу в финальный suspend (pre:74-78).
- Caller-side хелперы в том же модуле: `@adapter_coro_done` вызывает
  `coro.done` (pre:130-133), `@adapter_resume_or_destroy` вызывает
  `coro.resume` / `coro.destroy` по флагу (pre:136-147).
- Cleanup-блок формы: `coro.free(token %id, %hdl)` (pre:117) + условный
  `@free` только ненулевого блока (pre:118-123), `coro.end(ptr,i1)`
  (LLVM 14: два аргумента, возвращает i1) в `suspend.exit` (pre:126).

## Что сделал lowering (post-lowering, наблюдаемо) — и что осталось генератору

Post-снимок отличается от pre не оформлением, а выносом тел:

- Frame создан lowering'ом: `%suspend_read.Frame = type { void (Frame*)*,
  void (Frame*)*, i8*, i8*, i32, i1 }` (post:6), `@suspend_read.resumers`
  (post:8); функции `@suspend_read.resume` (post:139),
  `@suspend_read.destroy` (post:225), `@suspend_read.cleanup` (post:321)
  с `dereferenceable(40)`; атрибут presplit с ramp снят.
- Ramp (`@suspend_read`, post:57-96): размер свёрнут в константу 40
  (`zext i32 40`, post:59), `@malloc(40)` (post:60) — **это выделение
  генератора/адаптерной стороны осталось в ramp**, lowering его не убрал
  (allocation elision не наблюдается: malloc/free в post присутствуют).
  Ramp только инициализирует frame (указатели resume/destroy-or-cleanup,
  post:62-66), spill'ит аргументы в слоты frame: `%2`→slot3 (post:67-68),
  `%1`→slot2 (post:69-70), `%0`→slot4 (post:71-72), начальное состояние
  slot5=false (post:74-75), затем reload'ит op/buf для подачи (post:76-80).
- Состояние, сохраняемое LLVM: именно spill/reload слотов 2/3/4 при
  переходе через suspend. В resume-функции значение восстанавливается не
  как сохранённый `%expected`, а **rematerialize**: reload seed из slot4
  (post:172-173) → `%expected5 = add i32 %.reload, 41` (post:174) →
  `trunc … to i8` (post:177) → сравнение с copied first byte (post:176,178).
  Те же reload/rematerialize копии есть в outlined destroy/cleanup телах
  (post:258-264, 354-360) — это копии тел от split, а не второй источник
  истины.
- Финальный suspend в resume превращён в store `null` в ResumeFn-слот
  (post:188-189) + уход в cleanup/suspend.exit (post:199-202): resume после
  final suspend как путь отсутствует.
- Хелперы lowered: `coro.done` стал load первого поля frame и сравнением
  с null (post:98-104); `coro.resume/destroy` стали косвенными fastcc
  вызовами через указатели в первых двух полях frame (post:106-128).
  Это и есть наблюдаемая реализация resume/destroy для выбранного ABI
  в пределах этого модуля; прямой devirt-триггер добавлен lowering'ом
  (`@coro.devirt.trigger`, post:134).
- Освобождение: `dyn.free` в resume/destroy телах вызывает `@free` блока
  frame (post:212, 302) — это генераторная форма `coro.free` + условный
  free из pre (pre:117-123), перенесённая lowering'ом в outlined тела;
  в cleanup-функции вызов `@free(null)` (post:398) — буквально та форма,
  что напечатал lowering для этого пути, и она не трактуется здесь как
  освобождение живого блока.

## Разделение ответственности (явно)

| Забота | Генератор/адаптер (форма в pre) | Lowering (наблюдаемо в post) |
|---|---|---|
| Выделение frame | `coro.alloc` → `coro.size` → `@malloc(size)` (pre:56-62) | размер свёрнут в 40, malloc остался в ramp (post:59-60); elision нет |
| Layout и spill живого через suspend | объявлено порядком определений/использований (pre:68→99) | frame-тип, слоты 2/3/4, reload + rematerialize expected (post:6,67-72,172-177) |
| Suspend/resume/destroy точки | `coro.save/suspend` ×2, ветвление switch (pre:81-111) | ramp/resume/destroy/cleanup функции, resumers-константа, null-ResumeFn при final (post:8,139,188-202,225,321) |
| Освобождение frame | `coro.free` + условный `@free` (pre:117-123) | перенесено в dyn.free outlined тел (post:212,302; cleanup-путь post:398) |
| Request/buffer/outcome | только вызовы `@adapter_*` (pre:70,75-77,98,103); линкуется/исполняется не здесь | lowering этих вызовов не меняет по смыслу; тел adapter нет ни в pre, ни в post |
| Done/resume/destroy со стороны вызывающего | хелперы с intrinsics (pre:130-147) | load-null проверка и косвенные fastcc вызовы (post:98-128) |

Граница шага сохранена: сгенерированная корутина не исполнялась, native
object не строился, libuv не линкуется; adapter-вызовы — декларации.
Исполнение, повторные resume, handoff в обоих порядках, native object,
O0/O2 и замеры остаются остатком #104 (не заявляются этим наблюдением).

## Негативный контроль lowering (пробы, сохранены)

- Run-004 генератора с каноническими `.p0i8`-именами `coro.begin/free`:
  verifier PASS, но в post ramp остался presplit с `coro.suspend`
  и без `@suspend_read.resume` (`probes/run-004/post-lowering.ll`) —
  это и есть no-op-подобный исход, который шаг отличает от настоящего
  lowering. С plain-именами тот же модуль сплитится (probe-v1plain PASS +
  runs 005/006). Пробы textbook/opt (`logs/probe-textbook*.log`,
  `probe-v2-*.log`, `probe-opt1.log`) зафиксировали, что учебные формы
  сплитятся тем же набором pass'ов, а разница именно в именах intrinsics,
  не в pass pipeline. Все упавшие build/run логи 001-004 сохранены.

## Происхождение временного debug-скрипта

`step9/debug_anchor.py` (688 bytes, sha256
`d21070cf5af4c16f45e7f5420c4b35d7c58582a1d5e0dead9a19a6c3d838a219`) был
временным одноразовым скриптом проверки якоря Steps-строки статуса после
падения assert в `open_status.py`; его вывод тогда был `True` (якорь в
статусе присутствовал — ошибкой была строка самого скрипта). В этом
диспетче packaging файл удалён; других путей не удалялось. Кандидат,
IR и логи этим не затронуты (скрипт не входил в кандидат).
