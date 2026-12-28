# Observation — Step 40: смешанная синхронная цепочка в одном вызове (#105, mixed-sync срез)

Статус документа: DO-свидетельство шага 40 для независимого CHECK
(`105-MIXED-SYNC-1..3`); вердикт не выносится. Это изолированный
прототипный путь по плану шага; production parser/binder, stage-0
`koltc` и принятые async-компиляторы шагов 26–39 не используются и
не изменяются.

Критерии — `.pdca/issue-104-105/rv1/plan-step40-boundary.md`
(sha256 `a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca`):
`105-MIXED-SYNC-1` (изолированный прототип компилирует фактический
Kolt-образец; показаны generated IL для managed caller, LLVM IR для
синхронного native kernel и сгенерированные transition stubs;
рукописная fixture/host может предоставлять среду исполнения, но не
заменяет Kolt-ядро или сгенерированную связку),
`105-MIXED-SYNC-2` (в одном синхронном вызове наблюдаются все пять
звеньев `managed → native → managed → native → managed`; вход
managed→native — ordinary P/Invoke без `SuppressGCTransition`,
вызов native→managed — через reverse P/Invoke; после callback
нативное продолжение использует его результат, итоговое значение
наблюдается у исходного managed caller),
`105-MIXED-SYNC-3` (явно описана граница допустимого native-региона
и то, какие managed операции доступны только через явный adapter;
рецепт воспроизводит генерацию и запуск с фактическими командами,
версиями, target и exit codes; это подтверждает выбранную границу
образца, а не общий автоматический partitioner).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `df7a33ec421ab4e999a5d5b9a81466f342266e24`, ветка
`experiment/104-105-native-async`; шаг 39 закрыт (`N=39/r=1/n=3/3`)
и не переоткрывается. Полный #105 остаётся открытым.

## 1. Фактический Kolt-образец и новый синхронный компилятор

Образец `samples/mixedsync.kolt` (sha256
`2928a6c093a2c87a084d3fdfb816d169cdfedb5987326184bc267b1f195a6374`):

```kotlin
import InteropProbe.SyncProbe

fun kernel(seed: Int): Int {
    val mid = SyncProbe.Adjust(seed)
    return mid * 2 + 5
}

fun caller(seed: Int): Int {
    return kernel(seed)
}
```

Компилятор `compiler/kolt_mixed_native.py` (sha256
`82f54207abb5e00f09806e9088c2eff1ddb13e709c72b613842a3f8c1aaa6868`)
— новый отдельный файл шага 40 (принятые компиляторы шагов 26–39
байт-в-байт не тронуты, пины в §6). Поддерживаемое подмножество
задокументировано в его docstring: только точный import
`InteropProbe.SyncProbe`; `fun NAME(Int…): Int` с телом из
`val`-локалов и финального `return`; выражения — `i32`-литералы,
параметры/локалы, `+ - *`, скобки, унарный минус, вызовы тех же
программных `Int`-функций (ациклично) и фактор
`SyncProbe.Adjust(EXPR)`. Всё остальное отклоняется exit 1
`unsupported` без выходного файла; в частности `await`/`suspend`,
Task-типы, managed-члены кроме `SyncProbe.Adjust`, управляющие
потоки, generic — вне синхронного подмножества.

Привязка к фактической managed-левиси: вызов `SyncProbe.Adjust`
эмитируется только при metadata-descriptor, произведенном
инспектором из фактического `InteropProbe.dll` фикстуры и точно
совпадающем с `InteropProbe.SyncProbe.Adjust(int): int`
(public static, 0 generic params, 1 параметр, signature blob
`00010808`). Инспектор (`inspector-il/Program.cs`, sha256
`f2e6e580ec1f1ed952400bb71bacba9568f0939c79ef218a151ef421e08960c9`)
читает сборку через `System.Reflection.Metadata` (без загрузки):
`logs/metadata-inspector-fixture.log` фиксирует
`Method=Adjust … ParamCount=1 … SignatureBlobHex=00010808`;
runner записывает descriptor в `build/metadata-descriptor.json`
из этого фактического blob. Поддельный descriptor (`…08→09`) и
отсутствие descriptor отклоняются компилятором exit 1 без
выходного файла (`logs/unsupported-summary.log`: 5/5 проб вместе с
`u-await`, `u-unknown-managed`, `u-no-import`).

## 2. Сгенерированные артефакты: IL, LLVM IR, stubs

**LLVM IR** `build/mixedsync.ll` (sha256
`5001f963304feafd3181c5d035ed7d744b2e84c577f8876a58988d3499ff3950`,
2159 байт; `opt -passes=verify` exit 0, target
`x86_64-pc-linux-gnu`) содержит, всё сгенерировано компилятором из
образца:

