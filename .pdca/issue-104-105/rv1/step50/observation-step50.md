# Observation — Step 50: отказ обычного generated mutable caller при действующем shared borrow (`-21`, без запуска kernel) (#105, срез 105-S3)

Статус документа: DO-свидетельство кандидата шага 50 при `N=50/r=1/n=1/3`
для независимого CHECK (`105-ACQUIRE-DENIED-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step50-boundary.md`
(sha256 `0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86`):
`105-ACQUIRE-DENIED-1` (при действующем shared borrow обычный managed
caller, сгенерированный из Kolt, пытается получить исключительный
mutable-доступ к тому же буферу; guard отказывает, исполняется ветвь
отказа самого caller; события связывают идентичность буфера, живой
shared scope, вход в обычный caller и отказ acquire; прямой вызов denial
probe вместо caller не засчитывается),
`105-ACQUIRE-DENIED-2` (отказ возвращается как acquire-denied (`-21` в
текущем экспериментальном ABI); native kernel не запускается и буфер не
изменяется; вызов guard через ABI не считается входом в kernel),
`105-ACQUIRE-DENIED-3` (неудачная попытка не прекращает и не освобождает
действующий shared borrow; после штатного закрытия shared scope тот же
обычный mutable caller может получить доступ и выполнить ожидаемое
обновление на месте; приобретённые ресурсы освобождаются однократно,
невыданный mutable token не освобождается).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `21aa14fbe64e5bdd21ba8519b5a327b1c47e5c91`; шаг 49 закрыт и
не переоткрывается; принятый шаг 46 подтвердил отказ конфликтующего
acquire через probe, но обычный сгенерированный caller запускался при
свободном буфере и ветвь `-21` не исполнялась. Полный #105 остаётся
открытым.

## 0. Выбранное выражение сценария (выбор DO внутри плана)

- Образец `samples/lendbuf.kolt` — байт-в-байт принятый образец шага 46
  (sha256 `65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef`):
  `@lend(mutable) @managed mutableCaller` → `@native mutableAdd`,
  `@lend(shared) @managed sharedCaller` → `@native sharedRead`, probe-
  форвардеры. Обычный caller тот же, что в шаге 46; на шаге 50 он впервые
  вызывается при удержанном shared borrow.
- Компилятор `compiler/kolt_denied.py` (sha256
  `77e5f1c501433e578f773ddb14cda28b0f8c173bb06e01b211c746e0f42f96bc`;
  преемник принятого
  `compiler/kolt_lend.py` шага 46): подмножество lend, guard-проверки и
  deny-коды (`-11/-12/-21`) без изменений; добавлены только наблюдаемые
  трассы: generated `@lend` caller пишет `LINK_ENTER/LINK_ACQUIRE/
  LINK_REFUSAL/LINK_KERNEL_ENTER/LINK_KERNEL_RETURN/LINK_RELEASE` в
  stderr, а kernel `mutableAdd` пишет `KERNEL_ENTER` при входе
  (`guard/kernel_trace.c`, sha256
  `e3de88382055c68467d1ab53c9a5f84b7b8aad50bc7d1f90fa2d738d60c8e1d1`).
  Guard `guard/lendguard.c` байт-в-байт неизменён от шага 46.
- Хост (`host/Program.cs` sha256
  `fda3d9e1fb56a249d488edeaf8b5a6f9436b3b34207c805529ba3b0057e44f88`) —
  только владелец буфера и вызывающий generated-обёрток: удерживает
  shared borrow (`probeAcquireShared` → токен 1) исключительно как способ
  держать scope живым, затем дважды вызывает **обычный**
  `LendGenerated.mutableCaller(Addr, Len, 100)`. Хост не вызывает
  `probeAcquireMutable` (проверяется verifier'ом по форме вызова):
  конфликтующий acquire происходит внутри ordinary caller, а не прямой
  пробой guard. `probeRead` тем же shared-токеном после отказа доказывает
  живость scope; `probeRelease(tokS)` — его штатное закрытие.

## 1. Сгенерированные артефакты

Из образца сгенерировано (runner exit 0, `logs/build-compiler.log`,
`logs/build-opt-verify.log`, `logs/build-llc.log`):

- LLVM IR `build/lendbuf.ll` (sha256
  `fc92c03c7504a4323a091d413aeb88559be8f0b6be323a08f4e2a2657d466048`,
  target `x86_64-pc-linux-gnu`, `opt -passes=verify` exit 0): guard call
  sites без изменений (acquire_shared 1, acquire_mutable 1, release 1,
  check_read 2, check_write 1); ровно один
  `call void @lend_trace_kernel_mutable(i64 %buf, i32 %token, i32 %delta)`
  при входе в `mutableAdd`, до guard write-check.
- `build/generated/LendGenerated.cs` (sha256
  `bb9172bf81b5e1a726d722c94fc982ba3347a7f639f845b019808035c80e283f`):
  `mutableCaller` исполняет `LINK_ENTER` → `Native_acquireMutable` →
  `LINK_ACQUIRE token=`; при `token==0` — `LINK_REFUSAL … code=-21
  kernelLaunched=false tokenReleased=false` и `return -21` **до** `try`;
  kernel (`LINK_KERNEL_ENTER` → `Native_mutableAdd` →
  `LINK_KERNEL_RETURN`) достижим только после успешной проверки токена;
  `Native_releaseLend(token)` — только в `finally`. В IL
  (`logs/il-inspect-generated.log`): в `mutableCaller` ветвь отказа —
  `ldc.i4.s -21` на IL_00ef после refusal-трассы (IL_00c0), kernel-enter
  трасса — только в `try` (IL_0104).
- `build/lendbuf-capability.json` (sha256
  `dd79887e7ccb7771c195766042a28437ce1683b568821481db54544a014745c9`):
  `mutableCaller` = `@lend(mutable)` → `mutableAdd`, deny-коды
  read `-11` / write `-12` / acquire-denied managed `-21`, плюс
  `kernel_trace_call_sites = {lend_trace_kernel_mutable: 1}`.
- `build/kernel.o` (sha256
  `2fe2ae4641abe6fda13ada39ed55f9da4b457949658e4e132b2e219112284f0d`):
  `nm -u` — ровно `lend_acquire_shared/lend_acquire_mutable/lend_release/
  lend_check_read/lend_check_write/lend_trace_kernel_mutable`.
  `build/liblendbuf.so` (sha256
  `715e88ac905ca4b2a4d3e40fc54bcf12966c082fef3816697a404b615a3013d8`)
  экспортирует ядра и guard/trace.

## 2. Guard и kernel-трасса

Guard (неизменённый файл шага 46): mutable-acquire при любом активном
borrow на том же буфере отказывает событием
`LEND_DENY_ACQUIRE mode=mutable buf=… len=… reason=borrow-active` и
возвращает 0; токены не переиспользуются в процессе; сценарий
single-threaded. Вызов guard через ABI (`acquireMutable` внутри ordinary
caller) — не вход в kernel: вход в kernel наблюдаем отдельно как
`KERNEL_ENTER mutableAdd` из IR и `LINK_KERNEL_ENTER` из generated
caller. `kernel_trace.c` — только sink трассы (`KERNEL_ENTER mutableAdd
buf/token/delta`), guard-логику не меняет.

## 3. Исполненные метаданные

Инспектор по исполненным сборкам (`logs/inspector-generated.log`,
`logs/inspector-host.log`, exit 0): все пять `Native_*` —
`PInvokeImpl rva=0`, `UnmanagedCallConvAttribute` + reflection
`DllImportAttribute`, `suppress-typeref-count=0` в обеих сборках; у хоста
собственных `Native_*` нет. Generated/host/sample не содержат
`SuppressGCTransition`. IL-дампы (`logs/il-inspect-generated.log`,
`logs/il-inspect-host.log`): `mutableCaller` вызывает acquire, ветвь
`-21`, kernel и release в `finally`.

## 4. Runtime-сценарии (runs/run1.log и run2.log, идентичные траектории)

Хост: `Marshal.AllocHGlobal(32)`, паттерн `[10,20,30,40,50,60,70,80]`
(сумма 360). В каждом прогоне один адрес буфера во всех snapshot-событиях
владельца и во всех guard/kernel-событиях (регистр hex различается —
verifier нормализует); адреса между процессами различаются (ASLR),
нормализованные траектории run1/run2 совпадают; host CHECK 12/12 PASS,
`RUN_OK`, exit 0.

- **Отказ через обычный caller (105-ACQUIRE-DENIED-1/2).** При удержанном
  shared-токене 1 на том же адресе: `LINK_ENTER caller=mutableCaller
  … delta=100` → guard `LEND_DENY_ACQUIRE mode=mutable
  reason=borrow-active` → `LINK_ACQUIRE … token=0` →
  `LINK_REFUSAL … code=-21 kernelLaunched=false tokenReleased=false` →
  `RESULT mutable_caller_denied=-21`. В интервале удержанного shared
  scope нет ни `KERNEL_ENTER mutableAdd`, ни
  `LINK_KERNEL_ENTER … target=mutableAdd`, ни открытия mutable-токена;
  снимок после попытки байт-в-байт равен init `[10,…,80]`.
- **Shared borrow не повреждён (105-ACQUIRE-DENIED-3).** Тем же
  токеном 1 `probeRead` после отказа возвращает 360 (shared-чтение живо),
  снимок неизменен; guard-событий close токена 1 до штатного
  `probeRelease` нет (`LEND_CLOSE mode=shared token=1` →
  `SHARED_SCOPE_CLOSED … released=1` ровно один раз).
- **Тот же caller после закрытия.** Повторный
  `mutableCaller(...,100)`: `LINK_ENTER` → `LEND_OPEN mode=mutable
  token=2` → `LINK_KERNEL_ENTER` → единственный
  `KERNEL_ENTER mutableAdd token=2 delta=100` →
  `LINK_KERNEL_RETURN result=8` → `LEND_CLOSE mode=mutable token=2` →
  `LINK_RELEASE … released=1` → `RESULT …=8`; снимок владельца по тому же
  адресу `[110,120,130,140,150,160,170,180]` (init+100) — обновление на
  месте, не копия (ядро буфер не возвращает). Контрольный
  `sharedCaller` перечитывает 1160 токеном 3.
- **Жизненный цикл.** Opens/closes ровно: shared 1, mutable 2, shared 3;
  ровно один guard deny на прогон (сам acquire); deny read/write/release
  нет; `LINK_RELEASE` с `token=0` нет — невыданный mutable token не
  освобождается; приобретённый mutable-токен 2 освобождён ровно один раз
  в `finally`. После reuse `0xDEADBEEF` владелец освобождает буфер
  последним событием `OWNER_FREED`; доступов после free нет.
- Usage-негатив: аргумент хосту → exit 2 (`runs/run-usage.log`).
  Неподдержанные пробы компилятора 4/4 exit 1 без выходов
  (`logs/probe-u-*.log`).

## 5. Доказано выполнением vs не заявляется

Доказано на упражнённом сценарии: путь ordinary call → entry-traces →
guard acquire (ABI) → отказ по borrow-active → ветвь отказа самого
caller (`-21`) без kernel-запуска и без изменения буфера; действующий
shared borrow переживает попытку (чтение тем же токеном) и закрывается
штатно; тот же ordinary mutable caller после закрытия открывает токен,
запускает kernel один раз и обновляет буфер на месте; release —
exactly-once для выданных токенов и отсутствует для невыданного.

Не заявляются и не засчитываются (по PLAN шага 50): обратное направление
конфликта через обычный caller (shared caller под mutable borrow),
бесколлизионность sentinel `-21` для всего диапазона `Int` (различимость
установлена только против упражнённого успеха `8` и deny-кодов
`-11/-12`), статическое владение/borrow-checker (токен — значение
guard-таблицы), containment других исключений, concurrent ABA,
cleanup под forced GC. ABI несёт только i64-адрес и i32 token/len/delta:
managed-ссылок через границу нет; память стабильная unmanaged
(`AllocHGlobal`), pinning не нужен и не заявляется.

## 6. Сохранённые неудачи

- `logs/first-failed/verify1.log` (sha256
  `11fbaa202b48eae78c9b5c35b52312d991c1adcb101615a3e7661aad9f4f8b8b`):
  первый verifier — 73 PASS / 16 FAIL при `RESULT=FAIL checks=89`;
  все 16 отказов — ошибки самого verifier (regex exit-строки без конца
  строки, обрезка метода `mutableCaller` регулярным выражением,
  ожидание `Native_*` в хост-сборке, упоминание `probeAcquireMutable`
  в комментарии хоста, подсчёт проверок после консолидации inspector-
  блока). Кандидат при этом не менялся; runner прошёл с первого запуска
  (`FAILURES=[]`), исправлен только `verify50.py`, повторный verifier —
  86/86 PASS.
- Других неудачных прогонов нет: compiler/probes/opt/llc/gcc/builds/
  inspector/IL/run1/run2/usage — все ожидаемые exit с первого запуска.

## 7. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  в env-логах (opt/llc/llvm-config 14.0.0); gcc 11.4.0; dotnet SDK
  10.0.401; target `x86_64-pc-linux-gnu`; AMD Ryzen 7 5800HS, nproc=8.
  Без provisioning/downloads/sudo.
- Context7 пере-вызван перед кодом (`/dotnet/runtime`:
  `Marshal.AllocHGlobal/FreeHGlobal` — caller-owned unmanaged lifetime;
  ordinary `DllImport`/Cdecl/`UnmanagedCallConv`). Codegraph по C#
  consulted первой (semantic search; новый изолированный код в индексе
  отсутствует, семантика установлена компилятором, инспекторами
  метаданных/IL и исполнением).
- Совместимость: `collect_compat50.py` exit 0 PASS (tracked vs HEAD —
  только статус; untracked вне `.pdca/` нет; кумулятивно от
  `a35bd10c25993937e578e981adc92c2c908fc7a4` вне `.pdca/` нет).
  Baseline `make verify-frontend` 32 passed зафиксирован в PLAN, этим
  шагом не перезапускался. Принятые артефакты шагов 26–49 и оригиналы
  #104/#105 hash-checked неизменны (verify пины PLAN/оригиналов/шагов
  46 и 49).
- Verify: `verify50.py` exit 0, **86/86 PASS**
  (`logs/verify-step50.log` sha256
  `1b8fc6696f15eb9a55988474c5841faeb996820881c6a71cbd91f6b71a8c096d`):
  пины/байт-идентичность образца и guard, IR trace/guard-сайты/deny-коды,
  порядок refusal-ветви в generated source и IL, запрет
  `probeAcquireMutable` у хоста, исполненные метаданные, nm-символы,
  пробы+usage, полные траектории run1/run2 (адресная идентичность,
  отсутствие kernel под shared scope, однократный жизненный цикл
  токенов 1/2/3), git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step50/run_step50.py        # exit 0 FAILURES=[] (env, compiler, 4 probes, opt/llc/gcc, generated+host+inspector builds/IL, run1+run2, usage=2)
python3 .pdca/issue-104-105/rv1/step50/collect_compat50.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step50/verify50.py           # exit 0 86/86 (logs/verify-step50.log)
```

## 8. Пределы и не-заявки

Доказан только выбранный экспериментальный контракт на одной машине,
одном рантайме, одном буфере, одном потоке, двух идентичных прогонах.
Не заявляются и не засчитываются: обратное направление конфликта через
обычный caller, бесколлизионность sentinel для всего `Int`, статическое
владение, containment других исключений, concurrent ABA, cleanup под
forced GC, production-синтаксис владения, movable CLR storage/GC (#34).
Принятые результаты шагов 26–49 сохраняют свои границы; #105 целиком
открыт.
