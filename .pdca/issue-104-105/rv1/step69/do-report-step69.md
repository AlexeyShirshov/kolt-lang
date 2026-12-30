# DO report — Step 69 (защитное свидетельство 105-D2/G1)

DO-свидетельство (не вердикт) при `N=69/r=1/n=1/3`, overlay pdca-dotnet.
Полный отчёт: `observation-step69.md` в этом каталоге.

## Что сделано

- Принятая generation-aware линия шага 39 (fix1+fix2) скопирована
  байт-в-байт в `proto/` (компилятор `a1477e10…ae504`, мост
  `b3cd3118…a383`, исходник, фикстура-cancel, инспектор; принятые
  оригиналы шага 39 не тронуты, пины в `logs/identity-pins.log`).
  Единственное изменение — копия probe-host с новым режимом
  `g1reuse` (`proto/host69/Program.cs` sha256 `1afbeba8…73ea8`,
  патч `patch_host69.py`).
- Собранная `build/librepeat69.so` sha256 `b2311c2d…7987`
  байт-в-байт совпадает с принятой библиотекой шага 39 fix2;
  pre-IR совпадает с шагом 39 n=2.

## Ключевые числа (детали — observation §§3–6)

- Два процесса `g1reuse` (seed 7 и 1000): циклы 1–9 pending await на
  фактическом сгенерированном пути, по 9/9 `SEQ_CYCLE_OK`, exit 0,
  без CHECK_FAIL; цикл 9 — тот же физический слот, что цикл 1
  (TOKEN_CREATE: один указатель `0x7a3a7792a480`, slot 0, handle
  `0x8`→`0x48`, gen 1→9).
- Станции на живом цикле 9: ADMIT_1/ADMIT_2 (resolve current,
  genQuery=9, OPEN), REFUSE_1 (все 12 форм stale-отказа, query
  −1×4 без раскрытия, live-операция нетронута), HAMMER вторым
  потоком 300×12 отказов при pending gate, POSTCOMPLETE после
  исхода (liveTokens=1, stale release/close отказаны).
- Цикл 9: ровно один исход на сгенерированном пути (result 50 /
  1043, claim=1, resume_count=1, origin=1, один TASK_RESULT_EXTRACT
  на handle) и cleanup ровно один раз (destroys=2, tokenRelease
  1/0, live/active=0). Трейсов stage=13 по 622 на процесс.

## Прогоны и проверки

- Runner `run_step69.py` exit 0 `failures=[]`: env/tool-identity,
  inspector+descriptor (resolved identity), compile/opt-verify/
  lower/llc LINK, g1reuse×2, after, obtain, 2 binding-пробы exit 1
  без выхода. Сводка: `logs/run-summary.log`.
- Compat + task-start-compat PASS (`logs/compat-step69.log`,
  `logs/task-start-compat-step69.log`, backward-compatible, только
  `.pdca/`; кумулятивно 9676 путей).
- Verifier 86/86 PASS exit 0 (`logs/verify-step69.log`): пины,
  репарсинг обеих g1reuse-трасс, IR resolve-first прологи обеих
  generated-входов, bridge-якоря per-entry валидации, сохранённые
  first-failed попытки, compat пересчитан.
- Сохранённые dev-неудачи в `logs/first-failed/`: pass 1 — raw
  blob vs resolved identity (сборка зелёная, прогоны не стартовали);
  pass 2 — ошибочное runner-ожидание ownershipActive на
  POSTCOMPLETE (хост проходил). Библиотека между попытками не
  менялась.
- Новых .NET API поверх принятого хоста не добавлено (Context7 не
  потребовался); production C# не является маршрутом. LLVM 14
  pinned абсолютными путями с LD_LIBRARY_PATH caveat, dotnet
  10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Границы (не заявляется)

Нет претензий на общую потокобезопасность реестров, конкурентное
ABA при гонке живых входов на resolve, произвольные GC-порядки,
pointer-form протокол после resolve как внешнюю границу или
production-готовность; вывод ограничен G1 в рассмотренных
перекрытиях (observation §9). Production compiler/frontend/
backend/stdlib, штатная сборка и существующие тесты не изменялись;
provisioning/downloads/sudo не выполнялись; коммита до CHECK нет;
done не объявляется.
