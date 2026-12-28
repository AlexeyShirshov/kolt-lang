# Observation — Step 48: правило допуска 105-S4, применяемое к фактическим Kolt-входам (#105, срез 105-ELIGIBILITY)

Статус документа: DO-свидетельство кандидата шага 48 при `N=48/r=1/n=1/3`
для независимого CHECK (`105-ELIGIBILITY-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step48-boundary.md`
(sha256 `1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e`):
`105-ELIGIBILITY-1` (правило указывает допустимые операции, типы и
границы вызовов в native-регионе; прототип применяет его к фактическим
Kolt-входам, включая смысловой вариант образца; маркировка региона
сама не разрешает неподдержанные managed operations),
`105-ELIGIBILITY-2` (допустимый managed-вызов только через явно
разрешённый adapter к точной CLR-декларации; generated stubs
используются в исполнении, native-продолжение получает ожидаемый
результат), `105-ELIGIBILITY-3` (неподдержанная managed operation без
adapter явно отклоняется на границе eligibility; вариант достигает
этой проверки — отказ парсера или runtime missing-callback её не
заменяет; для отклонённого региона нет исполняемого native-пути).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `0a037f52365105c1b3b04a0af43b33bde6cb8e41`; шаги 26–47 и
принятые артефакты #104 сохранены; полный #105 остаётся открытым.

## 0. Правило 105-S4 (выбор DO внутри плана)

Документ правила: `eligibility-rule-105-S4.md` (sha256
`8471af60b1ea59db6e444afebafe71497a475717460e227d1be6f06277906c53`).
Компилятор применяет ровно его (`check_eligibility()` перед
metadata-привязкой и эмиссией):

- **R1 типы:** только `Int` параметры/локалы/результат native-eligible;
  прочие типы (String, Task<Int>, managed/generic) проходят парсер как
  синтаксис и отклоняются eligibility:
  `ELIGIBILITY_REJECT reason=non-Int-type-not-native-eligible`.
- **R2 native:** `val`/final return, литералы, `+ - *` унарный `-`,
  вызовы других `@native` функций программы (ацикличный граф). Метка
  решения `native-eligible`.
- **R3 managed:** только явный `ADAPTER_ROUTE` —
  `val x = SyncProbe.Adjust(<Int expr>)` в `@native`, связанный с точной
  декларацией `InteropProbe.SyncProbe.Adjust(int):int` (blob
  `00010808`), через generated stub `@kolt_mixed_adjust_transition` и
  generated `EligibilityGenerated.CallbackAdapter`. Операция помечена
  `ADAPTER_ROUTE` в capability/IR и **не** представляется
  native-eligible. Любой другой managed member (включая реальную
  декларацию `SyncProbe.Triple`) отклоняется:
  `ELIGIBILITY_REJECT operation=SyncProbe.Triple
  reason=no-applicable-adapter boundDeclaration=…Adjust(int):int`;
  вложенный adapter-вызов — `adapter-route-shape-not-whole-val`;
  adapter в `@managed` — `managed-region-adapter-call-forbidden`;
  без точного импорта — `missing-exact-import`. При отклонении ничего
  не пишется (нет IR/capability/generated), поэтому исполняемого
  native-пути в обход правила для отклонённого региона не существует.
- **R4 границы:** native→native напрямую; native→managed только R3;
  `@managed` — ровно один whole-return forwarding вызов `@native`
  (generated ordinary Cdecl P/Invoke, без suppress-GC callconv);
  функция без `@native`/`@managed` отклоняется
  (`missing-or-unknown-region-marking`).

Парсер намеренно принимает qualified-вызовы `Name.Member(args)` и
произвольные имена типов как синтаксис: отклоняемый вариант достигает
eligibility-проверки, и это различимо в диагностике (нет
`unsupported syntax` на главном варианте).

## 1. Входы и компилятор

- `samples/mixedsync.kolt` (sha256
  `cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb`,
  байт-в-байт равен принятому образцу шага 40): `@native kernel` +
  `@managed managedCaller`.
- `samples/variant.kolt` (sha256
  `e47f5deb91e83171f593280e71f62b2726ed6adbbe044b780abebcc071423e32`) —
  смысловой вариант: `@native scaleHelper(x){return x*4+1}`,
  `@native variantKernel(seed){ val mid = SyncProbe.Adjust(seed + 2);
  return scaleHelper(mid) - 7 }`, `@managed managedCaller` →
  `variantKernel`. Имена, аргумент adapter-вызова, helper-вызов и
  арифметика иные; то же правило даёт то же ADAPTER_ROUTE-решение —
  это отличает правило подмножества от распознавания одного файла.
- `samples/rejected-triple.kolt` (sha256
  `fcc8177ea6f7976bbc8e35b57e034b6e92aaef7fbc977ae6ad0a7e7d4cd249a4`):
  та же `@native`-форма с `SyncProbe.Triple(seed)`.
- Компилятор `compiler/kolt_eligibility_native.py` (sha256
  `a9b6121732c28c79f575b5f699a97f959f4a93d185a53d312dc68d7f60f6bed6`,
  successor компилятора шага 47, сохранённого неизменным; fault-ветви
  шага 47 не переиспользуются и не обобщаются). Сгенерировано на режим:
  LLVM IR `build/<mode>-snapshot/eligibility.ll` (original sha256
  `1e90c10f…25eea9`, variant `12544dfee…94f2a`), capability
  `eligibility-capability.json`, generated
  `ManagedCaller.cs` (original `daf910f7…a698c48`, variant
  `20b46028…6d4`) + `EligibilityGenerated.csproj`; `opt -passes=verify`
  exit 0, target `x86_64-pc-linux-gnu`; nm: undefined только
  `kolt_mixed_trace` (bridge), T — kernel(s)+transition+setter.

## 2. Fixture, bridge, хост

- Fixture `fixture/SyncProbe.cs` (sha256 `58c9050d…59a6a6`):
  `Adjust(int)=value*3+1` (единственная привязанная adapter-декларация,
  inspector blob `00010808`, `logs/metadata-inspector-fixture.log`) и
  `Triple(int)=value*10+9` — реальная CLR-декларация без adapter,
  существует только чтобы отклоняемый вариант был семантически
  корректным managed-вызовом; ни один принятый путь её не исполняет
  (`fixtureTripleInvocations=0` во всех прогонах).
- Bridge `bridge/bridge.c` (sha256 `3ee9d3cd…c6d6cd`) — преемник
  шага 47: только логирование/корреляция (стадии 12/13 в IR шага 48 не
  эмитятся).
- Хост `host/Program.cs` (sha256 `6be81565…7b7b6`) — только лоадер:
  `Body=SyncProbe.Adjust` (не Triple), rooted delegate handle до вызова,
  регистрация через generated setter, вызов generated
  `ManagedCaller.managedCaller(seed)`, очистка и free ровно один раз
  после последнего использования (как в шагах 40/47); режим
  `original|variant` задаёт только oracle-ожидание.

## 3. Решения eligibility по входам (capability + IR)

Оба принятых входа: kernel-решения `native-eligible` с ровно одним
`ADAPTER_ROUTE` (`InteropProbe.SyncProbe.Adjust(int):int` via
`@kolt_mixed_adjust_transition`, boundDeclaration из inspector
descriptor `build/metadata-descriptor.json` sha256 `9e16c62b…0eb574`);
`managedCaller` — `managed-caller-entry-not-native`. Variant-IR
показывает `add i32 %p0, 2` до transition-вызова, helper
`mul i32 %p0, 4`/`add i32 %v1, 1` и `sub i32 %v3, 7`; original-IR —
`mul …, 2`/`add …, 5` без helper. IL generated: ordinary P/Invoke
`EntryPoint=kernel|variantKernel` Cdecl без suppress callconv;
IL хоста: вызов generated managedCaller, `GetFunctionPointerForDelegate`,
GCHandle Alloc/Free, kernel P/Invoke отсутствует
(`logs/il-inspector-*-{original,variant}.log`).

## 4. Runtime-сценарии

### Original (105-ELIGIBILITY-1/2 на исходном образце), `runs/run-original-seed{7,0}.log`

seed 7: adapter arg=7, fixture result mid=22, continuation stage2
value=22, результат **49**; seed 0: arg=0, mid=1, результат **7**.
Порядок LINK1→stage1→stage10→adapter ENTER→fixture ENTER/RETURN→
adapter RETURN→stage11→stage2→stage3→LINK5→LOADER_RETURN, traceCalls=5,
stderr пуст, exit 0. `FIXTURE_TRIPLE_*` отсутствует.

### Variant (105-ELIGIBILITY-1/2 на смысловом варианте), `runs/run-variant-seed{5,10}.log`

seed 5: adapter arg=**7** (=seed+2, вычислено в generated IR до stub),
mid=22, helper stage1=22→stage3=89, kernel stage3=**82**;
seed 10: arg=12, mid=37, helper 37→149, результат **142**. traceCalls=7
(kernel+helper стадии 1/3), тот же порядок adapter-событий, exit 0,
stderr пуст, `fixtureTripleInvocations=0`. Native-продолжение (stage2)
получает именно mid возвращённый через generated stub/adapter от
fixture-тела `Adjust`.

### Cleanup

Во всех четырёх прогонах: `HANDLE_ACQUIRED count=1` до LINK1 →
`CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` после LINK5 и до `RESULT=OK` (exit 0).

### Отклонённый вариант и пробы (105-ELIGIBILITY-3)

`rejected-triple`: compile exit 1, stderr
`ELIGIBILITY_REJECT operation=SyncProbe.Triple
reason=no-applicable-adapter function=kernel
boundDeclaration=InteropProbe.SyncProbe.Adjust(int):int` (без
`unsupported syntax` — проверка именно eligibility); выходов нет
(нет .ll/capability/managed), т.е. исполняемого native-пути для
отклонённого региона не создано. Пробы `logs/unsupported-summary.log`
(9/9 exit 1 без выходов): r-stringtype/r-unannotated/r-managed-adjust/
r-adjust-nested — ELIGIBILITY_REJECT с именованными причинами;
r-unknown-call/r-await — unsupported; tampered/no descriptor —
metadata-отказ привязки Adjust. Usage хоста: 4× exit 2.

## 5. Сохранённые неудачи

- `logs/first-failed/runner1/`: первый runner — variant-прогоны
  RESULT=FAIL (helper `@native` эмитит свои stage1/stage3:
  traceCalls=7 и двойные kernel-enter/result; хост ожидал 5). Кандидат
  не менялся по существу: исправлены только ожидания хоста/runner под
  две границы traceCalls (original 5, variant 7) с явной проверкой
  значений stage1/stage3 helper и kernel по отдельности.
- `logs/first-failed/verify1.log`: первый verify — 181/182;
  единственный FAIL — поиск подстроки правила (`not a general…`
  против `**not**` в markdown), исправлен только учёт verifier.

## 6. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  в env-логах (opt/llc/llvm-config 14.0.0); gcc 11.4.0; dotnet SDK
  10.0.401; target `x86_64-pc-linux-gnu`. Без provisioning/downloads/sudo.
- Context7 (`/dotnet/runtime`: GetFunctionPointerForDelegate/GCHandle)
  проконсультирован перед кодом — новых API сверх принятых шагов 40/47
  не вводится; codegraph C# semantic search consulted первым (новый
  изолированный код в индексе отсутствует, семантика — компилятор +
  инспекторы метаданных/IL + исполнение).
