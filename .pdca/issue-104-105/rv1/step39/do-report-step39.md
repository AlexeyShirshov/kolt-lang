# DO report — Step 39 (repeat-cycles срез #105)

DO-свидетельство (не вердикт) при `N=39/r=1/n=1/3`, overlay pdca-dotnet
(наследует pdca-coder). Полный отчёт: `observation-step39.md` в этом каталоге.

## Что сделано

- Тот же сгенерированный артефакт из фактического `.kolt`:
  компилятор `compiler/kolt_repeat_native.py` байт-в-байт принятый
  компилятор шагов 37/38 (sha256 `72128018…db626c1d`), исходник и
  canonical-хост байт-в-байт шага 38, pre-IR байт-в-байт шага 38,
  lowered IR отличается только строкой ModuleID (путь шага 39).
  Меняется только мост: `bridge/bridge.c` sha256
  `12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a`
  (патч `patch_bridge39.py` от принятого моста шага 38).
- Протокол идентичности и жизненного цикла (выбор DO, детали —
  observation §1): фиксированный пул из 8 токен-слотов ×88 Б
  round-robin без per-operation heap-токена; поколение на создание
  (поле +84, layout 88 Б); live-записи удаляются при release;
  retired-снимки — ограниченное FIFO-кольцо на 8; ownership-записи
  ограничены 8 слотами и сбрасываются при повторной выдаче, активные
  (OPEN/HELD) считаются отдельно; release решается live-реестром по
  значению указателя (`not_live_no_deref`), singleton-guard удалён.
  Поднятие 128-лимита не применялось: реестры заменены ограниченным
  пулом, work-записи завершённых операций не остаются активными.
- Sequential-хост — копия принятого канонического хоста с режимом
  `sequential` (canonical `host/Program.cs` не тронут): один процесс,
  одна загрузка библиотеки, один loop-owner A; на цикл — pending
  Task, yield+ack, loop-диспатч, gate, один прямой CLR→native resume
  той же frame, predecessor-probe во время следующей живой операции,
  cleanup с проверкой нулевых live/active счётчиков моста.

## Ключевые числа (детали — observation §§3–5)

- Серия 200 (seedBase 7, pid 772135): 200/200 завершённых циклов,
  результаты 42…241 по seed+35, exit 0.
- Серия 140 (seedBase 1000, pid 772147): 140/140 циклов, exit 0.
  Обе серии > прежней границы 128 в одном процессе без перезапуска
  bridge; `HOST_LIB_LOADED` ровно один раз на процесс.
- На цикл: claim=1/resume_count=1 ровно один раз; мост-дельты
  read/is_completed/register/is_canceled/is_faulted/result/release
  по 1; token create/release по 1 (всего 200/140).
- Cleanup на цикл: destroys=2, tokenRelease=1/0, handle second=0,
  retired resume/ack=INT_MIN, liveTokens=0, ownershipActive=0,
  liveRoots=0 — 340/340 циклов.
- Predecessor-probe: 199+139 проб; resume/ack=INT_MIN (stage 10),
  release=0, close=3, retiredClaim=1, текущая операция нетронута
  (claim/outcome/acked 0, WaitingForActivation, live/active=1).
- Удержанное на конец серий: retiredRing=8, ownershipRetained=8,
  poolSlots=8 (константы пула), live/active = 0; поколения 1..200/1..140.
- Canonical-контроли на новом мосте: fastcompleted result=42
  claim=0, pending after result=42 claim=1, obtain Task-only — exit 0.

## Прогоны и проверки

- Runner `run_step39.py` exit 0 `failures=[]`: env/tool-identity,
  metadata-инспекторы+descriptor, compile/opt-verify/lower/llc/
  nm/objdump/link, canonical fastcompleted/after/obtain,
  sequential 200 + 140, 2 binding-пробы exit 1 без выхода.
  Сводка: `logs/seq-summary.log`.
- Compat + task-start PASS (`logs/compat-step39.log`,
  `logs/task-start-compat-step39.log`, backward-compatible, только
  `.pdca/`).
- Verifier 133/133 PASS exit 0 (`logs/verify-step39.log`); первый
  проход сохранён в `logs/first-failed/verify-step39-firstpass.log`
  (дефект только окна поиска verifier’а).
