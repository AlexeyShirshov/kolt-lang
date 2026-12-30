# DO report — Step 23 corrective n=2 (104-O4, 104-E5)

Статус: исправленный кандидат заморожен при n=2 (pending primary
attestation + recheck CHECK). Это DO-результат, не вердикт
(вердикт принадлежит CHECK). Язык диалога — русский; критерии и
PLAN — дословно по `plan-step23-boundary.md` sha256
`78ffc47f1a3b102012f530aef86ecb36c3e2faa6e0978eeda632ee64475076ed`.
Исправленный кандидат: `final-report-104.md` sha256
`d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8`;
снимок n=1 сохранён как `final-report-104-n1-superseded.md` sha256
`614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9`.

## Provenance и история дефектов (проверено до коррекции)

CHECK r1 (`ses_d47b962c1ffesih9R5a2mPF7sb`, припинен дословно:
`check-report-step23-r1.md` sha256
`b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19`)
при `N=23/r=1/n=1/3` отклонил шаг и полный gate #104 по двум
существенным находкам; маршрут CHECK → DO, содержательная
коррекция отчёта без новых прогонов.

- `104-O4/outlined-cleanup-attribution` — **первое возникновение
  на шаге 23, fix 1**. Стабильный ключ шага 17
  `104-INDIRECT-MATRIX-3/retained-state-attribution` отличен:
  первое возникновение там, fix 1 при n=2, рецидив опровергнут
  recheck'ом; unsupported cleanup-merge language была вторичной
  формулировкой той коррекции, а не этим стабильным ключом.
  Same-key recurrence для шага 23 не подтверждено (grep по status
  до записи: оба ключа шага 23 — 0 вхождений), hold по base не
  требуется и не применяется как waiver.
- `104-E5/terminal-destroy-guard` (также `104-ST4`) — **первое
  возникновение на шаге 23, fix 1**; прежнего исправления нет.

Исходящая попытка n=1 зафиксирована, коррекция стартовала с
продвижением n=1→2/3 (`N`/`r` без изменений). Снимки n=1
сохранены: отчёт (выше), `do-report-step23-n1-superseded.md`
sha256 `9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594`,
`logs/verify-step23-n1.log` sha256
`c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12`;
ready receipt n=1 и pending-пакет n=1 сохранены без изменений.

## Что исправлено (только отчёт; принятые факты, без новых прогонов)

- **Cleanup/destroy attribution (104-O4).** Удалено утверждение,
  что отдельная `.cleanup` освобождает живой кадр, и снято
  «слияние тел» для O2. Теперь: освобождение блока наблюдаемо в
  destroy-пути — `dyn.free`→`@free(block)` (post:212, 302, шаг 9);
  отдельная outlined `.cleanup` вызывает `@free(null)` (post:398)
  и живым блоком не освобождает. При O2 отдельного тела
  `.cleanup` нет как символа и `.destroy` упрощён, но механизм
  отсутствия (слияние/elision/иное решение lowering) не
  устанавливается; allocation elision кадра нет. Sweep по
  повторяющимся местам: таблица точек входа, раздел storage,
  allocation elision, native handoff и матрица покрытия.
- **Terminal destroy guard (104-E5/ST4).** Снята безусловная
  формулировка «нет destroy при `yield_confirmed=false`» и
  утверждение, что адаптер выполняет инвариант в таком виде на
  исполненных путях. Теперь разделены модель и runtime: запрет
  входа — в активный или ещё не подтверждённый **pending** frame
  (включая `yield_confirmed=false` у pending frame); на
  reject-пути шага 12 ramp вернул `done=1` при
  `yield_confirmed=0` (final suspend обнулил ResumeFn, pending
  yield не возникал), после чего тот же кадр уничтожен ровно
  один раз без callback/resume (seq 12–15) — это переход
  завершённого кадра `completed → destroyed` в модели шага 6, а
  не вход в suspended frame. Будущий checker обязан нести это
  pending/completed различение; static checker по-прежнему не
  реализован. Traces/map/handoff приведены к той же формулировке;
  runtime-дефекта трасса не показывает.

Остальные выводы отчёта (callee-allocated storage 40/72 B align 8,
1 alloc/read при indirect в проверенной конфигурации, timing без
causal attribution, stack UNKNOWN без upper bounds, PLT-охват
шага 20, исправленная формулировка шага 21, native-only baseline
шага 22, scoped GO/NO-GO, оценка 39–76 человеко-дней) не менялись
по существу. Код, IR, объекты и сырые логи не трогались; новых
прогонов нет. #104 gate остаётся unresolved до нового
независимого CHECK обоих scopes; #105 не открыт.

## Доказательства

- `verify_step23.py` (обновлён corrective-проверками): exit 0,
  **117/117 PASS** (`logs/verify-step23.log` sha256
  `cbc0831f544ddb36e51d6d491aa24dd3a34d887b327359b6da05b5bd0edfb0ac`;
  прежние 108 проверок чисел/пинов + отсутствие merger/cleanup-free/
  unqualified-guard формулировок и наличие `free(null)`, `dyn.free`,
  `done=1`/`yield_confirmed=0`, `completed → destroyed`).
- Compat-логи n=1 сохранены и остаются основанием на том же
  HEAD/tracked-diff базисе (перезапуск не требуется: tracked
  изменение по-прежнему только status, что verifier перепроверил
  при n=2): `logs/compat-step23.log` sha256
  `9b54c44477a865e39c49f252a0967c3ed0c06ea54ac89585e6149106179bfddf`,
  `logs/task-start-compat-step23.log` sha256
  `07995a34680a02d4cdfc75e95ae20b110541e32145acf45cfab2da9455763eb5`
  (22 коммита, 964 tracked-пути дельты только `.pdca/`).

## Git и граница

HEAD `fa6f3bc5081a648d5a9d67354935e2670a499ba0` не менялся;
коммита до независимого recheck нет, push/PR/fetch/публикации нет.
После corrective freeze status копируется в designated external
path; пара возвращается драйверу для свежей primary attestation;
ready recheck receipt до неё не выпускается.