- `@kolt_mixed_adjust_cb` — глобальный указатель обратного вызова;
- `@kolt_mixed_set_adjust_callback` — generated setter, через
  который managed host регистрирует callback;
- `@kolt_mixed_adjust_transition` — **сгенерированный transition
  stub сценария**: единственный native→managed путь модуля;
  загружает зарегистрированный указатель и вызывает его
  (`call i32 %cb(i32 %arg)`), трейсит вход/возврат (stages 10/11),
  при отсутствии callback возвращает `INT_MIN` (эта ветка
  exercised не была и не заявляется);
- `@kernel`: `call @kolt_mixed_adjust_transition(%p0)` → трейс
  stage 2 (продолжение после callback, значение `mid`) →
  `mul i32 %v1, 2` → `add …, 5` → трейс stage 3 → `ret`;
  verifier проверяет этот порядок индексов в IR;
- `@caller`: трейс stage 4 → `call @kernel` → трейс stage 5 →
  `ret`.

Capability-отчёт `build/mixedsync-capability.json`: `kernel`
region=`synchronous-native`, adapterCalls=1 (через сгенерированный
stub), `caller` callees=`[kernel]`.

Объект/библиотека: `llc -mtriple=x86_64-pc-linux-gnu -O0` exit 0,
`gcc -O2 -std=c11 -Wall -Wextra -Werror -shared -fPIC
bridge/bridge.c mixedsync.o -o libmixedsync.so` exit 0;
`build/libmixedsync.so` sha256
`ab9b351373d2d2f001cb6d857fe329c9691cabf1ada509e55137c1f3acbd10ee`
экспортирует `caller`, `kernel`, `kolt_mixed_adjust_transition`,
`kolt_mixed_set_adjust_callback` (`logs/nm-lib-mixedsync.log`).
Рукописный `bridge/bridge.c` (sha256
`4580f1c26a462129db84bca7dbcbde01972d5492313e51616465a5ff37fdbcea`)
предоставляет только logging/correlation-контекст
(`kolt_mixed_trace`, `kolt_mixed_begin_call/end_call`, счётчики):
в нём нет арифметики ядра и нет определения transition stub
(Verifier проверяет арифметику и отсутствие определения;
упоминание имени stub в комментарии моста — не реализация).

**Generated IL managed caller** (`build/host-out/MixedHost.dll`
sha256 `18dc86e26bfb3df994f2088f104d836ca0b6d2021a7e88c1cbab0072a033d081`;
инспектор, режим `il`, рефлексия без вызовов — только чтение
IL-байтов и разрешение call-токенов):

- metadata: `NativeCaller` — `PinvokeImpl`, DllImport
  `EntryPoint=caller`, библиотека `libmixedsync.so`, `Cdecl`;
- атрибуты в IL: `DllImportAttribute` у `NativeCaller` и
  `UnmanagedCallConvAttribute` с `CallConvs=[CallConvCdecl]`;
  `CallConvSuppressGCTransition` в IL и в исходнике хоста
  отсутствует — вход является ordinary P/Invoke без подавления
  GC-перехода (`logs/il-inspector-host.log`);
- `Main` IL содержит ровно один вызов `Program.NativeCaller`
  (токен `0x06000001` на `IL_010a`), вызов
  `Marshal.GetFunctionPointerForDelegate` и вызов setter
  `Program.SetAdjustCallback` до него;
- `OnAdjustCallback` IL содержит вызов
  `InteropProbe.SyncProbe.Adjust` (токен `0x0a000019`).

Хост `host/Program.cs` (sha256
`81d9571312cc01411d24a883324f29f58b960a072b94bd38e70ea794c1ab5996`)
— среда исполнения: регистрирует rooted-в-static-field делегат
обратного вызова (функция-указатель делегат не root-ит),
выполняет ровно один синхронный вызов `NativeCaller(seed)` на
процесс и наблюдает/утверждает результат. Ожидаемое значение в
хосте — тестовый оракул задокументированного контракта образца
(`Adjust(x)=3x+1`, ядро `2·mid+5`), проверяемый после возврата
P/Invoke; исполнением он не является (результат приходит из
вызова нативной библиотеки, см. IL выше). Фикстура
`fixture/SyncProbe.cs` (sha256
`8ab9ff16b2a6b3e49680bcc5e1d3be9cd1568743c8248e3c9da846eb720a76d5`,
сборка `InteropProbe.dll` sha256
`c15036b34a44116781b0215e03f9d394485df79ef89daf5dd317b702dd7ee6d0`)
вычисляет только adapter-результат `value*3+1`, финальные
`mid*2+5` не вычисляет.

## 3. Одно синхронное исполнение: все пять звеньев одного вызова (105-MIXED-SYNC-2)

