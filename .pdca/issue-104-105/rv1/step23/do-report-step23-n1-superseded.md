# DO report — Step 23 (104-O4, 104-E5)

Статус: кандидат заморожен при n=1 (pending primary attestation +
CHECK). Это DO-результат, не вердикт (вердикт принадлежит CHECK).
Язык диалога — русский; критерии и PLAN — дословно по
`plan-step23-boundary.md` sha256
`78ffc47f1a3b102012f530aef86ecb36c3e2faa6e0978eeda632ee64475076ed`.
Полный кандидат: `final-report-104.md` sha256
`614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9`.

## Что сделано

Один итоговый документальный отчёт #104 по критериям `104-O4` и
`104-E5` из boundary PLAN шага 23. Новых сборок, запусков продукта,
провизионинга и изменений кода нет; все числа пересчитаны из
принятых артефактов шагов 6, 9, 11–22 и оригиналов
`check-receipt-step1-ready.md` / `scout-issue-104.md` /
`scout-issue-105.md`.

- **104-O4 (ABI/storage для неизвестной цели).** Отчёт фиксирует
  callee-allocated frame: вызывающий передаёт только `(seed, op, buf)`
  и указатель функции; выбранный ramp сам выполняет
  `coro.alloc` → `coro.size` собственной цели → `malloc` →
  `coro.begin` (40 B small / 72 B large, alignment 8 B). В
  проверенной конфигурации косвенный вход (`callq *%reg`, runtime-
  адрес ramp подтверждён) не меняет сигнатуру, не добавляет
  аллокаций (1.000000 frame alloc/read и 40/72 B во всех 8 ячейках
  шага 17) и не добавляет второго уровня для resume (ResumeFn уже
  косвенный через слот кадра). Сравнение выполнено только внутри
  одной цели и одного уровня оптимизации. Sync C ABI шага 22
  (`sync_kernel_batch`, native-only медианы при n=4096: O0 11722 /
  O2 5872 нс/batch) отделена от coroutine ABI; загрузка из CLR,
  P/Invoke timing и GC не заявляются.
- **104-E5 (scoped GO/NO-GO).** Отчёт даёт явную scoped
  рекомендацию: **GO** для следующего прототипа и проектирования
  backend в проверенной оболочке; **NO-GO** для production backend
  и production calling convention. Блокеры B1–B5 (static checker,
  выбор storage-схемы, allocation failure/alignment >8 B, stack
  upper bounds, поддерживаемый toolchain/JDK) отделены от рисков
  R1–R8. Оценка интеграции — **39–76 человеко-дней** таблицей по
  строкам с суммой, допущениями и исключениями (#105, scheduler/
  Task library/GC, иные платформы исключены); оценка помечена как
  оценка, а не замер или срок.
- **Limits сохранены и исправлены.** Тайминг шага 18 — только
  описательный (hook без I/O, timer floor 21 нс, квант ≈11 нс,
  фиксированный порядок и межпроцессные эпизоды; causal-эффекты
  direct/indirect и O0/O2 не атрибутированы). Native stack шага 19
  — covered-значения плюс `UNKNOWN_malloc`/`UNKNOWN_free` без
  верхней границы, не worst case. Аллокационные нули шага 20 —
  только в PLT-охвате окон `ITER_BEGIN…ITER_COMPLETE`
  O0/direct/small. Формулировка шага 21 исправлена: неизмеренное
  время реального чтения не равно измеренному нулю и не доказано
  ненулевым. Наблюдаемые lifetimes отделены от статических
  инвариантов checker OWN-I1…I10, которые не реализованы.

## Карта покрытия и остаток

Отчёт содержит карту всех исходных требований #104 (standalone
эксперимент, acceptance evidence, O0/O2 + direct/indirect, stack,
handoff, sync baseline) с точными принятыми свидетельствами и
числами. Остаток помечен без вердикта CHECK: реальный immediate
`rc<0` от `uv_fs_read` (исполнена только injection), гонка/поздняя
отмена через сгенерированную корутину, allocation failure, alignment
>8 B, caller-allocated frame descriptor, upper bounds stack,
causal timing, полное время реального чтения, static checker.
Отдельный gate-вывод по полному оригиналу #104 принадлежит CHECK;
принятие настоящего отчёта само по себе #105 не открывает.

## Доказательства (все логи под evidence_root шага 23)

- `verify_step23.py`: exit 0, **108/108 PASS**
  (`logs/verify-step23.log` sha256
  `c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12`;
  пины принятых артефактов, числа отчёта против наблюдений шагов
  6/9/11–22, исправленная формулировка шага 21, арифметика оценки
  39–76, scoped GO/NO-GO, разделение sync/coroutine ABI). Первый
  проход 106/108 сохранён как `logs/verify-step23-first-failed.log`
  sha256 `aae51526c7c71f50606433e155408e67bf4e75d9f8220cdd749aca827962360b`
  (две ошибочные строки ожиданий самого verifier; кандидат не
  менялся).
- `collect_compat23.py`: exit 0 PASS vs HEAD
  `fa6f3bc5081a648d5a9d67354935e2670a499ba0` (tracked-изменение
  только `.pdca/status/issue-104-105.md`;
  `logs/compat-step23.log` sha256
  `9b54c44477a865e39c49f252a0967c3ed0c06ea54ac89585e6149106179bfddf`)
  и кумулятивно от task-start `a35bd10c25993937e578e981adc92c2c908fc7a4`
  (22 коммита, 964 tracked-пути дельты, все под `.pdca/`;
  `logs/task-start-compat-step23.log` sha256
  `07995a34680a02d4cdfc75e95ae20b110541e32145acf45cfab2da9455763eb5`);
  backward-compatible, production/normal-build/существующие тесты
  не тронуты и не перезапускались.

## Git и граница

HEAD `fa6f3bc5081a648d5a9d67354935e2670a499ba0` на
`experiment/104-105-native-async` не менялся; коммита до
независимого CHECK нет, push/PR/fetch/публикации нет. Изменён
только status (+ignored файлы шага 23 под `.pdca/`). Кандидат
заморожен этим отчётом; после freeze-записи status копируется в
designated external path, пара возвращается драйверу для свежей
primary attestation, ready receipt до неё не выпускается.
