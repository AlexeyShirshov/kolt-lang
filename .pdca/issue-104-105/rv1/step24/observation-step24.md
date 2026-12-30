# Шаг 24 (#105): отчёт о границе текущего компилятора на фактических Kolt-образцах `Reader.ReadAsync(): Task<int>`

Статус документа: диагностический кандидат шага 24 для независимого CHECK
(`105-BASE-1..3`, первый пункт `105-P1` — *“Identify missing compiler support
first”*). Это **не** доказательство native-исполнения и не end-to-end Kolt →
native путь: ни один образец не скомпилирован в native код и не исполнен как
Kolt-корутина. CLR-only демонстраций и C++-замен здесь нет; тело fixture
метода компилятором не вызывалось (inspector читает только метаданные через
`PEReader`/`MetadataReader`, сборку не загружает и не исполняет).

Действует дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `65a4c180e8251d6e7321ae925b1e27329a9c28de`, ветка
`experiment/104-105-native-async`, принятый шаг 23 (`N=23/r=1/n=2/3`, отдельный
полный gate #104 accepted) не изменён. Критерии шага — `105-BASE-1..3` в
`.pdca/issue-104-105/rv1/plan-step24-boundary.md`
(sha256 `d2c0bf2f7daee840bf91f91dc8b5502236a0e617d5e289e7167a34868e99d0b0`).
Все остальные требования `105-T/P/M/E/D/S` (реальный Kolt → native, direct CLR
completion, принудительный resume той же корутины на другом живом OS-потоке с
`7 + 35 = 42`, fast path, гонки, смешанный синхронный прототип по #62)
сохраняются и этим шагом не закрываются и не сужаются.

## 1. Фактическая CLR-декларация (`105-BASE-1`, наблюдаемо)

Изолированная fixture `step24/fixture/Reader.cs`
(sha256 `13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0`):

```csharp
namespace InteropProbe
{
    public static class Reader
    {
        public static Task<int> ReadAsync()
        {
            return Task.FromResult(35);
        }
    }
}
```

Сборка: `dotnet build step24/fixture/InteropProbe.csproj -c Release -o
step24/fixture/out -v q --nologo` → exit 0 (`logs/build-fixture.log`);
`InteropProbe.dll` sha256
`6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4`, 4096 байт,
SDK `10.0.401` (`logs/env-dotnet-version.log` exit 0).

Метаданные прочитаны probe-инспектором на `System.Reflection.Metadata`
(`step24/inspector/Program.cs`, sha256
`a4ab7a8f73cfc06eb43b1d4a1d4b032f34e4415c29e17094cff9216a84ff46d9`;
Context7 `/dotnet/docs` по `PEReader.GetMetadataReader` получен до кода;
первый build-inspector2 exit 1 — `CS1061 MetadataReader.TypeSpecifications`
отсутствует в API net10.0, блок удалён, успешный повтор в том же логе).
Прогон `logs/metadata-inspector2.log` exit 0:

- `AssemblyName=InteropProbe`, `AssemblyVersion=1.0.0.0`, `IsAssembly=True`;
- тип `InteropProbe.Reader`: `Public, Abstract, Sealed, BeforeFieldInit`;
- метод `ReadAsync`: `Public, Static, HideBySig`, generic-параметров 0;
- сигнатурный blob `00001512390108` декодируется как: calling convention
  `0x00` (DEFAULT, generic-метод отсутствует), 0 параметров, возврат
  `ELEMENT_TYPE_GENERICINST (0x15)` + `ELEMENT_TYPE_CLASS (0x12)` +
  TypeDefOrRef-код `(ряд 14 << 2) | 1 (TypeRef)` = `0x39`, где строка 14
  TypeRef в той же сборке — `Task\`1`, namespace `System.Threading.Tasks`
  (`TypeRefRow=14` в том же логе), число generic-аргументов `0x01`, аргумент
  `0x08 = ELEMENT_TYPE_I4` (`System.Int32`).

Итого наблюдаемый факт: декларация `InteropProbe.Reader.ReadAsync():
System.Threading.Tasks.Task<System.Int32>` существует в метаданных ровно в
требуемой форме (публичный статический не-generic метод без параметров).
 fixture возвращает детерминированно завершённый `Task.FromResult(35)`;
управляемая отложенная завершённость — более поздняя работа #105, здесь не
заявлена и не нужна для границы компиляции.

## 2. Текущий путь компилятора, реально запущенный в этом шаге

Запущен .NET frontend CLI (единственный доступный в checkout исполняемый
компиляторный этап для `.kolt`):

- `dotnet src/compiler/frontend-cli/bin/Release/net10.0/kolt-frontend.dll
  parse [--dump-ast] <file.kolt>` и `... check <file.kolt>`;
- DLL: sha256 `906965ce6df28d8bf16a2b326b3a8066fee91180a4eeb5a5e1963f5c2fa022f2`,
  18432 байт (`logs/env-compiler-identity.log`); исходники
  `src/compiler/frontend`, `frontend-cli`, `semantic-core` неизменны от
  task-start `a35bd10c25993937e578e981adc92c2c908fc7a4` до HEAD
  (`git diff --name-only a35bd10c… HEAD -- <эти пути>` пуст, exit 0,
  `logs/env-frontend-source-delta.log`), поэтому DLL связывается с этим
  исходным состоянием;
- семантика `check` точна и узка: это только parse + ownership-admission
  (`KoltFrontend.CheckExecutable`, `src/compiler/frontend/KoltFrontend.cs:99-117`:
  diagnostics из `Parse` плюс `KFE0003` от `OwnershipScanner`; аргумент
  `--compile-refs` CLI не принимает — `Program.cs:27-36` отклоняет неизвестные
  опции exit 2). `check` exit 0 **не** означает связывание с CLR.

Следующий этап — semantic binder (`Kolt.Semantic.dll`, `--compile-refs`,
exact CLR binding) в checkout отсутствует: `build/semantic-core/Kolt.Semantic.dll`
`exists=False`, `test -s` exit 1 (`logs/env-compiler-identity.log`). Его
штатная сборка `src/compiler/semantic-core/build.sh:4-6,15` — stage-0 на
унаследованном JVM/koltc toolchain (`need_kotc`), т.е. требует Java. Проверка
`java -version` выполнена только как релевантная этому этапу: exit 127,
stderr `FileNotFoundError: [Errno 2] No such file or directory: 'java'`
(`logs/env-java-version.log`). Это наблюдаемый сбой
среды для production-сборки binder'а, а не вывод о языке; provisioning в этом
шаге запрещён, штатная сборка не запускалась, поэтому binder-диагностика ниже
помечена **PREDICTED (по исходникам)**, а не observed. Codegraph-first
(`get_ast_node CheckExecutable`) сверен с точным исходником там же.

## 3. Образцы и наблюдаемые границы (`105-BASE-1`, `105-BASE-2`)

Все образцы — реальные файлы `.kolt` под `step24/samples/`. Отличия от
предложенного в #105 синтаксиса явны и перечислены в конце раздела; смысл
сравнения (получить Task / дождаться с сохранённым `seed` / вызвать ожидающую
функцию напрямую) сохранён.

| Образец (sha256) | Форма | parse exit | check exit | Наблюдаемая диагностика | Последний подтверждённый этап | Первая наблюдаемая граница |
|---|---|---|---|---|---|---|
| `a-obtain-task.kolt` `70a5a511b1178975f0f9579696df1f03567d2ddf796ed33e13b8b301236ce290` | `import InteropProbe.Reader.ReadAsync`; `val task = ReadAsync()` без await; возврат `Unit` | 0 | 0 | нет; AST: simple-name `CallExpr(ReadAsync, [])`, локал без объявленного типа (`logs/run-frontend-ast-a-obtain-task.log`) | frontend syntax + executable admission | binding не достигнут (binder executable отсутствует — среда); по исходникам предсказан отказ сигнатуры (см. §4) |
| `b-await-seed.kolt` `722d633ea20cd3a63ee1b3191748f38606a8fdf94d897fa9228f1c71bca5d83c` | получение + `val value = task.await()`; `return seed + value` | 1 | 1 | `KFE0002` (5,27) “call on a non-name expression is not supported by the .NET frontend syntax subset” | parse/import и вызов `ReadAsync()` как simple-name допустимы; файл отклонён целиком на await-вызове | **syntax**: member-call форма `task.await()` вне подмножества frontend'а |
| `b2-await-member.kolt` `5c9e66a55304acfca8ebb39f9a54d51967dbd4ed7bb67f9123dd029e10b26053` | как b, но `task.await` без вызова | 0 | 0 | нет; AST: `MemberAccessExpr(task.await)` (`logs/run-frontend-ast-b2-await-member.log`) | frontend syntax + admission (member access как синтаксис есть) | binding/inference не достигнуты (binder отсутствует); по исходникам предсказан `KSE0017` (см. §4) |
| `c-direct-caller.kolt` `e6b68741f3a40d14d67660d6e979bce2c80e384b795a004fca5889bd8081a3d4` | `readValue` как в b + `caller(seed)` напрямую вызывает `readValue(seed)` | 1 | 1 | только тот же `KFE0002` (5,27) на await-вызове внутри `readValue`; вызов `readValue(seed)` сам синтаксически обычен | прямой вызов как синтаксис подтверждён; файл отклонён из-за callee | **syntax в callee**; вывод suspension для прямого вызывающего не достигнут и не существует в этом срезе (см. §4) |
| `d-generic-task-type.kolt` `841772d529ec781c2cfff6ea0a5a4c3945bb9002f3af12b7f7a61c2bd4a0c6f0` | `fun getTask(): Task<Int> { return ReadAsync() }` | 1 | 1 | `KFE0002` (3,20) “generic type arguments is not supported…” | вызов `ReadAsync()` допустим; тип возврата отклонён | **syntax**: generic-тип `Task<Int>` вне `TypeRef` подмножества |
| `e-suspend-modifier.kolt` `b09c0b1f361c631076f82d0fd44fd88fbd03f12919f7184aa871aebbda10e979` | `suspend fun readValue…` + форма b | 1 | 1 | `KFE0002` (3,1) “function modifier or annotation is not supported…” и `KFE0002` (5,27) на await-вызове | ничего сверх разбора модификатора | **syntax**: объявление suspend-функции не принимается frontend'ом |
| `p-proposed-syntax.kolt` `543f77c007b83d5b3acb8326bdf7a80f0a9682785165dd78c7a54348074479f9` | дословная предложенная форма #105: `import InteropProbe.Reader`, `Reader.ReadAsync()`, `task.await()` | 1 | 1 | два `KFE0002` “call on a non-name expression”: (4,32) и (5,27) | import как синтаксис разобран | **syntax**: квалифицированный вызов `Reader.ReadAsync()` и member-вызов `task.await()` оба вне подмножества simple-name вызовов |

Каждый прогон (7 образцов × `parse` / `parse --dump-ast` / `check` = 21)
записан отдельным логом `step24/logs/run-frontend-*.log` с argv, cwd, exit,
stdout/stderr и UTC-окном; сводка — `logs/frontend-summary.log`.
Ожидаемые отказы exit 1 — диагностический результат, не сбои runner'а:
нулевых/пустых выборок нет (7/7 образцов, 21/21 прогонов выполнены).

Отличия от предложенного синтаксиса #105 (явно, смысл не изменён):
1. вместо `import InteropProbe.Reader` + `Reader.ReadAsync()` используется
   member-import `import InteropProbe.Reader.ReadAsync` + simple-name вызов
   `ReadAsync()` — единственная форма CLR-вызова в существующем срезе
   (паттерн фикстур `clr/positive/add.kolt`);
2. `task.await()` заменён в b2 на member access `task.await` (без вызова),
   чтобы отделить синтаксис member'а от синтаксиса вызова; в b сохранён
   именно вызов;
3. тип `Task<Int>` пишется только в образце d как диагностическая проба;
   в остальных локал `task` не аннотирован (inference из инициализатора);
4. `seed` сохранён как параметр `readValue(seed: Int)` и возвращается
   `seed + value` — проверка «локал до await доживает» относится к будущему
   executed-пути #105 и здесь не выполняется (компиляция останавливается раньше).

## 4. Что предсказывают исходники о недостигнутых этапах (не объявляются проверенными)

PREDICTED по точному исходнику текущего HEAD, **не** наблюдалось прогоном
binder'а в этом шаге (executable отсутствует, см. §2):

- **Exact binding получения Task (образцы a/b/b2/c).** Semantic core импортирует
  публичный статический метод по метаданным compile-refs
  (`ClrMetadata.kt`: owner/member находятся по TypeDef/MethodDef; кандидат
  добавляется даже при неподдерживаемой сигнатуре — `decodeMethodSymbol`
  сохраняет флаг `decoded.supported`). Декодер сигнатуры принимает только
  `System.Int32`, `System.Boolean` и `System.Void` на возврате
  (`decodeClrType`, `ClrMetadata.kt:245-256`; контракт среза —
  `src/compiler/semantic-core/README.md` “calls Member(arg, …) whose decoded
  target signature uses only Int32, Boolean (and Void for returns)”).
  Возврат `Task<int>` — generic instantiation, не примитив, значит кандидат
  `supported=false`. При вызове применимость требует `candidate.supported`
  (`AstBinder.kt:2128`), поэтому предсказание: импорт разрешается в кандидата,
  но вызов `ReadAsync()` отклоняется `KSE0008` “no applicable public static
  CLR member for call 'ReadAsync' with argument types () in target compile
  references” (`AstBinder.kt:2144-2152`). Это отказ именно декодера сигнатуры
  среза, а не отсутствие декларации: метаданные в §1 доказаны независимо.
  Точный текст/спаны binder'а остаются **непроверенными** до появления
  executable.
- **Member access `await` (образец b2).** Binder поддерживает member access
  только для `IntArray.size`; всё остальное — `KSE0017` “unsupported member
  access 'await' on type … in the bounded slice (supported: IntArray.size)”
  (`AstBinder.kt:1617-1642`). Frontend-accept в b2 — только синтаксис.
- **Generic-тип и квалифицированные вызовы (образцы d/p).** Это уже
  наблюдаемые frontend-отказы `KFE0002`: generic type arguments
  (`AstBuilder.cs:270-283` — `TypeRef` только dotted-имена без generic'ов) и
  call on a non-name expression (`AstBuilder.cs:914-925`: `CallExpr` строится
  только для `NameExpr`).
- **Suspend-объявление и inference suspension (образцы b/c/e).** Модификатор
  функции в frontend'е — `KFE0002` “function modifier or annotation”
  (`AstBuilder.cs:118-120`, наблюдаемо в e). В semantic core поиск по
  `Task|await|GetAwaiter|suspend` даёт только несвязанный комментарий про
  upstream tower-resolution; концепции suspend-инференса для функции и её
  прямого вызывающего в срезе нет. Дизайн-контракт среза прямо относит
  coroutines к out-of-scope: “the grammar may recognize them; executable
  compilation must reject unsupported semantics explicitly”
  (`docs/kolt/frontend-foundation.md:62`), типы среза — только
  `Int/Boolean/Unit` (+bounded `IntArray`) там же :33, CLR-вызовы — только
  “supported primitive signatures” :36. Поэтому для c прямой вызов
  `readValue(seed)` не может получить эффект suspension ни наблюдаемо, ни по
  исходникам предсказуемо: нечего выводить и некуда — нет ни suspend-объявления,
  ни await-операции в bound model.
- **Target lowering.** Не достигнут ни в одном образце и не заявляется:
  frontend отказывает раньше (b/c/d/e/p), для a/b2 binder недоступен.
  Отдельного Kolt → LLVM/native lowering в дереве компилятора нет; принятая
  работа #104 доказала LLVM coroutine ABI только как standalone C++-генератор
  (артефакты #104 этим шагом не изменяются).

Классификация границ: синтаксис (b, c-callee, d, e, p — наблюдаемо),
среда (binder executable отсутствует при доказанно отсутствующей Java —
наблюдаемо для этапа binding), binding-сигнатура и member-repertoire
(PREDICTED по исходникам для a/b2), inference suspension (отсутствует в срезе
по исходникам), target lowering (не достигнут). Смешение этих классов в один
«компилятор не поддерживает async» было бы неверным: получение Task без await
проходит frontend полностью, а await упирается сначала в форму вызова на
уровне синтаксиса.

## 5. Managed-поддержка — не native (`105-BASE-3`)

Существующая поддержка await в продукте — managed/CLR, и она не является
отсутствием всякого `.await()`:

- `dll2klib` синтезирует await-мост по сигнатуре `GetAwaiter`:
  `src/compiler/dll2klib/Program.cs:4743-4775` (`isGetAwaiter`,
  `TryAwaitResult`, `AddAwaitBridge`, включая ConfigureAwait-вариант при
  `SupportsConfigureAwait`);
- `bir2cir` разрешает awaitable-паттерн из reference-метаданных и эмитит
  awaiter-танец (`GetAwaiter`/`IsCompleted`/`GetResult`/`INotifyCompletion.
  OnCompleted`) для Task/ValueTask/custom awaitable внутри CLR cold-core
  state machine: `src/compiler/bir2cir/Metadata/ReferenceMetadataIndex/
  ReferenceMetadataIndex.Awaitable.cs:7-18` (“A type is awaitable IFF it has a
  `GetAwaiter()` … SuspendColdLowering's EmitAwaitPoint …”).

Это путь legacy Kotlin-компилятора и CLR state machines. Он не даёт
Kolt-исходнику из `.kolt` среза §2 ни синтаксиса `task.await()`/suspend, ни
native-корутины: frontend foundation (§4) относит coroutines к out-of-scope
среза, а #104 показал LLVM-корутинный ABI только вне Kolt-компилятора.
Формулировка границы поэтому: managed await поддерживается в CLR-пути;
для изолированного Kolt → native пути он недоступен, потому что недостаёт
слоёв ниже (§6), а не потому что awaitable-паттерна не существует.

## 6. Первый подтверждённый пробел и порядок закрытия (`105-BASE-3`)

Наблюдаемая последовательность для образца b (await с seed) упирается первой
в синтаксис: квалифицированный/member вызов. Для образца a (только получение)
первая непройденная по исходникам граница — декодер CLR-сигнатуры среза
(только Int32/Boolean/Void), а наблюдаемая граница раньше неё — отсутствие
исполняемого binder'а в checkout. Отсюда минимальный порядок для
изолированного Kolt → native пути (оценка DO, не вердикт):

1. **Сделать binding наблюдаемым**: исполняемый semantic binder для `.kolt`
   среза без JVM stage-0 (или явно зафиксированный stage-0 артефакт в
   поставке), чтобы `KSE0008`-предсказание §4 стало наблюдаемым exit/текстом —
   иначе каждая следующая граница смешивается со средой.
2. **Расширить декодируемую сигнатуру и логический тип**: generic
   `Task<T>` как возвращаемый тип импортируемого CLR-метода при сохранении
   exact identity (owner/сигнатура из метаданных, без угадывания по имени);
   локальный тип `task` должен получить bound-тип, а не только синтаксис.
3. **Frontend-формы**: simple-name ограничение вызовов должно быть снято
   ровно для member-вызовов (qualified `Reader.ReadAsync()` и `task.await()`),
   либо принят и задокументирован member-import эквивалент как канонический
   синтаксис #105; generic-тип `Task<Int>` — только если п.2 вводит его
   логический тип.
4. **Suspend-семантика среза**: объявление/инференс suspension для функции с
   await и для её прямого вызывающего, сохранение pre-await локалов в bound
   model — без этого любая native генерация не от чего строить.
5. **Native lowering**: отображение bound suspend/await в принятый #104
   coroutine ABI (resume/destroy, владение кадром) и managed adapter владения
   `Task` opaque handle'ами — только после пп.1–4; до них end-to-end
   утверждение невозможно по построению.

Что пока неизвестно: фактический текст binder-диагностики для fixture
(нужен executable, п.1); поведение импорта без вызова (разрешается ли
кандидат молча — предсказание §4 по коду, не прогон); как именно срез будет
именовать логический тип Task (нет в текущем словаре типов); стоимость и форма
suspend-инференса для прямого вызывающего; всё executed-поведение #105
(pending completion, cross-thread resume, гонки, аллокации) — за границей
этого диагностического шага и сохранено для последующих шагов.

## 7. Воспроизведение

Все команды запускались из worktree root; каждая — отдельный лог в
`step24/logs/` (argv/exit/UTC/stdout/stderr):

```bash
python3 .pdca/issue-104-105/rv1/step24/run_step24.py     # inventory + builds + 21 frontend прогон
python3 .pdca/issue-104-105/rv1/step24/run_inspector2.py  # inspector v2 (TypeRef-дамп)
python3 .pdca/issue-104-105/rv1/step24/verify_step24.py   # независимая пересборка утверждений из логов/исходников
python3 .pdca/issue-104-105/rv1/step24/collect_compat24.py
```

Совместимость (`pdca-coder` §Existing-test compatibility): режим
backward-compatible; существующих тестов, production-исходников, штатной
сборки и принятых артефактов #104 этот шаг не меняет — tracked-дельта от
task-start `a35bd10c…` целиком под `.pdca/` (пересчитывает
`collect_compat24.py`), новые файлы шага только под
`.pdca/issue-104-105/rv1/step24/` плюс этот статус.
