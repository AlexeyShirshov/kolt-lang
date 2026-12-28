# Observation — Step 52: однозначная граница исходов синхронного ABI-вызова, отдельная от значения `Int` (#105, срез 105-ABI-OUTCOME)

Статус документа: DO-свидетельство кандидата шага 52 при `N=52/r=1/n=1/3`
для независимого CHECK (`105-ABI-OUTCOME-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step52-boundary.md`
(sha256 `0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16`):
`105-ABI-OUTCOME-1` (на обеих проверяемых границах success, callback-fault
и missing-callback различаются независимо от численного значения
успешного `Int`; прежние sentinel нельзя исключать из допустимых успешных
результатов), `105-ABI-OUTCOME-2` (успешные `-2147483647` и `-2147483648`
проходят как данные и при возврате из managed callback в native, и при
итоговой доставке из native в managed caller), `105-ABI-OUTCOME-3` (на том
же протоколе контролируемый `InvalidOperationException` и отсутствие
callback дают два соответствующих отказа, не успешный `Int`, без managed
unwinding через C ABI, фактически приобретённые ресурсы освобождаются
однократно).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `6cadaabeaa2047fdda4be02d4378d018bb59565a`; шаг 51 закрыт и
не переоткрывается; принят только отказ обычного `sharedCaller` при
активном mutable borrow (`-21`, без запуска sharedRead). Шаги 47/49
исполнили callback-fault и missing-callback sentinel-значениями в канале
payload, но не доказали, что эти числа не совпадут с успешным `Int`.
Полный #105 остаётся открытым.

## 0. Выбранный протокол исходов (выбор DO внутри плана)

Прежние шаги 47/49 кодировали fault/missing как особые значения ТОГО ЖЕ
целочисленного канала, что и успешный результат (`-2147483647` /
`-2147483648`): такое значение может совпасть с легитимной полезной
нагрузкой. Шаг 52 разделяет каналы на ОБЕИХ границах; числовые sentinel
не исключаются из допустимых успешных значений — они упражняются как
обычные данные.

- **Outcome-канал (отдельный от payload):** `i32` код: `0`=success,
  `1`=callback-fault, `2`=missing-callback. Payload — отдельный `Int`,
  передаваемый через out-параметр. Ни stub, ни kernel, ни generated
  caller никогда не сравнивают payload с кодом или sentinel: все ветви
  смотрят только на код. Различение следует из представления на всём
  диапазоне `Int` (контракт + IR/IL ниже), а не из упражнённых значений;
  перебор всех `Int` не требуется и не заявляется.
- **Граница 1 — managed callback → native stub.** Unmanaged-сигнатура
  callback — `i32 (i32, i32*)`: аргумент, указатель payload-out; возврат —
  код исхода. Generated adapter `ContainedAdjust(value, out payload)`:
  `try { payload = Body(value); return 0; } catch (InvalidOperationException)
  { payload = 0 (dummy); return 1; }` — только контролируемый тип, только
  на managed-стороне; исключение не выходит за reverse-границу, поэтому
  unwinding через C ABI невозможен по построению. Generated stub
  `@kolt_mixed_adjust_transition(arg, payload_out)` загружает callback-
  указатель; при null — stage 14, dummy payload 0, `ret 2` (без вызова);
  иначе вызывает callback в локальный слот, копирует payload в out-слот
  и ветвит по `code == 0`: stage 11 (ok) / stage 12 (fault), возвращая код.
- **Граница 2 — native kernel → managed caller.** Kernel —
  `void @kernel(seed, i32* %code_out, i32* %payload_out)`. Kernel читает
  код stub: `==2` → stage 15, store code 2 + dummy payload, `ret void`;
  `==0` → stage 2, вычисляет результат, stage 3, store code 0 + payload;
  иначе → stage 13, store проброшенный код (1) + dummy payload, `ret void`.
  Generated managed caller вызывает kernel обычным Cdecl P/Invoke с
  отдельными `out int outcomeCode, out int outcomePayload`, затем:
  missing(2) → `LINK5_MANAGED_CALLER_MISSING_RETURN` + ровно один
  `MixedMissingCallbackException`; fault(1) → `LINK5_MANAGED_CALLER_ERROR_RETURN`
  + ровно один `MixedFaultException`; прочие ненулевые коды — fail-closed
  в fault-отказ (сгенерированный native производит только 0/1/2); только
  success(0) возвращает payload как `Int`. Публичная сигнатура
  `ManagedCaller.managedCaller(seed): int` (Kolt-семантика) сохранена.
- **Ресурс:** rooted delegate handle как в шагах 40/47/49: хост в
  registered-режиме приобретает `GCHandle` до вызова, в `finally`
  сначала очищает native-регистрацию в ноль тем же setter, затем
  `Free()` ровно один раз под guard'ом счётчика, до выхода. В missing-
  прогонах handle никогда не создаётся (`handleAcquired=0`,
  `HANDLE_NOT_ACQUIRED`); never-created handle не освобождается.

## 1. Kolt-образец и компилятор

Образец `samples/outcomesync.kolt` (sha256
`8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21`):
`@native kernel(seed) { val mid = SyncProbe.Adjust(seed); return mid }`,
`@managed managedCaller(seed) { return kernel(seed) }`. Отличие от образца
шагов 40/47/49 — только identity-возврат `mid` вместо `mid*2+5`: аффинное
преобразование нечётно и никогда не выдаёт чётное `-2147483648`, поэтому
для доставки прежних sentinel именно как payload на итоговой границе
нужен pass-through; адаптерная форма, регионы и forwarding неизменны.

Компилятор `compiler/kolt_outcome_native.py` (sha256
`ba7fe5ae152517e82adbd8abb727b95e732ac0d9b65ca15ef126343886caba6d`) —
successor компилятора шага 49 (eligibility-правило 105-S4, парсер,
metadata-привязка `Adjust(int):int` blob `00010808`, трассы стадий —
без изменений; шаг 49 сохранён неизменным, пин в verify) с outcome-ABI
эмиссией §0 и shape-ограничением шага 52 (ровно один `@native` kernel с
ровно одним whole-val adapter-вызовом и один `@managed` caller; прямые
native-вызовы вне подмножества отклоняются до эмиссии). Сгенерировано:
LLVM IR `build/outcome.ll` (sha256
`4e3e4a643423ef4dbdd177c5d9be546eb739c7cfcfc49f38e965b305741fe8ed`;
`opt -passes=verify` exit 0, target `x86_64-pc-linux-gnu`),
`build/generated/ManagedCaller.cs` (sha256
`0e204118db74f1fe06bbfaf5b818d5ffe16baf8dd68453a98dcccbb34da9573a`) +
`OutcomeGenerated.csproj` (sha256
`250186d29254dd244a2ca3e5b39f7e44617aa2226db42c38d217772b83ee1c25`),
capability `build/outcome-capability.json` (sha256
`348b47370ff84a656cd2d7c6a5a2fefff094c32b6ed24b2a95cf8252f1e8ab26`;
поле `outcomeAbi` фиксирует коды 0/1/2 и separate-channel payload).
Библиотека `build/liboutcome.so` sha256
`6c0623828b2edfc672f87efea64d3a3ca54e284df499fdfe744c29e5cc4f7309`;
`outcome.o` sha256
`5450f8956d96058b712230e98e907722ad93ee7949bd16c676f6ab44d86de197`;
неопределённый символ объектного файла — только `kolt_mixed_trace`.

## 2. Fixture, bridge, хост

- Fixture `fixture/SyncProbe.cs` (sha256
  `013d68e838e89a0450a8feac8a7fa1ee39f8f85ca45370a6c4e56e65d546d8eb`):
  `Adjust` — та же привязанная метаданными декларация, тело
  `value*3+1` (unchecked wrap как в шагах 40/47/49); на `FaultSeed=13`
  печатает `FIXTURE_ADJUST_THROW` и бросает контролируемый
  `InvalidOperationException("controlled-fault-step52")`. Wrap —
  несущий механизм экстремальных контрольных значений: seed
  `-2147483648` даёт payload `-2147483647`, seed `-715827883` даёт
  payload `-2147483648` (ровно, без переполнения). `Triple` — реальная
  декларация без adapter (только eligibility-проба, не исполняется).
- Bridge `bridge/bridge.c` (sha256
  `cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2`) —
  преемник шага 49: только логирование/корреляция, те же стадии
  1/2/3/10/11/12/13/14/15.
- Хост `host/Program.cs` (sha256
  `c5999c43ad6a8927a74bad91f7aba4b954d08673890e06ec3237546f18307064`) —
  только лоадер/владелец ресурсов по образцу шагов 40/47/49, режимы
  `registered|missing`: нет P/Invoke ядра, нет catch вокруг тела fixture;
  ловит только generated `MixedMissingCallbackException` /
  `MixedFaultException` и только в соответствующих режимах ожидает их.
  Ожидаемый payload хост вычисляет независимо как `wrap32(seed*3+1)`
  (identity kernel), но наблюдаемое значение приходит только из
  generated caller.

## 3. Generated код и исполненные метаданные

Generated assembly `OutcomeGenerated`: типы `AbiOutcome` (`Success=0`,
`CallbackFault=1`, `MissingCallback=2`), `MixedFaultException(Code,Payload)`,
`MixedMissingCallbackException(Code,Payload)`, `AdjustCallback` (delegate
Cdecl `(int, out int) -> int`), `CallbackAdapter.ContainedAdjust(value,
out payload)` (узкий catch только `InvalidOperationException`; missing-
код никогда не возвращает — его производит только stub), `ManagedCaller`
(ordinary P/Invoke `kernel` Cdecl `void(int, out int, out int)` +
`UnmanagedCallConv(CallConvCdecl)`, без suppress callconv; ветвление
только по `outcomeCode`). Инспектор (`logs/metadata-inspector-generated.log`,
`logs/il-inspector-generated.log`, exit 0): `Native_kernel` —
`PinvokeImpl` RVA=0; IL `managedCaller` вызывает `Native_kernel`; IL
`ContainedAdjust` вызывает body и содержит catch-область; IL хоста —
`GCHandle.Alloc`, `GetFunctionPointerForDelegate`, `GCHandle.Free`,
вызов generated `managedCaller`, kernel P/Invoke отсутствует. В
сгенерированных IR и C# нет литералов `-2147483647`/`-2147483648`
(проверяет verifier): сравнивать payload не с чем, потому что таких
сравнений нет по построению.

## 4. Runtime-сценарии

### Успех с экстремальными payload на обеих границах (105-ABI-OUTCOME-2)

Один процесс/поток/вызов на прогон; цепочка для seed `-2147483648`
(`runs/run-registered-seed-2147483648-extreme.log`, exit 0):
`FIXTURE_ADJUST_RETURN result=-2147483647` →
`CALLBACK_ADAPTER_RETURN outcome=0 payload=-2147483647` → stage 11
`transition-return-ok value=-2147483647` → stage 2 → stage 3
`kernel-result value=-2147483647` → `LINK5_MANAGED_CALLER_RETURN
outcome=0 payload=-2147483647` → `LOADER_RETURN outcome=0
payload=-2147483647` → `RESULT=OK ... outcome=0 payload=-2147483647
traceCalls=5 handleAcquired=1 handleReleased=1`. Прежнее fault-sentinel
значение `-2147483647` здесь — успешная полезная нагрузка: граница
callback→native приняла его в success-ветви stub (stage 11 достижим
только при `code==0`), а граница native→caller доставила его получателю
с `outcome=0`. Для seed `-715827883` (`runs/run-registered-seed-715827883-extreme.log`)
та же цепочка с payload `-2147483648` (прежнее missing-sentinel значение).
Обычный контроль seed 7 → payload 22 на обеих границах. Все receivers
связаны одним pid/osTid и invocation=1; значение не подставлено хостом —
оно вычислено телом fixture и прослежено через генерированные adapter,
stub, kernel и caller. Прежние seeds доказательством не считались: все
прогоны свежие, в этом кандидате.

### Fault-контроль на том же протоколе (105-ABI-OUTCOME-3)

`runs/run-registered-seed13-fault.log` (exit 0): seed 13 →
`FIXTURE_ADJUST_THROW` (контролируемый `InvalidOperationException`) →
`CALLBACK_ADAPTER_CATCH outcome=1 payload=0` → stage 12 → stage 13 →
`LINK5_MANAGED_CALLER_ERROR_RETURN outcome=1 payload=0
nativeReturned=true` → ровно один `CALLER_FAILURE_OBSERVED`
`OutcomeGenerated.MixedFaultException outcome=1` → `LOADER_FAULT_RETURN
successResultWouldBe=40 notDelivered=true` → cleanup ровно один раз.
Стадии 11/2/3 отсутствуют: успешная ветвь не выполнялась, 40 не доставлен.
Порядок catch → native-стадии → LINK5 доказывает отсутствие unwinding:
исключение перехвачено на managed-стороне adapter, native получил только
код 1 через ABI-возврат, отказ брошен generated caller уже после
штатного возврата из native.

### Missing-контроль на том же протоколе (105-ABI-OUTCOME-3)

`runs/run-missing-seed7.log` и `runs/run-missing-seed-715827883.log`
(exit 0): хост не создаёт делегат/handle и не вызывает setter, но
безусловно вызывает generated `managedCaller`:
`CALLBACK_NOT_REGISTERED` → LINK1 → stage 1 → stage 10 → stage 14
`transition-missing-callback-detected` → stage 15 → 
`LINK5_MANAGED_CALLER_MISSING_RETURN outcome=2 payload=0
nativeReturned=true` → ровно один `MISSING_CALLBACK_OBSERVED`
(`OutcomeGenerated.MixedMissingCallbackException`, `outcome=2`) →
`LOADER_MISSING_RETURN successResultWouldBe=<22|-2147483648>
notDelivered=true` → `HANDLE_NOT_ACQUIRED` → `RESULT=MISSING_CALLBACK_REFUSED`.
Тела callback нет (`adapterInvocations=0`, `fixtureAdjustInvocations=0`).
Второй missing-прогон намеренно использует seed, чей would-be payload —
`-2147483648`: то же числовое значение, которое в registered-прогоне
доставляется с `outcome=0`, в missing-прогоне не доставляется с
`outcome=2` — различение по коду, не по значению (дискриминационная пара
проверяется verifier'ом явно).

### Пробы компилятора (9/9 exit 1, без выходов)

`rejected-triple` — `ELIGIBILITY_REJECT operation=SyncProbe.Triple
reason=no-applicable-adapter`; r-stringtype/r-unannotated/
r-managed-adjust/r-adjust-nested — ELIGIBILITY_REJECT с именованными
причинами; r-unknown-call/r-await — unsupported; tampered/no descriptor —
metadata-отказ. Usage-негативы ×4 — exit 2. Итог —
`logs/unsupported-summary.log`.

## 5. Cleanup ровно один раз и отсутствие unwinding (105-ABI-OUTCOME-3)

Registered-прогоны (успех ×3 и fault): `HANDLE_ACQUIRED count=1` до
вызова → `CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` после LINK5 и до `RESULT=`. Missing-прогоны:
`handleAcquired=0/handleReleased=0`, `HANDLE_NOT_ACQUIRED` после
последнего использования; never-created handle не освобождается.
Unwinding: единственное исключение тела (`InvalidOperationException`)
ловится внутри generated adapter на managed-стороне reverse-границы;
через C ABI проходят только `i32` код и out-payload. Оба отказа брошены
generated caller уже после нормального возврата из native
(`nativeReturned=true`, порядок трейсов). Thunk function pointer runtime
живёт до конца процесса (Context7 /dotnet/runtime); освобождаемый ресурс
сценария — GCHandle-корень (registered) и native-регистрация, очищаемая
до free; шире не заявляется.

## 6. Сохранённые неудачи

- `logs/first-failed/runner1/`: первый запуск runner — `build-inspector`
  exit 1 (runner ссылался на `Step49Inspector.csproj`); исправлен только
  runner, кандидат этим не менялся.
- `logs/first-failed/runner2/` (+ `outcome-failed.ll`): второй запуск —
  `opt -passes=verify` exit 1: typed-pointer в store/load глобала
  callback (`i32 (i32,i32*)*` вместо `i32 (i32,i32*)**`); исправлена
  эмиссия глобала в компиляторе, сохранившийся IR зафиксирован рядом.
- `logs/first-failed/verify1.log`: первый verify — 173/174 PASS;
  единственный FAIL был глобальным поиском verifier'а (первое `, 0` в IR
  — stub, а не kernel); исправлен только verifier (поиск ограничен
  kernel-секцией), кандидат не менялся.

## 7. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  в env-логах (opt/llc/llvm-config 14.0.0); gcc 11.4.0; dotnet SDK
  10.0.401; target `x86_64-pc-linux-gnu`; CPU — `logs/env-cpu.log`.
  Без provisioning/downloads/sudo.
- Context7 пере-вызван перед кодом (`/dotnet/runtime`: reverse P/Invoke,
  `Marshal.GetFunctionPointerForDelegate`, blittable delegate с
  out-параметром); codegraph по C# consulted первым (semantic search,
  FTS-only; новый изолированный код в индексе отсутствует, семантика —
  компилятор, инспекторы метаданных/IL и исполнение).
