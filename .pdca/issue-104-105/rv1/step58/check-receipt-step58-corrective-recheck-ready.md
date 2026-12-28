# CHECK receipt — Step 58 CORRECTIVE RECHECK READY (attempt n=2/3; freeze pair attested by primary)
READY for independent recheck CHECK: the corrective-attempt checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen packet, every candidate pin carried in it, snapshot/evidence bindings and verbatim sections before assembling this receipt (mismatch would hold packaging). Counters N=58/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests, no edits.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-58 corrective-attempt checkpoint pair (N=58/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: e7f9737f9228d1ade5dccbdaeb81afeeaa7b14d9094f0ca6b88027723ef8bcbc (identical on both copies, primary-computed)
- cmp exit 0; sizes 2794832/2794832; mtimes 2026-12-28 08:21:49 +0500 / 08:21:49 +0500.
- Git: ahead 27 (steps 31–57 local commits, not pushed); only status file modified-uncommitted; no step-58 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to e7f9737f…f8bcbc, superseding 35016620… pair.

Proceed with recheck of step 58 (attempt n=2/3): the same seed-41 exception (whose Message read throws) now converts normally to a fault outcome with return through native and exactly-once cleanup — diagnostic Message reading no longer interrupts conversion; target and success variants preserved; executor checks 211/211 as reported. No commit before acceptance; no push/PR without fresh approval.

## Prior CHECK verdicts (literal, supplied by driver)

### CHECK r1 at n=1/3 (unverified)

## Вердикт CHECK: `not accepted`

Шаг 58, `N=58/r=1/n=1/3`. Оба целевых отказа подтверждены на одной сборке. Не подтверждено более широкое требование: общий обработчик должен доводить обычное исключение из поддерживаемого callback до `fault`, даже если чтение диагностических данных самого исключения выбрасывает другое исключение.

Критерии замороженного PLAN соответствуют `105-S1` и `105-S3`, не противоречат исходной задаче и проверяемы. Вердикт относится только к шагу 58; #105 остаётся открытым.

| Критерий | Статус | Основание |
|---|---|---|
| `105-SYNC-CONTAIN-1` | `met` | Компиляция фактического `unifiedfaultsync.kolt` завершилась с `exit=0`. `UnifiedFaultHost registered 29` и `registered 30` запустили один и тот же бинарник с одинаковым `LD_LIBRARY_PATH`; привязка к одной сборке зафиксирована в `logs/unifiedfault-summary.log` и `logs/verify-step58.log:139–149`. В обеих трассах native-стадии 1/10 предшествуют входу в зарегистрированный callback и соответствующему `throw`: `FormatException` и `InvalidOperationException`, по одному вызову, оба `exit=0`. |
| `105-SYNC-CONTAIN-2` | `unverified` | Для обоих целевых запусков доказана цепочка `throw → catch → native 12/13 → штатный возврат → один MixedFaultException`: код `1` передан отдельно от payload, успешные результаты `88` и `91` не доставлены. Общий `catch (System.Exception)` не фильтрует эти типы по имени. Но внутри обработчика до возврата `1` есть виртуальный вызов `Exception.get_Message` (`logs/il-inspector-generated.log:79–84`, `IL_01f8`). Оба прогона проверяют только исключения, для которых этот вызов завершился успешно. |
| `105-SYNC-CONTAIN-3` | `met` | В обеих отказных и обеих успешных трассах корневой handle действителен до возврата из native; регистрация очищена, handle освобождён ровно один раз до `RESULT`. `UnifiedFaultHost registered 7` и `registered -2147483648` завершились с `exit=0`, кодом `0` и payload `22` и `-2147483647`. `missing 7` дал отдельный код `2` без вызова callback и без приобретения handle. Команды, версии, target и статусы сохранены в `logs/` и `runs/`. |

**Находка — `105-SYNC-CONTAIN-2`, блокирующая, `unverified`.** Обычное исключение из тела callback может иметь переопределённый `Message`, чтение которого выбрасывает исключение. Наличие виртуального вызова в обработчике подтверждено IL; фактический исход такого случая на замороженном адаптере не наблюдался. `verify58.py` с результатом 196/196 этот случай не покрывает. Это не утверждение, что какой-либо из двух сохранённых запусков допустил unwinding.

Совместимость подтверждена в границах шага: сравнения с HEAD и стартовым `a35bd10c…` показывают изменения только под `.pdca/`; изменений production-кода, штатной сборки или существующих тестов не выявлено. Уверенность высокая для наблюдавшихся сценариев. Фатальные сбои, другие ABI-пути, async и конкурентное освобождение не проверялись и не засчитываются.

**Маршрут: CHECK → DO, только сбор свидетельства.** Действие `step58-callback-fault-diagnostic`, раунд 1: через драйвер запросить у executor изолированный прогон на неизменных сгенерированном адаптере и native-библиотеке. Поддерживаемый callback должен выбросить обычное исключение, у которого чтение `Message` даёт различимое событие и выбрасывает второе обычное исключение. Нужна трасса, различающая штатный возврат native с кодом `1` и один отказ caller от прерывания преобразования при чтении `Message`; одного exit code недостаточно. Сохранить привязку бинарников, команду, трассу и фактический exit status. Уже доказанные варианты не повторять. Кандидат и счётчики не менять; автокоммит до принятия не выполнять.

### Remediated recheck at n=1/3 after evidence round 1 (confirmed unmet)

## Вердикт CHECK: `not accepted`

Шаг 58, `N=58/r=1/n=1/3`. Диагностический прогон на неизменных managed-адаптере и native-библиотеке **подтвердил дефект**: чтение `Message` внутри обработчика прервало преобразование обычного исключения из callback в `fault`. Привязка к замороженной сборке подтверждена совпадающими хэшами до и после прогона.

| Критерий | Статус | Основание |
|---|---|---|
| `105-SYNC-CONTAIN-1` | `met` | `UnifiedFaultHost registered 29` и `registered 30` завершились с `exit=0`: оба целевых типа исключений вышли из зарегистрированного callback, вызванного сгенерированным native-регионом одной сборки. Свидетельства в `logs/unifiedfault-summary.log` и `logs/verify-step58.log:139–149` сохраняют силу. |
| `105-SYNC-CONTAIN-2` | `unmet` | `UnifiedFaultDiagHost 41` завершился с `exit=-6` (`SIGABRT`). Трасса показывает вход из native, исключение из callback, затем `DIAG_MESSAGE_GETTER_ATTEMPT`. Стек локализует второе, необработанное `InvalidOperationException` в `get_Message`, вызванном из `ContainedAdjust`. Native-стадии 12/13, штатный возврат и отказ caller отсутствуют. Причина установлена по трассе и стеку, а не по коду завершения. |
| `105-SYNC-CONTAIN-3` | `unmet` | Успешные контроли по-прежнему подтверждают разделение outcome и payload, а исходные целевые прогоны — однократное освобождение. Но в проверенном вызове с seed 41 handle приобретён, а очистка регистрации и освобождение до выхода процесса не состоялись. Это следствие того же дефекта, не отдельная ошибка владения. |

**Находка:** `105-SYNC-CONTAIN-2/callback-fault-diagnostic` — блокирующая, `confirmed`, впервые подтверждена на `58/1/1`; исправлений ещё не применялось. Свидетельство: `evidence-round1/runs/run-diag-seed41-badmessage.log:5–24`. `SIGABRT` здесь — следствие срыва обработки обычного исключения, а не фатальный входной отказ вне области PLAN. Трасса подтверждает выход второго исключения из адаптера, но не устанавливает механизм раскрутки native-кадров.

Критерии согласованы с `105-S1` и `105-S3` и проверяемы. Совместимость неизменного кандидата сохраняется. Вывод ограничен синхронной границей шага 58; #105 остаётся открытым.

**Маршрут: CHECK → DO, корректирующая работа.** На следующем кандидате показать, что этот же диагностический сценарий даёт отдельный `fault=1`, штатный возврат native, ровно один отказ caller и однократное освобождение handle. Сохранить текущий отрицательный прогон для сравнения и подтвердить затронутые целевые и успешные варианты на новой сборке. Автокоммит — только после приёмки.

## Fix history — `105-SYNC-CONTAIN-2/callback-fault-diagnostic` (bound at packaging)

- First occurrence: CHECK r1 at `N=58/r=1/n=1/3` — `105-SYNC-CONTAIN-2` `unverified` (virtual `Exception.get_Message` inside the handler before returning fault 1; actual outcome unobserved). Evidence-only round 1 then observed the actual outcome on the unchanged n=1 adapter.
- Confirmation: recheck CHECK (round 1) at n=1/3 — defect `confirmed`, criteria `-2`/`-3` `unmet` for the seed-41 diagnostic call (conversion interrupted at Message read, SIGABRT exit=-6, no native return, no cleanup). Prior fix count before correction: **0** (verified in status history before editing).
- Preservation before correction: n=1 candidate snapshot in `n1-snapshots/` (`manifest.log` sha256 `0107a29e796af13f094c7d0a5affcdd264198871ab2d2b4299d59dba44528f51`, 12 snapshot files incl. the negative diagnostic trace/report and n=1 compiler/generated/verify/packet copies); attempt advanced `n=1→2/3` only at the start of substantive correction (`open_corrective58.py`), `N/r` unchanged.
- Fix 1 (corrective DO at n=2/3): `fix58_n2.py` asserted replacements in `compiler/kolt_unifiedfault_native.py` — the generated adapter's catch now protects the Message diagnostic read (`try { message = ex.Message; } catch (Exception) { message = "<message-getter-threw>"; }`), capability `containmentRule` and scope comment updated; no unprotected `exceptionMessage={ex.Message}` remains; outcome/payload separation, common-handler rule (no fixture type-name matching) and successful paths unchanged; native IR (`unifiedfault.ll` sha256 `65cf3668…`) and library (`libunifiedfault.so` sha256 `499d408d…`) byte-identical to n=1.
- Corrected-build proof bound here: same seed-41 diagnostic scenario (diag sources byte-identical to round 1) now completes — `CALLBACK_ADAPTER_CATCH exceptionMessage=<message-getter-threw> outcome=1` before C-ABI return, native stages 12/13, LINK5 normal return, exactly one caller refusal, cleared/released exactly once, exit 0 (`evidence-round2/…` verbatim below); affected Format/InvalidOperation targets and success/extreme/missing controls rerun on the corrected build with no regression (packet evidence index). Executor verifier: `verify58.py` 211/211 PASS. Defect closure verdict belongs to recheck CHECK.

## Round-1 NEGATIVE diagnostic evidence — labelled REGRESSION BASELINE ONLY (verbatim, n=1 unchanged adapter)

### evidence-round1/evidence-report-step58-round1.md (verbatim, sha256 2c836e3fdc5168a6353fcc6532f601f41fdcb28dbd9c1586a17670f33026b558)

# Evidence report — Step 58, раунд 1: `step58-callback-fault-diagnostic`

Статус документа: evidence-only свидетельство раунда 1 при `N=58/r=1/n=1/3`
для recheck CHECK по находке `105-SYNC-CONTAIN-2` (unverified); вердикт
не выносится, кандидат не меняется. Уже доказанные target-запуски
(Format/InvalidOperation) в этом раунде **не повторялись**; выполнен
ровно один изолированный диагностический запуск.

## 0. Запрос CHECK (дословно, с поправкой драйвера)

Вердикт CHECK шага 58: `not accepted` (`ses_d455bc17fffeN9NfYz56q6xR8H`).
Дословная фраза основания (с исправленной поправкой драйвера — «и» между
логами): «Оба целевых отказа подтверждены на одной сборке.» … «`UnifiedFaultHost registered 29` и `registered 30` запустили один и тот же бинарник с одинаковым `LD_LIBRARY_PATH`; привязка к одной сборке зафиксирована в `logs/unifiedfault-summary.log` и `logs/verify-step58.log:139–149`.»

Находка `105-SYNC-CONTAIN-2` (блокирующая, `unverified`): «Обычное
исключение из тела callback может иметь переопределённый `Message`,
чтение которого выбрасывает исключение. Наличие виртуального вызова
в обработчике подтверждено IL; фактический исход такого случая на
замороженном адаптере не наблюдался.»

Маршрут CHECK → DO, только сбор свидетельства, действие
`step58-callback-fault-diagnostic`, раунд 1: поддерживаемый callback
выбрасывает обычное исключение, у которого чтение `Message` даёт
различимое событие и выбрасывает второе обычное исключение; трасса
должна различать штатный возврат native с кодом `1` и один отказ caller
от прерывания преобразования при чтении `Message`; одного exit code
недостаточно; сохранить привязку бинарников, команду, трассу и
фактический exit status.

## 1. Неизменность кандидата и привязка бинарников

Диагностика использовала **неизменные** сгенерированный adapter и native
библиотеку замороженного кандидата:

- `build/generated-out/UnifiedFaultGenerated.dll` sha256
  `19aa7d2bf27f00b6ef1916d2b744ed689bdc83546349c589dd81e25451a8e883`
  (diag-host ссылается на уже собранный кандидатный DLL напрямую —
  HintPath, без пересборки; копия DLL в diag-выводе сверена с кандидатной
  по хэшу: `diag_generated_dll_copy_matches_candidate=True`);
- `build/libunifiedfault.so` sha256
  `499d408d76a8a08c76788d3c0fafdd58ffc0e29ab883e75fc44bd0716009e5c0`
  (загружается через `LD_LIBRARY_PATH` кандидатной сборки);
- `build/generated/ManagedCaller.cs` sha256
  `fa12f0af1bd77f6b4842e4a88bf9f117b26dbdd541a4d4693e9a5bbeff11084e`.

Runner `evidence-round1/run_diag58.py` (sha256
`8448ad6b2bb21340e087f7bfeedc93ec4769fed3ea2fc844d3aa96415676f820`)
снял хэши 17 кандидатных артефактов до и после запуска
(`logs/bindings-before.log` sha256 `1e75cc88…`,
`logs/bindings-after.log` sha256 `906e0a15…`; файлы различаются только
строкой заголовка с UTC/label, все строки хэшей попарно равны —
`candidate_bindings_unchanged=True` в `logs/diag-summary.log` sha256
`2a4f91df…`). Кандидат, его счётчики (`N=58/r=1/n=1/3`) и замороженные
артефакты не изменялись; новые файлы — только evidence-only диагностика
под `evidence-round1/` (fixture `diag/DiagProbe.cs` sha256 `4d537f03…`,
host `host/Program.cs` sha256 `f7bb2721…`, собственные сборки под
`evidence-round1/build/`).

Среда: dotnet SDK `10.0.401`, python `3.10.12`, target
`x86_64-pc-linux-gnu` (WSL2, AMD Ryzen 7 5800HS) —
`logs/env-*.log`; `LD_LIBRARY_PATH` диагностического запуска —
кандидатная сборка первой (`evidence-round1/runs/run-diag-seed41-badmessage.log`).

## 2. Диагностический сценарий (evidence-only, не кандидат)

Отдельный evidence-only callback `DiagProbe.BadMessageAdjust.Adjust`
регистрируется тем же хостом как тело того же generated adapter
(`CallbackAdapter.Body = BadMessageAdjust.Adjust`, делегат
`ContainedAdjust`, `GCHandle.Alloc`, `GetFunctionPointerForDelegate`,
generated setter — тот же паттерн, что у кандидатного хоста; IL
diag-хоста: `logs/il-inspector-diaghost.log` exit 0 — вызывает generated
`managedCaller`, rooting-вызовы на месте). При seed `41` тело печатает
`DIAG_FIXTURE_THROW` и действительно бросает обычное managed-исключение
`DiagProbe.BadMessageException`, чей переопределённый `Message` при
чтении печатает `DIAG_MESSAGE_GETTER_ATTEMPT` и выбрасывает второе
различимое обычное исключение
`System.InvalidOperationException("second-exception-from-Message-getter-step58-diag")`.
Fixture сама `Message` не читает; diag-host в unexpected-handler'е печатает
только тип исключения, никогда `Message`.

Команда (единственный запуск раунда):

```bash
python3 .pdca/issue-104-105/rv1/step58/evidence-round1/run_diag58.py   # exit 0; failures=[]; bindings unchanged
# внутри: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/evidence-round1/build/host-out/UnifiedFaultDiagHost 41
```

## 3. Фактическая трасса и фактический исход (различение без предвзятости)

Единственный запуск: `runs/run-diag-seed41-badmessage.log` (sha256
`0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96`).
Один процесс, seed=41 (успех дал бы payload 124):

`HANDLE_ACQUIRED count=1` → `CALLBACK_REGISTERED nonzero=True` →
`BRIDGE_BEGIN_CALL` → `LOADER_ENTER` (generated `managedCaller`, seed=41) →
`LINK1_MANAGED_CALLER_ENTER` → stage 1 `kernel-enter value=41` → stage 10
`transition-enter value=41` → `CALLBACK_ADAPTER_ENTER invocation=1 arg=41` →
`DIAG_FIXTURE_ENTER invocation=1 arg=41` →
`DIAG_FIXTURE_THROW invocation=1 arg=41
exceptionType=DiagProbe.BadMessageException` →
`DIAG_MESSAGE_GETTER_ATTEMPT secondThrowType=System.InvalidOperationException
secondThrowMessage=second-exception-from-Message-getter-step58-diag` →
**процесс завершён сигналом: exit=-6 (SIGABRT)**; stderr (не пуст):

```
Unhandled exception. System.InvalidOperationException: second-exception-from-Message-getter-step58-diag
   at DiagProbe.BadMessageException.get_Message() in .../evidence-round1/diag/DiagProbe.cs:line 29
   at UnifiedFaultGenerated.CallbackAdapter.ContainedAdjust(Int32 value, Int32& payload) in .../step58/build/generated/ManagedCaller.cs:line 89
```

Различение исходов (запрошено CHECK): штатный вариант — `CALLBACK_ADAPTER_CATCH`
с outcome=1 до C ABI, native stages 12/13, `LINK5… nativeReturned=true`,
ровно один caller fault, `HANDLE_RELEASED` и `RESULT=` — **не наступил ни
один из этих маркеров** (все счётчики 0 в `logs/diag-summary.log`).
Вместо этого преобразование прервано чтением `Message` внутри catch-блока
adapter'а (строка 89 generated `ManagedCaller.cs`): виртуальный
`Exception.get_Message` выбросил второе исключение, оно вышло из
adapter'а как unhandled (стек выше), native return не состоялся,
clean-up в этом запуске не исполнился (`CALLBACK_CLEARED`/`HANDLE_RELEASED`
отсутствуют; `HANDLE_ACQUIRED count=1` до вызова — единственный
handle-маркер). Один pid/osTid на всём отрезке до прерывания
(1402714 — см. лог). Исход установлен трассой и стеком, не exit code
одним: exit=-6 сам по себе ничего не доказывает, но в связке с
последовательностью событий однозначно различает два запрошенных случая.

Что это свидетельство показывает и не показывает: на неизменном
замороженном adapter'е чтение `Message` внутри handler'а способно
прервать преобразование в `fault` до возврата через C ABI для
исключения с бросающим getter'ом `Message`. Это наблюдение за одним
диагностическим типом; утверждение о поведении для прочих типов getter'ов
и вердикт по `105-SYNC-CONTAIN-2` принадлежат recheck CHECK.

## 4. Пределы

Один evidence-only тип исключения с бросающим `Message`; одно чтение
`Message` в диагностической печати handler'а; одна машина/рантайм/процесс;
fatal-пути переопределённого `StackTrace`/`ToString` не упражнялись;
кандидат не изменялся и не пересобирался, поэтому это свидетельство о
замороженном adapter'е, а не о каком-либо исправлении (исправление —
отдельный корректирующий DO после вердикта recheck, если CHECK его
потребует). Автокоммита до принятия не выполняется.

