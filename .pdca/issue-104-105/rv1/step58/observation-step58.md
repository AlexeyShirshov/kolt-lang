# Observation — Step 58 (n=2, corrective): единый containment с защищённым чтением Message (#105, срез 105-SYNC-CONTAIN)

Статус документа: DO-свидетельство исправленного кандидата шага 58 при
`N=58/r=1/n=2/3` (corrective fix 1) для независимого recheck CHECK
(`105-SYNC-CONTAIN-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step58-boundary.md`
(sha256 `3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281`):
`105-SYNC-CONTAIN-1` (на **одной сборке** реально исполняются оба отказа:
`InvalidOperationException` и `FormatException`; вызов из native-региона;
две сборки/подстановка не засчитываются), `105-SYNC-CONTAIN-2` (для
обычных перехватываемых исключений из тела поддерживаемого callback
правило преобразования в `fault` не зависит от имён fixture-типов;
native получает отдельный исход ошибки, не `Int` payload; ровно один отказ
caller после штатного native return; нет unwinding/успеха), `105-SYNC-CONTAIN-3`
(ресурсы действительны до последнего использования, освобождаются
однократно; успешный вызов и разделение исхода/payload сохранены).

Основа и история дефекта: HEAD `6fe6470f5170045f29fd5507e88dc31d06967f9d`.
На n=1/3 CHECK принял оба целевых отказа, но `105-SYNC-CONTAIN-2` был
`unverified`, затем после evidence-раунда 1 — `unmet` (дефект
`105-SYNC-CONTAIN-2/callback-fault-diagnostic`, впервые подтверждён на
n=1, без предыдущих исправлений): чтение `Message` внутри catch-блока
adapter'а прервало преобразование (SIGABRT, exit=-6; трасса
`evidence-round1/runs/run-diag-seed41-badmessage.log`). Перед исправлением
кандидат n=1 сохранён в `n1-snapshots/` (12 файлов + `manifest.log`
sha256 `0107a29e…`, включая негативную трассу как сравнимую базу регрессии).
Настоящий документ описывает исправленного кандидата n=2; n=1 артефакты
не переоткрываются. Приёмка A→B остаётся за шагом 29; #105 открыт.

## 0. Механизм containment на исправленной сборке (фикс 1)

Тот же протокол шагов 52/57 (отдельный outcome-канал `0/1/2`, payload
out-параметр на обеих границах, payload никогда не сравнивается с кодом)
и тот же **один общий handler** шага 58, с исправлением диагностического
чтения внутри catch:

- Generated `CallbackAdapter.ContainedAdjust(value, out payload)`:
  `try { payload = Body(value); return 0; } catch (Exception ex) { ... }`.
  Внутри catch преобразование в fault выполняется **до** любой рискованной
  диагностики и не зависит от неё:
  `payload = 0; string message; try { message = ex.Message; }
  catch (Exception) { message = "<message-getter-threw>"; }`
  затем печать `CALLBACK_ADAPTER_CATCH ... exceptionMessage={message}
  outcome=1 payload=0` и `return AbiOutcome.CallbackFault` **до возврата
  через C ABI**. Незащищённого `exceptionMessage={ex.Message}` в generated
  коде нет (verifier проверяет). Если getter `Message` бросает второе
  обычное исключение, диагностическая строка деградирует в маркер
  `<message-getter-threw>`, а преобразование продолжается штатно.
  `ex.GetType().FullName` остаётся в печати catch (невиртуальный
  `Object.GetType`, runtime-тип; дефект касался только чтения `Message`).
- Правило по-прежнему не зависит от имён fixture-типов: generated
  `ManagedCaller.cs` не содержит строк `FormatException` /
  `InvalidOperationException` (verifier, оба счётчика 0); capability
  `containmentRule` фиксирует общий handler + защищённое чтение.
- **Seeds/типы на одной сборке:** fixture на seed 29 бросает
  `System.FormatException("controlled-unified-fault-step58-format")`, на
  seed 30 — `System.InvalidOperationException("controlled-unified-fault-step58-invalidoperation")`
  (как на n=1); на исправленной диагностике seed 41 evidence-only тело
  бросает исключение с бросающим getter'ом `Message` (см. §4b).
