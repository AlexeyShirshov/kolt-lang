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
