# Observation — Step 51: отказ обычного generated sharedCaller при действующем mutable borrow (`-21`, без запуска sharedRead) (#105, срез 105-S3)

Статус документа: DO-свидетельство кандидата шага 51 при `N=51/r=1/n=1/3`
для независимого CHECK (`105-REVERSE-DENIED-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step51-boundary.md`
(sha256 `4624be470faecf72d90aa84cbec9a47617ccc373ed3a727fff7167535b20a19f`):
`105-REVERSE-DENIED-1` (при действующем mutable borrow обычный
`sharedCaller`, сгенерированный из Kolt, запрашивает shared-доступ к тому
же буферу; guard отказывает, исполняется ветвь acquire-denied самого
caller; исходник, сгенерированный артефакт и события запуска связывают
активный mutable scope, буфер, вход в обычный caller и отказ acquire;
прямой вызов guard probe не заменяет исполнение этой ветви),
`105-REVERSE-DENIED-2` (отказ возвращается как acquire-denied (`-21` в
текущем экспериментальном ABI); отклонённый caller не запускает shared
native kernel и не читает или изменяет буфер; вызов самого guard не
считается входом в kernel; события отказа, ветви caller и отсутствия
входа в kernel отличают отказ от успешного вычисления),
`105-REVERSE-DENIED-3` (отказ не закрывает действующий mutable scope и не
освобождает его token; после законного завершения этого scope
`sharedCaller` на том же буфере успешно читает ожидаемые данные;
фактически приобретённые ресурсы освобождаются однократно; невыданный
shared token не освобождается).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `1429a104f7991fd45bdd5399cbbeab197043659d`; шаг 50 закрыт и
не переоткрывается; принят отказ обычного `mutableCaller` при активном
shared borrow. Обратный конфликт ранее проверялся через guard probe, но
обычный `sharedCaller` при ещё действующем mutable borrow не запускался.
Полный #105 остаётся открытым.

## 0. Выбранное выражение сценария (выбор DO внутри плана)

- Образец `samples/lendbuf.kolt` — байт-в-байт принятый образец шага 46
  (sha256 `65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef`):
  `@lend(shared) @managed sharedCaller` → `@native sharedRead`,
  `@lend(mutable) @managed mutableCaller` → `@native mutableAdd`,
  probe-форвардеры. Обычный caller тот же, что в шагах 46/50; на шаге 51
  он впервые вызывается при удержанном mutable borrow.
- Компилятор `compiler/kolt_reverse.py` (sha256
  `897bb0c22d816bbb04cbbb22db6746dfd7c1215ecc8043cdb9959ff62cfdfea9`;
  преемник принятого шага 50 `compiler/kolt_denied.py`): подмножество
  lend, guard-проверки и deny-коды (`-11/-12/-21`) без изменений;
  трассы generated `@lend` caller (`LINK_ENTER/LINK_ACQUIRE/
  LINK_REFUSAL/LINK_KERNEL_ENTER/LINK_KERNEL_RETURN/LINK_RELEASE`,
  как на шаге 50) сохранены; добавлена трасса входа в `sharedRead`
  наряду с существующей трассой `mutableAdd` (`guard/kernel_trace.c`,
  sha256 `13be0fcad4c4b0eb887ca970837f11d161ba5b50a3983b61b8094bd5da66791c`:
  `KERNEL_ENTER mutableAdd …` и `KERNEL_ENTER sharedRead buf/token`).
  Guard `guard/lendguard.c` байт-в-байт неизменён от шага 46
  (sha256 `4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806`).
- Хост (`host/Program.cs` sha256
  `3bc70681c97682d8ca22a11531beee9d27106661b2c735523ee6c164e4d4a24b`) —
  только владелец буфера и вызывающий generated-обёрток: удерживает
  mutable borrow (`probeAcquireMutable` → токен 1) исключительно как
  способ держать scope живым, затем дважды вызывает **обычный**
  `LendGenerated.sharedCaller(Addr, Len)`. Хост не вызывает
  shared-acquire probe (проверяется verifier'ом по коду без комментариев):
  конфликтующий acquire происходит внутри ordinary caller, а не прямой
  пробой guard. Живость удержанного mutable-токена после отказа
  доказывается zero-delta mutable probe write тем же токеном
  (`probeWrite(..., tokM, 0)` → результат 8, значения буфера неизменны):
  это повторно проверяет и активность, и mutable-режим токена, при этом
  `sharedRead` в интервале удержанного scope не запускается.
  `probeRelease(tokM)` — штатное закрытие scope.

## 1. Сгенерированные артефакты

Из образца сгенерировано (runner exit 0, `logs/build-compiler.log`,
`logs/build-opt-verify.log`, `logs/build-llc.log`):

- LLVM IR `build/lendbuf.ll` (sha256
  `07d9e0b40df54d88d08a6695d2b57d27ea0205daf8bc2ce8012f513c3e01fb95`,
  target `x86_64-pc-linux-gnu`, `opt -passes=verify` exit 0): guard call
  sites без изменений (acquire_shared 1, acquire_mutable 1, release 1,
  check_read 2, check_write 1); ровно по одному
  `call void @lend_trace_kernel_shared(i64 %buf, i32 %token)` при входе в
  `sharedRead` (до guard read-check) и
  `call void @lend_trace_kernel_mutable(i64 %buf, i32 %token, i32 %delta)`
  при входе в `mutableAdd`.
- `build/generated/LendGenerated.cs` (sha256
  `d8bbcd1841bd03b121b37a002403512eda635044e32b256065a22ddec299ece5`):
  `sharedCaller` исполняет `LINK_ENTER` → `Native_acquireShared` →
  `LINK_ACQUIRE token=`; при `token==0` — `LINK_REFUSAL … code=-21
  kernelLaunched=false tokenReleased=false` и `return -21` **до** `try`;
  kernel (`LINK_KERNEL_ENTER` → `Native_sharedRead` →
  `LINK_KERNEL_RETURN`) достижим только после успешной проверки токена;
  `Native_releaseLend(token)` — только в `finally`. В IL
  (`logs/il-inspect-generated.log`): в `sharedCaller` ветвь отказа —
  refusal-трасса IL_00ac, `ldc.i4.s -21` на IL_00db, kernel-enter трасса —
  только в `try` (IL_00f0).
- `build/lendbuf-capability.json` (sha256
  `c8b9de29274160089be6d9fd46b30ad3ed67de97bb44c414bd63ffbad979e27f`):
  `sharedCaller` = `@lend(shared)` → `sharedRead`,
  `mutableCaller` = `@lend(mutable)` → `mutableAdd`, deny-коды
  read `-11` / write `-12` / acquire-denied managed `-21`, плюс
  `kernel_trace_call_sites = {lend_trace_kernel_mutable: 1,
  lend_trace_kernel_shared: 1}`.
- `build/kernel.o` (sha256
  `3aaa2f13993ebb02b3904e5ffc75effab9a6f0225bc2dbc3b38091828a2851e1`):
  `nm -u` — ровно `lend_acquire_shared/lend_acquire_mutable/lend_release/
  lend_check_read/lend_check_write/lend_trace_kernel_mutable/
  lend_trace_kernel_shared`. `build/liblendbuf.so` (sha256
  `1cb75e1a1023b88b92473fb00beb273d4ca684c3bfc72e52a56ae7c22613bf47`)
  экспортирует ядра и guard/trace.

## 2. Guard и kernel-трассы

Guard (неизменённый файл шага 46): shared-acquire при активном mutable
borrow на том же буфере отказывает событием
`LEND_DENY_ACQUIRE mode=shared buf=… len=… reason=mutable-active` и
возвращает 0; токены не переиспользуются в процессе; сценарий
single-threaded. Вызов guard через ABI (`acquireShared` внутри ordinary
caller) — не вход в kernel: вход в shared-kernel наблюдаем отдельно как
`KERNEL_ENTER sharedRead` из IR и `LINK_KERNEL_ENTER caller=sharedCaller
target=sharedRead` из generated caller. `kernel_trace.c` — только sink
трасс, guard-логику не меняет.

## 3. Исполненные метаданные

Инспектор по исполненным сборкам (`logs/inspector-generated.log`,
`logs/inspector-host.log`, exit 0): все пять `Native_*` —
`PInvokeImpl rva=0`, `UnmanagedCallConvAttribute` + reflection
`DllImportAttribute`, `suppress-typeref-count=0` в обеих сборках; у хоста
собственных `Native_*` нет. Generated/host/sample не содержат
`SuppressGCTransition`. IL-дампы (`logs/il-inspect-generated.log`,
`logs/il-inspect-host.log`): `sharedCaller` вызывает acquire, ветвь
`-21`, kernel и release в `finally`; порядок IL внутри `sharedCaller`
(refusal-трасса < `ldc.i4.s -21` < kernel-enter-трасса) проверяется
verifier'ом по сегменту метода.

## 4. Runtime-сценарии (runs/run1.log и run2.log, идентичные траектории)

Хост: `Marshal.AllocHGlobal(32)`, паттерн `[10,20,30,40,50,60,70,80]`
(сумма 360). В каждом прогоне один адрес буфера во всех snapshot-событиях
владельца и во всех guard/kernel-событиях (регистр hex различается —
verifier нормализует); адреса между процессами различаются (ASLR),
нормализованные траектории run1/run2 совпадают; host CHECK 11/11 PASS,
`RUN_OK`, exit 0.

- **Отказ через обычный caller (105-REVERSE-DENIED-1/2).** При удержанном
  mutable-токене 1 на том же адресе: `LINK_ENTER caller=sharedCaller
  … len=8` → guard `LEND_DENY_ACQUIRE mode=shared
  reason=mutable-active` → `LINK_ACQUIRE … token=0` →
  `LINK_REFUSAL … code=-21 kernelLaunched=false tokenReleased=false` →
  `RESULT shared_caller_denied=-21`. В интервале удержанного mutable
  scope нет ни `KERNEL_ENTER sharedRead`, ни `LINK_KERNEL_ENTER
  caller=sharedCaller`, ни открытия shared-токена; снимок после попытки
  байт-в-байт равен init `[10,…,80]` (отклонённый caller буфер не читал
  через kernel и не изменял).
- **Mutable borrow не повреждён (105-REVERSE-DENIED-3).** Тем же
  токеном 1 zero-delta `probeWrite` после отказа возвращает 8 (единственный
  `KERNEL_ENTER mutableAdd token=1 delta=0` на прогон) — токен по-прежнему
  активен и mutable; снимок неизменен; guard-событий close токена 1 до
  штатного `probeRelease` нет (`LEND_CLOSE mode=mutable token=1` →
  `MUTABLE_SCOPE_CLOSED … released=1` ровно один раз).
- **Тот же caller после закрытия.** Повторный `sharedCaller(...)`:
  `LINK_ENTER` → `LEND_OPEN mode=shared token=2` → `LINK_KERNEL_ENTER`
  → единственный `KERNEL_ENTER sharedRead token=2` →
  `LINK_KERNEL_RETURN result=360` → `LEND_CLOSE mode=shared token=2` →
  `LINK_RELEASE … released=1` → `RESULT …=360`; снимок владельца по тому
  же адресу `[10,…,80]` (чтение ожидаемых данных на месте).
- **Жизненный цикл.** Opens/closes ровно: mutable 1, shared 2; ровно
  один guard deny на прогон (сам acquire); deny read/write/release нет;
  `LINK_RELEASE` с `token=0` нет — невыданный shared token не
  освобождается; приобретённый shared-токен 2 освобождён ровно один раз
  в `finally`. После reuse `0xDEADBEEF` владелец освобождает буфер
  последним событием `OWNER_FREED`; доступов после free нет.
- Usage-негатив: аргумент хосту → exit 2 (`runs/run-usage.log`).
  Неподдержанные пробы компилятора 4/4 exit 1 без выходов
  (`logs/probe-u-*.log`).

## 5. Доказано выполнением vs не заявляется

Доказано на упражнённом сценарии: путь ordinary call → entry-traces →
guard acquire (ABI) → отказ по mutable-active → ветвь отказа самого
caller (`-21`) без запуска `sharedRead` и без чтения/изменения буфера
отклонённым caller; действующий mutable borrow переживает попытку
(zero-delta mutable write тем же токеном) и закрывается штатно; тот же
ordinary `sharedCaller` после закрытия открывает токен, запускает kernel
один раз и читает ожидаемые данные с того же адреса; release —
exactly-once для выданных токенов и отсутствует для невыданного.

Не заявляются и не засчитываются (по PLAN шага 51): уникальность `-21`
во всём диапазоне `Int` (различимость установлена только против
упражнённого успеха `360` и deny-кодов `-11/-12`), общее containment
исключений, статическое владение/borrow-checker (токен — значение
guard-таблицы), concurrent ABA, cleanup под forced GC, межпоточная
гонка (сценарий однопоточный; проверяются перекрывающиеся сроки жизни
заимствований). ABI несёт только i64-адрес и i32 token/len/delta:
managed-ссылок через границу нет; память стабильная unmanaged
(`AllocHGlobal`), pinning не нужен и не заявляется.

## 6. Сохранённые неудачи

- Неудачных прогонов нет: compiler/probes/opt/llc/gcc/builds/
  inspector/IL/run1/run2/usage — все ожидаемые exit с первого запуска;
  verifier прошёл с первого запуска (**95/95 PASS**, exit 0), поэтому
  `logs/first-failed/` в этом шаге отсутствует.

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
- Совместимость: `collect_compat51.py` exit 0 PASS (tracked vs HEAD —
  только статус; untracked вне `.pdca/` нет; кумулятивно от
  `a35bd10c25993937e578e981adc92c2c908fc7a4` вне `.pdca/` нет).
  Baseline `make verify-frontend` 32 passed зафиксирован в PLAN, этим
  шагом не перезапускался. Принятые артефакты шагов 26–50 и оригиналы
  #104/#105 hash-checked неизменны (verify пины PLAN/оригиналов/шагов
  46, 49 и 50).
- Verify: `verify51.py` exit 0, **95/95 PASS**
  (`logs/verify-step51.log` sha256
  `64400866adc40e0707c9c7a7d7b964609715b5b3584beb4d05080c6f60744bfe`):
  пины/байт-идентичность образца и guard, IR trace/guard-сайты/deny-коды,
  порядок refusal-ветви в generated source и IL, запрет
  shared-acquire probe у хоста, исполненные метаданные, nm-символы,
  пробы+usage, полные траектории run1/run2 (адресная идентичность,
  отсутствие `sharedRead` под mutable scope, однократный жизненный цикл
  токенов 1/2), git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step51/run_step51.py        # exit 0 FAILURES=[] (env, compiler, 4 probes, opt/llc/gcc, generated+host+inspector builds/IL, run1+run2, usage=2)
python3 .pdca/issue-104-105/rv1/step51/collect_compat51.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step51/verify51.py           # exit 0 95/95 (logs/verify-step51.log)
```

## 8. Пределы и не-заявки

Доказан только выбранный экспериментальный контракт на одной машине,
одном рантайме, одном буфере, одном потоке, двух идентичных прогонах.
Не заявляются и не засчитываются: уникальность `-21` во всём диапазоне
`Int`, общее containment исключений, статическое владение, concurrent
ABA, cleanup под forced GC, production-синтаксис владения, movable CLR
storage/GC (#34). Принятые результаты шагов 26–50 сохраняют свои
границы; #105 целиком открыт.