Каждый прогон хоста — отдельный свежий процесс, ровно один вызов,
мс один OS-поток (все события с одним `callId=1`, одним pid и
одним osTid; порядок и все значения перепроверяет runner и
independently verifier на логах):

| звено | событие (seed=7) | значение |
|---|---|---|
| 1 managed caller | `LINK1_MANAGED_CALLER_ENTER … seed=7 … path=ordinary_pinvoke_no_suppress_gc_transition` | seed 7 |
| 2 native | `NATIVE_TRACE stage=4 caller-enter` → `stage=1 kernel-enter` → `stage=10 transition-enter` | 7 → 7 → 7 |
| 3 managed callback (reverse P/Invoke) | `LINK3_MANAGED_CALLBACK_ENTER arg=7` → `FIXTURE_ADJUST_ENTER/RETURN` → `LINK3_MANAGED_CALLBACK_RETURN result=22` → `stage=11 transition-return` | arg 7, mid 22 |
| 4 native continuation | `stage=2 kernel-continuation-after-adjust value=22` → `stage=3 kernel-result value=49` → `stage=5 caller-result value=49` | 22 → **49** |
| 5 managed caller | `LINK5_MANAGED_CALLER_RETURN result=49 expected=49` | 49 |

Логи: `logs/run-mixed-seed7.log` (exit 0, pid/osTid 847267 на
момент финального runner-прогона) и `logs/run-mixed-seed1000.log`
(exit 0: seed 1000 → arg 1000 → mid 3001 → final **6007**);
второй seed исключает подстановку результата хостом под один
случай. Каждый прогон: callbackInvocations=1,
fixtureInvocations=1, traceCalls=7, failures=0, stderr пуст.
Нативное продолжение demonstrably использует результат callback:
в IR между возвратом из `@kolt_mixed_adjust_transition` и
`mul i32 %v1, 2` стоит только трейс stage 2 с тем же `%v1`; в
runtime stage 2 несёт mid=22/3001 непосредственно перед
kernel-result 49/6007. Никакого await, suspension, polling,
отдельного потока или перезапуска между звеньями нет — цепочка
остаётся в исходной синхронной активации на том же OS-потоке.

Expected-negative: запуск хоста без аргументов и с нечисловым
seed завершаются exit 2 с usage (`logs/run-usage-*.log`); это
заявленные отказы, не зелёные прогоны.

## 4. Граница native-региона (105-MIXED-SYNC-3)

Полное описание — `native-region-boundary.md` (sha256
`fcf73f72f5c17722dfe11815e18dbea5092be533ff6b48ab56725f23794ad9e3`).
Кратко: внутри региона образца сгенерированное ядро исполняет
прямолинейную `Int`-арифметику, вызовы одно-программных
`Int`-функций и явные adapter-вызовы `SyncProbe.Adjust(expr)`
через сгенерированный stub. Вне региона и доступны только через
явный metadata-bound adapter: `await`/`suspend`/Task, managed
объекты и их доступ, аллокации, строки/IO, исключения,
управляющий поток, `lend`/`lend mutable` и любой иной managed
член. Компилятор отклоняет их на образце (§1 пробы); новый
adapter требует новой bound-левиси и нового сгенерированного
stub. Это подтверждает выбранную границу образца; общий
автоматический partitioner, eligibility-проверка и lend-контракт
не заявляются.

## 5. Сохранённые неудачи и исправления (до финального зелёного runner)

- `logs/first-failed/` (первый runner exit 1): хост не собирался
  — `SuppressGCTransition` не является свойством
  `DllImportAttribute` в .NET (это callconv
  `CallConvSuppressGCTransition`); инспектор не собирался —
  `MetadataTokens` живёт в `System.Reflection.Metadata.Ecma335`,
  а shortcuts для ImplMap/ModuleReferences в использованном
  `MetadataReader` API нет. Исправление `fix_first_attempt40.py`
  по Context7: ordinary P/Invoke = `DllImport(Cdecl)` +
  `UnmanagedCallConv(CallConvCdecl)` без suppress callconv;
  P/Invoke-свидетельство — рефлексионные атрибуты + IL-токены
  инспектора. Компиляция образца тогда падала только из-за
  отсутствующего descriptor (вход инспектора).
- `logs/first-failed2/`: blob `Adjust` оказался 4 байта
  `00010808` (ожидалось 5); атрибуты P/Invoke-методов пропускались
  из-за `IL=null` до печати. Исправление
  `fix_second_attempt40.py`: точный blob в компиляторе/runner,
  печать атрибутов до null-проверки. Library/IR от этого не
  изменились (финальные хеши §2).