- **Native/caller/handle:** без изменений протокола — stub/kernel при
  code=1 стадии 12/13 без success-арифметики, generated caller после
  штатного возврата ровно один `MixedFaultException`, rooted handle
  cleared/released ровно раз после LINK5 до RESULT/exit.

## 1. Образец и компилятор

Образец `samples/unifiedfaultsync.kolt` sha256
`8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21`
(байт-в-байт равен шагам 52/57, не менялся).

Компилятор `compiler/kolt_unifiedfault_native.py` sha256
`8ba7647d38e6e06c5aaccc333c2a50d6f34adfafc236c7e23cf05c9b641425c4` —
successor n=1 компилятора (`bf76af19…`, сохранён в `n1-snapshots/`):
eligibility 105-S4/парсер/metadata/shape/outcome-эмиссия без изменений;
fix 1 (`fix58_n2.py` sha256 `4a7b2d69…`, asserted replacements) меняет
только generated catch-блок (защищённое чтение `Message`), scope-комментарий
и строки containmentRule/docstring. Сгенерировано: IR
`build/unifiedfault.ll` sha256 `65cf36689b6c398bc2a1f625d5befcc95133b159bb4d2414c616cf58912bfcb4`
(**неизменен** относительно n=1 — native эмиссия та же; opt verify exit 0),
`build/generated/ManagedCaller.cs` sha256
`e010b64ede8296ab808ce8d11cdcdbce9b7636d2949ec8acf8b69d8a2ced864b` +
`UnifiedFaultGenerated.csproj` sha256 `ff89b435…` (неизменен),
capability `build/unifiedfault-capability.json` sha256
`385cd877ce12bc42ead566d9ac5edb8bfa76fc25f5274a917a99746730b70d0a`
(`containmentRule` дополнен защищённым чтением). Библиотека
`build/libunifiedfault.so` sha256 `499d408d…` (**неизменна**);
`build/generated-out/UnifiedFaultGenerated.dll` sha256
`02a4da020abb0d18dd01be39b58e8daa3615eb352176b32d38e055832c993015`
(новая сборка с фиксом); undefined символ объекта — только
`kolt_mixed_trace`.

## 2. Fixture, bridge, хост (без изменений относительно n=1)

Fixture `fixture/SyncProbe.cs` sha256 `2ecd1502…` (seed 29 Format / seed 30
InvalidOperation, catch отсутствует); bridge `bridge/bridge.c` sha256
`cbba04a6…` (Stages 1/2/3/10/11/12/13/14/15); host `host/Program.cs`
sha256 `17fe19ef…` (лоадер/владелец, fault-предикат обоих seed, без catch
типов fixture и без kernel P/Invoke).

## 3. Generated код и метаданные

`UnifiedFaultGenerated`: `AbiOutcome` 0/1/2, `MixedFaultException` /
`MixedMissingCallbackException`, `AdjustCallback(int,int out)->int`,
`CallbackAdapter.ContainedAdjust` с общим `catch (Exception ex)` и
защищённым чтением сообщения, `ManagedCaller` (ordinary Cdecl P/Invoke
`void(int,out int,out int)`, без suppress callconv). Инспектор
(`logs/metadata-inspector-generated.log`, `logs/il-inspector-generated.log`
exit 0): `Native_kernel` PinvokeImpl RVA=0; IL `ContainedAdjust` вызывает
Body и содержит catch-область; IL хоста без kernel P/Invoke. В IR/generated
нет sentinel-литералов и имён типов fixture (verifier).

## 4. Runtime-сценарии на исправленной сборке

### Target A, seed 29 FormatException — `runs/run-registered-seed29-unified-fault-format.log`
(sha256 `c31a035c…`, exit 0, stderr пуст)

Та же цепочка, что на n=1: native стадии 1/10 → `CALLBACK_ADAPTER_ENTER
invocation=1 arg=29` → `FIXTURE_ADJUST_THROW System.FormatException
controlled-unified-fault-step58-format` → `CALLBACK_ADAPTER_CATCH` (тот же
тип/сообщение/invocation) `outcome=1 payload=0` → stages 12/13 → LINK5
`nativeReturned=true` → ровно один `MixedFaultException` → would-be 88
`notDelivered=true` → handle cleared/released 1/1 → `RESULT=FAULT_CONTAINED`,
traceCalls=4. `InvalidOperationException` в stdout отсутствует.