### evidence-round1/runs/run-diag-seed41-badmessage.log (verbatim, sha256 0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96; exit=-6 SIGABRT baseline)

# run run-diag-seed41-badmessage.log
recorded_utc_start=2026-12-28T03:16:41Z
recorded_utc_end=2026-12-28T03:16:41Z
cwd=/home/alex/sources/kolt-lang-worktrees/issue-104-105
argv=['/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/evidence-round1/build/host-out/UnifiedFaultDiagHost', '41']
env_LD_LIBRARY_PATH=/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/build:/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/build/host-out:/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/build/generated-out:/home/alex/.local/llvm-14/usr/lib/llvm-14/lib:/home/alex/.local/llvm-14/usr/lib/x86_64-linux-gnu
step58 evidence-round1 SINGLE diagnostic run on unchanged candidate adapter/library: seed=41 -> DiagProbe.BadMessageAdjust throws BadMessageException whose overridden Message getter throws System.InvalidOperationException (second-exception-from-Message-getter-step58-diag) when read; outcome NOT prejudged (normal fault return vs conversion interrupted/crash distinguished by this trace and factual exit only)
exit=-6
--- stdout ---
HANDLE_ACQUIRED count=1 handle=0x7B75398F13A0 pid=1402714 thread=1 osTid=1402714 role=rooted_delegate_diag
CALLBACK_REGISTERED cbPtr=0x7B74BAE12748 nonzero=True pid=1402714 osTid=1402714
BRIDGE_BEGIN_CALL callId=1 pid=1402714 osTid=1402714 beginCalls=1
LOADER_ENTER generatedManagedCaller=UnifiedFaultGenerated.ManagedCaller.managedCaller callId=1 mode=registered-diag seed=41 pid=1402714 thread=1 osTid=1402714 role=loader_only
LINK1_MANAGED_CALLER_ENTER callId=1 seed=41 pid=1402714 thread=1 osTid=1402714 path=ordinary_pinvoke_cdecl_no_suppress_callconv
NATIVE_TRACE callId=1 stage=1 stageName=kernel-enter value=41 pid=1402714 osTid=1402714 traceSeq=1
NATIVE_TRACE callId=1 stage=10 stageName=transition-enter value=41 pid=1402714 osTid=1402714 traceSeq=2
CALLBACK_ADAPTER_ENTER invocation=1 arg=41 pid=1402714 thread=1 osTid=1402714
DIAG_FIXTURE_ENTER invocation=1 arg=41 thread=1 osTid=1402714
DIAG_FIXTURE_THROW invocation=1 arg=41 exceptionType=DiagProbe.BadMessageException note=Message-getter-throws-on-read thread=1 osTid=1402714
DIAG_MESSAGE_GETTER_ATTEMPT secondThrowType=System.InvalidOperationException secondThrowMessage=second-exception-from-Message-getter-step58-diag
--- stderr ---
Unhandled exception. System.InvalidOperationException: second-exception-from-Message-getter-step58-diag
   at DiagProbe.BadMessageException.get_Message() in /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/evidence-round1/diag/DiagProbe.cs:line 29
   at UnifiedFaultGenerated.CallbackAdapter.ContainedAdjust(Int32 value, Int32& payload) in /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/build/generated/ManagedCaller.cs:line 89