- Совместимость: `collect_compat48.py` exit 0 PASS
  (`logs/compat-step48.log`, `logs/task-start-compat-step48.log`):
  tracked-дельта только `.pdca/` относительно HEAD и кумулятивно от
  task-start `a35bd10c…`. Baseline `make verify-frontend` 32 passed
  зафиксирован в PLAN, этим шагом не перезапускался. Пины принятых
  артефактов шагов 40/46/47 и оригиналов #104/#105 неизменны (verify).
- Verify: `verify48.py` exit 0, **182/182 PASS** (`logs/verify-step48.log`
  sha256 `f97a852760a35f4199162dcdebadd98f72d79194e7eb8503f5cf996285b10830`).

```bash
python3 .pdca/issue-104-105/rv1/step48/run_step48.py        # exit 0 failures=[] (env, fixture/inspector+descriptor, 9 probes, compile original+variant -> IR+generated, opt/llc/gcc, generated+host builds/IL both modes, runs original 7/0 + variant 5/10, 4 usage exit2)
python3 .pdca/issue-104-105/rv1/step48/collect_compat48.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step48/verify48.py           # exit 0 182/182 (logs/verify-step48.log)
```

## 7. Пределы и не-заявки

Доказано только подмножество правила 105-S4 на упражнённых входах:
один привязанный adapter (`Adjust`), целые `val`-форма, синхронный
один поток/процесс, одна машина/рантайм. Не заявляются и не
засчитываются: общий автоматический partitioner, containment шага 47
для других исключений, бесколлизионность ABI-сентинеля на всём `Int`,
исполнение missing-callback/acquire-denied, static ownership,
concurrent ABA, cleanup под forced GC, production-синтаксис владения.
Принятые результаты шагов 26–47 сохраняют свои границы; #105 целиком
открыт.
