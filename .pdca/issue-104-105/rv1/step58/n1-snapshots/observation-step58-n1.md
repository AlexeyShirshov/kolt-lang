# Observation — Step 58: единый containment managed-исключений в sync callback (#105, срез 105-SYNC-CONTAIN)

Статус документа: DO-свидетельство кандидата шага 58 при `N=58/r=1/n=1/3`
для независимого CHECK (`105-SYNC-CONTAIN-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step58-boundary.md`
(sha256 `3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281`):
`105-SYNC-CONTAIN-1` (на **одной сборке** смешанного прототипа из
фактического Kolt-исходника реально исполняются оба отказа:
`InvalidOperationException` и `FormatException` из зарегистрированного
managed callback; в обоих случаях вызов приходит из сгенерированного
native-региона; две специализированные сборки или подставленный в хосте
статус не засчитываются), `105-SYNC-CONTAIN-2` (для обычных
перехватываемых исключений, вышедших из тела поддерживаемого callback,
правило преобразования в `fault` не зависит от совпадения с двумя
именами fixture-типов; в проверенных запусках native получает отдельный
исход ошибки, не `Int` payload; managed caller получает один отказ после
штатного native return; нет managed unwinding через ABI или успешного
результата на отказном пути), `105-SYNC-CONTAIN-3` (ресурсы,
приобретённые в каждом проверенном вызове, действительны до последнего
использования и освобождаются однократно; сохранены успешный вызов и
разделение исхода и payload).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `6fe6470f5170045f29fd5507e88dc31d06967f9d`; шаг 57 закрыт и
не переоткрывается; принят только как containment одного другого
исключения с узким catch. Шаги 47 и 57 исполнили
`InvalidOperationException` и `FormatException` в разных вариантах с
узкими обработчиками — это не свидетельство единой защищённой границы;
шаг 58 поставляет именно её. Приёмка A→B остаётся за сценарием шага 29
после подтверждённого yield; порядки и payload шага 56 не расширяют её
на `before` или `inline`. Полный #105 остаётся открытым.

## 0. Выбранный механизм containment (выбор DO внутри плана)

Преемник принятого протокола шага 52/57: отдельный outcome-канал на обеих
границах (`0`=success, `1`=callback-fault, `2`=missing-callback; payload —
отдельный `Int` через out-параметр; ни stub, ни kernel, ни generated caller
никогда не сравнивают payload с кодом). Шаг 58 меняет границу containment:

- **Один общий handler (ключевое изменение):** generated
  `CallbackAdapter.ContainedAdjust(value, out payload)` вызывает
  body-делегат внутри **единственного**
  `try { payload = Body(value); return 0; } catch (Exception ex) {
  payload = 0 (dummy); return 1; }`. Ловится `System.Exception` — базовый
  тип обычных перехватываемых managed-исключений; правило преобразования
  в `fault` (outcome `1`, dummy payload `0`) завершается **до возврата
  через C ABI** и **не зависит от совпадения с именами fixture-типов**:
  сгенерированный `ManagedCaller.cs` не содержит ни строки
  `FormatException`, ни строки `InvalidOperationException` (проверяет
  verifier дословно, оба счётчика 0); handler только логирует runtime-тип
  и сообщение пойманного исключения (`ex.GetType().FullName`, `ex.Message`).
  Исключение не выходит за managed-сторону, поэтому unwinding через
  C ABI невозможен по построению. Область правила: только обычные
  перехватываемые managed-исключения, вышедшие из тела поддерживаемого
  синхронного callback; фатальные отказы процесса, другие ABI-пути и
  общий CLR exception lowering — вне области и не упражнялись.
- **Типы и seeds (выбор DO):** fixture `SyncProbe.Adjust` на **одной
  сборке** бросает при `FormatFaultSeed=29` —
  `System.FormatException("controlled-unified-fault-step58-format")`, при
  `InvalidOperationFaultSeed=30` —
  `System.InvalidOperationException("controlled-unified-fault-step58-invalidoperation")`
  — оба после `FIXTURE_ADJUST_ENTER` с тем же invocation id. Прочие
  аргументы возвращают `value*3+1` (unchecked wrap как в шагах 40/47/49/52/57).
  Оба target-запуска исполняются одним и тем же host-бинарником и одной
  библиотекой (`libunifiedfault.so`, один compile в runner; summary и
  argv обеих трасс связывают их с одной сборкой — verifier проверяет
  хэши summary против текущих артефактов и одинаковый exe/LD_LIBRARY_PATH).
- **Native:** generated stub/kernel шага 52/57 без изменений протокола:
  stub при `code==1` — stage 12 `transition-fault-detected`, kernel —
  stage 13 `kernel-fault-return`, store кода `1` + dummy payload в
  раздельных out-слотах, `ret void` без success-арифметики (стадий
  11/2/3 нет). Native обрабатывает именно отказ по коду канала, не
  успешный `Int` (would-be результаты 88/91 не доставлены).
- **Managed caller:** после штатного возврата из P/Invoke ветвит только
  по `outcomeCode`: fault(1) → `LINK5_MANAGED_CALLER_ERROR_RETURN
  ... nativeReturned=true` + ровно один
  `UnifiedFaultGenerated.MixedFaultException(Code=1, Payload=0)`. Порядок
  catch → native stages 12/13 → LINK5 в обеих трассах доказывает
  отсутствие unwinding: throw остаётся внутри generated adapter.
- **Ресурс:** rooted delegate handle как в шагах 40/47/49/52/57: хост до
  вызова `Body=SyncProbe.Adjust`, делегат `ContainedAdjust`,
  `GCHandle.Alloc`, `GetFunctionPointerForDelegate`, регистрация через
  generated setter; в `finally` после последнего использования сначала
  `SetAdjustCallback(IntPtr.Zero)` (`CALLBACK_CLEARED` ×1), затем
  `rooted.Free()` (`HANDLE_RELEASED releaseCount=1`) под guard'ом
  счётчика, однократно, до выхода в обоих путях. Хост ни одно из
  исключений fixture не ловит (нет `catch (FormatException` /
  `catch (InvalidOperationException` в хосте) — containment целиком
  в generated adapter.

## 1. Kolt-образец и компилятор

Образец `samples/unifiedfaultsync.kolt` (sha256
`8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21` —
байт-в-байт равен принятым образцам шагов 52/57):
`@native kernel(seed) { val mid = SyncProbe.Adjust(seed); return mid }`,
`@managed managedCaller(seed) { return kernel(seed) }`.

Компилятор `compiler/kolt_unifiedfault_native.py` (sha256
`bf76af19a88d9d20e88219395cb29ecde3d57789b3839f373c9008d0b41a458e`) —
successor компилятора шага 57 (`c3705060…`, сохранён неизменным, пин в
verify): eligibility 105-S4, парсер, metadata-привязка `Adjust(int):int`
(blob `00010808`), shape-проверка и separate-channel outcome-эмиссия без
изменений; изменения только containment (§0: один
`catch (Exception ex)`, capability `containmentRule` /
`exceptionTypesExercisedOnThisBuild` / `containmentScope` вместо
одиночного `containedException`) плюс переименование
ModuleID/generated assembly/library в step58/unifiedfault.
Сгенерировано: LLVM IR `build/unifiedfault.ll` (sha256
`65cf36689b6c398bc2a1f625d5befcc95133b159bb4d2414c616cf58912bfcb4`;
`opt -passes=verify` exit 0, target `x86_64-pc-linux-gnu`),
`build/generated/ManagedCaller.cs` (sha256
`fa12f0af1bd77f6b4842e4a88bf9f117b26dbdd541a4d4693e9a5bbeff11084e`) +
`UnifiedFaultGenerated.csproj` (sha256
`ff89b435e330d8705a5fb666b9552caaaa81a614ebf946743d9273d47aafd963`),
capability `build/unifiedfault-capability.json` (sha256
`5ba058419997a7c53ad56952879b89bb85505fff8918b52934cb8ef7854c618a`;
`outcomeAbi.containmentRule` фиксирует общий handler без
type-name matching, `exceptionTypesExercisedOnThisBuild` =
`[System.FormatException, System.InvalidOperationException]` на этой
сборке, `containmentScope` фиксирует область §0). Библиотека
`build/libunifiedfault.so` sha256
`499d408d76a8a08c76788d3c0fafdd58ffc0e29ab883e75fc44bd0716009e5c0`;
`unifiedfault.o` sha256
`a8a22bc8fa959315786b57bb81ddf81ee05aa803efe59ffe1b11904387301ba4`;
неопределённый символ объектного файла — только `kolt_mixed_trace`.

## 2. Fixture, bridge, хост

- Fixture `fixture/SyncProbe.cs` (sha256
  `2ecd1502193e800887d35c56bb780774415034b1acdb67e4fe2ec07919139f7b`):
  сигнатура та же, что привязана метаданными; два fault-seed (29/30) с
  отдельными сообщениями; оба throw после `FIXTURE_ADJUST_ENTER` с тем же
  invocation id; catch в файле отсутствует.
- Bridge `bridge/bridge.c` (sha256
  `cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2` —
  байт-в-байт равен bridge шагов 52/57): только логирование/корреляция,
  те же стадии 1/2/3/10/11/12/13/14/15.
- Хост `host/Program.cs` (sha256
  `17fe19eff825543a2a356a757596ac5a77b7462853c2475f8ace45acaf20ca2c`) —
  преемник хоста шага 57: только лоадер/владелец handle, режимы
  `registered|missing`; fault-предикат покрывает оба seed
  (`FormatFaultSeed`/`InvalidOperationFaultSeed`); нет P/Invoke ядра,
  нет catch типов fixture; ловит только generated
  `MixedMissingCallbackException` / `MixedFaultException` и только на
  fault-seed ожидает fault.

## 3. Generated код и исполненные метаданные

Generated assembly `UnifiedFaultGenerated`: типы `AbiOutcome`
(`Success=0`, `CallbackFault=1`, `MissingCallback=2`),
`MixedFaultException`/`MixedMissingCallbackException`, `AdjustCallback`
(delegate Cdecl `(int, out int) -> int`), `CallbackAdapter`
(`ContainedAdjust` с единственным общим `catch (Exception ex)`;
missing-код никогда не возвращает — его производит только stub),
`ManagedCaller` (ordinary P/Invoke `kernel` Cdecl
`void(int, out int, out int)` + `UnmanagedCallConv(CallConvCdecl)`, без
suppress callconv). Инспектор (`logs/metadata-inspector-generated.log`,
`logs/il-inspector-generated.log`, exit 0): `Native_kernel` —
`PinvokeImpl` RVA=0; IL `managedCaller` вызывает `Native_kernel`; IL
`ContainedAdjust` вызывает body (`Func<int,int>.Invoke`) и содержит
catch-область на `System.Exception`; IL хоста — `GCHandle.Alloc`,
`GetFunctionPointerForDelegate`, `GCHandle.Free`, вызов generated
`managedCaller`, kernel P/Invoke отсутствует. В сгенерированных IR и C#
нет литералов `-2147483647`/`-2147483648` и нет имён типов fixture
(проверяет verifier).

## 4. Runtime-сценарии

### Целевой путь A (105-SYNC-CONTAIN-1..3), `runs/run-registered-seed29-unified-fault-format.log`
(sha256 `6061b346a1389e6c2279df59f5d6185726dec49ac36d20638aa792e465cc3060`, exit 0, stderr пуст)

Один процесс/поток/вызов, seed=29 (успех дал бы payload 88):

`HANDLE_ACQUIRED count=1` → `CALLBACK_REGISTERED nonzero=True` →
`BRIDGE_BEGIN_CALL` → `LOADER_ENTER` → `LINK1_MANAGED_CALLER_ENTER`
(seed=29) → stage 1 `kernel-enter value=29` → stage 10
`transition-enter value=29` → `CALLBACK_ADAPTER_ENTER invocation=1
arg=29` → `FIXTURE_ADJUST_ENTER invocation=1 arg=29` →
`FIXTURE_ADJUST_THROW invocation=1 arg=29
exceptionType=System.FormatException
exceptionMessage=controlled-unified-fault-step58-format` →
`CALLBACK_ADAPTER_CATCH invocation=1 arg=29
exceptionType=System.FormatException
exceptionMessage=controlled-unified-fault-step58-format outcome=1 payload=0` →
stage 12 `transition-fault-detected value=0` → stage 13
`kernel-fault-return value=0` → `LINK5_MANAGED_CALLER_ERROR_RETURN
outcome=1 payload=0 nativeReturned=true` → ровно один
`CALLER_FAILURE_OBSERVED count=1
exceptionType=UnifiedFaultGenerated.MixedFaultException outcome=1` →
`LOADER_FAULT_RETURN successResultWouldBe=88 notDelivered=true` →
`CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` → `BRIDGE_END_CALL traceCalls=4` →
`RESULT=FAULT_CONTAINED ... outcome=1 adapterInvocations=1
fixtureAdjustInvocations=1 callerFailureObservations(faultObservations)=1
traceCalls=4 handleAcquired=1 handleReleased=1 failures=0`, exit 0.

Линковка одного вызова: одинаковые pid/osTid на throw/catch/stages12-13/
LINK5/caller-observed (проверяет verifier), одинаковые
invocation=1/arg=29 и тип/сообщение на throw и catch; native-стадии
исполняются после catch и до LINK5 — исключение не пересекало C ABI.
Отсутствуют: `FIXTURE_ADJUST_RETURN`, `CALLBACK_ADAPTER_RETURN`, stages
11/2/3, success `LINK5..._RETURN`/`LOADER_RETURN`, missing-события и
любое упоминание `InvalidOperationException` или сообщения seed 30
в stdout прогона (verifier проверяет дословно). Ненулевой exit code не
используется: процесс хоста завершается штатно с exit 0 и
`RESULT=FAULT_CONTAINED` именно потому, что отказ доставлен как outcome
после native return.

### Целевой путь B (та же сборка), `runs/run-registered-seed30-unified-fault-invalidoperation.log`
(sha256 `45fc5da0d4f407855bac583ff67467c58afd7d2e40f95c44997c240b054dffe9`, exit 0, stderr пуст)

Идентичная цепочка при seed=30 (успех дал бы payload 91):
`FIXTURE_ADJUST_THROW invocation=1 arg=30
exceptionType=System.InvalidOperationException
exceptionMessage=controlled-unified-fault-step58-invalidoperation` →
тот же `CALLBACK_ADAPTER_CATCH` (тот же invocation/arg, тот же тип и
сообщение) `outcome=1 payload=0` → stages 12/13 → LINK5 → ровно один
caller fault → would-be 91 `notDelivered=true` → handle cleared/released
однократно → `RESULT=FAULT_CONTAINED` (traceCalls=4, failures=0).
Отсутствуют `FormatException` и сообщение seed 29 в stdout (verifier
проверяет дословно). Обе трассы вызваны одним exe
(`build/host-out/UnifiedFaultHost`, argv в логах) после одного compile и
одной линковки библиотеки в runner; summary фиксирует
`same_build_single_compile=true` с хэшами lib/compiler/generated/
fixture/ll/host-exe, совпадающими с текущими артефактами (verifier
перепроверяет). Две специализированные сборки исключены построением
runner'а и привязкой summary; подставленный статус исключён тем, что
хост не ловит типы fixture и не производит outcome.

### Успешный путь сохранён

Та же сборка без fault-событий: seed 7 → payload **22**
(`runs/run-registered-seed7.log`, sha256 `ffb6b99a…`, outcome=0,
traceCalls=5); seed `-2147483648` → payload **-2147483647** как успешные
данные на обеих границах (`runs/run-registered-seed-2147483648-extreme.log`,
sha256 `5d300b82…`, outcome=0). Handle acquired/released по одному разу
и там.

### Missing-контроль (различение канала, не целевой путь)

`runs/run-missing-seed7.log` (sha256 `a20001d8…`): хост не создаёт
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

## 5. Cleanup ровно один раз (105-SYNC-CONTAIN-3)

В каждом registered-прогоне (оба target и оба success):
`HANDLE_ACQUIRED count=1` до вызова, `CALLBACK_CLEARED count=1` и
`HANDLE_RELEASED releaseCount=1` после LINK5 (последнее использование
native — внутри generated caller) и до финального `RESULT=` (выхода
процесса). Сначала native-регистрация очищается в ноль тем же generated
setter, затем освобождается GCHandle-корень делегата; guard счётчика
исключает двойной free. Verifier переупорядочивает события из сохранённых
логов независимо и проверяет те же неравенства и счётчики. Thunk
function pointer, созданный runtime для делегата, живёт до конца
процесса (Context7 /dotnet/runtime); освобождаемый ресурс этого
сценария — наш GCHandle-корень и native-регистрация указателя,
очищаемая до free; шире не заявляется. Scoped lend в этом срезе не
используется.

## 6. Сохранённые неудачи

- Runner первый запуск: **чистый** (`failures=[]`, exit 0) — first-pass
  runner сохранён копированием summary и обеих target-трасс в
  `logs/first-pass/` при починке verifier ниже, без выдумывания отказа.
- Verify первый запуск: **195/196 FAIL** — единственная failing-проверка
  «compiler documents unified rule» сравнивала фразу
  `BEFORE returning through the C ABI` с исходным текстом, где слова
  разорваны переносом строки в docstring; кандидатная семантика этим не
  затрагивалась. Первый verify-лог сохранён как
  `logs/first-pass/verify-step58-first-195of196.log`; verifier исправлен
  только нормализацией пробелов в этой проверке, кандидатные артефакты
  не менялись, verify перезапущен: **196/196 PASS**.
- Transform56/57-подобных падений якорей не было: `transform58.py`
  прошёл с первого запуска (asserted replacements).

## 7. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  в env-логах (opt/llc/llvm-config 14.0.0); gcc 11.4.0; dotnet SDK
  10.0.401; python 3.10.12; target `x86_64-pc-linux-gnu`; CPU —
  `logs/env-cpu.log` (AMD Ryzen 7 5800HS, 8). Без provisioning/
  downloads/sudo.
- Context7 пере-вызван перед кодом (`/dotnet/runtime`: reverse P/Invoke,
  `Marshal.GetFunctionPointerForDelegate`, blittable delegate с
  out-параметром, `GCHandle.Alloc/Free`, unmanaged-to-managed exception
  boundary); codegraph по C# consulted первым (semantic search,
  FTS-only; новый изолированный код в индексе отсутствует, семантика —
  компилятор, инспекторы метаданных/IL и исполнение; запись — в
  `logs/env-tool-identity.log`).
