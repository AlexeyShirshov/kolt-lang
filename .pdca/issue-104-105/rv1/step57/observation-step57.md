# Observation — Step 57: containment другого managed-исключения в reverse callback (#105, срез 105-CALLBACK-OTHER-FAULT)

Статус документа: DO-свидетельство кандидата шага 57 при `N=57/r=1/n=1/3`
для независимого CHECK (`105-CALLBACK-OTHER-FAULT-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step57-boundary.md`
(sha256 `b1e3d33bfe5a8a57a6fe60469799d9d2a34ab7a06c17bb3aa9981766b95daddf`):
`105-CALLBACK-OTHER-FAULT-1` (сгенерированный из `.kolt` native-регион
действительно входит в зарегистрированный callback через reverse P/Invoke;
тело fixture выбрасывает исключение за пределами типа, проверенного на
шаге 47; подставленный статус, missing-callback или повтор прежнего
исключения не засчитываются), `105-CALLBACK-OTHER-FAULT-2` (adapter
преобразует исключение в `fault` до возврата через C ABI; native
обрабатывает именно отказ, не успешный `Int`, managed caller получает один
исход ошибки после нативного возврата; нет unwinding через ABI или
аварийного выхода), `105-CALLBACK-OTHER-FAULT-3` (фактически приобретённые
ресурсы действуют до последнего использования и освобождаются однократно;
managed references непрозрачными rooted handles; успешный путь сохраняется).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `19d408acc6d628d0db354660b4fe0c69cb4f0bb3`; шаг 56 закрыт и
не переоткрывается; принят только как доставка крайних payload в
before/inline (миграция A→B в этих порядках не принята, доказательство
остаётся за шагом 29). Синхронный reverse callback до этого шага был
проверен на отказ только с `InvalidOperationException` (шаги 47/52).
Полный #105 остаётся открытым.

## 0. Выбранный механизм containment (выбор DO внутри плана)

Преемник принятого протокола шага 52: отдельный outcome-канал на обеих
границах (`0`=success, `1`=callback-fault, `2`=missing-callback; payload —
отдельный `Int` через out-параметр; ни stub, ни kernel, ни generated caller
никогда не сравнивают payload с кодом). Шаг 57 меняет только тип
исключения, seed и generated catch:

- **Тип и seed (выбор DO):** fixture `SyncProbe.Adjust` при аргументе
  `FaultSeed=29` после `FIXTURE_ADJUST_ENTER` печатает
  `FIXTURE_ADJUST_THROW` и **действительно бросает**
  `System.FormatException("controlled-other-fault-step57")` — обычное
  прикладное исключение BCL вне типа `InvalidOperationException`,
  проверенного на шагах 47/52. Прочие аргументы возвращают `value*3+1`
  (unchecked wrap как в шагах 40/47/49/52).
- **Containment rule и область (явно в capability и сгенерированном
  комментарии):** generated `CallbackAdapter.ContainedAdjust(value,
  out payload)` вызывает body-делегат внутри
  `try { payload = Body(value); return 0; } catch (FormatException) {
  payload = 0 (dummy); return 1; }`. Ловится **только**
  `FormatException`, только на managed-стороне reverse-границы, и
  conversion в `fault` (outcome `1`, dummy payload `0`) завершается
  **до возврата через C ABI**: исключение не выходит за managed-сторону,
  поэтому unwinding через C ABI невозможен по построению. Тип
  `InvalidOperationException` шагов 47/52 fixture шага 57 не выбрасывает
  и adapter его не ловит; все прочие типы исключений — вне области
  containment и этим шагом не упражняются и не заявляются (не-целевой
  uncontained путь намеренно не запускался: он выходит за скоуп среза).
- **Native:** generated stub/kernel шага 52 без изменений протокола:
  stub при `code==1` — stage 12 `transition-fault-detected`, kernel —
  stage 13 `kernel-fault-return`, store кода `1` + dummy payload в
  раздельных out-слотах, `ret void` без success-арифметики (стадий
  11/2/3 нет). Native обрабатывает именно отказ по коду канала, не
  успешный `Int` (would-be результат 88 не доставлен).
- **Managed caller:** после штатного возврата из P/Invoke ветвит только
  по `outcomeCode`: fault(1) → `LINK5_MANAGED_CALLER_ERROR_RETURN
  ... nativeReturned=true` + ровно один
  `OtherFaultGenerated.MixedFaultException(Code=1, Payload=0)`. Порядок
  catch → native stages 12/13 → LINK5 в одной трассе доказывает
  отсутствие unwinding: throw остаётся внутри generated adapter.
- **Ресурс:** rooted delegate handle как в шагах 40/47/49/52: хост до
  вызова `Body=SyncProbe.Adjust`, делегат `ContainedAdjust`,
  `GCHandle.Alloc`, `GetFunctionPointerForDelegate`, регистрация через
  generated setter; в `finally` после последнего использования сначала
  `SetAdjustCallback(IntPtr.Zero)` (`CALLBACK_CLEARED` ×1), затем
  `rooted.Free()` (`HANDLE_RELEASED releaseCount=1`) под guard'ом
  счётчика, однократно, до выхода в обоих путях. Хост исключение fixture
  не ловит и не содержит (`catch (FormatException`/`catch
  (InvalidOperationException` в хосте отсутствуют) — containment целиком
  в generated adapter.

## 1. Kolt-образец и компилятор

Образец `samples/otherfaultsync.kolt` (sha256
`8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21` —
байт-в-байт равен принятому образцу шага 52 `outcomesync.kolt`):
`@native kernel(seed) { val mid = SyncProbe.Adjust(seed); return mid }`,
`@managed managedCaller(seed) { return kernel(seed) }`.

Компилятор `compiler/kolt_otherfault_native.py` (sha256
`c3705060ab8f1d18b5019f8555b229abe8527cd2449b9d169633709bb3510ce2`) —
successor компилятора шага 52 (`ba7fe5ae…`, сохранён неизменным, пин в
verify): eligibility 105-S4, парсер, metadata-привязка `Adjust(int):int`
(blob `00010808`), shape-проверка и separate-channel outcome-эмиссия без
изменений; изменения только containment (§0) плюс переименование
ModuleID/generated assembly/library в step57/otherfault. Сгенерировано:
LLVM IR `build/otherfault.ll` (sha256
`957e7f39e536108490fb42741465d8916c0c5ba7b72bf172b98fe9840728a842`;
`opt -passes=verify` exit 0, target `x86_64-pc-linux-gnu`),
`build/generated/ManagedCaller.cs` (sha256
`c531c7863044bfad2757f5e07c1766efc4130732fae5f625dabf4b683c3c7e94`) +
`OtherFaultGenerated.csproj` (sha256
`8d3768b344b07fdc05df2a4d740066e62d0ffecd93fcbf832f5016818c8e845b`),
capability `build/otherfault-capability.json` (sha256
`5eadee974f711192e394cd2c98ae6f0db329b3435641062fa7aa3e39b982e05d`;
`outcomeAbi.containedException="System.FormatException"`,
`containmentScope` и `previousCheckedException` фиксируют правило и
область §0). Библиотека `build/libotherfault.so` sha256
`dad67d10dd0eed2a193504f5d037c40c2057ccb0d0e3f608ea503ed0a3ed712a`;
`otherfault.o` sha256
`5bbe69bcce3f8a45f14fa09a17bd380cbc405c735272580956ecefb71c8f1539`;
неопределённый символ объектного файла — только `kolt_mixed_trace`.

## 2. Fixture, bridge, хост

- Fixture `fixture/SyncProbe.cs` (sha256
  `b324fca2c84beddf2da6610c0afdfcacff0e5013945b1c8199a86fd00c4224bb`):
  сигнатура та же, что привязана метаданными; `FaultSeed=29`,
  `FaultMessage="controlled-other-fault-step57"`; throw после
  `FIXTURE_ADJUST_ENTER` с тем же invocation id; `throw new
  InvalidOperationException` в файле отсутствует, catch отсутствует.
- Bridge `bridge/bridge.c` (sha256
  `cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2` —
  байт-в-байт равен bridge шага 52): только логирование/корреляция,
  те же стадии 1/2/3/10/11/12/13/14/15.
- Хост `host/Program.cs` (sha256
  `6e21f10fc551115f12ab41835fda5629b1c0f1e0b8514570319279a15f937fe6`) —
  преемник хоста шага 52: только лоадер/владелец handle, режимы
  `registered|missing`; нет P/Invoke ядра, нет catch типа fixture;
  ловит только generated `MixedMissingCallbackException` /
  `MixedFaultException` и только на fault-seed ожидает fault.

## 3. Generated код и исполненные метаданные

Generated assembly `OtherFaultGenerated`: типы `AbiOutcome`
(`Success=0`, `CallbackFault=1`, `MissingCallback=2`),
`MixedFaultException`/`MixedMissingCallbackException`, `AdjustCallback`
(delegate Cdecl `(int, out int) -> int`), `CallbackAdapter`
(`ContainedAdjust` с узким `catch (FormatException)`; missing-код
никогда не возвращает — его производит только stub), `ManagedCaller`
(ordinary P/Invoke `kernel` Cdecl `void(int, out int, out int)` +
`UnmanagedCallConv(CallConvCdecl)`, без suppress callconv).
Инспектор (`logs/metadata-inspector-generated.log`,
`logs/il-inspector-generated.log`, exit 0): `Native_kernel` —
`PinvokeImpl` RVA=0; IL `managedCaller` вызывает `Native_kernel`; IL
`ContainedAdjust` вызывает body (`Func<int,int>.Invoke`) и содержит
catch-область; IL хоста — `GCHandle.Alloc`,
`GetFunctionPointerForDelegate`, `GCHandle.Free`, вызов generated
`managedCaller`, kernel P/Invoke отсутствует. В сгенерированных IR и C#
нет литералов `-2147483647`/`-2147483648` (проверяет verifier).

## 4. Runtime-сценарии

### Целевой путь (105-CALLBACK-OTHER-FAULT-1..3), `runs/run-registered-seed29-otherfault.log`
(sha256 `3b0e5c4b0bc477961f24b025dbc8ac7142c13100846487a97dc7679fcf2a0e67`, exit 0, stderr пуст)

Один процесс/поток/вызов, seed=29 (успех дал бы payload 88):

`HANDLE_ACQUIRED count=1` → `CALLBACK_REGISTERED nonzero=True` →
`BRIDGE_BEGIN_CALL` → `LOADER_ENTER` → `LINK1_MANAGED_CALLER_ENTER`
(seed=29) → stage 1 `kernel-enter value=29` → stage 10
`transition-enter value=29` → `CALLBACK_ADAPTER_ENTER invocation=1
arg=29` → `FIXTURE_ADJUST_ENTER invocation=1 arg=29` →
`FIXTURE_ADJUST_THROW invocation=1 arg=29
exceptionType=System.FormatException
exceptionMessage=controlled-other-fault-step57` →
`CALLBACK_ADAPTER_CATCH invocation=1 arg=29
exceptionType=System.FormatException
exceptionMessage=controlled-other-fault-step57 outcome=1 payload=0` →
stage 12 `transition-fault-detected value=0` → stage 13
`kernel-fault-return value=0` → `LINK5_MANAGED_CALLER_ERROR_RETURN
outcome=1 payload=0 nativeReturned=true` → ровно один
`CALLER_FAILURE_OBSERVED count=1
exceptionType=OtherFaultGenerated.MixedFaultException outcome=1` →
`LOADER_FAULT_RETURN successResultWouldBe=88 notDelivered=true` →
`CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` → `BRIDGE_END_CALL traceCalls=4` →
`RESULT=FAULT_CONTAINED ... outcome=1 adapterInvocations=1
fixtureInvocations=1 callerFailureObservations(faultObservations)=1
traceCalls=4 handleAcquired=1 handleReleased=1 failures=0`, exit 0.

Линковка одного вызова: одинаковые pid/osTid на throw/catch/stages12-13/
LINK5/caller-observed (проверяет verifier), одинаковые
invocation=1/arg=29 и тип/сообщение на throw и catch; native-стадии
исполняются после catch и до LINK5 — исключение не пересекало C ABI.
Отсутствуют: `FIXTURE_ADJUST_RETURN`, `CALLBACK_ADAPTER_RETURN`, stages
11/2/3, success `LINK5..._RETURN`/`LOADER_RETURN`, missing-события и
любое упоминание `InvalidOperationException` в stdout прогона (verifier
проверяет дословно) — подставленный статус, missing-путь и повтор типа
шага 47 исключены. Ненулевой exit code не используется: процесс хоста
завершается штатно с exit 0 и `RESULT=FAULT_CONTAINED` именно потому,
что отказ доставлен как outcome после native return.

### Успешный путь сохранён

Та же цепочка без fault-событий: seed 7 → payload **22**
(`runs/run-registered-seed7.log`, sha256 `8d7fbeff…`, outcome=0,
traceCalls=5); seed `-2147483648` → payload **-2147483647** как успешные
данные на обеих границах (`runs/run-registered-seed-2147483648-extreme.log`,
sha256 `0600eb7b…`, outcome=0). Handle acquired/released по одному разу
и там.

### Missing-контроль (различение канала, не целевой путь)

`runs/run-missing-seed7.log` (sha256 `310db3f5…`): хост не создаёт
делегат/handle, безусловно вызывает generated `managedCaller`: stage 14
до любого вызова → outcome=2 → ровно один
`MixedMissingCallbackException`, would-be 22 не доставлен,
adapter/fixture invocations=0. Различение fault(1)/missing(2)/success(0)
— по отдельному outcome-коду, не по payload и не по подстановке хоста.

### Пробы компилятора (9/9 exit 1, без выходов) и usage (4×exit 2)

`rejected-triple`, `r-stringtype`, `r-unannotated`,
`r-managed-adjust`, `r-adjust-nested`, `r-unknown-call`, `r-await`,
tampered-descriptor, no-descriptor — `logs/compile-probe-*.log`, итог
`logs/unsupported-summary.log`; usage-негативы — `runs/run-usage-*.log`.

## 5. Cleanup ровно один раз (105-CALLBACK-OTHER-FAULT-3)

В каждом registered-прогоне: `HANDLE_ACQUIRED count=1` до вызова,
`CALLBACK_CLEARED count=1` и `HANDLE_RELEASED releaseCount=1` после
LINK5 (последнее использование native — внутри generated caller) и до
финального `RESULT=` (выхода процесса). Сначала native-регистрация
очищается в ноль тем же generated setter, затем освобождается
GCHandle-корень делегата; guard счётчика исключает двойной free.
Verifier переупорядочивает события из сохранённых логов независимо и
проверяет те же неравенства и счётчики. Thunk function pointer,
созданный runtime для делегата, живёт до конца процесса (Context7
/dotnet/runtime); освобождаемый ресурс этого сценария — наш
GCHandle-корень и native-регистрация указателя, очищаемая до free;
шире не заявляется. Scoped lend в этом срезе не используется.

## 6. Сохранённые неудачи

- `logs/first-pass/`: первый запуск runner прошёл (`failures=[]`), но
  transform missed переименование build-артефактов `outcome.ll/.o` →
  `otherfault.ll/.o` (имя файла, не содержимое: lib hash
  `dad67d10…` идентичен до и после). Summary и целевой лог первого
  прохода сохранены в `logs/first-pass/`; `transform57.py` исправлен
  (`"/outcome.ll"` → `"/otherfault.ll"`), stale `outcome.ll/.o` удалены,
  runner перезапущен чисто; кандидатная семантика этим не менялась.
- Лог transform: первые две попытки `transform57.py` падали на якорях
  (comment anchor; `re.sub` escape в sample-блоке сгенерированного
  runner) — исправлен только transform, до первого запуска runner;
  сохранены в observation как факт (скрипт в репозитории =
  финальный).
- Verify первый запуск: **168/168 PASS** с первого раза, first-failed
  verify отсутствует честно (не выдумывался).

## 7. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  в env-логах (opt/llc/llvm-config 14.0.0); gcc 11.4.0; dotnet SDK
  10.0.401; python 3.10.12; target `x86_64-pc-linux-gnu`; CPU —
  `logs/env-cpu.log` (AMD Ryzen 7 5800HS, 8). Без provisioning/
  downloads/sudo.
- Context7 пере-вызван перед кодом (`/dotnet/runtime`: reverse P/Invoke,
  `Marshal.GetFunctionPointerForDelegate`, blittable delegate с
  out-параметром, `GCHandle.Alloc/Free`); codegraph по C# consulted
  первым (semantic search, FTS-only; новый изолированный код в индексе
  отсутствует, семантика — компилятор, инспекторы метаданных/IL и
  исполнение; запись — в `logs/env-tool-identity.log`).
- Совместимость: `collect_compat57.py` exit 0 PASS
  (`logs/compat-step57.log` sha256 `59c7a41e…`,
  `logs/task-start-compat-step57.log` sha256 `972c884b…`):
  tracked-дельта только `.pdca/` относительно HEAD и кумулятивно от
  task-start `a35bd10c25993937e578e981adc92c2c908fc7a4` (7262 путей,
  56 коммитов). Baseline `make verify-frontend` 32 passed зафиксирован
  в PLAN, этим шагом не перезапускался. Пины принятых артефактов
  шагов 47/52/56 и оригиналов #104/#105 неизменны (verify).
- Verify: `verify57.py` exit 0, **168/168 PASS**
  (`logs/verify-step57.log` sha256
  `50f5393934524cc81454d1db91d33af7718785a96fcc115d4c609ef25f2956c6`):
  пины, IR outcome-ветвей/порядок и отсутствие sentinel-сравнений,
  containment catch/scope в compiler+generated+capability, provenance
  generated, исполненные метаданные/IL, nm-символы, 9 проб + usage ×4,
  все траектории (линковка throw/catch/native/caller одного вызова,
  отсутствие `InvalidOperationException` в целевом stdout, порядок
  handle lifecycle), first-pass, git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step57/transform57.py        # exit 0 (sources/runner/compat from step52 predecessors, asserted replacements)
python3 .pdca/issue-104-105/rv1/step57/run_step57.py          # exit 0 failures=[] (env, fixture/inspector+descriptor, 9 probes, compile->IR+generated, opt/llc/gcc, generated+host builds/IL, success seeds 7/-2147483648, TARGET seed29 FormatException, missing seed7, 4 usage exit2)
python3 .pdca/issue-104-105/rv1/step57/collect_compat57.py     # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step57/verify57.py             # exit 0 168/168 (logs/verify-step57.log)
```

## 8. Пределы и не-заявки

Доказан только выбранный сценарий: один eligible образец (identity
kernel шага 52), один bound adapter (`Adjust`), одно исключение
(`System.FormatException` из fixture на seed 29), узкий catch только
этого типа, синхронно, один поток/процесс, одна машина/рантайм.
Не заявляются и не засчитываются: containment всех исключений CLR
(узкий catch только `FormatException`; прочие типы вне области и не
упражнялись), async отказные пути, missing-callback как целевой путь
(только контроль outcome=2), concurrent ABA, cleanup под forced GC,
статическое владение/borrow-checker, исчерпывающий перебор всех `Int`
(свойство разделения следует из представления в контракте/IR/IL).
Принятые результаты шагов 26–56 сохраняют свои границы; #105 целиком
открыт.
