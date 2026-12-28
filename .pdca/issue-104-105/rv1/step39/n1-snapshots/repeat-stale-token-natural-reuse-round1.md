# Evidence round 1 — `repeat-stale-token-natural-reuse` (шаг 39, #105)

Действие: evidence-only раунд 1 по маршруту CHECK → DO после
`not accepted` при `N=39/r=1/n=1/3`. Кандидат (компилятор, мост,
хосты, библиотека) и счётчики не изменяются; новых кандидатских
прогонов нет, только отдельные targeted-процессы probe-хоста на
неизменённой библиотеке. Вердикт не выносится; вывод ниже —
фактическое свидетельство и точный блокер для recheck CHECK.

Пришпиненные источники (дословно, researcher/check сессии как в
диспетче):

- CHECK `not accepted`: `check-report-step39-r1.md` (sha256
  `bd4b1eae34f8f5fd08ef4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b`);
  `105-REPEAT-1`/`105-REPEAT-2` met, `105-REPEAT-3` unverified —
  пробы подтверждают отказ для непосредственного предшественника
  с другим значением токена, но токен цикла 1 естественно совпал
  по значению с живым токеном цикла 9, а предъявили токен цикла
  8; дефект реализации не подтверждён, пробел доказательства.
- Scout: `scout-step39-repeat-stale-token.md` (sha256
  `802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d`):
  pointer value сам не различает цикл 1 и цикл 9, различает
  generation bookkeeping в трейсе; host identity — только
  pointer-valued IntPtr, не pointer+generation.

Идентичности замороженного кандидата сверены до действий
(runner `logs/round1/identity.log`, все match): компилятор
`72128018…db626c1d`, мост `12ddfa9a…b6950a`, canonical host
`00eb8e60…40072ea0`, sequential host `2fcd6e2b…18e23`, библиотека
`build/librepeat.so` `e6e04e0b…5cd3` (до и после раунда — та же),
pre-IR `541373ca…e31b`, plan `88f7baae…1254`, attested pair
`c762f2c3…9794` (status не трогался до freeze этого раунда).

## Метод (probe-only, отделён от кандидата)

Отдельный probe-хост `round1-probehost/Program.cs` — копия
замороженного sequential-хоста с патчами только probe-копии
(`patch_probehost39.py`, `fix_probe_resume39.py`; после патчей
sha256 `53fb57a460c632f3d7f5bcd6d730ecd1da0f794ed2f0bb27fa8b3e5ba082f3ff`).
Замороженные bridge/compiler/library/hosts не изменены; библиотека
загружается по неизменному пути и хэшу, хэш сверён runner’ом до и
после (`logs/round1/identity.log`, `round1-summary.log`).

Каждый targeted-процесс исполняет циклы 1..9 обычного
sequential pending-пути на той же библиотеке. На цикле 1 хост
сохраняет логическую идентичность завершённой операции:
pointer value токена и его поколение (generation=1). Естественная
повторная выдача round-robin пула из 8 слотов не форсировалась:
в каждом процессе цикл 9 получил тот же pointer value слота 0
(`samePointerAsSaved=True`, `savedToken==curToken` во всех шести
процессах; в замороженной серии-200 это уже было на логах
строк 26/551). На живом цикле 9, до его ack, сохранённая
идентичность предъявляется ровно через один вид пробы на процесс
(state-changing пробы изолированы в отдельные процессы):

- `stale-query` (seed 7 и seed 1000): только query-записи
  `kolt_clr_token_generation`, `kolt_clr_token_is_retired`,
  `kolt_clr_token_retired_claim`, `kolt_clr_token_ownership_state`;
  затем обычное завершение цикла 9.
- `stale-resume`: `kolt_resume_token(savedPtr)` до ack.
- `stale-ack`: `kolt_token_ack_yield(savedPtr)` до легитимного ack.
- `stale-release`: `kolt_clr_token_release(savedPtr)`.
- `stale-close`: `kolt_clr_token_ownership_close_for_teardown(savedPtr)`.

Managed-хост сам IntPtr не разыменовывает; решения моста по
pointer value до разыменования — как в замороженном кандидате.
Слот токена — удержанная статическая память пула, не освобождённая
heap-аллокация; обращения к освобождённой памяти в раунде нет.

Прогоны: `run_round1_probe39.py` exit 0; шесть процессов exit 0,
`CHECK_FAIL` нет, stderr пуст; сводка фактов —
`logs/round1/round1-summary.log` (sha256
`f48efebd87337c2152fee6aade854376a9eb3adec5768809e221a48d6e801dac`).
Первая попытка stale-resume сохранена в `logs/first-failed-round1/`
(дефекты только ожиданий probe-хоста: relaxations без cycle==8 и
неучтённый фактический исход преждевременного resume; исправлены
`fix_probe_resume39.py`, кандидат не тронут).

## Фактические результаты (все процессы: savedGeneration=1, curGeneration=9, samePointerAsSaved=True)

Общее состояние до проб на цикле 9 (`STALE_BEFORE`): задача
`WaitingForActivation`, claim/outcome/acked = 0/0/0, liveTokens=1,
ownershipActive=1; generation-query по сохранённому pointer
возвращает **9** (`genMatchesSaved=False`), `isRetired=0`,
`retiredClaim=-1`, `ownershipState=0` (OPEN) — то есть все query
записи описывают **живой токен цикла 9**, а не retired цикл 1.

