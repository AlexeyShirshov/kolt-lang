# Observation — Step 49: обнаружение отсутствующей регистрации callback до вызова (#105, срез 105-MISSING-CALLBACK)

Статус документа: DO-свидетельство кандидата шага 49 при `N=49/r=1/n=1/3`
для независимого CHECK (`105-MISSING-CALLBACK-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step49-boundary.md`
(sha256 `add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4`):
`105-MISSING-CALLBACK-1` (фактический Kolt-образец проходит eligibility и
компиляцию; generated managed caller входит в native-регион, где
generated граница adapter обнаруживает отсутствие регистрации callback;
исполненный runtime-отказ отличим от ошибки связывания, защиты в тестовом
хосте или одной лишь ветви в IR), `105-MISSING-CALLBACK-2` (нет попытки
вызова отсутствующей цели или исполнения тела callback; после штатного
возврата через ABI managed caller получает ровно один исход
missing-callback, различимый от успеха и исключения **вызванного**
callback; путь не продолжает успешное вычисление и не падает; события
проверки регистрации, native return и обработки отказа относятся к одному
вызову), `105-MISSING-CALLBACK-3` (все фактически приобретённые до отказа
ресурсы освобождаются однократно после последнего использования;
освобождение never-created handle не требуется; путь с зарегистрированным
callback сохранён).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `a872a144efc970e46057519eae1281200d7161d7`; шаги 26–48 и
принятые артефакты #104 сохранены; полный #105 остаётся открытым.

## 0. Выбранный механизм отказа (выбор DO внутри плана)

Компилятор шага 49 — successor принятого eligibility-компилятора шага 48
(`compiler/kolt_missing_native.py` sha256
`ea2200b40226e253bbd19dd0943bb4010813e00057c50631782184075683f66a`;
правило 105-S4 не изменено, документ
`eligibility-rule-105-S4.md` sha256
`6e9e92621352eddfedff3fda12e0e59059ff202f0c7e02c0e8c8ed2654c68e7f`)
плюс две различимые отказные ветви внутри сгенерированного adapter route:

- **Missing callback (новый исполненный путь шага 49).** Сгенерированный
  stub `@kolt_mixed_adjust_transition` загружает зарегистрированный
  callback-указатель и сравнивает с null **до** вызова: ветвь
  `missing.cb` — трейс stage 14 `transition-missing-callback-detected`
  (value = аргумент вызова) и `ret -2147483648`; вызова `%cb` в этой ветви
  нет. Сгенерированный kernel сравнивает результат stub с
  `-2147483648` до потребляющей арифметики: ветвь `kernel.missing1` —
  stage 15 `kernel-missing-callback-return` и возврат сентинеля (без
  stages 11/12/13/2/3 и без `mid*2+5`). Сгенерированный managed caller
  после штатного возврата из P/Invoke при `-2147483648` печатает
  `LINK5_MANAGED_CALLER_MISSING_RETURN ... nativeReturned=true` и бросает
  ровно один `MissingGenerated.MixedMissingCallbackException` с
  `Code=-2147483648` (проверка missing — первой, до fault).
- **Вызванный callback выбросил исключение (контроль шага 47 сохранён).**
  Fixture `SyncProbe.Adjust(13)` действительно бросает
  `InvalidOperationException("controlled-fault-step49")`; generated
  `CallbackAdapter.ContainedAdjust` ловит только этот тип на managed-
  стороне и возвращает `-2147483647`; stub stage 12 / kernel stage 13
  возвращают его до арифметики; generated caller бросает ровно один
  `MixedFaultException`. Missing-исход тем самым различим от fault-исхода
  кодом ABI (`-2147483648` vs `-2147483647`), типом исключения, именами
  LINK5-событий и стадиями трейса — и от успеха (вычисленные 49/7).
- **Как получается незарегистрированное состояние.** Хост в режиме
  `missing` не создаёт делегат, не приобретает GCHandle, не вызывает
  `GetFunctionPointerForDelegate` и не вызывает setter: глобальный
  callback-указатель stub остаётся начальным null в свежем процессе
  (один процесс на прогон). При этом хост **безусловно** вызывает
  generated `ManagedCaller.managedCaller(seed)` — отказ производит
  generated native-путь (LINK1 → stage 1 → stage 10 → stage 14 → stage 15
  → LINK5-missing), а не хост-guard, пропускающий вызов, и не ошибка
  связывания (библиотека загружается, kernel исполняется).
- **Ресурсы.** В missing-прогонах handle никогда не создавался:
  `handleAcquired=0, handleReleased=0, callbackCleared=0`, событие
  `HANDLE_NOT_ACQUIRED ... beforeExit=true` после последнего
  использования; освобождать never-created handle не требуется и не
  делается. В registered-прогонах rooted handle приобретается до вызова,
  регистрация очищается в ноль тем же generated setter, затем
  `GCHandle.Free()` ровно один раз после LINK5 и до `RESULT=` (guard
  счётчика), как в шагах 40/47/48.

## 1. Kolt-образец и компилятор

Образец `samples/mixedsync.kolt` (sha256
`cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb` —
байт-в-байт равен принятому образцу шагов 40/47/48):
`@native kernel(seed) { val mid = SyncProbe.Adjust(seed); return mid*2+5 }`,
`@managed managedCaller(seed) { return kernel(seed) }`.

Компилятор `compiler/kolt_missing_native.py` — successor шага 48
(тот сохранён неизменным, пин в verify): eligibility `check_eligibility()`
(105-S4 R1–R4) выполняется до metadata-привязки и эмиссии; допустимый
managed-вызов — только помеченный `ADAPTER_ROUTE` к точной декларации
`InteropProbe.SyncProbe.Adjust(int):int` (blob `00010808`) через generated
stub. Сгенерировано: LLVM IR `build/missing.ll` (sha256
`b1924f40c00a8aa612dce79fa1c4b0a0db85de8c65880f6654e4b78ef266a2e7`;
`opt -passes=verify` exit 0, target `x86_64-pc-linux-gnu`),
`build/generated/ManagedCaller.cs` (sha256
`c3e1374a01baecaa5058420b64d8c11f3b30936018ae02057c9ae6e7f2a9cda8`) +
`MissingGenerated.csproj` (sha256
`335c3c8561510fc0d82fdb4e0e30c0a41749272cde26154ebe7f47aab71f206f`),
capability `build/missing-capability.json` (sha256
`fd6ba012b07b07250d108058f37956d233a37cf76fecffc0db00e20e504c98c9`).
Объект `build/missing.o` sha256
`c9f6e1a1bb2e30860071d518d5decd1259239db1005ebd7343f5f5e680d6d8d1`;
библиотека `build/libmissing.so` sha256
`f4f1f69bcbf885036553ae239e6f9d3123fa2db520b788dc6b388e52967905cc`;
неопределённый символ объектного файла — только `kolt_mixed_trace`.

## 2. Fixture, bridge, хост

- Fixture `fixture/SyncProbe.cs` (sha256
  `ab30b31362c1a6f00715bcd4697e9eaf50898cf2a1a50a2692d773bcb7368416`):
  `Adjust` привязан метаданными (blob `00010808`), возвращает `value*3+1`,
  на `FaultSeed=13` печатает `FIXTURE_ADJUST_THROW` и бросает
  контролируемое исключение; `Triple` — реальная декларация без adapter
  (только для eligibility-пробы, нигде не исполняется).
- Bridge `bridge/bridge.c` (sha256
  `196dcb8ee0ab489503dafc23bd53dfe0d7f2562795aa20901fe3ffe6961dc796`) —
  преемник шага 48: только логирование/корреляция, добавлены имена
  stage 14 `transition-missing-callback-detected` и 15
  `kernel-missing-callback-return`.
- Хост `host/Program.cs` (sha256
  `a7e944ed021575b79e681bfccb0d3a49b4c39ef6fd65ddbf4b5b2f7a309f678d`) —
  только лоадер/владелец ресурсов по образцу шагов 40/47/48, режимы
  `registered|missing`: нет P/Invoke ядра, нет catch вокруг тела fixture;
  ловит только generated `MixedMissingCallbackException` /
  `MixedFaultException` и только в соответствующих режимах ожидает их.

## 3. Generated код и исполненные метаданные

Generated assembly `MissingGenerated`: типы `MixedFaultException`,
`MixedMissingCallbackException`, `AdjustCallback` (delegate Cdecl),
`CallbackAdapter` (оба сентинеля, Body, `ContainedAdjust` с узким catch;
adapter никогда не возвращает missing-сентинель — его производит только
stub до вызова), `ManagedCaller` (ordinary P/Invoke `kernel` Cdecl +
`UnmanagedCallConv(CallConvCdecl)`, без suppress callconv; missing-проверка
первой, затем fault). Инспектор (`logs/metadata-inspector-generated.log`,
`logs/il-inspector-generated.log`, exit 0): `Native_kernel` —
`PinvokeImpl` RVA=0, blob `00010808`; IL `managedCaller` вызывает
`Native_kernel`; IL `ContainedAdjust` вызывает body и содержит catch;
IL хоста — `GCHandle.Alloc/GetFunctionPointerForDelegate/GCHandle.Free`,
вызов generated `managedCaller`, kernel P/Invoke отсутствует.
ctor бросков инспектор не перечисляет (он сканирует call/callvirt);
факт бросков доказан исходником и исполнением.

## 4. Runtime-сценарии

### Missing-путь (105-MISSING-CALLBACK-1..3), `runs/run-missing-seed{7,0}.log`
(seed 7 sha256 `79d6a21103530b178a3c67c5928e4918751d5fdb30ca262aca82321ff9ca8461`; exit 0)

Один процесс/поток, один вызов (seed 7; успешный результат был бы 49):

`BRIDGE_BEGIN_CALL callId=1` → `CALLBACK_NOT_REGISTERED callId=1 seed=7
registration=absent setterCalled=false handleAcquired=0` →
`LOADER_ENTER mode=missing` → `LINK1_MANAGED_CALLER_ENTER seed=7` →
stage 1 `kernel-enter value=7` → stage 10 `transition-enter value=7` →
stage 14 `transition-missing-callback-detected value=7` →
stage 15 `kernel-missing-callback-return value=-2147483648` →
`LINK5_MANAGED_CALLER_MISSING_RETURN abiCode=-2147483648
nativeReturned=true` → ровно один
`MISSING_CALLBACK_OBSERVED count=1
exceptionType=MissingGenerated.MixedMissingCallbackException
code=-2147483648 ... afterNativeReturn=true` →
`LOADER_MISSING_RETURN abiCode=-2147483648 successResultWouldBe=49
notDelivered=true` → `HANDLE_NOT_ACQUIRED count=0 handleAcquired=0
handleReleased=0 beforeExit=true` → `BRIDGE_END_CALL traceCalls=4` →
`RESULT=MISSING_CALLBACK_REFUSED ... result=-2147483648
adapterInvocations=0 fixtureAdjustInvocations=0
fixtureTripleInvocations=0 missingObservations=1 faultObservations=0
traceCalls=4 handleAcquired=0 handleReleased=0 callbackCleared=0
failures=0`, exit 0, stderr пуст. Seed 0 аналогично (would-be 7).

Отсутствуют (проверено verifier'ом независимо по сохранённым логам):
`CALLBACK_ADAPTER_*`, `FIXTURE_*` (тело callback не исполнялось —
следовательно, отсутствующая цель не вызывалась, что подкреплено IR:
в `missing.cb` нет вызова `%cb`), stages 11/12/13/2/3 (успешная и
fault-ветви не выполнялись, результат 49 не доставлен), success/fault
LINK5-события и `LOADER_RETURN`. Все события одного вызова связаны
`callId=1`, одинаковыми pid/osTid и seed, последовательным порядком
native-трейсов между `CALLBACK_NOT_REGISTERED`/`LINK1` и
`MISSING_CALLBACK_OBSERVED`: stage 14 исполняется после stage 10
внутри generated stub и до LINK5-missing, что отличает исполненный
runtime-отказ от linking error (процесс дошёл до kernel), host guard
(хост вызвал generated caller безусловно) и одной лишь ветви в IR
(ветвь реально выполнена в обоих missing-прогонах).

### Registered success сохранён (шаги 40/48), `runs/run-registered-seed7.log`

seed 7 → mid 22 → **49**; stages 1,10,11,2,3; `RESULT=OK`, traceCalls=5,
adapter/fixture по одному разу, handle exactly-once. Missing/fault
событий нет.

### Registered fault сохранён (шаг 47, различимость), `runs/run-registered-seed13-fault.log`

seed 13 → fixture THROW → adapter CATCH (`abiError=-2147483647`) →
stages 12/13 → `LINK5_MANAGED_CALLER_ERROR_RETURN` → ровно один
`MixedFaultException`. Missing-событий нет; handle exactly-once.
Usage-негативы ×4 — exit 2 (`runs/run-usage-*.log`).

### Пробы компилятора (9/9 exit 1, без выходов)

`rejected-triple` — `ELIGIBILITY_REJECT operation=SyncProbe.Triple
reason=no-applicable-adapter` без `unsupported syntax` (eligibility
достигнута; компиляторное отклонение отлично от runtime missing-отказа);
r-stringtype/r-unannotated/r-managed-adjust/r-adjust-nested —
ELIGIBILITY_REJECT с именованными причинами; r-unknown-call/r-await —
unsupported; tampered/no descriptor — metadata-отказ. Итог —
`logs/unsupported-summary.log`.

## 5. Cleanup ровно один раз (105-MISSING-CALLBACK-3)

Registered-прогоны: `HANDLE_ACQUIRED count=1` до вызова →
`CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` после LINK5 и до финального `RESULT=`. Missing-прогоны:
handle не создавался, поэтому `handleAcquired=0/handleReleased=0` и
`HANDLE_NOT_ACQUIRED` после последнего использования до выхода;
never-created handle не освобождается. Verifier переупорядочивает
события из сохранённых логов независимо и проверяет те же счётчики и
неравенства. Thunk function pointer runtime живёт до конца процесса
(Context7 /dotnet/runtime); освобождаемый ресурс сценария — наш
GCHandle-корень (registered) и native-регистрация, очищаемая до free;
шире не заявляется.

## 6. Сохранённые неудачи

Первых неудачных прогонов нет: runner (`run_step49.py`) и verifier
(`verify49.py`) прошли с первого запуска (failures=[], 163/163 PASS);
соответствующий лог первого запуска не фабрикуется задним числом.

## 7. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  в env-логах (opt/llc/llvm-config 14.0.0); gcc 11.4.0; dotnet SDK
  10.0.401; target `x86_64-pc-linux-gnu`. Без provisioning/downloads/sudo.
- Context7 пере-вызван перед кодом (`/dotnet/runtime`:
  `Marshal.GetFunctionPointerForDelegate`, `GCHandle.Alloc/Free`);
  codegraph по C# consulted первым (semantic search; новый изолированный
  код в индексе отсутствует, семантика — компилятор, инспекторы
  метаданных/IL и исполнение). Новых API сверх принятых шагов 40/47/48
  не вводится.
- Совместимость: `collect_compat49.py` exit 0 PASS
  (`logs/compat-step49.log`, `logs/task-start-compat-step49.log`):
  tracked-дельта только `.pdca/` относительно HEAD и кумулятивно от
  task-start `a35bd10c25993937e578e981adc92c2c908fc7a4`. Baseline
  `make verify-frontend` 32 passed зафиксирован в PLAN, этим шагом не
  перезапускался. Пины принятых артефактов шагов 40/46/47/48 и
  оригиналов #104/#105 неизменны (verify).
- Verify: `verify49.py` exit 0, **163/163 PASS** (`logs/verify-step49.log`
  sha256 `3456be8b134bf136428a386c764ccfc6919ba2985f574b6eb275b150b35267d1`):
  пины, IR missing/fault-ветвей и порядка, provenance generated,
  исполненные метаданные/IL, nm-символы, 9 проб + usage ×4, все четыре
  траектории (привязка callId/pid/tid/seed, отсутствие чужих событий,
  порядок handle lifecycle), git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step49/run_step49.py        # exit 0 failures=[] (env, fixture/inspector+descriptor, 9 probes, compile->IR+generated, opt/llc/gcc, generated+host builds/IL, registered seed7 OK, registered seed13 fault, missing seeds 7+0, 4 usage exit2)
python3 .pdca/issue-104-105/rv1/step49/collect_compat49.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step49/verify49.py           # exit 0 163/163 (logs/verify-step49.log)
```

## 8. Пределы и не-заявки

Доказан только выбранный сценарий: один eligible образец, один bound
adapter (`Adjust`), целые `val`-форма, синхронно, один поток/процесс,
одна машина/рантайм, seeds 7/0 в missing и 13 в fault-контроле.
Не заявляются и не засчитываются: ordinary-caller acquire-denied,
бесколлизионность сентинелей на всём диапазоне `Int` (различимость
показана только для упражнённых исходов 49/7, `-2147483647`,
`-2147483648` на этих семенах), containment других исключений (узкий
catch только controlled `InvalidOperationException`),
concurrent ABA, cleanup под forced GC, общий автоматический
partitioner, production-синтаксис владения. Принятые результаты
шагов 26–48 сохраняют свои границы; #105 целиком открыт.