- Сохранённые dev-неудачи: первая попытка runner’а
  (`logs/first-failed/`: сборка sequential CS0136/FaultPending +
  nocall на coro-библиотеке) и первый sequential-прогон
  (`logs/first-failed-seq/`: ошибочное ожидание хоста, все циклы
  проходили). Исправления — `fix_first_attempt39.py`,
  `fix_bridge_delta39.py`; мост после первого canonical-успеха
  не менялся.
- Новых .NET API поверх принятого хоста не добавлено (Context7 не
  потребовался); production C# не является маршрутом, прототип
  под `.pdca/` не в production-индексе — сверка чтением/
  компилятором/трассами. LLVM 14 pinned абсолютными путями с
  LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0.

## Corrective n=2: generation-aware opaque-token граница

Recheck CHECK `not accepted` (`check-report-step39-r2.md` sha256
`c1761eff…cc02`, ключ `105-repeat3-stale-token-alias-on-natural-reuse`,
первое подтверждение при n=1, исправлений ранее не было;
evidence round 1 попытку не потратил): сохранённый токен цикла 1
воздействовал на живой цикл 9 (resume/ack мутировали флаги,
release/close сорвали завершение). Снимки n=1 сохранены
(`n1-snapshots/manifest.log`, включая мост/компилятор/хосты/
библиотеку `e6e04e0b…5cd3`/status af3fb6a3…).

Исправление fix 1 при n=2 (детали — observation §9): host-
предъявляемый токен становится handle `(generation<<3)|slot`;
generated resume/ack сначала разрешают его через мост и при
несоответствии поколения отказывают stage=13 до
ownership/frame-доступа; все host-записи моста (getters,
release, retired-запросы, ownership close/wait/state)
валидируют поколение до разыменования/изменения состояния.
Идентичности кандидата n=2: компилятор `a1477e10…ae504`, мост
`f5a60081…e510`, библиотека `7c117c06…7666`. Comparable
regression: сохранённые n=1 пробы вмешательства
(`logs/round1/`) против post-fix targeted проб
(`logs/round1-n2/`, все exit 0): stale handle gen1/slot0 на
живом gen9/slot0 отказывается без изменения состояния
(resume/ack INT_MIN stage13, release 0, close -1), цикл 9
завершается штатно (50; seed1000 query 1043). Основные серии
перепроверены: canonical + sequential 200+140 exit 0,
cleanup per-cycle сохранён.

## Corrective fix 2 n=3: read/query generation refusal

Recheck CHECK при n=2 (`check-report-step39-r3.md` sha256
`6a4abefd…1d343`): `105-REPEAT-3` unmet рекурренсом того же ключа —
fix 1 закрыл state-changing вмешательство, но generation query
по stale handle `0x8` возвращал текущее поколение 9.
Снимки n=2 сохранены (`n2-snapshots/manifest.log`).

Fix 2 только в мосту (`patch_bridge39_n3.py`, мост sha256
`b3cd3118…a383`, библиотека `b2311c2d…7987`): generation query
возвращает поколение лишь при exact совпадении с записью слота
(иначе -1), `is_retired` handle-формы при несовпадении -1,
stale-refusal трейсы без record generation. Comparable
read-регрессия: n=2 пробы (`logs/round1-n2/`,
savedGenObserved=9) против post-fix (`logs/round1-n3/`):
stale query = -1 без раскрытия и без изменения состояния,
resume/ack/release/close отказы fix 1 сохранены, цикл 9
завершается штатно во всех процессах; canonical +
sequential 200+140 перепроверены exit 0.

## Границы (не заявляется)

Нет претензий на конкурентное переиспользование токена или
конкурентную ABA-безопасность (pointer той же ячейки через 8
созданий — новый живой токен; проверена только непосредственная
предшествующая идентичность в последовательной серии), перекрытие
с forced GC, повторные циклы completed fast path (только
одиночный canonical-контроль), скорость/время, смешанный
синхронный прототип, одновременные операции (пределы шага 37 на
его библиотеке сохранены). Production compiler/frontend/backend/
stdlib, штатная сборка и существующие тесты не изменялись;
provisioning/downloads/sudo не выполнялись; коммита до CHECK нет.