- `logs/first-failed3/pre-expand-*`: копии зелёного прогона до
  расширения печати вложенных attribute-значений; финальный
  инспектор печатает `CallConvs=[…CallConvCdecl]`
  (`fix_ilattr40.py`).
- `logs/first-failed4/verify-step40-first.log`: первый verifier
  110/113 — опечатка пина моста step39 (63 знака), перенос фразы
  границы и слишком строгая проверка комментария моста;
  исправления `fix_verify40.py`/`fix_pin40.py`, финальный verify
  113/113 (§6).

Финальный runner: exit 0, `failures=[]`
(`logs/mixed-summary.log` sha256
`002c61a962ebc3f0e8d670cf2385b108c9fbf06492bfa11c44f717b297d787b7`;
seed7-лог sha256
`421b9f03047d04e890d2cfc14d009391e40c46ab76ccc187974f1cc131c2d7c8`
на момент записи observation — логи перезаписываются каждым
runner-прогоном, актуальные хеши всегда в `artifact-manifest.log`).

## 6. Среда, совместимость, пины

- Инструменты pinned user-local LLVM 14 абсолютными путями,
  dotnet 10.0.401, gcc 11.4.0 (`logs/env-*.log`,
  `logs/env-tool-identity.log` с sha256 инструментов); target
  `x86_64-pc-linux-gnu`. Для извлечённых `opt`/`llvm-config`
  сохранён `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (caveat: извлечённым бинарникам нужен loader-путь; собственным —
  rpath не требуется для хост-прогонов, где путь дополнительно
  включает каталог библиотеки). Provisioning/downloads/sudo нет.
- Context7 вызван до изменений P/Invoke: ordinary P/Invoke и
  `CallConvSuppressGCTransition` как callconv (не свойство
  DllImport), `UnmanagedCallConv(CallConvCdecl)` для callback и
  `Marshal.GetFunctionPointerForDelegate` с root-ом делегата в
  static-поле. Новые .NET API сверены с документацией .NET.
- Codegraph: CLI `code-graph-mcp` в PATH отсутствует (записано в
  `env-tool-identity.log`); production C# шагом не затрагивается,
  а факты о прототипном C# установлены семантическим методом —
  инспектором на `System.Reflection.Metadata` + рефлексионными
  IL-токенами/атрибутами собранных DLL (§2), не текстовым поиском.
- Совместимость (backward-compatible): `collect_compat40.py`
  exit 0 PASS — tracked-дельта против HEAD только
  `.pdca/status/issue-104-105.md`, кумулятивно от task-start
  `a35bd10c25993937e578e981adc92c2c908fc7a4` tracked-изменений
  вне `.pdca/` нет (`logs/compat-step40.log`,
  `logs/task-start-compat-step40.log`). Baseline task-start
  (`make verify-frontend` exit 0, 32 passed, не full gate)
  зафиксирован в PLAN и этим шагом не перезапускался.
  Принятые артефакты шагов 38–39 и оригиналы #104/#105
  hash-checked неизменны (пины в runner/verifier,
  `logs/step39-pins.log`, verify 113/113, sha256 verify-лога
  `f2b6831a0d8011a918b8d86f845cb5ff2d4957306370d3b4e6a3806c5b8e84d0`
  на момент записи observation).
- Тестовый объём шага: verify 113/113 — восемь пинов принятых
  артефактов, exit-коды всех build/compile/link/run логов,
  структура и порядок IR, IL-свидетельства, обе runtime-цепочки
  (порядок, значения, один pid/osTid), 5 expected-negative проб,
  сохранность failed-логов, boundary-описание, привязка хешей
  summary к файлам, git-конфигурация дельты.

## 7. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step40/run_step40.py        # exit 0 failures=[]; fixture/inspector/host builds, 5 probes, compile/verify/llc/link, seed7 + seed1000, 2 usage
python3 .pdca/issue-104-105/rv1/step40/collect_compat40.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step40/verify_step40.py     # exit 0 (logs/verify-step40.log)
```

## 8. Пределы и не-заявки

- Доказана только выбранная граница образца на одной машине и
  одном рантайме: один синхронный вызов, один OS-поток, два seed.
- Не заявляются и не измеряются: временные сравнения по #62
  (forced blocking GC против без него, alloc-free ядра, crossover),
  `lend`/`lend mutable`, полная проверка eligibility,
  containment исключений на отказных путях (ветка missing-callback
  stub существует в IR, но не упражнялась), конкурентный ABA,
  cleanup-безопасность под forced GC, миграция между потоками,
  автоматический partitioner. Успех синхронной цепочки не
  доказывает ни одного из этих свойств; принятые async-результаты
  шагов 26–39 сохраняют свои границы. Полный #105 остаётся
  открытым, кампания не завершена.