- Совместимость: `collect_compat58.py` exit 0 PASS
  (`logs/compat-step58.log` sha256 `34a28422…`,
  `logs/task-start-compat-step58.log` sha256 `0d52a014…`):
  tracked-дельта только `.pdca/` относительно HEAD и кумулятивно от
  task-start `a35bd10c25993937e578e981adc92c2c908fc7a4` (7366 путей,
  57 коммитов). Baseline `make verify-frontend` 32 passed зафиксирован
  в PLAN, этим шагом не перезапускался. Пины принятых артефактов
  шагов 47/52/56/57 и оригиналов #104/#105 неизменны (verify).
- Verify: `verify58.py` exit 0, **196/196 PASS** (после исправленного
  первого запуска 195/196, см. §6; `logs/verify-step58.log` sha256
  `720b87ab…`): пины, IR outcome-ветвей/порядок и отсутствие
  sentinel-сравнений, unified catch/scope в compiler+generated+
  capability (включая отсутствие имён типов fixture в generated),
  provenance generated, исполненные метаданные/IL, nm-символы, 9 проб +
  usage ×4, обе target-траектории (линковка throw/catch/native/caller
  одного вызова, отсутствие другого типа в каждом stdout, порядок
  handle lifecycle), same-build привязка summary/argv/env обеих трасс,
  first-pass честность, git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step58/transform58.py        # exit 0 (sources/runner/compat from step57 predecessors, asserted replacements)