### Target B, seed 30 InvalidOperationException (та же сборка) — `runs/run-registered-seed30-unified-fault-invalidoperation.log`
(sha256 `b6cc4c34…`, exit 0, stderr пуст)

Идентично при arg=30: throw `System.InvalidOperationException
controlled-unified-fault-step58-invalidoperation` → тот же общий handler →
outcome=1 → would-be 91 не доставлен → `RESULT=FAULT_CONTAINED`.
`FormatException` в stdout отсутствует. Same-build привязка: один compile,
summary `logs/unifiedfault-summary.log` sha256 `f6399379…` с
`same_build_single_compile=true` и хэшами, сверенными verifier'ом.

### Успех и missing сохранены

seed 7 → payload 22 outcome=0 (`runs/run-registered-seed7.log` sha256
`bcc81ffc…`, traceCalls=5); seed -2147483648 → payload -2147483647 outcome=0
(`runs/run-registered-seed-2147483648-extreme.log` sha256 `89382145…`);
missing seed 7 → outcome=2 stage14 до вызова, adapter/fixture 0
(`runs/run-missing-seed7.log` sha256 `606347a0…`). Пробы компилятора 9/9
exit 1 без выходов; usage 4×exit 2.

### 4b. Исправленная диагностика seed 41 (тот же сценарий, что негативный n=1)
`evidence-round2/runs/run-diag-seed41-badmessage.log` (sha256 `25e1b536…`) —
evidence-only тело (байт-в-байт то же, что в раунде 1: fixture sha256
`4d537f03…`, host `f7bb2721…`) на неизменной кроме фикса сборке
(diag-host ссылается на кандидатный DLL напрямую; bindings до/после равны,
`evidence-round2/logs/diag-summary.log` sha256 `105ca558…`):

`HANDLE_ACQUIRED` → LINK1 → stages 1/10 (seed 41) →
`CALLBACK_ADAPTER_ENTER invocation=1 arg=41` →
`DIAG_FIXTURE_THROW exceptionType=DiagProbe.BadMessageException` →
`DIAG_MESSAGE_GETTER_ATTEMPT` (getter бросил второе
`InvalidOperationException`) → **`CALLBACK_ADAPTER_CATCH
exceptionType=DiagProbe.BadMessageException
exceptionMessage=<message-getter-threw> outcome=1 payload=0`** →
stage 12/13 dummy 0 (success-стадий нет) → `LINK5… outcome=1
nativeReturned=true` → ровно один `DIAG_CALLER_FAULT_OBSERVED
UnifiedFaultGenerated.MixedFaultException afterNativeReturn=true` →
`CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` → `RESULT=DIAG_COMPLETED seed=41 outcome=1 payload=0
successResultWouldBe=124 observed=fault … handleAcquired=1
handleReleased=1 callbackCleared=1`, **exit 0, stderr пуст**, один
pid/osTid на throw/getter/catch/native/caller.