- Совместимость: `collect_compat52.py` exit 0 PASS
  (`logs/compat-step52.log`, `logs/task-start-compat-step52.log`):
  tracked-дельта только `.pdca/` относительно HEAD и кумулятивно от
  task-start `a35bd10c25993937e578e981adc92c2c908fc7a4`. Baseline
  `make verify-frontend` 32 passed зафиксирован в PLAN, этим шагом не
  перезапускался. Пины принятых артефактов шагов 40/46/47/48/49/51 и
  оригиналов #104/#105 неизменны (verify).
- Verify: `verify52.py` exit 0, **174/174 PASS** (`logs/verify-step52.log`):
  пины, IR outcome-ветвей/порядков и отсутствие sentinel-сравнений,
  provenance generated, исполненные метаданные/IL, nm-символы,
  9 проб + usage ×4, все шесть траекторий (линковка
  outcome/payload/receiver одного вызова, дискриминационная пара
  `-2147483648`, порядок handle lifecycle), first-failed, git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step52/run_step52.py        # exit 0 failures=[] (env, fixture/inspector+descriptor, 9 probes, compile->IR+generated, opt/llc/gcc, generated+host builds/IL, registered seed7 OK, extremes seed-2147483648/-715827883 OK, fault seed13, missing seeds 7/-715827883, 4 usage exit2)
python3 .pdca/issue-104-105/rv1/step52/collect_compat52.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step52/verify52.py           # exit 0 174/174 (logs/verify-step52.log)
```

## 8. Пределы и не-заявки

Доказан только выбранный сценарий: один eligible образец (identity
kernel), один bound adapter (`Adjust`), целые `val`-форма, синхронно,
один поток/процесс, одна машина/рантайм. Не заявляются и не
засчитываются: различение `-21` в lend ABI (вне среза; шаг 51 его не
доказывал), containment других типов исключений (узкий catch только
controlled `InvalidOperationException`), async retired-token paths,
concurrent ABA, cleanup под forced GC, статическое владение,
исчерпывающий перебор всех `Int` (свойство разделения следует из
представления в контракте/IR/IL; запуски упражняют прежние конфликтные
значения и обычные). Принятые результаты шагов 26–51 сохраняют свои
границы; #105 целиком открыт.