| проба | фактический ABI-вход | результат пробы | состояние цикла 9 после | завершение цикла 9 |
|---|---|---|---|---|
| stale-query (seed 7 и 1000) | query-записи выше по savedPtr | observedGeneration=9 ≠ saved 1; isRetired=0; retiredClaim=-1; ownershipState=0 | нетронуто: claim/outcome/acked 0/0/0, WaitingForActivation, live/active=1 | обычное: ack→gate→один resume, результат 50 (seed 15+35), origin=1 (`SEQ_CYCLE_OK cycle=9`) |
| stale-resume | `resume_token(IntPtr_savedToken)` | `-2147483647` (DEFERRED) | **outcome 0→1** mutated до outcome; acked=0, claim=0, задача ещё pending, frames not done | легитимный ack затем claim’нул и возобновил frame **преждевременно, пока Task ещё pending**: resume-сегмент получил `TASK_RESULT_WHILE_PENDING` (INT_MIN), tokenResult=`-2147483633` (=INT_MIN+seed15) вместо 50, origin=2, afterTid=loop TID; cleanup цикла выполнен |
| stale-ack | `ack_yield(IntPtr_savedToken)` | `-2147483647` (DEFERRED) | **acked 0→1** mutated; outcome=0, claim=0, pending, frames not done | обычное: gate→continuation resume ровно один раз, результат 50, origin=1 (`SEQ_CYCLE_OK cycle=9`) |
| stale-release | `token_release(IntPtr_savedToken)` | **1** (released) | liveTokens 1→0, retired-снимок цикла 9 (claim=0, generation=9), ownershipActive=1 (запись OPEN удержанна) | **завершение невозможно**: gate в RanToCompletion, continuation-refusal trampoline INT_MIN (stage 10 retired), parentDone=childDone=0 |
| stale-close | `ownership_close_for_teardown(IntPtr_savedToken)` | **1** (teardown won) | ownership OPEN→TEARDOWN_CLOSED (state=2), ownershipActive→0, liveTokens=1, claim/outcome/acked 0/0/0 | **завершение невозможно**: gate в RanToCompletion, continuation-refusal INT_MIN (stage 12 teardown_closed, трейс в логе), parentDone=childDone=0, liveTokens=1 |

Логи: `logs/round1/run-stale-{query-seed7,query-seed1000,resume-seed7,ack-seed7,release-seed7,close-seed7}.log`
(у каждого `STALE_BEFORE`/`STALE_*_PROBE` с точными входами и
состоянием до/после; resume/ack/query — с последующим
`SEQ_RESUMED`/`SEQ_CYCLE_OK` цикла 9, release/close — с
`STALE_*_TERMINATED` и `RESULT_EVIDENCE … cycle9Completed=False`).

## Точный блокер (вывод только для этой последовательной natural-reuse последовательности)

Поддерживаемая opaque-token граница **не может принять
сохранённую generation-aware идентичность завершённой операции**
на state-changing записях: ни одна из них не принимает поколение.

- Сгенерированные C ABI записи принимают только `i8*` токен:
  `@kolt_resume_token(i8*)`, `@kolt_token_ack_yield(i8*)`
  (компилятор байт-в-байт языка кандидата); мостовые
  `kolt_clr_token_release(void*)` и
  `kolt_clr_token_ownership_close_for_teardown(void*)` — только
  pointer; делегаты хоста `ResumeTokenFn(IntPtr)`.
- Сохранённый pointer цикла 1 на цикле 9 **ABI-идентичен**
  живому pointer цикла 9 (естественное совпадение значения
  round-robin слота, во всех пробах `samePointerAsSaved=True`).
  Предъявление его state-changing записям выше фактически
  предъявило живой токен цикла 9: resume/ack изменили его
  флаги, release/close завершили его операцию.
- Единственное generation-aware различение, доступное на
  границе, — query-уровень: `kolt_clr_token_generation(savedPtr)`
  возвращает поколение **живой** записи (9), не сохранённое (1);
  сравнение возвращённого значения с сохранённым хостом —
  единственный способ отличить логические идентичности, и он
  возможен только **до** любых state-changing предъявлений.
  Замороженный sequential-хост кандидата сохраняет только
  pointer (не поколение цикла 1 для цикла 9) и потому такого
  сравнения для повторно выданного слота не выполняет; его
  predecessor-probe цикла 9 адресовал различный pointer цикла 8.

Это не подмена сохранённой идентичности текущим токеном и не
принудительное совпадение адресов: совпадение возникло из
существующего round-robin пула кандидата, а несовпадение
поколений зафиксировано query-пробами в тех же процессах.
Вывод ограничен последовательной natural-reuse последовательностью
(слот 0: цикл 1 → цикл 9, seed 7; query также seed 1000) и не
является доказательством конкурентной ABA-безопасности или
её отсутствия вне этой последовательности. Кандидат при этом
не менялся; решение о критерии 105-REPEAT-3 — за recheck CHECK.
