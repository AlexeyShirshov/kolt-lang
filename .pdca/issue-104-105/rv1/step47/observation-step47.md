# Observation — Step 47: containment исключения reverse callback внутри CLR-границы (#105, срез 105-SYNC-FAULT)

Статус документа: DO-свидетельство кандидата шага 47 при `N=47/r=1/n=1/3`
для независимого CHECK (`105-SYNC-FAULT-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step47-boundary.md`
(sha256 `8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4`):
`105-SYNC-FAULT-1` (фактический Kolt-образец проходит через generated
managed caller и native-регион к зарегистрированному managed callback
через reverse P/Invoke; тело callback действительно выбрасывает
исключение; отсутствующий callback, отказ acquire или подставленный в
хосте код ошибки не засчитываются), `105-SYNC-FAULT-2` (исключение
перехвачено на managed-стороне; native получает ABI-представление
ошибки, не выполняет успешную ветвь, исходный managed caller получает
ровно один различимый отказ после возврата из native; без unwinding
через C ABI и без crash), `105-SYNC-FAULT-3` (ресурсы вызова
действительны до последнего использования и освобождаются однократно;
при scoped lend/opaque rooted handle отказ не оставляет живое
заимствование/неосвобождённый handle, наблюдаемо до выхода).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `00642baf0b5dedd0f98350fd99bdc1575273cd77`; шаги 26–46 и
принятый успешный путь шага 40 сохранены; полный #105 остаётся открытым.

## 0. Выбранный механизм containment (выбор DO внутри плана)

- ABI-ошибка callback: сентинель **`-2147483647`** (отличен от
  missing-callback `-2147483648` шага 40; missing-путь этим шагом не
  упражняется и не заявляется).
- Fixture `SyncProbe.Adjust` при аргументе `13` печатает
  `FIXTURE_ADJUST_THROW` и **действительно бросает**
  `InvalidOperationException("controlled-fault-step47")`; прочие
  аргументы возвращают `value*3+1`, как в шаге 40.
- Generated `FaultGenerated.CallbackAdapter.ContainedAdjust` вызывает
  body-делегат внутри `try/catch (InvalidOperationException)` — только
  этот контролируемый тип — печатает `CALLBACK_ADAPTER_CATCH` с
  `abiError=-2147483647` и возвращает сентинель. Исключение не выходит
  за managed-сторону reverse-границы, поэтому unwinding через C ABI
  невозможен по построению, а не по наблюдению краша.
- Generated stub в LLVM IR сравнивает результат callback с сентинелем:
  fault-ветвь — трейс stage 12 и `ret -2147483647` (без stage 11);
  success-ветвь — stage 11 как в шаге 40.
- Generated kernel сравнивает результат stub с сентинелем **до**
  потребляющей арифметики: fault-ветвь — stage 13 и возврат сентинеля
  (без stages 2/3 и без `mid*2+5`); success-ветвь — stage 2, арифметика,
  stage 3, как в шаге 40.
- Generated managed caller после возврата из P/Invoke проверяет
  результат: при сентинеле печатает
  `LINK5_MANAGED_CALLER_ERROR_RETURN ... nativeReturned=true` и бросает
  ровно один `FaultGenerated.MixedFaultException` с `Code=-2147483647`.
  Этот throw — уже на managed-стороне после нормального возврата
  native, поэтому порядок трейсов доказывает отсутствие unwinding:
  native stage 12/13 исполняются **после** catch и **до** LINK5-error.
- Ресурс вызова: rooted delegate handle. Хост-лоадер до вызова:
  `Body=SyncProbe.Adjust`, делегат `ContainedAdjust`,
  `GCHandle.Alloc(delegate)`, `GetFunctionPointerForDelegate`,
  регистрация через generated setter. В `finally` после последнего
  использования: сначала `SetAdjustCallback(IntPtr.Zero)`
  (`CALLBACK_CLEARED` ×1), затем `rooted.Free()` (`HANDLE_RELEASED
  releaseCount=1`) — под guard'ом счётчика, однократно, до выхода
  процесса в обоих путях (успех и fault).

## 1. Kolt-образец и компилятор

Образец `samples/faultsync.kolt` (sha256
`cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb` —
байт-в-байт равен принятому образцу шага 40 `mixedsync.kolt`):
`@native kernel(seed) { val mid = SyncProbe.Adjust(seed); return mid*2+5 }`,
`@managed managedCaller(seed) { return kernel(seed) }`.

Компилятор `compiler/kolt_fault_native.py` (sha256
`2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba`) —
successor компилятора шага 40 (тот сохранён неизменным, пин в verify):
то же подмножество и metadata-привязка `Adjust(int):int` (blob
`00010808`), плюс ограничение шага 47 — `Adjust` допустим только как
целый `val x = SyncProbe.Adjust(...)` стейтмент в `@native` (нужен
для fault-ветви до арифметики); вложенный в return/expression Adjust
отклоняется (проба `u-adjust-in-return`). Сгенерировано: LLVM IR
`build/faultsync.ll` (sha256
`ab761c705761f9f6215ad93646465bb8cc020fc7d49084150be41eeb9382a8cb`;
`opt -passes=verify` exit 0, target `x86_64-pc-linux-gnu`),
`build/generated/ManagedCaller.cs` (sha256
`896ff2ecde99128b7f740759013cb4a66ed6866a3b18d23d7b3addec4f0035e9`) +
`FaultGenerated.csproj` (sha256
`35437915e68668f5e241451108fa7e9bb140b6e070ad986c76938d80a09a17e7`),
capability `build/faultsync-capability.json` (sha256
`72b03a6b8e34d7d3a9c889f7994da7479028261ce604bebc222597d50656972c`).
Библиотека `build/libfaultsync.so` sha256
`88ea55182c2535803b041a76ae961ea7bdd43b9052858f891ec71e99fed46fbc`;
`faultsync.o` sha256
`feafd7cc57f5f7551b198572653a8c9f9f6be049366b4c008db5557ded8cf43f`;
неопределённый символ объектного файла — только `kolt_mixed_trace`
(bridge).

## 2. Fixture, bridge, хост

- Fixture `fixture/SyncProbe.cs` (sha256
  `659e28c08b3c744872ee39fcb5e3626caee1ac4e430b30f41be795c63717848d`):
  сигнатура та же, что привязана метаданными; `FaultSeed=13`,
  `FaultMessage="controlled-fault-step47"`; throw после
  `FIXTURE_ADJUST_ENTER` с тем же invocation id.
- Bridge `bridge/bridge.c` (sha256
  `008c91b2e1e7fe0f07f95cfe37a42fdfcc0c33e96d5723db2c3ce60b1dfbf79d`) —
  преемник шага 40: только логирование/корреляция, добавлены имена
  stage 12 `transition-fault-detected` и 13 `kernel-fault-return`;
  stage 11 переименован в `transition-return-ok` (значение 11 то же).
- Хост `host/Program.cs` (sha256
  `a7683b422133736b94decb0a3f5743b4b6906255294bed9aebc05dcf46a13542`) —
  только лоадер/владелец handle по образцу шага 40: нет P/Invoke ядра,
  нет catch вокруг тела fixture (тип исключения упомянут лишь в
  комментарии), ловит только generated `MixedFaultException` и только
  на fault-seed ожидает его.

## 3. Generated код и исполненные метаданные

Generated assembly `FaultGenerated`: типы `MixedFaultException`,
`AdjustCallback` (delegate Cdecl), `CallbackAdapter` (сентинель,
Body, InvocationCount, `ContainedAdjust` с узким catch),
`ManagedCaller` (ordinary P/Invoke `kernel` Cdecl +
`UnmanagedCallConv(CallConvCdecl)`, без suppress callconv).
Инспектор (`logs/metadata-inspector-generated.log`,
`logs/il-inspector-generated.log`, exit 0): `Native_kernel` —
`PinvokeImpl` RVA=0, blob `00010808`; IL `managedCaller` вызывает
`Native_kernel`; IL `ContainedAdjust` вызывает
`Func<int,int>.Invoke` (body) и содержит catch-область; IL хоста —
`GCHandle.Alloc`, `GetFunctionPointerForDelegate`, `GCHandle.Free`,
вызов generated `managedCaller`, kernel P/Invoke отсутствует.
(newobj броска `MixedFaultException` инспектор не перечисляет —
он сканирует call/callvirt; факт броска доказан исходником и
исполнением.)

## 4. Runtime-сценарии

### Fault-путь (105-SYNC-FAULT-1..3), `runs/run-fault-seed13.log`
(sha256 `64b41b37ef2507871c9e7cca2ec000af1b71baff68110aeb36373a3bdbcb10f1`, exit 0)

Один процесс/поток, один вызов, seed=13 (успех дал бы mid=40 → 85):

`HANDLE_ACQUIRED count=1` → `CALLBACK_REGISTERED nonzero=True` →
`BRIDGE_BEGIN_CALL` → `LOADER_ENTER` → `LINK1_MANAGED_CALLER_ENTER`
(seed=13) → stage 1 `kernel-enter value=13` → stage 10
`transition-enter value=13` → `CALLBACK_ADAPTER_ENTER invocation=1
arg=13` → `FIXTURE_ADJUST_ENTER invocation=1 arg=13` →
`FIXTURE_ADJUST_THROW invocation=1 arg=13
exceptionType=System.InvalidOperationException
exceptionMessage=controlled-fault-step47` →
`CALLBACK_ADAPTER_CATCH invocation=1 arg=13
exceptionType=System.InvalidOperationException
exceptionMessage=controlled-fault-step47 abiError=-2147483647` →
stage 12 `transition-fault-detected value=-2147483647` → stage 13
`kernel-fault-return value=-2147483647` →
`LINK5_MANAGED_CALLER_ERROR_RETURN abiCode=-2147483647
nativeReturned=true` → ровно один
`CALLER_FAILURE_OBSERVED count=1
exceptionType=FaultGenerated.MixedFaultException code=-2147483647`
→ `LOADER_FAULT_RETURN successResultWouldBe=85 notDelivered=true` →
`CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` → `BRIDGE_END_CALL traceCalls=4` →
`RESULT=FAULT_CONTAINED ... adapterInvocations=1
fixtureInvocations=1 callerFailureObservations=1 traceCalls=4
handleAcquired=1 handleReleased=1 callbackCleared=1 failures=0`,
exit 0, stderr пуст.

Отсутствуют (проверено verifier'ом): `FIXTURE_ADJUST_RETURN`,
`CALLBACK_ADAPTER_RETURN`, stages 11/2/3, success `LINK5..._RETURN` и
`LOADER_RETURN` — success-ветвь не выполнялась, результат 85 не
доставлен. Все события одного вызова связаны одним pid/osTid,
одинаковыми invocation=1/arg=13 на throw и catch и последовательным
порядком native-трейсов между catch и LINK5-error.

### Успешный путь сохранён (шаг 40), `runs/run-success-seed{7,1000}.log`

Та же цепочка без fault-событий: seed 7 → mid 22 → **49**; seed 1000 →
mid 3001 → **6007**; stages 1,10,11,2,3; `RESULT=OK`, traceCalls=5,
handle acquired/released по одному разу и там (`HANDLE_RELEASED`
после LINK5, до RESULT). Usage-негативы: без аргумента и с нечисловым
seed — exit 2 (`runs/run-usage-*.log`).

### Пробы компилятора (7/7 exit 1, без выходов)

`u-await`, `u-unannotated`, `u-managed-adjust`, `u-adjust-in-return`,
`u-managed-local`, tampered-descriptor, no-descriptor —
`logs/compile-probe-*.log`, итог `logs/unsupported-summary.log`.

## 5. Cleanup ровно один раз (105-SYNC-FAULT-3)

В каждом из трёх прогонов: `HANDLE_ACQUIRED count=1` до вызова,
`CALLBACK_CLEARED count=1` и `HANDLE_RELEASED releaseCount=1` после
LINK5 (последнее использование native — внутри generated caller) и до
финального `RESULT=` (выхода процесса). Сначала native-регистрация
очищается в ноль тем же generated setter, затем освобождается
GCHandle-корень делегата; guard счётчика исключает двойной free.
Verifier переупорядочивает события из сохранённых логов независимо и
проверяет те же неравенства и счётчики. Scoped lend в этом срезе не
используется: поведение lend шага 46 сохранено без изменений
(артефакты пинятся в verify), а rooted-handle ветка реализована
выше. Т thunk function pointer, созданный runtime для делегата,
живёт до конца процесса (Context7 /dotnet/runtime); освобождаемый
ресурс этого сценария — наш GCHandle-корень и native-регистрация
указателя, очищаемая до free; шире не заявляется.

## 6. Сохранённые неудачи

- `logs/first-failed/runner1/`: первый запуск runner упал на
  копировании библиотеки в ещё не созданную `host-out`
  (FileNotFoundError; traceback + ключевые логи сохранены).
  Исправлен только runner (mkdir перед copy); сгенерированные
  исходники и траектории этим не менялись.
- `logs/first-failed/verify1.log`: первый verify — 66/67 PASS;
  единственный FAIL был наивным поиском подстроки verifier'а
  (`InvalidOperationException` в комментарии хоста), исправлен учёт
  (`catch (InvalidOperationException` отсутствует в хосте);
  кандидат не менялся.

## 7. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  в env-логах (opt/llvm-config 14.0.0); gcc 11.4.0; dotnet SDK
  10.0.401; target `x86_64-pc-linux-gnu`; CPU — `logs/env-cpu.log`.
  Без provisioning/downloads/sudo.
- Context7 пере-вызван перед кодом (`/dotnet/runtime`:
  `Marshal.GetFunctionPointerForDelegate`, `GCHandle.Alloc/Free`,
  `GC.KeepAlive`); codegraph по C# consulted первым (semantic search;
  новый изолированный код в индексе отсутствует, семантика —
  компилятор, инспекторы метаданных/IL и исполнение).
- Совместимость: `collect_compat47.py` exit 0 PASS
  (`logs/compat-step47.log`, `logs/task-start-compat-step47.log`):
  tracked-дельта только `.pdca/` относительно HEAD и кумулятивно от
  task-start `a35bd10c25993937e578e981adc92c2c908fc7a4`. Baseline
  `make verify-frontend` 32 passed зафиксирован в PLAN, этим шагом не
  перезапускался. Принятые артефакты шагов 40/46 и оригиналы
  #104/#105 hash-checked неизменны (verify пины).
- Verify: `verify47.py` exit 0, **67/67 PASS** (`logs/verify-step47.log`
  sha256 `7b7af465e91b1c15bbc76b1dbab23423e2c13aa242a16d3936220f8a0fa00ede`):
  пины, IR fault-ветви/порядок, provenance generated, исполненные
  метаданные/IL, nm-символы, 7 проб + usage, все три траектории
  (одинаковая привязка invocation/pid/tid, отсутствие success-событий
  на fault-пути, порядок handle lifecycle), first-failed, git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step47/run_step47.py        # exit 0 failures=[] (env, fixture/inspector, 7 probes, compile->IR+generated, opt/llc/gcc, generated+host builds/IL, success seeds 7+1000, fault seed 13, 2 usage exit2)
python3 .pdca/issue-104-105/rv1/step47/collect_compat47.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step47/verify47.py           # exit 0 67/67 (logs/verify-step47.log)
```

## 8. Пределы и не-заявки

Доказан только выбранный сценарий: одно контролируемое исключение
(`InvalidOperationException` из fixture на seed 13) в одном
синхронном вызове на одном OS-потоке, одна машина/рантайм.
Не заявляются и не засчитываются: containment для всех исключений
(узкий catch только этого типа), missing-callback и acquire-denied
пути (сентинель missing существует в stub, не упражнялся), полная
eligibility-приёмка, статическое владение/borrow-checker,
concurrent ABA, cleanup под forced GC, production-синтаксис
владения, movable CLR storage / GC #34, crossover и полная 105-S2.
Принятые результаты шагов 26–46 сохраняют свои границы; #105
целиком открыт.