python3 .pdca/issue-104-105/rv1/step58/run_step58.py          # exit 0 failures=[] (env, fixture/inspector+descriptor, 9 probes, ONE compile->IR+generated, opt/llc/gcc, generated+host builds/IL, success seeds 7/-2147483648, TARGETS seed29 FormatException + seed30 InvalidOperationException same build, missing seed7, 4 usage exit2)
python3 .pdca/issue-104-105/rv1/step58/collect_compat58.py     # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step58/verify58.py             # exit 0 196/196 (logs/verify-step58.log); first run 195/196 preserved in logs/first-pass/
```

## 8. Пределы и не-заявки

Доказан только выбранный сценарий: один eligible образец (identity
kernel шага 52), один bound adapter (`Adjust`), одно общее правило
`catch (System.Exception)` на одной сборке, два упражнённых типа
(`System.FormatException` seed 29 и `System.InvalidOperationException`
seed 30 из fixture), синхронно, один поток/процесс, одна машина/рантайм.
Не заявляются и не засчитываются: containment фатальных отказов
процесса; другие ABI-пути; общий CLR exception lowering; async отказные
пути; missing-callback как целевой путь (только контроль outcome=2);
конкурентное освобождение; ABA; cleanup под forced GC; статическое
владение/borrow-checker; исчерпывающий перебор всех `Int` и всех типов
исключений CLR (общность правила следует из представления handler'а в
compiler/generated/capability — один catch на базовый тип без
type-name matching, — а два типа лишь упражняют его на одной сборке;
свойство разделения исхода и payload следует из представления в
контракте/IR/IL). Принятые результаты шагов 26–57 сохраняют свои
границы; #105 целиком открыт.
