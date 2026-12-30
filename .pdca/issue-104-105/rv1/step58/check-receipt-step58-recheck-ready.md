# CHECK receipt — Step 58 RECHECK READY (evidence round 1; freeze pair attested by primary)
READY for independent recheck CHECK: the evidence-round-1 checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen ready receipt, every candidate pin carried in it, round-1 evidence bindings (candidate unchanged) and verbatim sections before assembling this receipt (mismatch would hold packaging). Counters N=58/r=1/n=1/3 unchanged. Packaging only: candidate, status and counters unchanged, no reruns, no tests, no edits.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-58 evidence-round-1 checkpoint pair (N=58/r=1/n=1/3; candidate unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 35016620fc9544b85d6c252cecfea429d8cba6028095ad8a66820fbcdad33da7 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2784425/2784425; mtimes 2026-12-28 08:17:23 +0500 / 08:17:23 +0500.
- Git: ahead 27 (steps 31–57 local commits, not pushed); only status file modified-uncommitted; no step-58 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 35016620…cdad33da7, superseding e7a9f8ec… pair.

Proceed with recheck of step 58 (evidence round): exactly one isolated run on the unchanged adapter/native with an exception whose Message read throws a second exception — conversion interrupted at Message read, no normal native return recorded; previously proven variants were NOT repeated. Whether this bounds the unified-containment claim is for CHECK to determine. No commit before acceptance; no push/PR without fresh approval.

## Prior CHECK r1 (literal, supplied by driver)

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

## Evidence round 1 — diagnostic evidence (verbatim)

### evidence-report-step58-round1.md (verbatim, sha256 2c836e3fdc5168a6353fcc6532f601f41fdcb28dbd9c1586a17670f33026b558)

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

### runs/run-diag-seed41-badmessage.log (verbatim, sha256 0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96)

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

### logs/diag-summary.log (verbatim, sha256 2a4f91dfcdd6bc1bdc47b3b0b65063377e305b84bcc0053881e4a627d8c0c35b)

# step58 evidence-round1 diagnostic summary recorded_utc=2026-12-28T03:16:41Z
action=step58-callback-fault-diagnostic round=1
diag_run_exit=-6 (factual; negative means terminated by signal, -6=SIGABRT -11=SIGSEGV)
diag_run_stderr_empty=False diag_run_stderr_chars=500
candidate_bindings_unchanged=True
diag_generated_dll_copy_matches_candidate=True
candidate_generated_dll_sha256=19aa7d2bf27f00b6ef1916d2b744ed689bdc83546349c589dd81e25451a8e883
candidate_libunifiedfault_sha256=499d408d76a8a08c76788d3c0fafdd58ffc0e29ab883e75fc44bd0716009e5c0
candidate_managedcaller_cs_sha256=fa12f0af1bd77f6b4842e4a88bf9f117b26dbdd541a4d4693e9a5bbeff11084e
diag_fixture_cs_sha256=4d537f03257489bef0fafcb3f366eec827edf3193e25a309f8eb89357867a629
diag_host_cs_sha256=f7bb27211082bf01011c8cf60684cfef628087adabbce2342602dc892c9d6832
marker_counts (factual presence in diag stdout; no verdict here):
count[DIAG_FIXTURE_ENTER]=1
count[DIAG_FIXTURE_THROW]=1
count[CALLBACK_ADAPTER_ENTER]=1
count[CALLBACK_ADAPTER_CATCH]=0
count[DIAG_MESSAGE_GETTER_ATTEMPT]=1
count[NATIVE_TRACE callId=1 stage=12]=0
count[NATIVE_TRACE callId=1 stage=13]=0
count[LINK5_MANAGED_CALLER_ERROR_RETURN]=0
count[DIAG_CALLER_FAULT_OBSERVED]=0
count[DIAG_CALLER_UNEXPECTED_OBSERVED]=0
count[LOADER_RETURN]=0
count[RESULT=DIAG_COMPLETED]=0
count[CALLBACK_CLEARED]=0
count[HANDLE_RELEASED]=0
note: already-proven Format/InvalidOperation candidate runs were NOT repeated; exactly one diagnostic run (seed 41) was executed in this round

## Candidate identity pins (verified at packaging against the unchanged frozen candidate)

- observation-step58.md 0a1fec8c8dbf76bcbc5806cf16db77318769bfd4a503d9e37a2c69c65464434a
- do-report-step58.md 6ffe67eaa77d5878001ed2c48add788d1cfcc25c21a8a42818fd99a8a308cfd9
- samples/unifiedfaultsync.kolt 8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21
- samples/rejected-triple.kolt fcc8177ea6f7976bbc8e35b57e034b6e92aaef7fbc977ae6ad0a7e7d4cd249a4
- samples/r-adjust-nested.kolt a3abc3f67c6f604338b03e39461aca11c12b6db7a0b1bc371dc78a2fed49b99a
- samples/r-await.kolt d667e8f2e294b95594d7089a2f1483bc59dd5d8ad45d02bed2fdab7506b1efdf
- samples/r-managed-adjust.kolt 90df4ae939d5b16196f295be6d04b6fcf9a92a6d8f30e299930e14a2bdb04f8b
- samples/r-stringtype.kolt c07c6a2033cc63c075e5e82d8ec4a731f1d32e311e95e55b262c372aba01f901
- samples/r-unannotated.kolt 921747b3fa7f81491d9d206d4492cbde0d9bc456e1aa57acc93bb3221d31f9e1
- samples/r-unknown-call.kolt b2137430b2765109800dc57c3fd461dfc32effd4dc0a22a6600cbb9fff8dc7d3
- compiler/kolt_unifiedfault_native.py bf76af19a88d9d20e88219395cb29ecde3d57789b3839f373c9008d0b41a458e
- transform58.py e65f9af2bfb7ecf9ca679aeec6c4ddac736f989a5ba9ab23edfa224de5995424
- bridge/bridge.c cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2
- fixture/SyncProbe.cs 2ecd1502193e800887d35c56bb780774415034b1acdb67e4fe2ec07919139f7b
- fixture/InteropProbe.csproj 652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
- host/Program.cs 17fe19eff825543a2a356a757596ac5a77b7462853c2475f8ace45acaf20ca2c
- host/UnifiedFaultHost.csproj b989360173f27a3f8c91c4543a45cc3fd7ac09d031420b23d4de76f46446210f
- inspector/Program.cs 9c072f64e8afaf60d7a2b4ed6cd6cd17cfada7ff631039a154dc7fb18cf053f1
- inspector/Step58Inspector.csproj a36968f1116a6e7d7d37db9d12a389f52873cb24ad81b5f331a5ce008244687c
- build/generated/ManagedCaller.cs fa12f0af1bd77f6b4842e4a88bf9f117b26dbdd541a4d4693e9a5bbeff11084e
- build/generated/UnifiedFaultGenerated.csproj ff89b435e330d8705a5fb666b9552caaaa81a614ebf946743d9273d47aafd963
- build/unifiedfault.ll 65cf36689b6c398bc2a1f625d5befcc95133b159bb4d2414c616cf58912bfcb4
- build/unifiedfault-capability.json 5ba058419997a7c53ad56952879b89bb85505fff8918b52934cb8ef7854c618a
- build/unifiedfault.o a8a22bc8fa959315786b57bb81ddf81ee05aa803efe59ffe1b11904387301ba4
- build/libunifiedfault.so 499d408d76a8a08c76788d3c0fafdd58ffc0e29ab883e75fc44bd0716009e5c0
- build/metadata-descriptor.json 9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
- run_step58.py 7f4fcdee009e6bb702e88dbe2387861b88238dd5410cf2197c50f6928da5f003
- verify58.py 67a1384c45258c4b273f57fd4a1362e96aaa4ad4d5bf5d38d2f51acbb88e6857
- collect_compat58.py 9296a212f9ea7dc982bc764b96f3dd9c1d69a360da8006545f664b07c372d09a
- open_status58.py 32d861ff103f0660e6c168210fc687450cbbee901cc65315ea1945beecd367bf
- freeze_status58.py c3dd007e9af44ba26dae7fb150109af100cce00119a3d3bbc0b7c9ae9a73ea2e
- copy_checkpoint_freeze58.py e341bf3cb2355a75e937c85b637ee41d3e6c1ef9e9ba530a308c7ab6221aa7b5
- build_packet58.py 63cb62ee3f741b45b65deb5558124271db01da9c83b086869bd36952bad91437
- runs/run-registered-seed29-unified-fault-format.log 6061b346a1389e6c2279df59f5d6185726dec49ac36d20638aa792e465cc3060
- runs/run-registered-seed30-unified-fault-invalidoperation.log 45fc5da0d4f407855bac583ff67467c58afd7d2e40f95c44997c240b054dffe9
- runs/run-registered-seed7.log ffb6b99a264a63b312ccf06ea1c5355a9d7e0fa998679b54198ad5d748135715
- runs/run-registered-seed-2147483648-extreme.log 5d300b821ffa019c7835f9d1d49af3c6fc9da28b16281cb472a3789c21a873c9
- runs/run-missing-seed7.log a20001d8d5ac4ca743249de632d07c32c64260d5f7e9a773c425a9ff481c5e64
- runs/run-usage-noargs.log f7138a7a37f396f2c3b7d94b14aeafd6918d47686065d5a7670993e2660b30ba
- runs/run-usage-noseed.log fced8014bcbb17268466b141ed0d4763734f6f8f9bb45d658faf0d2afebf8704
- runs/run-usage-badmode.log 07d2e7e55a72f072621e8059ef1925a84a8e50ab525f8893dc60b036a79cb954
- runs/run-usage-badseed.log ed3acb18b7d288588012a547c420d402b72e911afceed22407804e4f72c2293f
- logs/verify-step58.log 720b87ab602ea6898f0153b42c7496b0876d49f5da0fcda158a2dadb20b13a87
- logs/compat-step58.log 34a284228eabf41f3d6f346c1e2163c068c8b10444b5a58242456213e2d4e49b
- logs/task-start-compat-step58.log 0d52a014de288d9ee9c19932108c603887b467d244d710c4abebcbae6b680fd6
- logs/unifiedfault-summary.log 819c353f098697177086803d738a0b5c10cb40b52fce1946b3e2be4e8152af8a
- logs/metadata-inspector-generated.log 3b5ec7066014eef7595620f5fe16828232066f60e9d3770f2558a4237be93198
- logs/metadata-inspector-host.log 088106ac49c1160ec085a72458243d17f1d6029cf8a4d623fbb02214a9c3ae25
- logs/il-inspector-generated.log dc82dd8ce352006624c0e040761d7092f3ccfb074ee62f8d4ed89bf58bced192
- logs/nm-unifiedfault.log 054d2f69ed2515ce143ba5f1bb1058173b91c57e1fb44c5e5c6457282a6a7440
- logs/first-pass/verify-step58-first-195of196.log 9b2108b3fb391f2b733eb07d0aeee34d961a2a9c1dc7393076ccae09ad1b4029
- logs/first-pass/unifiedfault-summary.log 819c353f098697177086803d738a0b5c10cb40b52fce1946b3e2be4e8152af8a

Originals bound unchanged at packaging (exact hashes re-verified by make_ready58_recheck.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281; prior ready receipt check-receipt-step58-ready.md sha256 b38915eb3b07568d10705ab035dc2e4fb68163c7aebed2c9d36ba4cdcf97e169 (unchanged input).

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
- Recheck scope is the UNCHANGED frozen Step 58 candidate at N=58/r=1/n=1/3 (candidate pins re-verified at this packaging against `check-receipt-step58-ready.md` sha256 `b38915eb3b07568d10705ab035dc2e4fb68163c7aebed2c9d36ba4cdcf97e169`) plus the evidence-only round-1 diagnostic bound below. No corrective edits were made in round 1; the generated adapter, native library and counters are unchanged (bindings of 17 candidate artifacts identical before/after the diagnostic run, hash rows in `evidence-round1/logs/bindings-before.log` / `bindings-after.log`).
- Prior CHECK r1 (literal above) was `not accepted`: `105-SYNC-CONTAIN-1` met, `105-SYNC-CONTAIN-2` unverified blocking (virtual `Exception.get_Message` inside the handler before returning fault 1; actual outcome for a throwing Message getter unobserved), `105-SYNC-CONTAIN-3` met, compatibility confirmed within the step. Round 1 was evidence gathering only, per that route; the recheck verdict belongs to CHECK.
- Round-1 exact outcome (evidence report + full run log verbatim above): exactly ONE isolated run (seed 41) on the unchanged generated adapter (`UnifiedFaultGenerated.dll` sha256 `19aa7d2b…`, referenced directly, copy hash matched) and unchanged `libunifiedfault.so` (sha256 `499d408d…`, via candidate-build LD_LIBRARY_PATH), with only the callback body substituted by evidence-only `DiagProbe.BadMessageAdjust`. The callback threw ordinary `BadMessageException` whose overridden `Message` getter printed `DIAG_MESSAGE_GETTER_ATTEMPT` and threw a second ordinary `InvalidOperationException` (`second-exception-from-Message-getter-step58-diag`) when read by the handler's catch-block diagnostic (generated `ManagedCaller.cs:89`). The process then terminated by SIGABRT (factual exit `-6`, stderr `Unhandled exception` with stack `get_Message` → `ContainedAdjust`); NO `CALLBACK_ADAPTER_CATCH` fault conversion line, NO native stages 12/13, NO LINK5 native return, NO caller refusal, NO cleanup and NO RESULT were recorded in this diagnostic run. The interruption is distinguished by trace+stack, not by exit code alone; no containment is claimed from the exit code. Previously proven Format/InvalidOperation variants were NOT repeated in round 1.
- Whether this diagnostic outcome bounds the unified-containment claim under `105-SYNC-CONTAIN-2` (common handler must carry an ordinary callback exception to fault even when reading the exception's own diagnostics throws) is for recheck CHECK to determine; DO prejudges no verdict. Limits of the round-1 evidence: one diagnostic exception type with one throwing getter, one Message read in the handler's diagnostic print, single thread/process/machine/runtime; other throwing diagnostic accessors (`StackTrace`/`ToString`), fatal process failures, other ABI paths, general CLR lowering, async paths, concurrent release/ABA and forced-GC cleanup were not exercised and are not claimed. #105 whole remains open.
- Round-1 freeze-log disclosure (verified at this packaging): `evidence-round1/logs/external-checkpoint-copy-freeze58-round1.log` (sha256 `9b63a003f4dc652038269ddaede7c5e9c1cdcdb0201b06ec81b87b46ce7e3e1f`) binds `sha_src=35016620fc9544b85d6c252cecfea429d8cba6028095ad8a66820fbcdad33da7` with `cp_exit=0`/`cmp_exit=0`; it was written after the round-1 evidence report in the same evidence dispatch and is not a frozen-candidate pin. `evidence-round1/freeze_round1_status58.py` and `copy_checkpoint_freeze58_round1.py` are round-1 status/copy packaging (post-candidate); this receipt's builder `evidence-round1/make_ready58_recheck.py` is post-round-1 packaging. Originals bound by hash below (step1 receipt + scout-104/105 snapshots) and the frozen PLAN were verified unchanged at packaging.

<!-- end CHECK handoff -->