Сравнение с базой n=1 (та же трасса до getter'а): на n=1 после
`DIAG_MESSAGE_GETTER_ATTEMPT` процесс падал SIGABRT (exit=-6, unhandled
стек в ContainedAdjust), маркеров catch/native/caller/cleanup не было.
На n=2 тот же сценарий завершается штатно именно защищённым чтением.

## 5. Cleanup ровно один раз

В обоих target, обоих success и диагностическом round-2 прогонах:
handle acquired до LINK1, registration cleared и handle freed ровно раз
после LINK5 и до RESULT/exit (`beforeExit=true`); guard счётчика в хосте.
В негативном n=1 прогоне cleanup не состоялся — это сохранённое следствие
старого дефекта, не поведение исправленной сборки; снапшот см. §6.

## 6. Сохранённые неудачи и снапшоты

- `n1-snapshots/` (manifest sha256 `0107a29e…`): копии n=1 do-report/packet/
  ready/recheck-ready/observation/compiler/generated/verify/summary +
  негативная diag-трасса раунда 1 и её summary; `before` хэши кандидата n=1
  в manifest. Verifier сверяет все хэши manifest против снапшот-файлов.
- Негативный baseline: `evidence-round1/runs/run-diag-seed41-badmessage.log`
  sha256 `0082adf0…` (exit=-6) сохранён без изменений; round-2 перезапуск —
  отдельный каталог `evidence-round2/`, раунд-1 файлы не перезаписывались.
- Verify n=1 первый запуск 195/196 (verifier phrase vs line-wrap) — в
  `logs/first-pass/` и снапшоте; на n=2 verifier расширен (§7) и проходит
  целиком с первого запуска.
- Runner/transform на n=2: `run_step58.py` failures=[] с первого запуска;
  падений якорей `fix58_n2.py` не было.

## 7. Среда, совместимость, воспроизведение

- Pinned LLVM 14 абсолютными путями + `LD_LIBRARY_PATH` caveat в env-логах;
  dotnet 10.0.401; gcc 11.4.0; python 3.10.12; target
  `x86_64-pc-linux-gnu`. Без provisioning/downloads/sudo. Context7/codegraph
  из DO-диспетча шага 58 применимы (новых API не добавлено: тот же
  reverse-P/Invoke/delegate/GCHandle паттерн, фикс — только локальный
  try/catch вокруг чтения свойства).
- Совместимость: `collect_compat58.py` exit 0 PASS
  (`logs/compat-step58.log` sha256 `65aa6c8f…`,
  `logs/task-start-compat-step58.log` sha256 `96bd4113…`): дельта только
  `.pdca/` vs HEAD и кумулятивно от `a35bd10c…`. Baseline `make
  verify-frontend` 32 passed из PLAN, не перезапускался.
- Verify: `verify58.py` exit 0, **211/211 PASS** (`logs/verify-step58.log`
  sha256 `7d8f9dd0…`): пины предшественников, IR/capability, общий handler
  + защищённое чтение в compiler/generated/capability, отсутствие имён
  fixture-типов в generated, обе target-трассы, success/extreme/missing,
  same-build привязка, **снапшот n=1 (manifest) и round-2 диагностика
  (порядок, fallback-маркер, fault=1, native refusal, один caller fault,
  cleanup 1/1, bindings)**, пробы, usage, env, compat, git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step58/snapshot_n1_58.py      # exit 0 (n=1 preserved before edits)
python3 .pdca/issue-104-105/rv1/step58/open_corrective58.py   # exit 0 (advance n=1->2/3, status)
python3 .pdca/issue-104-105/rv1/step58/fix58_n2.py            # exit 0 (protected Message read)
python3 .pdca/issue-104-105/rv1/step58/run_step58.py           # exit 0 failures=[] (corrected build: success/extreme, targets 29/30, missing, probes, usage)
python3 .pdca/issue-104-105/rv1/step58/evidence-round2/run_diag58.py  # exit 0 (same seed-41 diagnostic now completes fault=1, cleanup 1/1)
python3 .pdca/issue-104-105/rv1/step58/collect_compat58.py     # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step58/verify58.py             # exit 0 211/211
```

## 8. Пределы и не-заявки

Доказан исправленный сценарий: один образец (identity kernel), один bound
adapter, общий handler с защищённым чтением `Message`, два fixture-типа
(seed 29/30) + один диагностический тип с бросающим getter'ом (seed 41)
на одной исправленной сборке, синхронно, один поток/процесс. Не
заявляются: прочие бросающие diagnostic-аксессоры (`StackTrace`/`ToString`),
фатальные отказы процесса, другие ABI-пути, общий CLR lowering, async-пути,
конкурентное освобождение/ABA, forced-GC cleanup, статическое владение,
исчерпывающий перебор типов исключений (общность следует из представления
handler'а: один catch на `System.Exception` без type-name matching +
защищённое чтение единственной диагностической операции на пути
конверсии). Дефект n=1 закрыт этим фиксом только в границах-traces выше;
вердикт принадлежит recheck CHECK. #105 целиком открыт.
