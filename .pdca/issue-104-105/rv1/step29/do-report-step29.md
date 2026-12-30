# DO report — Step 29 (N=29/r=1/n=1/3): принудительная миграция той же Kolt-корутины A→B

Fresh sole writer `ses_d472816d7ffepQvHIakTtVHwiV`; outgoing writer шага 28
`ses_d4745dc82ffepUc9HpVyMiTQq8` idle/manual, no live handles. Root
`/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
`experiment/104-105-native-async`, HEAD до открытия
`59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04`; boundary pair attested pre-open
sha256 `dc50e015…985ce572` (cmp 0, 1193952/1193952). Frozen PLAN
`plan-step29-boundary.md` sha256 `707eaa86…e532c`, criteria `105-MIGRATION-1..4`.

## Changed (только под .pdca/issue-104-105/rv1/step29/ + status)

- `compiler/kolt_migration_native.py` `e15b1a75…9306` — наследник шага 28 плюс
  `probe_before` сразу перед suspend и `probe_after` первой инструкцией resume.
- `bridge/bridge.c` `522e6f07…9d9d` — пробы OS TID (`SYS_gettid`), `/proc` alive-check A,
  token-поля проб, геттеры, `set_a_tid`; `RESUME_TRACE` с osTid.
- `host/Program.cs` `a204f24e…eddb` — supervisor + loop-owner Thread A,
  регистрация A TID в bridge, проверки проб/однократности; режимы
  migration/fastcompleted/obtain/nocall.
- `samples/migrationawait.kolt` `40a925ba…10e4` (тот же текст, что шаги 27/28),
  `fixture-pending/`, `fixture-completed/`, `host-pending/`, `host-completed/`,
  `inspector/` (Step29Inspector), `int-v1/v2`, 8 unsupported-образцов.
- `run_step29.py` `bc261837…9736`, `verify_step29.py` `01d20f4d…67b59`,
  `migration_predicate29.py` `d850d31b…ed6` + `run_predicate_receipt29.py`,
  `collect_compat29.py`, сгенерированные `build/` (IR/lowered/object/lib/
  descriptor/capability/fixtures/hosts), `logs/**`, этот отчёт и observation.

## Completed

Один forced successful migration сценарий: та же generated корутина на A с
реальным pending Task; completion только после HOST_YIELD_ACK и loop work на
A; resume той же frame на B, пока A жив (probe_after `/proc` alive=1 +
managed IsAlive на continuation); seed 7 + тот же Task 35 → native caller 42;
direct continuation→trampoline, claim ровно один, cleanup на A ровно один раз.
Контроли fastcompleted/obtain/nocall отдельно без проб/кредита.

## Evidence

- Runner `python3 .pdca/issue-104-105/rv1/step29/run_step29.py`: exit 0,
  failures=[] (первый проход exit 1 — только порядок маркеров runner,
  сохранён в `logs/first-failed/`; кандидат не менялся).
  Migration x5 exit 0: seed7 x3 → 42, seed0 → 35, seed10 → 45; во всех
  `beforeTid==aTid` (A), `afterTid==continuationOsTid` (B), distinct,
  same token+childframe, seqs 1/1, aAlive=1 (`logs/migration-summary.log`
  `f339b53f…6c37`).
- Same-executable predicate: migration x5 exit 0; fastcompleted/obtain/nocall
  exit 1 (`missing required in-coroutine probes: before=0 after=0`)
  (`logs/regression-migration-summary.log` `5a9872e9…20b4`).
- Verifier `verify_step29.py`: exit 0, **149/149 PASS**
  (`logs/verify-step29.log` `49228ed9…96b6`); compat + task-start PASS
  (`logs/compat-step29.log`, `logs/task-start-compat-step29.log`).
- Controls: fastcompleted claim=0/register=0/no probes result 42; obtain
  bridges 1/0/0/0/0, pending after return+GC; sensitivity call invocations=1/
  result=42 vs nocall invocations=0 (оговорка: режим хоста различается,
  как в шагах 27/28); int-срез 19/-7 и 51/11; 10 unsupported/binding exit 1.
- Toolchain: dotnet 10.0.401, LLVM 14.0.0 pinned user-local absolute paths с
  recorded `LD_LIBRARY_PATH`, gcc 11.4.0; Context7 `/dotnet/docs`
  (`RunContinuationsAsynchronously`/`TaskScheduler.Default`) до кода;
  codegraph по существующим C# (production не тронут).

## Blockers

Нет. CHECK не запускался этим диспетчем (вердикт не выносится); ready receipt
не выпускается до свежей primary attestation freeze-пары.

## Unfinished

Независимый CHECK по `105-MIGRATION-1..4`; далее только по принятому вердикту
ACT/коммит принятого шага. Раннее/inline completion, гонки, cancel/error,
GC-стресс, измерения и прочие требования #105 целиком не вложены и не
заявляются. Commit/push/PR/fetch/publication не выполнялись.
