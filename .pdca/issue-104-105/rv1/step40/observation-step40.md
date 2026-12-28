# Observation — Step 40 (corrective n=2): смешанная синхронная цепочка с managed caller из Kolt (#105)

Статус документа: DO-свидетельство корректирующего кандидата шага 40
при `N=40/r=1/n=2/3` для независимого CHECK (`105-MIXED-SYNC-1..3`);
вердикт не выносится. Кандидат n=1 сохранён в `n1-snapshots/`.

Критерии — `.pdca/issue-104-105/rv1/plan-step40-boundary.md`
(sha256 `a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca`):
`105-MIXED-SYNC-1` (фактический Kolt-образец компилируется; обе
стороны границы происходят из него — generated IL для managed
caller, LLVM IR для native kernel, generated transition stubs;
рукописная fixture/host не заменяет Kolt-ядро, Kolt-caller или
сгенерированную связку), `105-MIXED-SYNC-2` (все пять звеньев в
одном синхронном вызове: ordinary P/Invoke без подавления
GC-перехода, reverse P/Invoke, нативное продолжение использует
результат callback, финал у исходного managed caller),
`105-MIXED-SYNC-3` (граница native-региона и adapter-only операций
описана явно и точно по исполненным метаданным; рецепт с командами,
версиями, target, exit codes; граница образца, не partitioner).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `df7a33ec421ab4e999a5d5b9a81466f342266e24`; шаг 39
закрыт и не переоткрывается; полный #105 остаётся открытым.

## 0. Что исправил corrective n=2 (ключ CHECK r1)

CHECK `not accepted` при n=1 (`check-report-step40-r1.md` sha256
`3316eafea90f6a3f95817e34622587b699fc40c6cffd603116153a3d8272fd15`,
ses_d4662ab24ffeZGNDLtN5awMylG) подтвердил два ключа первого
происхождения, исправлений ранее не было (проверено в defect
history статуса до правок):

- `105-mixed-sync-managed-caller-not-from-kolt`
  (`105-MIXED-SYNC-1` unmet): managed caller был рукописным C# в
  хосте; ни одна функция Kolt-образца не стала managed caller.
- `105-mixed-sync-boundary-dllimport-mismatch`
  (`105-MIXED-SYNC-3` unmet): `native-region-boundary.md`
  представлял отсутствующий аргумент DllImport как фактический.

Снимки n=1 сохранены до существенных правок
(`n1-snapshots/manifest.log` sha256
`020bc7f08726a1e5975bcb416a142a9b55205c901244c3ab6f669c05856dc385`,
включая observation/do-report/packet/ready, компилятор n=1, хост
n=1, IL и трассы n=1, статус аттестованной пары `10e278df…`).
Сопоставимая регрессия происхождения: n=1 IL
(`n1-snapshots/logs__il-inspector-host.log`): `Program.Main` →
`Program.NativeCaller`; post-fix IL (§2–3): хост вызывает только
`MixedGenerated.ManagedCaller.managedCaller`, а сгенерированный
caller вызывает P/Invoke `kernel`.

## 1. Фактический Kolt-образец с явными регионами и новый компилятор

Образец `samples/mixedsync.kolt` (sha256
`cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb`):

```kotlin
import InteropProbe.SyncProbe

@native
fun kernel(seed: Int): Int {
    val mid = SyncProbe.Adjust(seed)
    return mid * 2 + 5
}

@managed
fun managedCaller(seed: Int): Int {
    return kernel(seed)
}
```

Компилятор `compiler/kolt_mixed_native2.py` (sha256
`96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69`)
— successor компилятора n=1 (тот сохранён неизменным в снимках).
Каждая функция обязана объявить регион `@managed` или `@native`;
без аннотации — отказ. Native-регион: прежнее синхронное
подмножество (`Int`-арифметика, вызовы `@native`, adapter
`SyncProbe.Adjust`). Managed-регион в этом подмножестве — ровно
один whole-return вызов `@native`-функции с форвардом собственных
параметров по порядку; локалы, арифметика и `SyncProbe.Adjust`
внутри `@managed` отклоняются. Всё остальное (`await`/`suspend`,
Task, managed-объекты, управляющие потоки, прочие managed-члены)
отклоняется exit 1 `unsupported` без IR и без generated managed
source. Из образца компилятор генерирует обе стороны:

- LLVM IR native-ядра (§2);
- C#-исходники managed caller: `build/generated/ManagedCaller.cs`
  (sha256 `364008d964dbd543f84de380cd64fbe3fd01b6e3fe0fd6ae8f0d3605db33f35c`)
  и `build/generated/MixedGenerated.csproj` (sha256
  `fcd04bea517ec19a60973fed5e15aa78d132e747c42d3974bffeaaba443867d3`,
  explicit compile item + `EnableDefaultCompileItems=false`),
  собираемые в `MixedGenerated.dll` (sha256
  `18f3f83d1f51f188b743ba252a628a98d18e9e5cded2914ad6f363905ffc8205`).
  Содержимое generated-файлов с хешами — `logs/generated-managed-source.log`.