## Corrected-build diagnostic evidence (attempt n=2, verbatim)

### evidence-round2/evidence-report-step58-round2.md (verbatim, sha256 738d886d2e8ada3ea536967e2d23737975232765ab8832a73d82dd9388c39345)

# Evidence report — Step 58 corrective round 2: повторный seed-41 сценарий на исправленной сборке

Статус: corrective-свидетельство при `N=58/r=1/n=2/3` для recheck по
дефекту `105-SYNC-CONTAIN-2/callback-fault-diagnostic` (fix 1:
защищённое чтение `Message` в generated adapter). Вердикт не выносится.

## Сценарий (тот же, что негативный baseline n=1)

Evidence-only тело `DiagProbe.BadMessageAdjust` (байт-в-байт то же, что
в раунде 1: fixture sha256 `4d537f03257489bef0fafcb3f366eec827edf3193e25a309f8eb89357867a629`,
host sha256 `f7bb27211082bf01011c8cf60684cfef628087adabbce2342602dc892c9d6832`)
на исправленном кандидатном adapter'е: diag-host ссылается на уже
собранный кандидатный `UnifiedFaultGenerated.dll` напрямую (копия сверена
по хэшу), `libunifiedfault.so` грузится из кандидатной сборки
(LD_LIBRARY_PATH); привязки кандидатных артефактов до/после запуска равны
(`logs/bindings-before.log`/`bindings-after.log`,
`candidate_bindings_unchanged=True` в `logs/diag-summary.log` sha256
`105ca55894f55a30d143bfc3c15083ae1b66e0270b5d45e43a83af4032efbcb8`).
Команда: `python3 .pdca/issue-104-105/rv1/step58/evidence-round2/run_diag58.py`
(exit 0); внутри ровно один запуск host с seed 41.

## Фактический исход на исправленной сборке

`runs/run-diag-seed41-badmessage.log` sha256
`25e1b536df94f6ce6e911ad6ad7c429bba7a1df07f5bf20dc257e91f88e5e2cc`,
**exit=0, stderr пуст**, один pid/osTid:

`HANDLE_ACQUIRED` → LINK1/stage1/stage10 (seed 41) →
`CALLBACK_ADAPTER_ENTER invocation=1 arg=41` →
`DIAG_FIXTURE_THROW exceptionType=DiagProbe.BadMessageException` →
`DIAG_MESSAGE_GETTER_ATTEMPT` (второе исключение
`InvalidOperationException` из getter'а) →
`CALLBACK_ADAPTER_CATCH exceptionType=DiagProbe.BadMessageException
exceptionMessage=<message-getter-threw> outcome=1 payload=0` →
stage 12/13 dummy 0 без success-стадий → `LINK5… outcome=1
nativeReturned=true` → ровно один `DIAG_CALLER_FAULT_OBSERVED
UnifiedFaultGenerated.MixedFaultException afterNativeReturn=true` →
`CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` → `RESULT=DIAG_COMPLETED seed=41 outcome=1 payload=0
successResultWouldBe=124 observed=fault adapterInvocations=1
diagFixtureInvocations=1 handleAcquired=1 handleReleased=1
callbackCleared=1`.

Сравнение с сохранённым негативом n=1 (`evidence-round1/…` sha256
`0082adf0…`, exit=-6 SIGABRT, после getter-attempt — unhandled стек в
`ContainedAdjust`, без catch/native/caller/cleanup): тот же сценарий на
исправленной сборке доходит до fault outcome=1 штатно. Затронутые
варианты подтверждены на той же исправленной сборке кандидатным runner:
targets seed 29/30, success seed 7 и extreme, missing seed 7 — все как
на n=1 (см. observation §4); детали — в `logs/unifiedfault-summary.log`
и verifier 211/211.

Пределы: один диагностический тип с бросающим getter'ом `Message`;
прочие diagnostic-аксессоры и fatal-пути не упражнялись; кандидат n=1 и
его негативная трасса сохранены в `n1-snapshots/` и `evidence-round1/`
без изменений. Автокоммит — только после приёмки.

### evidence-round2/runs/run-diag-seed41-badmessage.log (verbatim, sha256 25e1b536df94f6ce6e911ad6ad7c430bba7a1df07f5bf20dc257e91f88e5e2cc; exit=0 corrected)

# run run-diag-seed41-badmessage.log
recorded_utc_start=2026-12-28T03:20:19Z
recorded_utc_end=2026-12-28T03:20:19Z
cwd=/home/alex/sources/kolt-lang-worktrees/issue-104-105
argv=['/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/evidence-round2/build/host-out/UnifiedFaultDiagHost', '41']
env_LD_LIBRARY_PATH=/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/build:/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/build/host-out:/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step58/build/generated-out:/home/alex/.local/llvm-14/usr/lib/llvm-14/lib:/home/alex/.local/llvm-14/usr/lib/x86_64-linux-gnu
step58 corrective round2 SINGLE diagnostic rerun of the SAME seed-41 scenario on the CORRECTED candidate adapter/library (protected Message read): seed=41 -> DiagProbe.BadMessageAdjust throws BadMessageException whose overridden Message getter throws System.InvalidOperationException (second-exception-from-Message-getter-step58-diag) when read; n=1 negative baseline preserved in evidence-round1/ and n1-snapshots/; outcome recorded factually by this trace and exit only)
exit=0
--- stdout ---
HANDLE_ACQUIRED count=1 handle=0x749AE94413A0 pid=1409587 thread=1 osTid=1409587 role=rooted_delegate_diag
CALLBACK_REGISTERED cbPtr=0x749A6A612748 nonzero=True pid=1409587 osTid=1409587
BRIDGE_BEGIN_CALL callId=1 pid=1409587 osTid=1409587 beginCalls=1
LOADER_ENTER generatedManagedCaller=UnifiedFaultGenerated.ManagedCaller.managedCaller callId=1 mode=registered-diag seed=41 pid=1409587 thread=1 osTid=1409587 role=loader_only
LINK1_MANAGED_CALLER_ENTER callId=1 seed=41 pid=1409587 thread=1 osTid=1409587 path=ordinary_pinvoke_cdecl_no_suppress_callconv
NATIVE_TRACE callId=1 stage=1 stageName=kernel-enter value=41 pid=1409587 osTid=1409587 traceSeq=1
NATIVE_TRACE callId=1 stage=10 stageName=transition-enter value=41 pid=1409587 osTid=1409587 traceSeq=2
CALLBACK_ADAPTER_ENTER invocation=1 arg=41 pid=1409587 thread=1 osTid=1409587
DIAG_FIXTURE_ENTER invocation=1 arg=41 thread=1 osTid=1409587
DIAG_FIXTURE_THROW invocation=1 arg=41 exceptionType=DiagProbe.BadMessageException note=Message-getter-throws-on-read thread=1 osTid=1409587
DIAG_MESSAGE_GETTER_ATTEMPT secondThrowType=System.InvalidOperationException secondThrowMessage=second-exception-from-Message-getter-step58-diag
CALLBACK_ADAPTER_CATCH invocation=1 arg=41 exceptionType=DiagProbe.BadMessageException exceptionMessage=<message-getter-threw> outcome=1 payload=0 pid=1409587 thread=1 osTid=1409587
NATIVE_TRACE callId=1 stage=12 stageName=transition-fault-detected value=0 pid=1409587 osTid=1409587 traceSeq=3
NATIVE_TRACE callId=1 stage=13 stageName=kernel-fault-return value=0 pid=1409587 osTid=1409587 traceSeq=4
LINK5_MANAGED_CALLER_ERROR_RETURN callId=1 seed=41 outcome=1 code=1 payload=0 pid=1409587 thread=1 osTid=1409587 nativeReturned=true
DIAG_CALLER_FAULT_OBSERVED count=1 callId=1 seed=41 exceptionType=UnifiedFaultGenerated.MixedFaultException outcome=1 payload=0 pid=1409587 osTid=1409587 afterNativeReturn=true
DIAG_TRACE_CALLS callId=1 seed=41 traceCalls=4 pid=1409587 osTid=1409587
CALLBACK_CLEARED count=1 ptr=0x0 pid=1409587 osTid=1409587
HANDLE_RELEASED releaseCount=1 pid=1409587 osTid=1409587 beforeExit=true
BRIDGE_END_CALL callId=1 expectedCallId=1 pid=1409587 osTid=1409587 endCalls=1 traceCalls=4
RESULT=DIAG_COMPLETED seed=41 outcome=1 payload=0 result=0 successResultWouldBe=124 observed=fault adapterInvocations=1 diagFixtureInvocations=1 handleAcquired=1 handleReleased=1 callbackCleared=1 pid=1409587 osTid=1409587
--- stderr ---

## Candidate identity pins (verified at packaging against the corrected frozen candidate)

- observation-step58.md 9e2669b196944a46a1186681b4287bb4bc31bb0ae28af4a66a79b9416780c4d2
- do-report-step58.md 7cbc4304ac1b6382c6d13f15dd8157cc45334ba2b28255f7152c7d06cf063f1a
- samples/unifiedfaultsync.kolt 8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21
- samples/rejected-triple.kolt fcc8177ea6f7976bbc8e35b57e034b6e92aaef7fbc977ae6ad0a7e7d4cd249a4
- samples/r-adjust-nested.kolt a3abc3f67c6f604338b03e39461aca11c12b6db7a0b1bc371dc78a2fed49b99a
- samples/r-await.kolt d667e8f2e294b95594d7089a2f1483bc59dd5d8ad45d02bed2fdab7506b1efdf
- samples/r-managed-adjust.kolt 90df4ae939d5b16196f295be6d04b6fcf9a92a6d8f30e299930e14a2bdb04f8b
- samples/r-stringtype.kolt c07c6a2033cc63c075e5e82d8ec4a731f1d32e311e95e55b262c372aba01f901
- samples/r-unannotated.kolt 921747b3fa7f81491d9d206d4492cbde0d9bc456e1aa57acc93bb3221d31f9e1
- samples/r-unknown-call.kolt b2137430b2765109800dc57c3fd461dfc32effd4dc0a22a6600cbb9fff8dc7d3
- compiler/kolt_unifiedfault_native.py 8ba7647d38e6e06c5aaccc333c2a50d6f34adfafc236c7e23cf05c9b641425c4
- fix58_n2.py 4a7b2d69db9f45672586039b0246cdab76dc3680cb9e3445d559689a0179bf58
- snapshot_n1_58.py 9f86b3e9d8f95d5475532b9d0475020419fb52d9092720607151428b8e6c965b
- open_corrective58.py bc4b99b106ab3bc2dd524ab765bd954f05044758395c17e1cbdcc765c2264fb0
- transform58.py e65f9af2bfb7ecf9ca679aeec6c4ddac736f989a5ba9ab23edfa224de5995424
- bridge/bridge.c cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2
- fixture/SyncProbe.cs 2ecd1502193e800887d35c56bb780774415034b1acdb67e4fe2ec07919139f7b
- fixture/InteropProbe.csproj 652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
- host/Program.cs 17fe19eff825543a2a356a757596ac5a77b7462853c2475f8ace45acaf20ca2c
- host/UnifiedFaultHost.csproj b989360173f27a3f8c91c4543a45cc3fd7ac09d031420b23d4de76f46446210f
- inspector/Program.cs 9c072f64e8afaf60d7a2b4ed6cd6cd17cfada7ff631039a154dc7fb18cf053f1
- inspector/Step58Inspector.csproj a36968f1116a6e7d7d37db9d12a389f52873cb24ad81b5f331a5ce008244687c
- build/generated/ManagedCaller.cs e010b64ede8296ab808ce8d11cdcdbce9b7636d2949ec8acf8b69d8a2ced864b
- build/generated/UnifiedFaultGenerated.csproj ff89b435e330d8705a5fb666b9552caaaa81a614ebf946743d9273d47aafd963
- build/unifiedfault.ll 65cf36689b6c398bc2a1f625d5befcc95133b159bb4d2414c616cf58912bfcb4
- build/unifiedfault-capability.json 385cd877ce12bc42ead566d9ac5edb8bfa76fc25f5274a917a99746730b70d0a
- build/unifiedfault.o a8a22bc8fa959315786b57bb81ddf81ee05aa803efe59ffe1b11904387301ba4
- build/libunifiedfault.so 499d408d76a8a08c76788d3c0fafdd58ffc0e29ab883e75fc44bd0716009e5c0
- build/metadata-descriptor.json 9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
- run_step58.py 7f4fcdee009e6bb702e88dbe2387861b88238dd5410cf2197c50f6928da5f003
- verify58.py 3788831e5095f001b5be3a516a88b6039884ab77e3e275b54cac3ff7e18ff8da
- collect_compat58.py 9296a212f9ea7dc982bc764b96f3dd9c1d69a360da8006545f664b07c372d09a
- freeze_correct58.py 60d249bfb4d6313ee4d0bd53a192139f91be654c07d197a7afe1c3c54be62624
- copy_checkpoint_freeze58_n2.py d841436ee44766575e1dade28bcbab979843a444c708024973aadf418a1309fb
- build_packet58_n2.py c3bf9a5f10c8d80885e5934834e9ef6f5e154262e0b5987fe0f9d609116b4c06
- n1-snapshots/manifest.log 0107a29e796af13f094c7d0a5affcdd264198871ab2d2b4299d59dba44528f51
- n1-snapshots/run-diag-seed41-badmessage-negative-n1.log 0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96
- runs/run-registered-seed29-unified-fault-format.log c31a035cb678397f694289d2610f7935e9bc1f79945162882ae96da840aeb355
- runs/run-registered-seed30-unified-fault-invalidoperation.log b6cc4c34af9c5e666119408a5d475d53a9ba00068f107feb4648d08266317269
- runs/run-registered-seed7.log bcc81ffc40afd9397ecc277fadc62462f33cd84c1af796f1e7befe2b03bffea0
- runs/run-registered-seed-2147483648-extreme.log 89382145066e32e2677e2bbf016de7f21c2b74035df4894fcccd0a4ebabf8a33
- runs/run-missing-seed7.log 606347a0d7b9effe8ef921511afebe1e69427309b5ecaaab7f4a197d393a7473
- runs/run-usage-noargs.log 9e72bc743e1f1b8ff1ec9ce3361d0b0cd998282a85a5b16a83013238e0830ac9
- runs/run-usage-noseed.log b80838709e60be0bb065f3140244175e868b9e6b38045e5b6dabece54df3470d
- runs/run-usage-badmode.log 892e66790fb36f6cbe500cff3ae80b9f8fc4329aead3cd55f26765152503bac7
- runs/run-usage-badseed.log 4cf11d30b988e2222c8b1b27f47cd3c63d11b227cce579457cbb1d11b38b3ffd
- evidence-round1/runs/run-diag-seed41-badmessage.log 0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96
- evidence-round1/evidence-report-step58-round1.md 2c836e3fdc5168a6353fcc6532f601f41fdcb28dbd9c1586a17670f33026b558
- evidence-round2/evidence-report-step58-round2.md 738d886d2e8ada3ea536967e2d23737975232765ab8832a73d82dd9388c39345
- evidence-round2/runs/run-diag-seed41-badmessage.log 25e1b536df94f6ce6e911ad6ad7c430bba7a1df07f5bf20dc257e91f88e5e2cc
- evidence-round2/logs/diag-summary.log 105ca55894f55a30d143bfc3c15083ae1b66e0270b5d45e43a83af4032efbcb8
- evidence-round2/run_diag58.py 2f80d751051c2eb421297f1afa632cc7758ae55c1a4daa7f3cfe35db016c49fe
- logs/verify-step58.log 7d8f9dd0e4ce0098bcbf564e1526a88b84657a4c96c02a474333e8fac77990c1
- logs/compat-step58.log 65aa6c8f995db25a4d2598e5d3212cff7a5cc88b6f89e8316d80137ab07a1be7
- logs/task-start-compat-step58.log 96bd4113ea684a7ec0ef761083225fa61a9003b1d01aab592f78e30335c93443
- logs/unifiedfault-summary.log f63993793d410862456d10126a8f718e986d3968e5cd410d5a14cb7b09ad007d
- logs/metadata-inspector-generated.log fd32c9faf63d5c265f10ea71361efebba0c12bec68c4bbe43f3aa55173da1d9b
- logs/metadata-inspector-host.log 21d51df2b6e60d58bf71e1ff5951d2c2eb903d7815722d1d0a8a2b874c5f7ab6
- logs/il-inspector-generated.log d2865829722a33b8fefe09c364cc24b16c0c0be7ba7b5cb0ee292865c2a67256
- logs/nm-unifiedfault.log deb1d5e0a609fba94787b4263d8597dd4af36c23bd6007a9d773214fef19ef1a

