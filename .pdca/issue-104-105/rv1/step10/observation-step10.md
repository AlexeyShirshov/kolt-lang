# Observation — Step 10 candidate-bound (104-NATIVE-OBJ-1..3)

Документ привязан к замороженному кандидату шага 10 и объясняет, что именно
показывает фактический объект, выпущенный из принятого post-lowering модуля,
а что в него не входит. Вердикт не выносится (принадлежит CHECK); здесь —
только наблюдаемые факты с привязкой к строкам IR, командам, выходам и хешам.

## Идентичность кандидата (перепроверено перед упаковкой)

- Входной IR (принятый шаг 9, без изменений):
  `.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll` (17868 bytes)
  sha256 `7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df`.
  Исходный генератор шага 9 `step9/src/gen.cpp` sha256
  `8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3` —
  не редактировался (проверено в `verify-step10.log`).
- Кандидатный объект (доступный CHECK, малый):
  `.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o` (3624 bytes)
  sha256 `c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9`.
- Формальные прогоны эмиссии (одинаковый объект, повтор подтверждён cmp):
  - `step10-run-001` → `obj/run-001/suspend_read_104.o`, llc exit 0 —
    `logs/run-step10-run-001.log` sha256 `c945a72f02530c902b5ef9566ab0311025dbc0c4f281541d7371a229ef3fc90c`.
  - `step10-run-002` → `obj/run-002/suspend_read_104.o`, llc exit 0 —
    `logs/run-step10-run-002.log` sha256 `cf36e23694c46d42b6f2a3a3f0566e27d677c0f406bcdc046502c09ac94872ce`;
    `cmp` run-001/run-002 exit 0.
  - `step10-run-003` → кандидатный `obj/suspend_read_104.o`, llc exit 0 —
    `logs/run-step10-run-003.log` sha256 `fe9a9fe84d3a6cd0bc81d1d1cf5258f2779100c9bb78260b596118a2bb2810fc`;
    `cmp` с run-001 и run-002 exit 0/0 (байты объекта идентичны во всех трёх).
  Каждый run-лог фиксирует входной sha256, версию кита, точный argv `llc`,
  exit codes всех инспекционных инструментов и RESULT=PASS; линковки и
  исполнения объекта не было ни в одном прогоне.
- Семантическая проверка кандидата: `verify_step10.py` **56/56 PASS** —
  `logs/verify-step10.log` sha256 `b713cfa39059acc1bf29405c2b95ca53bb0b6b1f93df4564c06c8338e07e0861`.
  Первый запуск верификатора 51/56 из-за двух ошибок самого скрипта
  (офсет данных секций ELF и regex строки `define i8* @suspend_read`)
  сохранён как `logs/verify-step10-first-failed.log` sha256
  `7b8c95321b57cbbdeaf4f400c553a4b02edef3e07a1ab042e481c1ceb7dadca0`;
  кандидат и объект при этом не менялись (sha256 выше неизменны).
- Проба на pre-lowering входе (вне кандидата, сохранена):
  `probe_pre_object.py` → `logs/probe-pre-lowering-object.log` sha256
  `5b8e70791d0e5382e530be0419af87f82464695607833cf4d72ac9e7b0428c8a`:
  тот же рецепт `llc` на принятом pre-lowering IR завершился
  `llc_exit=-11` (SIGSEGV в X86 DAG->DAG Instruction Selection на
  `@suspend_read`) и объекта не произвёл — см. «Негативный контроль» ниже.
- Совместимость: `logs/compat-step10.log` sha256
  `39347d678d18cf3e95e4d06ff58f29039266fb7871b6ad13f1d02ecfd578a0c9` PASS
  (vs HEAD `bea13d7e8…`); `logs/task-start-compat-step10.log` sha256
  `19fe28f3146b0f648c6c6e1eb5997fa7bc9bfc8fec23b05521e10391ba7f7b8c` PASS
  (от `a35bd10c…`, 9 коммитов, 367 tracked-путей только под `.pdca/`,
  ignored входы step10 на момент записи — 14).

## Точный рецепт (run-001..003, argv дословно в логах)