Привязка adapter та же, что в n=1: `SyncProbe.Adjust` эмитируется
только при inspector-descriptor фактической `InteropProbe.dll`
(blob `00010808`, 1 параметр; `logs/metadata-inspector-fixture.log`).
Capability-отчёт: `managedCaller` region=`managed-caller`,
callsNative=`[kernel]`,
generatedManaged=`MixedGenerated.ManagedCaller.managedCaller`;
`kernel` adapterCalls=1 (`build/mixedsync-capability.json`).
Пробы: 8/8 отказов exit 1 без IR и без generated managed source
(`u-await`, `u-unknown-managed`, `u-no-import`, `u-unannotated`,
`u-managed-adjust`, `u-managed-nontail`, tampered/no descriptor;
`logs/unsupported-summary.log`).

## 2. Generated managed IL: caller из Kolt, P/Invoke по точным метаданным

Generated `ManagedCaller.cs` содержит ровно (дословно):

```csharp
[DllImport("libmixedsync.so", EntryPoint = "kernel", CallingConvention = CallingConvention.Cdecl)]
[UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]
private static extern int Native_kernel(int seed);
```

`DllImportAttribute` не имеет именованного аргумента подавления
GC-перехода, и ни один такой аргумент в сгенерированном исходнике
не присутствует и не заявляется (исправление второго ключа на
уровне артефакта и описания, §4). Применён только
`CallConvCdecl`. Инспектор по собранной `MixedGenerated.dll`
(`logs/metadata-inspector-generated.log`,
`logs/il-inspector-generated.log`): `Native_kernel` —
`PinvokeImpl`; атрибуты: `DllImportAttribute … EntryPoint=kernel …
CallingConvention=2` и `UnmanagedCallConvAttribute …
CallConvs=[…CallConvCdecl]`; типа подавления в IL нет; IL
`managedCaller` (355 байт) вызывает
`MixedGenerated.ManagedCaller.Native_kernel` после LINK1-трейса и
печатает LINK5 после возврата. Именно этот generated caller
печатает `LINK1_MANAGED_CALLER_ENTER`/`LINK5_MANAGED_CALLER_RETURN`
(callId читает из bridge-контекста, выставленного loader-ом).

Рукописный хост (`host/Program.cs` sha256
`86527959c4c4814a05c033b65c36fb7fc1527dd68b3719fa55b297abbc83c701`)
больше не реализует managed caller: в нём нет P/Invoke ядра и нет
`NativeCaller`. Он только (а) регистрирует rooted-в-static-field
adapter-делегат через generated setter, (б) ставит bridge callId,
(в) вызывает `MixedGenerated.ManagedCaller.managedCaller(seed)`
и (г) утверждает результат оракулом образца после возврата.
IL хоста (`logs/il-inspector-host.log`): `Program.Main` →
`MixedGenerated.ManagedCaller.managedCaller` (токен `0x0a000020`),
`GetFunctionPointerForDelegate` присутствует,
`OnAdjustCallback` → `InteropProbe.SyncProbe.Adjust`;
`NativeCaller` и kernel EntryPoint в IL хоста отсутствуют
(verifier проверяет отсутствие).

## 3. LLVM IR, stub и runtime-цепочка через generated caller

IR `build/mixedsync.ll` (sha256
`fb852305db7b3995d0707851346f5f62be1db12445df2466fdde01b7d2599aa7`;
`opt -passes=verify` exit 0; target `x86_64-pc-linux-gnu`):
`@kernel`, generated `@kolt_mixed_adjust_transition` (stub:
загружает и вызывает зарегистрированный callback) и generated
`@kolt_mixed_set_adjust_callback`; native `@caller` больше нет.
Порядок в `@kernel`: вызов transition → трейс stage 2 с `mid` →
`mul i32 %v1, 2` → `add …, 5` → трейс stage 3 → `ret` (verifier
проверяет индексы). Библиотека `build/libmixedsync.so` sha256
`c43a509e1701718386627f0bb61db4c00a3046983b227979e47a3cf08f0da9a4`
экспортирует `kernel`/stub/setter (llc/gcc exit 0, nm/objdump в
логах); мост `bridge/bridge.c` (неизменен, sha256
`4580f1c2…fdbcea`) — только logging/correlation.

Оба прогона — свежий процесс, один синхронный вызов, один
OS-поток, `LOADER_ENTER → LINK1 (generated) → native kernel-enter
→ transition-enter → LINK3 callback → fixture → transition-return
→ native continuation (stage2=mid) → kernel-result → LINK5
(generated) → LOADER_RETURN`:

- seed 7 (`logs/run-mixed-seed7.log` exit 0): arg 7 → mid 22 →
  **49** (`RESULT=OK … traceCalls=5`, callback/fixture по 1);