Originals bound unchanged at packaging (exact hashes re-verified by make_ready58_corrective_recheck.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281.

## Frozen packet body (complete check.md + pdca-coder + pdca-dotnet sections + frozen PLAN, verbatim from the attested packet)

===== pdca references/check.md =====
# CHECK: evidence, criteria and verdict

Reference for the CHECK phase: the procedure delivered to `pdca-check`. The base contract
(`../SKILL.md`) owns the state machine, the phase exits and the host and permission boundaries; this
file holds what CHECK receives, how it verifies, and what its verdict carries.

## How this reference reaches you

The executor packages this file's **complete contents inline** in every
`pdca-check` dispatch file for a candidate — first CHECK, recheck, step, item or integration.
Read the `.pdca/**` handoff named by the driver through its end marker (continue partial reads).
CHECK has no permission to read the installed reference. If the complete text is absent,
truncated or visibly incomplete, CHECK returns an explicit blocker and no verdict; it does not judge
from the agent prompt alone.

## What CHECK receives

The original task, the acceptance criteria by exact reference to their source (the original task for
user-supplied criteria; the saved plan for PLAN-derived criteria), the frozen candidate's identity,
and the available evidence and observations. Later handoffs use exact references and stable
criterion IDs, not a second paraphrased criteria set. It also receives counters `N`, `r`, `n/3` from
the status, never restated from a brief or earlier turn; the **defect history** (stable defect keys,
observed revisions/attempts, applied fix count, last outcome); and, on a loop-back, the previous CHECK
report and the finding it routed. CHECK takes none of these as established: it assesses the task and
criteria itself, verifies the result against them, and treats the author's restatement as no evidence.

The driver verifies model independence. Judge the candidate and return your verdict
without requesting or waiting for confirmation of your own model or effort.

CHECK is read-only and judges; it runs no proving action and delegates nothing. Its file reads
are limited to `.pdca/**` for task records and evidence.
An observation or run its chosen method needs is requested through the driver, which has
`pdca-executor` produce it or `pdca-scout` observe it.

CHECK is acceptance against the recorded criteria, not a general code review. For a formal
criterion, judge the evidence that demonstrates it (for example, the build exit status or a
validator's coverage and findings). Verify software behavior with tests or direct execution of the
program or API through `pdca-executor`; source text and a successful build alone do not prove
behavior. Accept equivalent solutions on equally strong evidence. Reject a method only for a
demonstrated failure or a binding constraint; cite its source. If the requested result itself
is not behavior (for example, documentation),
`pdca-scout` can make a targeted observation in place and report the criterion-specific finding.

## Evidence packaging

CHECK confirms the frozen candidate identity and criterion IDs, then chooses a verification method
for each criterion before judging evidence completeness. Completeness is the evidence those actual
criteria need under the chosen methods, bound to the candidate — not a pre-method audit of every
manifest link or referenced artifact. Keep the candidate in its checkout. Do not copy or stage
changed product files or diffs under `.pdca/`, or send them inline. CHECK neither requests changed
files nor treats their absence as missing evidence. Persist run logs, measurements, and targeted
observations bound to the candidate instead.

Do not inline a file inventory into the CHECK brief. For large outputs, select a criterion-specific
machine check that runs against the candidate in place.
Have DO return concise, candidate-bound results: the method, coverage (files expected and examined),
exit status, failure counts, a bounded set of actionable examples, and a pointer to the full report.
Read specific report sections only where needed to judge the criterion. Sampling is not proof of
full coverage when the criterion requires it; use a full machine check or mark it unverified.

Missing optional evidence unused by the chosen methods is diagnostic only. For a real gap,
consolidate requests by round: name the criteria, missing observations and proving actions,
including relevant variants. A case inventory is not evidence of behavior. Reuse applicable
logs and results; request only missing or invalidated cases where separable. DO may write and
run a temporary verification probe on the frozen candidate. Preserve its evidence. If a required
behavior or a test required as part of the deliverable is missing, route corrective DO.

## Candidate identity

DO identifies the frozen result and binds each evidence item to the inputs and conditions it actually
covers: relevant product/source, tests, build settings and outputs, runtime configuration, and
meaningful environment. Here, current evidence means applicable to the current result, not necessarily
newly executed. A commit or `HEAD` is a useful locator, not an all-purpose identity test.
Status, logs, manifests, evidence packaging and commit-only changes are bookkeeping unless they change
one of those inputs, are themselves part of the requested result/criterion, or the task explicitly
requires an exact revision. A `HEAD` mismatch alone neither invalidates the result nor requires retest
or STOP; establish relevant-input equivalence from available evidence, and use the existing bounded
evidence-gather path for a targeted clarification when it is unclear. No universal hash, manifest or
audit gate is required.

Reuse each run or artifact whose relevant inputs and conditions remain equivalent; a changed input
invalidates only the evidence that depends on it, not the whole pack. Do not repeat unrelated checks.
An explicit exact-revision requirement remains binding: evidence must cover that revision. A changed
product result still needs CHECK; a report-only change is not a product change unless the report itself
is the requested result/criterion. Keep the result identity and the evidence it supplies distinct, with
durable pointers for any evidence CHECK needs. Correcting only evidence or packaging keeps the product
result identity and does not consume an attempt.

For file-backed observations use **relevant hashes** when available: link each finding to its
criterion, source locations, input paths and digests, including dependencies and conditions
that could change the finding. Compare those inputs with the new freeze. For a local wording
change, request fresh quotes and observations only for changed files and dependent claims
(including cross-file agreement). Reuse the rest by original reference with the equivalence
basis. A new manifest digest alone invalidates no observation. Never relabel stale quotes:
unknown dependencies or an unproven match leave the affected claim `unverified`.

## Assess the criteria

Before judging the result, assess the criteria against the original task: do they cover its
mandatory requirements and the explicit cycle scope, do they contradict each other or the task, is
each one judgeable? Every criterion in the recorded PLAN is binding, whether supplied by the user
or added by PLAN. Acceptance requires `met` for each criterion. Missing coverage, contradiction or
an unjudgeable criterion is a criteria defect for PLAN, not a reason to judge the result against a
weaker reading. One failed candidate is not proof that a criterion is unachievable.

Compare the handoff with the exact sources by stable ID. If only transport distorted an
intact original, request correction through the driver before judging. This changes no
revision or counter. Only explicit user input changes supplied criteria.

A pre-existing observation outside the explicit cycle scope is diagnostic; it does not expand a scoped
criterion. An original-task/global mandatory criterion still binds every cycle and is not waived by a
narrow local scope.

A campaign step follows the agreed credit rule. A forecast or work quota substituted for
the threshold is a criteria defect for PLAN, not a failure of the candidate.

**Verify all mandatory requirements in scope.** A checkable requirement referenced directly in PLAN
is part of acceptance without a separate criterion. Route a genuine coverage defect to PLAN, which
may add a derived criterion under `plan.md` §Criteria. CHECK never defines criteria itself.

A proven contradiction or unresolved ambiguity in the supplied input follows PLAN's clarification
and terminal rules. Carry the exact supplied criterion and the concrete defect to PLAN; do not
weaken the criterion or turn it into an implementation retry.

A measurable goal whose value no available method computes is the same class of defect and resolves as
`goal cannot be measured under the available means`, carrying the missing metric, instrument or
comparable basis — never a proxy invented at CHECK time.

## Verify the result

CHECK verifies that assumptions are justified and conclusions are supported by the evidence, and that
the parts of a composite result are consistent with each other. Findings for one candidate must not
be generalized to the whole goal without additional evidence.

CHECK chooses the verification method and the evidence sufficient for each criterion. Where the
original task prescribes a method, source or tool, that constraint is respected; otherwise the choice
is its own and never inherited as binding from PLAN. A successful check establishes only what its
method examined, so a criterion is judged on that, not on the report about it.

**Equivalent proof.** If the target architecture hides the direct signal, assess an exact
indirect proof before requesting another run. In the criterion row record the deviation:
direct signal, demonstrated limitation, alternative evidence refs, inference, scope and limits.
Check that no failing case fits the observations. Respect any required method or artifact;
a proxy or ambiguous match stays `unverified`. This is a method choice, not an exception or
a weaker criterion. If the standard needs PLAN clarification, send those facts through the
driver and independently assess the recorded answer in this cycle. Only a real contract
change warrants a revision. A preferred artifact format alone never justifies STOP.

If the evidence leaves a substantive dispute or DO and CHECK cannot resolve a failure, ask
the driver for expert diagnosis, new facts or concrete instructions under the base contract's
§Escalation — expert review (`pdca-escalate`). Evaluate that input independently. You retain
the verdict. Missing evidence alone follows the gathering rules.

## Recorded exceptions

An exception may be accepted only from the fixed catalog — **environment/infrastructure**,
**tooling incompatibility**, **scope/resource policy**, **historical provenance** — each with its
evidence and the substitute that covers the requirement. The same class in three or more units of
one campaign is a **systemic defect**, not a fourth exception. A PASS introduces no new exception
class.

## Matrix and findings

One row per criterion: a stable criterion ID, its status `met | unmet | unverified`, a specific basis
or reason, and the evidence pointer where one applies. Numbers appear where the criterion is
quantitative, a command and exit status where a run decided it. A row distinguishes what was
observed, what rests on an assumption and what remains unknown; evidence that resolves nothing
leaves the status `unverified`, and a missing check is not a pass. Matching result identities do not
establish content correctness.

A finding names the criterion or original requirement it concerns (by ID where one exists), its
severity, the reason and the concrete evidence, and carries its own status — `confirmed`, `refuted`,
`unverified` — separately from the criterion status. For a confirmed product defect give its
stable failure key, the checked `N/r/n` and any previous applied fix it refutes. Reuse the key
across revisions. Distinguish a new failure under the same criterion from a recurrence.

## Verdict and routing

The verdict is `accepted` or `not accepted`, with the criteria matrix, the findings, the criteria
assessment (coverage, contradiction, judgeability), the verification limits — what was established
and what remains unknown — the next authorized transition and its reason, and the confidence and
gaps: what is verified and what remains an assumption.

**A campaign step is never refused for being small.** Accept supported progress in the agreed
direction meeting the applicable floor after uncertainty and adverse effects, or new
decision-relevant knowledge, when every other step requirement is met. A forecast is never a
threshold. This verdict covers only the checked scope.

Judge any required Git outcome on evidence. Neither a DO handoff nor your verdict sets
commit or push policy. If a governing constraint conflicts with a required action, use
**CHECK → PLAN** with the clause and affected requirement. Do not attach a new `record-only`
condition to acceptance. A restriction on push alone does not block a local commit.

- **→ DO** — separate corrective work for a confirmed implementation defect from a re-gather to obtain
  required evidence. Name the exact missing evidence and the proving action; the driver routes
  the request to the executor. Label observation regeneration, receipt repair and rebinding on
  unchanged product inputs as evidence-only, even on the last attempt.
  Route newly identified proving work even if another action for the same criterion has
  exhausted its allowance.
- **→ PLAN** — a real criteria defect: criteria wrong or incomplete against the original
  requirements, contradictory, unjudgeable, or actually unachievable. A failed implementation or a
  failed verification method is not such a defect. Refer a disputed proof standard for clarification
  under §Verify the result without presuming a revision. For a mandatory gap after a spent allowance,
  apply §Feasibility review even if no criteria defect has yet been established.
- **→ ACT** — the result is accepted; or the terminal case of the base contract's §CHECK and
  §Escalation — expert review (`pdca-escalate`): substantive product failures exhausted the revision and
  the mandatory expert review found no criteria defect, so ACT finalizes `incomplete`/`STOP` with no
  false PASS.

Counter effects and their recording stay in the base contract's §State machine and counters.
Re-gathering evidence changes neither revision nor attempt counters. **Apply the two-round allowance
to each proving action, not to a criterion as a whole.** Give each action a stable ID based on
the case and the work required. For example, live ordering on PostgreSQL and on SQLite are
different actions, even under the same criterion. Record the action ID, criteria, round, and outcome
in status. Keep the same ID for the same work across requests; changes to wording, criterion IDs,
or grouping do not renew the allowance. Continuing an interrupted assignment uses the same round.

### Feasibility review

When an action exhausts its allowance and a mandatory criterion remains `unverified`, return
`not accepted` and route by the evidence:

1. If another available proving action can close the gap, route it to DO.
2. If an external failure prevents obtaining the evidence, apply §Recoverable CHECK blocker after
   a spent allowance below.
3. Otherwise **CHECK → PLAN is mandatory** before any STOP or campaign boundary decision. Report
   the criterion ID and source, the attempted actions and rounds, their diagnostics, and which
   outcomes the evidence cannot distinguish. Explain why no available action closes the gap.
   Request a review of judgeability and achievability, not a choice of verification tool.

### Recoverable CHECK blocker after a spent allowance

If the preserved diagnostic establishes a resource, capability or transport failure that prevents
producing or accessing required evidence within CHECK's existing permissions — without establishing a
failed product result or a criteria defect — report the precise resource blocker. The driver routes
recording of it to `pdca-executor`, the sole status writer, and keeps this same CHECK active under base
§Recovery with `N`, `r`, `n/3` and defect history unchanged. This is not a fourth exit or a
`CHECK → PLAN`/`DO`/`ACT` transition; no containing-form boundary is inferred as a fallback. Return
control under existing blocker handling: do not repeat the exhausted action, poll, wait indefinitely,
or change counters.

Resume this pending CHECK only after a host notification or an authorized `pdca-executor`/`pdca-scout`
report, through existing input channels, establishes changed availability. The driver gains no read or
poll rights and does not probe for the change. CHECK may then inspect existing evidence within its
current permissions; this is not a re-gather and changes no counters. If availability has not changed,
do not redispatch CHECK. If the diagnostic or evidence shows a completed proving run that failed, judge
that result normally, never as a resource blocker. A criteria defect still follows CHECK → PLAN, and a
third failed substantive CHECK still requires the base's mandatory expert review before a fourth
attempt. Missing or unverified evidence alone is neither a substantive failure nor an ESCALATE ground.
Only a distinct, sufficiently informed low-confidence feasibility judgment that meets existing
escalation grounds may be referred through the driver; the expert's advice returns to CHECK and does
not select a transition.

## Honest limits

If a completed result cannot be verified, mark the affected criterion `unverified`. An unverified
mandatory criterion blocks acceptance.

A mandatory requirement that is `unmet` or `unverified` prevents acceptance, and the goal is not
weakened to obtain a PASS. A refuted finding stands on independently checked evidence, not on the
author's claim. A genuine user-requested scope change remains possible; it is the user's, and neither
CHECK nor approval of the agent's plan may substitute or narrow a user-supplied requirement or
criterion.

## Retrospective mode (ACT)

An ACT retrospective produces no verdict. Its full contract is the inline retrospective
section of `act.md`, not this candidate procedure.
===== pdca-coder SKILL.md =====
---
name: pdca-coder
description: "Programming evidence, compatibility and safety for PDCA. PLAN selects it for software work; pdca-dotnet inherits it for .NET."
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
---

# pdca-coder: the programming overlay

## Composition

Before applying work, load base `pdca` by exact skill ID. If unavailable, stop and report the exact ID
and host loader's failure. Follow its §Preflight — required skill contracts. Preserve the active form and
overlay selection; if none exists, use base entry PLAN. This overlay adds no cycle, gate, permission
or status shape. Candidate CHECK receives the complete `../pdca/references/check.md` inline;
retrospective CHECK receives only the full retrospective section of `act.md`.

## When it applies

Apply to the software component of the current cycle, step or collection item: code, tests, build
configuration and related docs. Auxiliary verification code does not reclassify a non-coding goal.
Local acceptance covers only its scope.

## Toolchain and lenses

Use applicable user, host and repository requirements, including mandated methods, commands and
thresholds. Otherwise DO chooses implementation, tools and developer verification; CHECK chooses
independent verification per criterion. Use only applicable checks. Project practices take precedence
over generic guidance without overriding the governing contract, task, permissions or safety.
Record why a considered check is inapplicable or a required observation remains unverified.

## Code-specific plan deltas

Preserve the original task and supplied criteria verbatim. State observable correctness, public
behavior, security, measurement and documentation requirements where applicable, including relevant
failure behavior and variants. Record required methods and their sources, not a test strategy or
implementation recipe. Apply §Existing-test compatibility.

## Existing-test compatibility

**Default and baseline.** Compatibility mode is independent of normal/autonomous control mode. Unless
the user explicitly selects `non-backward-compatible`, use `backward-compatible`; an absent or unclear
choice, autonomy, and general plan approval do not authorize changes to existing tests. The baseline
is the unit and integration tests present when the user task starts. Preserve that same baseline
through retries, replans and step cycles of the same task.

**Authorization.** In `backward-compatible` mode, preserve every baseline test and its checks: do not
change, delete, skip, disable or weaken them, directly or indirectly through fixtures, shared helpers,
snapshots or configuration when that changes an existing test. Adding tests is allowed, including in
an existing file, while leaving its baseline tests unchanged. Explicit user consent authorizes only
the named tests and agreed change scope; it does not switch modes or permit further changes. Only the
user's explicit `non-backward-compatible` choice selects that mode. The choice authorizes changes to
the existing public contract and baseline tests within the task scope without separate confirmation;
it does not relax acceptance or quality criteria or override an explicit preservation requirement.

**Public contract.** In `backward-compatible` mode, a required change to an existing public
signature, format or guaranteed observable behavior needs explicit user authorization. A clear
instruction in the task itself can authorize that change; autonomy and general plan approval
cannot. In this mode, permission to change the public contract does not cover existing-test edits,
and test authorization does not cover public-contract changes. Additive work that preserves
existing guarantees does not need this extra decision.

**Handoffs and CHECK.** PLAN records the mode, a reference to the task-start baseline, and the source
and exact scope of any explicit permission, then passes them unchanged to DO. DO preserves them and
passes them with the candidate identity and evidence to CHECK. CHECK evaluates a baseline comparison
produced in place by DO or observed by `pdca-scout`, not the test files or a copied diff. The comparison
must cover each existing-test change against the selected mode and explicit permission; a missing
baseline or authorization is not proof of permission or a pass. CHECK also verifies any change to
an existing public contract against the recorded mode and any applicable scoped permission.

**STOP.** If the requested result cannot be achieved in `backward-compatible` mode without an
existing-test change outside explicit consent, stop DO before making that change. Return `cannot
finish` through the base DO→ACT route with the cause, evidence, affected tests and exact user decision
needed; ACT records STOP under its contract. No autonomous workaround or escalation can waive this
boundary.

Use the same stop as soon as a required, unauthorized public-contract change is established, before
changing the contract. State the current and proposed behavior or signature, the affected callers
and tests where known, and which authorization is still needed. For either stop, ACT follows
[`act.md` §User decision on compatibility](../pdca/references/act.md#user-decision-on-compatibility).

**Status.** In the existing base status record, reference the baseline and record the mode and its
authorization basis; in `backward-compatible` mode also record any explicit user consent and its
scope. In `non-backward-compatible` mode, name each changed existing test, the nature of its change
and the reason. Preserve these records across retries, replans and step cycles of the same task. Use
the base status shape: no new schema, section or status file.

## Code-specific check deltas

CHECK independently judges the actual candidate (the combined result after integration), including
§Existing-test compatibility and every relevant variant of a criterion. A missing observation is
`unverified`, not a product defect. A failure assertion must distinguish the required refusal from
incidental failure; an exception class or nonzero exit alone does not prove its cause. Where an audit
flags a marker or suppression, judge its actual effect, not its presence. For a confirmed pattern
defect, account for all affected sites in the candidate scope. DO and specialists report evidence,
not acceptance.

### Code evidence requirements

- Record each started run separately, including failed, interrupted and over-budget runs. Keep a
  unique run ID, phase, exact argv, worktree/unit/attempt, completion state, actual exit status and
  applicable counts (passed, failed, skipped, warnings, coverage), and a pointer to the full log.
  Preserve completed evidence; retries add records. Never invent an exit code or count.
- Bind artifacts, observations and findings to the actual candidate inputs, including relevant
  uncommitted changes, and cite locations where applicable. A stale build, absent result, or zero or
  wrong selection is not a pass. Record expected selection and cases actually selected; distinguish
  failed or canceled execution from verified product failure.
- For a bug fix, show that the executable regression test fails **for the defect** without the fix
  and passes with it. Preserve both receipts and exit codes under comparable conditions. This is
  a comparison; it imposes no TDD ordering.
- Report applicable quantitative results against a comparable baseline and any required threshold;
  a number cannot replace a mandatory criterion. Build, lint, mutation, coverage and performance
  evidence are required where the task or governing policy requires them.

### Semantic probes

When uncertainty affects acceptance, obtain an observation that distinguishes required behavior from
a plausible failure. DO chooses the probe and shows that the observation did not invalidate the
behavior measured. Preserve baseline tests and keep exploratory code outside the deliverable unless
approved. Evidence-only CHECK requests keep the candidate frozen; a missing required deliverable
test needs corrective DO.

### Coverage evidence lifecycle

Measure the complete required scope when coverage is applicable. A targeted instrumented probe may
answer a local question but cannot replace a required complete gate. Preserve raw artifacts and
reuse adequate evidence while relevant source, tests, build, tool, scope, provider and runtime
conditions remain equivalent. Invalidate affected evidence only; retain a partition only when its
input independence is established. A role, session, revision or attempt change alone is not grounds
to rerun. Failed, incomplete or wrong-selection evidence is never a reusable success. Keep the
prescribed scope and method for campaigns, global metrics and paired measurements.

### Build and test command forms

Choose commands that preserve arguments, exercise the claimed scope and use matching artifacts.
Classify runs by what executed. Respect project gates and authorized boundaries for expensive or
external runs. Confirm scope before consuming shared resources; obtain authorization before
expanding it. Record deviations and retain live handles to avoid duplicate execution.

### Test run safety (every phase — DO and CHECK)

Bound test-host memory, duration and shared-resource use under applicable host and project policy.
Keep logs available during execution and preserve them on failure. Coordinate competing workloads
and protect measurement validity without serializing independent work. Do not kill unrelated or
unknown processes. A resource exit or timeout is a symptom, not a diagnosis. Retry infrastructure
failures only if evidence is still needed and the relevant cause is supported and shown corrected
or recovered; retain the original failed run.

### Security boundaries

Require security evidence when the actual change touches authentication, authorization, credentials,
external input, cryptography or another trust boundary. Treat external input as untrusted; preserve
execution, path and resource boundaries. Before dispatch, sanitize excerpts and diffs (including
deletions and context). Keep raw credentials and
secret-bearing scanner output out of model inputs, transcripts and evidence. Use permitted local
checks or safe existing reports; reduce findings to type and location and presence checks to
`set/not set`. If no safe way to establish a required property exists, mark it `unverified` and
continue the remaining review. CHECK decides; review cannot waive permission or safety.

### Optional specialists

Use available specialists such as `pdca-security-auditor` as needed; otherwise use base roles for facts, execution
and judgment. When stuck, seek missing facts or expert guidance through the governing route. An
expert can suggest concrete instructions or supply new facts; the requesting phase retains its
decision, permissions and responsibility to verify.

## Code-specific do/act deltas

### Parallel DO streams

DO owns decomposition and coordination. If work proceeds in parallel, give each write footprint one
owner and reconcile interfaces; CHECK judges the resulting candidate. Apply §Existing-test
compatibility. Required docs describe the delivered behavior.

### Worktree sub-tasks

If authorized, isolate unit edits within their worktrees and nest unit state and evidence in the
parent cycle. Branch creation, integration and cleanup require authorization; preserve recovery.

### Status, ACT and handoff additions

Apply §Existing-test compatibility. Keep the base defect history and touched-file ledger;
execution-unit metadata is DO's. Nest unit state, criteria, ownership and evidence in
`## DO result`. ACT records the outcome and retrospective, not product or documentation work.
Apply base §Git policy separately to commits and pushes, including in unit worktrees.
===== pdca-dotnet SKILL.md =====
---
name: pdca-dotnet
description: "PLAN selects this pdca-coder extension for .NET work: build identity, symbol evidence, integration and comparable measurements."
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
---

# pdca-dotnet: the .NET/C# overlay

## Composition

This overlay inherits `pdca-coder`. Apply both to the .NET component of the current scope, including C#, F#
and VB. Preserve the original task, supplied criteria, form, overlay selection and permissions.
Before applying work, load base `pdca` by exact skill ID and explicitly load `pdca-coder` by exact skill ID.
If `pdca` is unavailable, stop and report the exact ID and host loader's failure. Follow base
§Preflight — required skill contracts; if
no form is active, use base entry PLAN. Inherit base reference routing and evidence storage;
no separate counter, gate, status record or evidence path. Candidate CHECK receives the complete
`../pdca/references/check.md` inline.

## .NET toolchain and commands

Follow project, host and user requirements. Bind build and test evidence to the compiled product
and test inputs, dependencies and effective settings of the actual candidate, including uncommitted
changes. A commit ID alone is insufficient. Reuse matching outputs; concurrent builds need isolated
outputs and adequate capacity. Build the original candidate in its checkout and persist evidence,
not a project copy. A docs-only change needs no build unless required.

Report the configured runner, selectors, actual selected cases and exit status as interpreted by that
runner; zero or wrong selection is not a pass. Report actual analyzer IDs where relevant and use
results only for analyzers that ran under the effective project policy. Attribute probes to their
actual inputs, provider, configuration and candidate.

### Semantic tooling for C# symbols

When exact symbol identity, reference completeness or rename impact matters, use a permitted semantic
method that can establish the fact. Roslyn is one possible method, not an overlay dependency or
the sole resolver allowed by this skill. Higher-priority host/project requirements and permissions
govern. A permission denial is a policy constraint: do not bypass it or treat it as an automatic
install request. Text matches alone do not establish resolved bindings or complete references;
label them as candidates and state uncertainty. Bind tool evidence to its actual snapshot. If no
permitted method establishes a required symbol fact, report that criterion as unverified under the
base contract; this does not block unrelated criteria or all .NET work.

## .NET check deltas

Keep nullability, analyzer, API and documentation obligations where the task or declared policy
requires them. Required XML or generated docs reflect the delivered signatures and behavior; apply
the project's actual warning and documentation conventions. .NET alone imposes neither bilingual
docs nor a line ending. CHECK alone judges candidate evidence. Missing or stale evidence is
`unverified`, not a product defect.

### Tests are judged on the applicable complete scope

Prove the required scope with actual selected and executed cases. Report skips and missing provider
prerequisites explicitly; compare any skip budget against the applicable complete scope, not a filtered
subset. Keep separately required coverage and integration gates distinct. Report only applicable
metrics and configured thresholds. A broken mutation harness yields no score; a controlled mutant
can demonstrate a specific assertion but cannot stand in for a required full score. Justify surviving
mutants against the criterion where mutation is required.

If discovery and results use different identifiers, retain the mapping for the actual build,
runner, target and selection. An exact transitive join (discovery ID → unique display name →
TRX result ID) can establish case identity. Show both links and full one-to-one coverage,
including parameterized cases. Counts alone, collisions or missing links leave those cases
unverified. A join cannot replace a specifically required native-ID receipt.

### Coverage comparison and report reuse

Bind baseline and candidate to their respective inputs; source equality is not comparability. Compare
the same measurement basis: metric, scope, exclusions, instrumentation, provider and relevant
environment. Report the denominators, including new branches in the candidate; attribute branch
deltas only with a defensible mapping. A filtered diagnostic report cannot satisfy a complete gate.
Combine reports only with comparable configurations and preserved branch data.

Retain raw reports immutably. Reuse valid baseline, raw and summary evidence while their relevant
inputs remain equivalent. A summary failure does not invalidate valid raw coverage; use it to
recover the still-needed report. Neither a new attempt nor a CHECK continuation invalidates evidence.

## .NET do/act deltas

Keep runner, artifact and measurement evidence in the base `evidence_root` and current cycle record.
Keep product files in place and preserve proof and recovery. Cleanup is not a gate; limit it to
authorized task-owned artifacts.

### Freeze order and line endings

Follow project normalization policy. Record candidate identity in place. Evidence must match the
final normalized inputs it measures. If relevant inputs drift, recover affected evidence under the
base identity rule; a stale measurement is not an implementation defect by itself.

### Integration lane

Honor the project's authorized integration scope, boundary, provider configuration and shared-resource
policy. Record any deviation where the run occurred. Unavailable prerequisites or provider skips
cannot prove behavior that requires a real provider.

### Test host safety (DO and CHECK)

Apply `pdca-coder` §Test run safety (every phase — DO and CHECK) in full. Choose resource limits under
the owning policy and preserve partial or failed evidence. Treat OOM and timeout as symptoms;
establish the cause before classifying failure or authorizing a retry.
===== frozen PLAN step58 boundary (verbatim) =====
# PLAN — открыть шаг 58: единый containment managed-исключений в sync callback

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 57 закрыт (`N=57/r=1/n=1/3`), чистый HEAD `6fe6470f5170045f29fd5507e88dc31d06967f9d`. Шаги 47 и 57 исполнили `InvalidOperationException` и `FormatException` в разных вариантах с узкими обработчиками. Это не свидетельство единой защищённой границы. Приёмка A→B остаётся за сценарием шага 29 после подтверждённого yield; порядки и payload шага 56 не расширяют её на `before` или `inline`.

## Результат и приёмка шага 58

**Один сгенерированный синхронный reverse-P/Invoke adapter, который преобразует обычные перехватываемые managed-исключения из тела поддерживаемого callback в `fault` до возврата через C ABI.** Нужна общая обработка на этой границе, а не ещё одна сборка с заменённым типом `catch`.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-SYNC-CONTAIN-1` — из `105-S1`, `105-S3` | На **одной сборке** смешанного прототипа из фактического Kolt-исходника реально исполняются оба отказа: `InvalidOperationException` и `FormatException` из зарегистрированного managed callback. В обоих случаях вызов приходит из сгенерированного native-региона. | Исходники, generated IL/LLVM IR/stubs и события запуска связывают вход в реальный callback, выброшенный тип и тот же adapter. Две специализированные сборки или подставленный в хосте статус не засчитываются. |
| `105-SYNC-CONTAIN-2` — из `105-S3` | Для обычных перехватываемых исключений, вышедших из тела поддерживаемого callback, правило преобразования в `fault` не зависит от совпадения с двумя именами fixture-типов. В проверенных запусках native получает отдельный исход ошибки, не `Int` payload; managed caller получает один отказ после штатного native return. Нет managed unwinding через ABI или успешного результата на отказном пути. | Артефакт границы показывает область действия правила; трассы связывают исключение, ABI-исход и обработку вызывающим. Два прогона сами по себе не доказывают общность правила, а ненулевой exit code не доказывает containment. |
| `105-SYNC-CONTAIN-3` — из `105-S3` | Ресурсы, приобретённые в каждом проверенном вызове, действительны до последнего использования и освобождаются однократно. Сохранены успешный вызов и разделение исхода и payload. | События владения и освобождения видны до выхода процесса. Рецепт фиксирует команды, версии, target и exit codes; успешный контроль отличает containment от отключения callback. |

DO выбирает реализацию границы, CHECK — доказательство. Область проверки — **тело поддерживаемого синхронного callback**, не фатальные отказы процесса, другие ABI-пути или общий CLR exception lowering. Не засчитывать новые async-отказы, конкурентное освобождение, ABA, forced-GC cleanup или статическое владение. Все исходные требования сохраняются; **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=57 → N=58` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 58 с `pdca-dotnet`.**

## Recheck scope and known limits (judge transparently)
- Recheck scope is the CORRECTED frozen Step 58 candidate at `N=58/r=1/n=2/3` (attempt advanced n=1→2 only at the start of substantive correction; `N/r` unchanged), bound by the 60 candidate pins in the frozen pending packet (re-verified at this packaging) plus the round-1 negative diagnostic (labelled regression baseline ONLY — not corrected-candidate evidence) and the round-2 diagnostic on the corrected build.
- Prior verdicts (literal above): CHECK r1 at n=1/3 `not accepted` (`105-SYNC-CONTAIN-2` unverified); recheck round 1 at n=1/3 `not accepted` (defect `105-SYNC-CONTAIN-2/callback-fault-diagnostic` confirmed/unmet on the unchanged n=1 adapter: Message read inside the handler interrupted conversion, SIGABRT exit=-6, no native return/caller refusal/cleanup in the seed-41 call). Fix history is bound above: first confirmed at n=1/3, no prior fix, n=1 snapshot preserved before editing, fix 1 = protected Message read.
- Corrected outcome to judge: on the corrected build the SAME seed-41 scenario (diag sources byte-identical to round 1) converts normally — protected read falls back to `<message-getter-threw>`, fault outcome `1` with dummy payload `0` is produced before C-ABI return, native stages 12/13 refuse by code with no success branch, exactly one caller refusal follows normal native return, handle cleared/released exactly once before exit, host exit 0 stderr empty (round-2 run log verbatim above). Affected targets (seed 29 FormatException, seed 30 InvalidOperationException on one corrected build) and success/extreme/missing controls were rerun with no regression (packet runs/logs; verifier 211/211 incl. snapshot-manifest, protected-read and round-2 checks).
- The n=1 SIGABRT trace (`evidence-round1/…`, exit=-6) is included ONLY as the labelled regression baseline for comparison; it is not evidence about the corrected build. Limits: one diagnostic type with a throwing `Message` getter (other throwing accessors such as `StackTrace`/`ToString` not exercised), exercised fixture types seeds 29/30, single thread/process/machine/runtime; fatal process failures, other ABI paths, general CLR lowering, async paths, concurrent release/ABA and forced-GC cleanup not claimed. #105 whole remains open; defect-closure and criteria verdicts belong to recheck CHECK.
- Freeze-log disclosure (verified at packaging): `logs/external-checkpoint-copy-freeze58-n2.log` (sha256 `5b2a9ee54b85f3e4e36f7f1b1870128334c9692a55c19e25f060ae37c650b16f`) was written after the pending packet was built in the same corrective dispatch, so it is not among the packet pins; its body binds `sha_src=e7f9737f9228d1ade5dccbdaeb81afeeaa7b14d9094f0ca6b88027723ef8bcbc` with `cp_exit=0`/`cmp_exit=0`. `freeze_correct58.py`/`copy_checkpoint_freeze58_n2.py`/`build_packet58_n2.py`/`freeze58_n2_hashupdate.py` ARE packet pins or corrective packaging bound by the pin loop (freeze-script hash-coherence update after an anchor fix is disclosed in `freeze58_n2_hashupdate.py`); this receipt's builder `evidence-round2/make_ready58_corrective_recheck.py` is post-packet packaging. Originals bound by hash below were verified unchanged at packaging.

<!-- end CHECK handoff -->