- Извлечённые инструменты кита (без PATH/`llvm-config` системы), где
  `L=$HOME/.local/llvm-14/usr/lib/llvm-14`:
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu $L/bin/llc …`
  (в логах значение целиком: `…/usr/lib/llvm-14/lib:…/usr/lib/x86_64-linux-gnu`).
  Закреплённый пакет `1:14.0.0-1ubuntu1.1`; `llvm-config --version` = `14.0.0`,
  `llc --version` первая строка `Ubuntu LLVM version 14.0.0`,
  default target `x86_64-pc-linux-gnu`; хост `uname -m` = `x86_64`.
- Эмиссия (единственная команда выпуска):
  `$L/bin/llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0 .pdca/issue-104-105/rv1/step9/ir/post-lowering.ll -o <out.o>`
  exit 0 во всех трёх прогонах. Выбор `-O0`/`pic` — зафиксированный рецепт
  этого шага; он записан в argv каждого лога и не подменяется между прогонами.
- Инспекция фактического объекта теми же китовыми инструментами
  (`llvm-nm -g --defined-only`, `llvm-nm -u`, `llvm-nm -S`,
  `llvm-readobj --file-headers/--sections/--symbols/--relocations`,
  `llvm-objdump -d`, `llvm-size`), каждый exit 0, полные выходы — в run-логах.
- Context7 перед использованием CLI: resolve-library-id → `/llvm/llvm-project`;
  query-docs (version `14`) вернул формы `llc -filetype=obj`,
  `llvm-nm --defined-only/-u`, `llvm-readobj --symbols/--relocations`.
  Все флаги дополнительно подтверждены фактическими exit 0 закреплённого кита.

## Что внутри объекта (наблюдаемо, привязка к принятому IR)

- ELF-заголовок (парсится независимо из байтов объекта в
  `verify-step10.log`): ELF64, little-endian, OS/ABI SystemV,
  `Type: Relocatable (0x1)`, `Machine: EM_X86_64 (0x3E)`, program headers нет.
  Секции: `.text` 1047 bytes, `.data.rel.ro` 24 bytes, `.eh_frame` 208 bytes,
  `.symtab`, релокационные `.rela.text` (552 = 23 записи × 24) и др. — всего 10.
- Определённые глобальные символы (`llvm-nm -g --defined-only`, T) — ровно те,
  что `define` без `internal` в принятом post IR (post:57, 98, 106):
  `suspend_read` (addr 0x0, size 0xc7=199), `adapter_coro_done` (0xd0, 10),
  `adapter_resume_or_destroy` (0xe0, 39).
- Определённые локальные символы (t) — ровно outlined тела lowering
  (post:139, 225, 321): `suspend_read.resume` (0x120, 227),
  `suspend_read.destroy` (0x210, 262), `suspend_read.cleanup` (0x320, 247).
  Именно эти адреса стоят в релокациях таблицы resumers ниже.
- Таблица resumers: приватная константа `@suspend_read.resumers` (post:8,
  3 указателя) легла в `.data.rel.ro` (24 bytes) с тремя
  `R_X86_64_64 .text` релокациями на 0x120/0x210/0x320 — то есть на
  `.resume`/`.destroy`/`.cleanup` соответственно. Символ самой таблицы
  приватный и в глобальные не выходит; данные на месте и связаны релокациями.
- Неопределённые символы (`llvm-nm -u`, U) — ровно 9 объявлений post IR,
  тел которых в модуле нет (post:39, 41, 43, 45, 47, 49, 51, 53, 55):
  `malloc`, `free`, `adapter_submit_read`, `adapter_cleanup_request_once`,
  `adapter_publish_submit_rejected`, `adapter_outcome_tag`,
  `adapter_outcome_count`, `adapter_copied_first_byte`,
  `adapter_store_result_valid`.
  Все 23 релокации `.rela.text` имеют тип `R_X86_64_PLT32` и цели ровно из
  этого множества (malloc×1, submit×1, cleanup×1, publish×1, store×7,
  tag×3, count×3, copied×3, free×3). Неразрешённые внешние символы в
  relocatable object — ожидаемый остаток линковки; ни один `adapter_*`
  из этого списка не выдаётся за реализованный: тел у них в объекте нет,
  есть только PLT32-ссылки. Определённые `adapter_coro_done` /
  `adapter_resume_or_destroy` — не адаптерные операции libuv, а два
  хелпера, определённые в самом post IR (post:98-128) и lowered в
  load-null проверку и косвенные вызовы через слоты frame.
- Машинный код (`llvm-objdump -d` в run-логах) привязан к формам post IR:
  - ramp `suspend_read`: `movl $40, %eax` перед вызовом с релокацией
    `R_X86_64_PLT32 malloc` (константа 40 из `zext i32 40`, post:59-60);
    `lea` на `.resume`, выбор `.destroy`/`.cleanup` через `cmovne`
    (select post:64), stores в слоты frame по смещениям 0/8/24/16/32/36
    (resume, destroy-or-cleanup, buf slot3, op slot2, seed slot4, init slot5 —
    post:62-75); reload op/buf и вызов submit (PLT32
    `adapter_submit_read`, post:76-80); ветвь rejected вызывает
    cleanup/publish/store-false (post:87-89) и обнуляет ResumeFn.
  - `adapter_coro_done`: `movq (%rdi), %rax; testq %rax, %rax; sete` —
    lowered форма load первого поля и сравнения с null (post:98-104).
  - `adapter_resume_or_destroy`: тест флага и косвенные
    `callq *(%rax)` (слот resume) / `callq *8(%rax)` (слот destroy) —
    lowered форма helper'а (post:106-128).
  - `suspend_read.resume`: reload seed `movl 32(%rax), %eax` (slot4),
    `addl $41, %eax` (rematerialize `%expected5`, post:172-174), вызовы
    tag/count/copied-first-byte через PLT32, сравнение байта, затем
    store_result_valid (post:159-181); final-suspend обнуление ResumeFn
    (post:188-189) видно как стор нуля в слот 0 перед cleanup-путём.
  - Стековая обвязка `-O0` (home-слоты под `%rsp` в ramp/resume) — форма
    кодогенерации именно при записанном `-O0`; семантические привязки выше
    (константы 40/+41, смещения слотов, PLT32-цели) от неё не зависят.

## Разделение ответственности (явно)

| Забота | В объекте есть (defined) | Осталось адаптеру/линковке (undefined) |
|---|---|---|
| Точки входа корутины | `suspend_read`, локальные `.resume/.destroy/.cleanup`, resumers в `.data.rel.ro` | — |
| Caller-side хелперы | `adapter_coro_done`, `adapter_resume_or_destroy` (определения из post IR) | — |
| Подача/исход/валидация | только PLT32-вызовы | `adapter_submit_read`, `adapter_cleanup_request_once`, `adapter_publish_submit_rejected`, `adapter_outcome_tag/count`, `adapter_copied_first_byte`, `adapter_store_result_valid` |
| Выделение/освобождение frame | вызовы `malloc`/`free` как PLT32-ссылки (ramp/dyn.free формы post IR) | сами `malloc`/`free` — libc, на момент линковки |

Граница шага сохранена: объект не линкуется, сгенерированная корутина не
исполняется, libuv в объекте отсутствует (ни одного `uv_*` символа;
`adapter_*` — декларации независимого интерфейса, не libuv-линковка).
Исполнение, фактический resume с сохранённым значением, оба порядка
native handoff, линковка с реальным адаптером, O0/O2-сравнения, замеры
и sync baseline остаются остатком #104 (не заявляются этим наблюдением).

## Негативный контроль входа (проба, сохранена)

Тот же `llc`-рецепт на принятом **pre**-lowering IR (sha256
`9981efbd…18e`, presplit-форма с `coro.suspend`-интринсиками lowering'а
шага 9 ещё не применённым) не выпускает объекта: exit `-11`, дамп стека в
`logs/probe-pre-lowering-object.log` обрывается в X86 DAG->DAG на
`@suspend_read`, файла `probes/pre-lowering.o` не существует
(`probe_object_exists=False`). Это различает вход кандидата именно как
принятый post-lowering модуль: outlined `.resume/.destroy/.cleanup`
появляются в объекте только из lowered-формы, а не из pre-формы,
переименованного IR или smoke-объекта. Падение пробы — ограничение
`llc` на не-lowered coroutine intrinsic'ах в этом ките, а не дефект
кандидата (его три формальных прогона — exit 0, объект побайтно
воспроизводим).
