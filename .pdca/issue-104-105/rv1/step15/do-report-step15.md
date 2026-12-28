# DO report — Step 15 (104-H1..H3), candidate frozen pending attestation

Исполнитель: fresh sole writer `ses_d485fe828ffeRUGDlewkpEtd56` (DO, cheap tier),
manual, без elected adapters. Цикл: **N=15/r=1/n=1/3**, contract rv1.
Pre-write подтверждение: `git rev-parse --show-toplevel` =
`/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
`experiment/104-105-native-async`, HEAD
`508c91a52389efb1ba2b86767f08878df860b7b4` (принятый шаг 14 закрыт
N=14/r=1/n=1/3), дерево — только модифицированный status (boundary шага 15).
Открыто против primary-attested boundary-пары sha256
`9637815241f2261b84e3bbfcd9e0286d861eb34be7ad7ba59b24bb7687f97b34`
(cmp exit 0, 530271/530271; лог
`../logs/external-checkpoint-copy-boundary-step15.log`). ACT-авторизация
N=14→N=15 уже записана исходящим writer'ом; этот dispatch открыл только
шаг 15 (N=15/r=1/n=1).

## Замороженный кандидат

- `step15/src/host.cpp` sha256
  `d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4` —
  successor принятого host шага 14 (шаг 14 host не редактировался):
  определения семи внешних `adapter_*` принятого объекта шага 10 поверх
  реального libuv; реальные пути success (шаг 11), injected immediate
  submit-reject (шаг 12), реальной async callback-ошибки (шаг 13) и
  реальной отмены принятого чтения (шаг 14) сохранены в том же бинаре
  как контроли. Новый native test hook (`publish_hook_outcome` +
  `resume_hook_frame_once` claim-guard): в hook-режимах
  `adapter_submit_read` НЕ вызывает `uv_fs_read` (source=HOOK,
  libuv_called=0, read callback не существует) и возвращает ramp
  acceptance 0; hook публикует ровно один исход (tag=1, count=15,
  first_byte='h', payload `hook-step15-ok\n` в записи операции) либо
  (before) после фактического возврата ramp (`done=false` — точка, где
  вызывающая сторона узнаёт о yield), но ДО записи хостом
  `yield_confirmed` — без resume в неподтверждённый frame, с повторной
  перепроверкой в точке подтверждения (lost-wakeup guard), либо
  (after) после подтверждения, через 0ms `uv_timer`: frame удерживается
  приостановленным в записи операции через итерацию uv_run до
  timer-callback, публикующего исход и claim-ящего единственный
  переход. В каждом запуске сгенерированное продолжение потребляет
  исход после ровно одного resume той же frame (validate.success:
  tag/count/first getters внутри resume, store true), destroy ровно
  один раз, loop чисто. Payload hook ('h') намеренно отличается от
  первого байта fixture ('l'): store=true не может быть чтением файла.
  Реальные open/close вокруг hook-запусков — настоящие fs-операции,
  но не завершение чтения; hook-события помечены HOOK везде.
- `step15/build/run-001|002|003/host` — 57240 bytes каждый, sha256
  `5239905229f007e8a2be3b6506dff14ef8e2e6128e9ce030fcaff47607155342`
  (байт-идентичны; линковка `g++ -std=c++20 -O2 -Wall -Wextra -Werror`
  с принятым `step10/obj/suspend_read_104.o` и `-luv`) + fixture
  `input.txt` (`libuv-host-step2-ok\n`, 20 bytes) и каталог
  `inputdir/` каждого прогона.
- `observation-step15.md` sha256
  `f104105e55356602a464fc053269d2bb4a7d650a5ff595dd3fcaf24a6b224049` —
  кандидат-связанное наблюдение: фактические generated entry points
  (ramp/`adapter_coro_done`/`adapter_resume_or_destroy`/resume/destroy/
  cleanup с привязкой к строкам принятого post-IR), владение frame,
  две точки yield (фактический return vs host acknowledgement),
  loop-owner и loop-affine операции, оба порядка с seq-трассами,
  no-re-entry/lost-wakeup аргументы, hook-vs-real-I/O разделение,
  переиспользование в #105.

## Выполненные действия и свидетельства (exit + числа + логи)

- Context7 (`/libuv/libuv`) перед новым API: `uv_timer_start` с
  timeout=0 срабатывает на следующей итерации loop; `uv_close` —
  close_cb асинхронно, обязателен перед освобождением памяти;
  `uv_loop_close` требует закрытых handles (иначе UV_EBUSY). Timer
  start/callback/close-request/close учтены в after-трассе.
- Формальные прогоны `run_host.py` (каждый: свежая линковка принятого
  объекта + ШЕСТЬ вызовов того же бинаря, timeout 30s):
  - `logs/run-step15-run-001.log` sha256
    `fd524ae0ab03807ecebfcca204386fc581eaf84f379c1e8f49f6fef47c895b02` —
    build exit 0; hook-before exit 0 `OK_HOOK_BEFORE_YIELD_FROM_GENERATED`
    (seed=63; submit rc=0 HOOK/libuv_called=0; return done=0 →
    hook_outcome_published yield_confirmed_at_publish=0/resume=0 →
    yield_confirmed → hook_yield_recheck found=1 → ровно один resume
    того же handle, tag=1/count=15/first=104/store=true внутри resume →
    destroy 1 → close clean; read callback 0, READ_N=-1, READ_HEX empty,
    hook payload hex ≠ fixture hex);
    hook-after exit 0 `OK_HOOK_AFTER_YIELD_FROM_GENERATED` (seed=63;
    yield_confirmed → timer_started(rc=0,resume=0) → timer_callback
    (yield=1,resume=0) → hook_outcome_published yield_confirmed_at_publish=1/resume=0 →
    ровно один resume того же handle → destroy 1 → timer close 1 →
    close clean; read callback 0);
    success exit 0 `RESULT=OK` (seed=67, реальное чтение fixture);
    cancel exit 1 expected-negative (`FAIL_READ_CANCELLED_FROM_GENERATED`,
    UV_ECANCELED); reject exit 1 expected-negative (INJECTED, без
    callback/resume); async exit 1 expected-negative (UV_EISDIR);
    checks 81/81 PASS.
  - `logs/run-step15-run-002.log` sha256
    `459cbce95382ebe9e5e720458f61d4d87cc8f3b909ef546bcd3b2882293eb84b` — те же exit/counts, 81/81 PASS.
  - `logs/run-step15-run-003.log` sha256
    `846829fc4864f1ffe4abbd97e810daf268bc0cf861eae034e078f44c8b0f23e8` — те же exit/counts, 81/81 PASS.
- `probe_asan.py` → `logs/probe-asan-step15.log` sha256
  `4efe57ed0f2686a85fe795222f5a3af83ff7fd9f5f4360d8398f9a66df6929e5`:
  ASan+UBSan, все шесть режимов одного бинаря — hook-before exit 0 /
  hook-after exit 0 / cancel exit 1 / success exit 0 / reject exit 1 /
  async exit 1, 19/19 PASS, диагностик нет (включая timer close и
  destroy кадра на обоих hook-путях). Проба вне кандидата; принятый
  объект целиком не инструментируется.
- `verify_step15.py` → `logs/verify-step15.log` sha256
  `e1d0d093094159696d817eada1817e9ab4fc3ba0902f367078427a3e234c1491`:
  exit 0, **149/149 PASS** (хеши входов incl. неизменные accepted host
  шага 14 / host шага 13 / standalone host шага 5 / объект шага 10 /
  генератор+IR шага 9, якоря единственной hook-submit-ветви без
  `uv_fs_read`, публикации before между `suspend_read_returned` и
  `yield_confirmed=true`, recheck до guarded resume, timer
  publish→resume в callback, post-IR якори resume-ветвей,
  перепарсинг всех шести режимов всех трёх логов,
  executable/fixture/inputdir проверки, ASan/compat привязки).
  Первая попытка верификатора 148/149 FAIL (один якорь верификатора —
  первое текстовое вхождение `resume_hook_frame_once(op)` находится в
  `on_hook_timer` раньше recheck в `on_open`; кандидат не менялся,
  host sha256 до/после identical) сохранена как
  `logs/verify-step15-first-failed.log` sha256
  `6faddebe25356808c192276b3888cd14aaacb7ad9ce25c2c6d8e0e604bb45751`.
  Финальный verifier-запуск выполнен против замороженного кандидата
  и сохранённых сырых трасс без перепрогона candidate runs.
- Совместимость (backward-compatible, baseline task-start
  `a35bd10c25993937e578e981adc92c2c908fc7a4`):
  `logs/compat-step15.log` sha256
  `955b307fbaf686c7241032946fe0f1547c56b458e19098362915f56897453639`
  exit 0 PASS vs HEAD `508c91a52…` (только status; accepted шаги 1–14 и
  их продукты, включая host шага 14, объект шага 10 и генератор/IR
  шага 9, без диффов);
  `logs/task-start-compat-step15.log` sha256
  `16425b83d7ac946623abb1c037cf884dccf753dc507204a68e0174bd31248c8c`
  exit 0 PASS cumulative (14 коммитов, 548 tracked-путей только под
  `.pdca/`, незакоммичен только status, ignored входы step15 на момент
  записи — 23). Существующие тесты не менялись и не запускались
  (JDK/full gate не заявляется); production/normal-build не тронуты.

## Критерии (DO-свидетельство; вердикт — CHECK)

- `104-H1`: observation документирует фактические generated entry points
  из принятого IR/объекта, владение frame (ramp malloc / generated
  destroy free / Op владеет request+buffer+timer), точный yield
  acknowledgement (фактический return ramp done=false vs запись
  yield_confirmed), loop-owner tid и loop-affine операции — с
  привязкой к событиям запуска в обоих hook-режимах.
- `104-H2`: два отдельных управляемых запуска одного бинаря с
  противоположными порядками публикации (снимки
  yield_confirmed_at_publish=0 с recheck-found и =1 через timer);
  в каждом ровно один resume той же frame, геттеры/store строго
  внутри resume, resume_count=0 в точках публикации, recheck
  предотвращает потерю пробуждения; hook помечен HOOK и отделён от
  реальных чтений/ошибки/отмены контролей в том же бинаре.
  Переиспользуемое в #105 отмечено в observation (outcome slot +
  yield acknowledgement + recheck/claim, seq-дисциплина) без открытия #105.
- `104-H3`: baseline standalone (только принятый native object + host
  на libuv, без CLR/Kolt/production/normal-build), исполняется именно
  сгенерированная корутина шага 10 (тот же байт-идентичный объект во
  всех прогонах; рукописной замены нет); рецепт/argv/exits/версии/
  target — в run-логах.

## Граница и неизменяемость кандидата

Кандидат заморожен этой записью: после неё host/executable/fixtures не
пересобирались и не перезапускались (хеши перепроверены верификатором
при упаковке; починка якоря верификатора кандидата не касалась).
CHECK в этом dispatch не запускался; вердикт принадлежит CHECK.
Коммита до независимого CHECK нет; push/PR/merge/fetch/remote/tracking
изменений нет, публикаций нет. Статические гарантии владения,
cross-thread resume, гонки, late-refusal, замеры O0/O2/elision, sync
baseline #62, полный гейт, остаток #104 (открыт) и весь #105 шагом 15
не заявляются и не открываются.

CHECK-пакет: `check-packet-step15-pending-attestation.md` (pending attestation;
ready receipt — только после свежей primary attestation freeze-пары).