- seed 1000 (`logs/run-mixed-seed1000.log` exit 0): 1000 → 3001 →
  **6007**.

Expected-negative usage: exit 2 без аргументов / с нечисловым
seed (`logs/run-usage-*.log`).

## 4. Граница региона: исправленное описание точно по артефакту

`native-region-boundary.md` (sha256
`073d384ec2c5c67dc565b511cd4eaecc0a7a0fb8c3ba8613f39e06524fca4e4b`)
переписан: переход managed→native описан дословным сгенерированным
объявлением из §2; прямо сказано, что у `DllImportAttribute` нет
такого именованного аргумента и он не заявляется; применён только
`CallConvCdecl`, что подтверждено IL-атрибутами (§2). Регионы:
`@native` — `Int`-арифметика, вызовы `@native`, явный
`SyncProbe.Adjust` через generated stub; `@managed` — ровно
whole-return форвард в `@native`. Вне регионов (только через
явный metadata-bound adapter): await/Task, managed-объекты,
аллокации, строки/IO, исключения, потоки управления,
lend/lend mutable, прочие managed-члены. Это граница образца, не
автоматический partitioner. Verifier дополнительно требует
отсутствие ложной формулировки аргумента в boundary-документе,
generated C# и хосте.

## 5. Сохранённые неудачи

- n=1 неудачи сохранены в `logs/first-failed/`, `first-failed2/`,
  `first-failed3/`, `first-failed4/` (см. снимок n=1 observation).
- Первый прогон n=2 runner сохранён в `logs/first-failed-n2/`:
  generated csproj дублировал default Compile items
  (NETSDK1022) при явном `Compile Include`, пин моста в runner
  был 63-значным. Исправление `fix_n2_first40.py`:
  `EnableDefaultCompileItems=false` в emitted csproj компилятора
  и пин из фактического хеша; generated C# при этом не менялся.
  Финальный runner exit 0, `failures=[]`.

## 6. Среда, совместимость, пины

- Pinned user-local LLVM 14 абсолютными путями + записанный
  `LD_LIBRARY_PATH` (caveat для извлечённых инструментов как
  прежде), dotnet 10.0.401, gcc 11.4.0, target
  `x86_64-pc-linux-gnu` (`logs/env-*.log`,
  `logs/env-tool-identity.log`). Без provisioning/downloads/sudo.
- Context7 пере-вызван перед коррекцией для тех же P/Invoke/
  callconv и delegate-rooting API: ordinary P/Invoke —
  `DllImport(Cdecl)`; подавление — отдельный callconv-тип, а не
  аргумент `DllImport`; делегат для native-колбэка root-ится в
  static-поле. Новых API сверх n=1 не добавлено.
- Codegraph: CLI `code-graph-mcp` в PATH отсутствует (записано в
  env-tool-identity); production C# не затронут; факты о
  прототипном C# установлены семантически инспектором
  (`System.Reflection.Metadata` + рефлексионные IL-токены обеих
  сборок), не текстовым поиском.
- Совместимость: `collect_compat40.py` exit 0 PASS (tracked vs
  HEAD — только статус; кумулятивно от `a35bd10c…` вне `.pdca/`
  нет). Baseline `make verify-frontend` 32 passed зафиксирован
  в PLAN, этим шагом не перезапускался. Принятые артефакты
  шагов 38–39, оригиналы #104/#105 и снимки n=1 hash-checked
  неизменны (пины runner/verifier).
- Verify: `verify_step40_n2.py` exit 0, **150/150 PASS**
  (`logs/verify-step40.log` sha256
  `2926c47b45356bd2511bbfb259f70f09e9598b4e982f72083bf58af9ab4bd565`):
  пины, exit-коды, структура/порядок IR, generated IL+source
  provenance, инверсия хоста (нет своего kernel P/Invoke), обе
  runtime-цепочки (порядок/значения/один pid+tid), 8 проб,
  граница без ложного аргумента, привязки summary-хешей, снимки
  n=1, git-дельта.

## 7. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step40/run_step40_n2.py        # exit 0 failures=[] (fixture/inspector, 8 probes, compile->IR+generated, link, generated+host builds/IL, seed7+seed1000, 2 usage)
python3 .pdca/issue-104-105/rv1/step40/collect_compat40.py     # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step40/verify_step40_n2.py     # exit 0 150/150 (logs/verify-step40.log)
```

## 8. Пределы и не-заявки

Доказана только выбранная граница образца на одной машине и
одном рантайме: один синхронный вызов, один OS-поток, два seed,
generated managed caller из Kolt `@managed`. Не заявляются и не
измеряются: #62 timing с/без forced blocking GC, lend/lend
mutable, полная eligibility, exception containment на отказных
путях (ветка missing-callback в stub существует, не упражнялась),
конкурентный ABA, cleanup под forced GC, миграция потоков,
автоматический partitioner. Принятые async-результаты шагов
26–39 сохраняют свои границы; #105 целиком открыт.
