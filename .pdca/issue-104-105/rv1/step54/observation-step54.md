# Observation — Step 54: отказы read/write guard после успешного acquire доставляются обычными generated callers, а успешные `-11`/`-12` остаются данными (#105, срез 105-S3)

Статус документа: DO-свидетельство кандидата шага 54 при `N=54/r=1/n=1/3`
для независимого CHECK (`105-LEND-GUARD-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step54-boundary.md`
(sha256 `d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e`):
`105-LEND-GUARD-1` (отдельно исполнены отказ read guard и отказ write guard
после успешного acquire через обычные generated callers; guard реально
отклоняет запрошенный доступ до чтения или записи; вызывающий получает
соответствующий отказ; прямой guard probe, acquire-denied или
подставленный итоговый статус не засчитываются),
`105-LEND-GUARD-2` (на проверяемой границе success, read-denied,
write-denied и acquire-denied различаются независимо от численного
значения успешного `Int`; в реальных успешных вызовах сгенерированный
kernel выдаёт `-11` и `-12`, вызывающий получает их как данные),
`105-LEND-GUARD-3` (отклонённый доступ не выполняется; в проверенных путях
заимствование и приобретённые ресурсы освобождаются однократно после
последнего использования; сохраняются принятые shared/mutable и
acquire-denied пути).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `458fbaa457fb2257262860fae98ac72449fd0be1`; шаг 53 закрыт и
не переоткрывается; принято разделение success и acquire-denied на
generated lend-границе (outcome отдельным каналом от Int payload,
успешный `-21` как данные на обоих ordinary callers) — это отказ **до
входа в kernel**. Пробы шага 46 показывали отказы read/write guard
(`-11`/`-12` внутри kernel после входа), но не их доставку через обычных
сгенерированных callers: в шаге 53 kernel-internal `-11`/`-12` по-прежнему
возвращались payload'ом и caller засчитал бы их успехом. Шаг 54 продлевает
разделение каналов на kernel-границу, чтобы тот же числовой код внутри
kernel не определял исход у получателя. Полный #105 остаётся открытым.

## 0. Выбранное выражение сценария (выбор DO внутри плана)

- Контракт исхода (представление выбирает DO по PLAN): два раздельных
  канала вместо одного payload. (1) Kernel-граница: lend-kernels
  (`sharedRead`, `mutableAdd`, новые `sharedWriteAttempt`, `readWrongBuf`)
  несут синтетический kernel-outcome канал — в IR трейлинг-параметр
  `i32* %kernel_outcome`, на generated P/Invoke границе `out int
  kernelOutcome`. Kernel записывает `0` при входе и `2` (read) / `3`
  (write) в deny-блоке guard **до** возврата kernel-internal кода
  `-11`/`-12`; payload-возврат kernel при отказе своим кодом не несёт
  исхода. (2) Caller-граница (приём шага 53): каждый generated `@lend`
  caller возвращает Int payload и присваивает `out int outcome` на каждом
  пути — `0` success, `1` acquire-denied, `2` read-denied, `3`
  write-denied. Ветвление caller — только по acquire-токену до входа в
  kernel и только по `kernelOutcome` после возврата kernel (`outcome =
  kernelOutcome`); payload нигде не сравнивается с кодом или sentinel, и
  никакое значение `Int` (включая `-11`, `-12`, `-21`) не исключено из
  успеха. На любом отказе payload — dummy `0`, значимый только outcome;
  kernel-internal `-11`/`-12` при этом видны в трассах как `result=`.
  Это тот же двухканальный приём, что принят на шагах 52–53, перенесённый
  на обе под-границы lend-вызова.
- Два новых ordinary callers (не probe-форвардеры: токен выдаёт scope
  внутри caller, хост токен не передаёт):
  - `writeGuardCaller` (`@lend(shared)` → `sharedWriteAttempt`): acquire
    shared успешен, kernel пытается `writeU32` под shared-токеном; guard
    `lend_check_write` отклоняет режим shared (`reason=shared-token`)
    **до** вычисления значения и записи; caller получает `outcome=3`.
  - `readGuardCaller` (`@lend(shared)` → `readWrongBuf`): acquire shared
    для основного буфера успешен, kernel пытается `readU32` из **другого**
    буфера (`otherBuf`); guard `lend_check_read` привязывает токен к
    приобретённому буферу и отклоняет чтение другого буфера
    (`reason=buf-mismatch`) **до** вычисления адреса элемента; caller
    получает `outcome=2`. Оба сценария — нарушения границ, которые guard
    существует чтобы отклонять (режим токена и идентичность буфера),
    исполненные внутри обычных сгенерированных scopes.
- Образец `samples/lendguard.kolt` (sha256
  `9781791b454c8d3ef9c64a3f75f1484770f37e16eb84a8386ee086a373a1e630`) —
  преемник принятого образца шага 53 (`b75ebe16…`): все прежние декларации,
  probe-форвардеры, `sharedRead` (сумма) и `mutableAdd` (возврат элемента 0
  после обновления) без изменений; добавлены только два kernel
  `sharedWriteAttempt`/`readWrongBuf` и два `@lend(shared)` caller
  `writeGuardCaller`/`readGuardCaller`. Готовые контроли для `-11`/`-12`
  созданы в этом шаге хостом (паттерны C11/M12src, §4), а не взяты из
  прежних fixture.
- Компилятор `compiler/kolt_lend_guard.py` (sha256
  `d33b588445e80c6e26d74b0e3f46c699ff91c14c025e689d65e160feb1f7f679`;
  преемник принятого `compiler/kolt_lend_outcome.py` шага 53): lend-
  подмножество и guard-проверки без изменений (guard check по-прежнему
  перед каждым доступом, write check по-прежнему до вычисления значения);
  добавлены только трейлинг `kernel_outcome` параметр outcome-kernels,
  записи 0/2/3 в entry/deny-блоках, ветвь `kernelOutcome!=0` → `outcome =
  kernelOutcome` + `LINK_GUARD_DENIED` + dummy return в generated callers,
  допуск второго Ptr в `@lend` caller (приобретённый буфер — первый Ptr)
  и требование, чтобы lend-target был outcome-kernel. Прямой native-вызов
  outcome-kernel из native-тела компилятор отклоняет (`kernel-outcome`).
- Guard `guard/lendguard.c` байт-в-байт неизменён от шагов 46/53
  (sha256 `4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806`);
  `guard/kernel_trace.c` (sha256
  `490d11f8c6e46aa8d208e09c3a8cb67108b4b2efb211a12bf7e1f141719784e5`) —
  принятые трассы шага 51 без изменений плюс две entry-трассы новых kernel
  (`lend_trace_kernel_shared_write`, `lend_trace_kernel_read_wrong`).
- Хост (`host/Program.cs` sha256
  `905d680009c84934dbe1b4fe2be4b07f204ed4fa19b37fdac954bec6db45f8a2`) —
  владелец двух стабильных unmanaged буферов (основной и другой) и
  вызывающий generated-обёрток; один `AllocHGlobal` на буфер, переполнение
  владельцем между фазами только при отсутствии активного borrow.
  Конфликтующие borrow удерживаются хостом (`probeAcquireMutable` /
  `probeAcquireShared`) исключительно как способ держать scope живым, как
  на шаге 53; хост вызывает ordinary `sharedCaller` 5 раз (acquire-denied,
  360, `-21`, `-11`, пост-отказный 360), `mutableCaller` 4 раза
  (acquire-denied, `-21`, 15, `-12`), `readGuardCaller` и
  `writeGuardCaller` по одному разу. Хост-вывод (`RESULT …
  outcome=… payload=…`, `SNAPSHOT`/`OTHER_SNAPSHOT`) связывает режим
  доступа, решения acquire и guard, вход в kernel, исход и payload у
  получателя в одном процессе на тех же адресах буферов.

## 1. Сгенерированные артефакты

Из образца сгенерировано (runner exit 0, `logs/build-compiler.log`,
`logs/build-opt-verify.log`, `logs/build-llc.log`):

- LLVM IR `build/lendbuf.ll` (sha256
  `c27c42e886ee0b473942c80d0afd9e7f2a971209ae86f20b80a8ccf9bcaca972`,
  target `x86_64-pc-linux-gnu`, `opt -passes=verify` exit 0): guard call
  sites acquire_shared 1, acquire_mutable 1, release 1, check_read **5**
  (sharedRead loop + mutableAdd loop + mutableAdd возврат-элемент0 +
  sharedWriteAttempt value-read + readWrongBuf loop), check_write 2
  (mutableAdd loop + sharedWriteAttempt loop); ровно по одному
  `lend_trace_kernel_*` call при входе в каждый из четырёх kernel до
  первой guard-проверки. Все четыре lend-kernel несут трейлинг
  `i32* %kernel_outcome`: `store i32 0` при входе (до guard-check),
  deny-блоки пишут `2` перед `ret i32 -11` (read) и `3` перед
  `ret i32 -12` (write); в `readWrongBuf`/`sharedWriteAttempt`
  guard-check предшествует вычислению адреса элемента (`inttoptr`).
  Литерала `-21` в IR нет.
- `build/generated/LendGenerated.cs` (sha256
  `8d9dba50ac648f1c8e7b13841b6e61248d7e346504fa678a68380a1fcf20a202`):
  семь ordinary `Native_*` P/Invoke (Cdecl), четыре lend-kernel — с
  трейлинг `out int kernelOutcome`; сигнатуры `sharedCaller(long buf,
  int len, out int outcome)`, `mutableCaller(long buf, int len, int delta,
  out int outcome)`, `writeGuardCaller(long buf, int len, int delta, out
  int outcome)`, `readGuardCaller(long buf, long otherBuf, int len, out
  int outcome)`. Каждый lend caller: `LINK_ENTER` → acquire →
  `LINK_ACQUIRE token=`; при `token==0` — `outcome = 1;`,
  `LINK_REFUSAL … outcome=1 payload=0 kernelLaunched=false
  tokenReleased=false`, `return 0` (dummy) **до** `try`; при успешном
  токене — `LINK_KERNEL_ENTER` → kernel c `out int kernelOutcome` →
  `LINK_KERNEL_RETURN … result=… kernelOutcome=…` →
  `if (kernelOutcome != 0) { outcome = kernelOutcome; LINK_GUARD_DENIED …
  outcome=… payload=0; return 0; }` → `outcome = 0; return result;`;
  `Native_releaseLend(token)` — только в `finally` (ровно один вызов на
  caller). Probe-форвардеры (`probeRead`/`probeWrite`) передают и
  игнорируют `kernelOutcome` (`ignoredKernelOutcome`), возвращая payload
  как раньше, но они не ordinary lend callers и в guard-сценарий не
  входят. Литерала `-21` и сравнений payload (`result ==`/`result !=`) в
  generated C# нет; ветви зависят только от `token==0` и
  `kernelOutcome!=0` в сорсе и в IL (verifier §3).
- `build/lendbuf-capability.json` (sha256
  `102e9780d2e045b49dddd4a3cef693752120e989795ee9b635b416472705b166`):
  `sharedCaller` = `@lend(shared)` → `sharedRead`, `mutableCaller` =
  `@lend(mutable)` → `mutableAdd`, `writeGuardCaller` =
  `@lend(shared)` → `sharedWriteAttempt`, `readGuardCaller` =
  `@lend(shared)` → `readWrongBuf`; kernel-internal deny-коды read
  `-11` / write `-12`; `lend_outcome_codes = {success: 0,
  acquire_denied: 1, read_denied: 2, write_denied: 3}`,
  `kernel_outcome_codes = {success: 0, read_denied: 2, write_denied: 3}`
  и текстовый `lend_outcome_contract` (acquire-ветвь по токену до kernel,
  guard-ветвь по kernelOutcome после kernel, payload никогда не
  сравнивается, dummy 0 бессмысленна при любом отказе, успешные
  `-11`/`-12` доставляются с `outcome=0`), плюс
  `kernel_trace_call_sites` по одному на каждый из четырёх kernel.
- `build/kernel.o` (sha256
  `60ad6e0dbaf0171b5ea547e10f434a8ea0d2e0fd674fe9b3342aba26ab983cf4`):
  `nm -u` — ровно `lend_acquire_shared/lend_acquire_mutable/lend_release/
  lend_check_read/lend_check_write` и четыре
  `lend_trace_kernel_*`. `build/liblendbuf.so` (sha256
  `dcce26b318f900a417f628494ebf960cad61015be7125f0734dc7c40c539f885`)
  экспортирует четыре ядра и guard/trace.

## 2. Guard и kernel-трассы

Guard (неизменённый файл шагов 46/53): mutable-acquire при любом активном
borrow на том же буфере отказывает событием
`LEND_DENY_ACQUIRE mode=mutable … reason=borrow-active` и возвращает 0;
shared-acquire при активном mutable — `… mode=shared …
reason=mutable-active`, возвращает 0; `lend_check_write` при shared-токене
отказывает `LEND_DENY_WRITE … reason=shared-token` и возвращает 0;
`lend_check_read` при чужом буфере отказывает `LEND_DENY_READ …
reason=buf-mismatch` и возвращает 0. Generated IR вызывает check перед
каждым доступом и на отказе уходит в deny-блок, не вычисляя адрес
элемента: отклонённый доступ не выполняется по построению IR, что
подтверждается снимками обоих буферов (§4) и порядком в IR (§1). Токены
не переиспользуются в процессе; сценарий single-threaded.
`kernel_trace.c` — только sink трасс, guard-логику не меняет.

## 3. Исполненные метаданные

Инспектор по исполненным сборкам (`logs/inspector-generated.log`,
`logs/inspector-host.log`, exit 0): все семь `Native_*` —
`PInvokeImpl rva=0`, `UnmanagedCallConvAttribute` + reflection
`DllImportAttribute`, `suppress-typeref-count=0` в обеих сборках; у хоста
собственных `Native_*` нет. Generated/host/sample не содержат
`SuppressGCTransition`. IL-дампы (`logs/il-inspect-generated.log`,
`logs/il-inspect-host.log`): в сегментах всех четырёх ordinary callers
порядок refusal-трассы < kernel-enter-трассы < guard-denied-трассы,
присутствует `out` параметр `outcome` (byref), release присутствует во
всех caller; verifier дополнительно проверяет отсутствие `-21` load в
сегменте `sharedCaller`.

## 4. Runtime-сценарии (runs/run1.log и run2.log, идентичные траектории)

Хост: `Marshal.AllocHGlobal(32)` × два буфера; основной паттерны владельца:
A = `[10,20,30,40,50,60,70,80]` (сумма 360), B = `[-21,0,0,0,0,0,0,0]`
(сумма `-21`), C11 = `[-11,0,…]` (сумма `-11`), M12src = `[-17,0,…]`;
другой буфер Other = `[99,98,97,96,95,94,93,92]` (сумма 764) на всём
протяжении неизменен. В каждом прогоне ровно два адреса буферов во всех
snapshot-событиях владельца и guard/kernel-событиях (адреса между
процессами различаются — ASLR; нормализованные траектории run1/run2
совпадают, включая десятичный `otherBuf=` в LINK-трассах); host CHECK
43/43 PASS, `RUN_OK`, exit 0.

- **Shared/mutable acquire-denied и успехи шага 53 сохранены дословно по
  траектории** (токены 1–6): удержанный mutable-токен 1 → ordinary
  `sharedCaller` `outcome=1 payload=0` до входа в kernel, снимок равен A,
  тот же токен жив (zero-delta `probeWrite == 10`); тот же `sharedCaller`
  → `outcome=0 payload=360`, затем на паттерне B `outcome=0 payload=-21`;
  удержанный shared-токен 4 → ordinary `mutableCaller(delta=100)`
  `outcome=1` до kernel, снимок равен B, тот же shared читает `-21`;
  `mutableCaller(delta=-31)` → `outcome=0 payload=-21` со снимком A−31 на
  месте; `mutableCaller(delta=5)` → `outcome=0 payload=15`, снимок A+5.
- **Успешный `-11` как данные (105-LEND-GUARD-2).** Паттерн
  C11 = `[-11,0,0,0,0,0,0,0]`: тот же ordinary `sharedCaller` →
  `RESULT shared_success_m11 outcome=0 payload=-11`
  (`LINK_KERNEL_RETURN … result=-11 kernelOutcome=0`, ровно один вход в
  kernel на вызов); снимок равен C11.
- **Успешный `-12` как данные (105-LEND-GUARD-2).** Паттерн
  M12src = `[-17,0,…]`, `mutableCaller(delta=5)` → элемент 0 после
  обновления на месте равен `-12`: `RESULT mutable_success_m12 outcome=0
  payload=-12` (`result=-12 kernelOutcome=0`); снимок владельца
  `[-12,5,5,5,5,5,5,5]` по тому же адресу.
- **Read-guard отказ после успешного acquire (105-LEND-GUARD-1/3).**
  Основной буфер перезаполнен A, другой — Other: ordinary
  `readGuardCaller(main, other, 8)` →
  `LINK_ENTER caller=readGuardCaller` → guard `LEND_OPEN mode=shared
  token=9` на основном буфере (acquire успешен) →
  `LINK_KERNEL_ENTER target=readWrongBuf` → `KERNEL_ENTER readWrongBuf
  buf=<main> otherBuf=<other> token=9` → guard `LEND_DENY_READ
  buf=<other> token=9 reason=buf-mismatch` →
  `LINK_KERNEL_RETURN … result=-11 kernelOutcome=2` →
  `LINK_GUARD_DENIED … kernelOutcome=2 outcome=2 payload=0` →
  `RESULT read_guard_denied outcome=2 payload=0`; токен 9 освобождён
  ровно один раз в `finally` (`LEND_CLOSE token=9` после denied-события).
  Снимки после вызова: основной равен A, другой равен Other — чтение не
  выполнено. В интервале вызова нет ни `LEND_DENY_WRITE`, ни
  `LEND_DENY_ACQUIRE`: отказ — именно read guard после успешного acquire
  и входа в kernel, а не недопуск к kernel и не прямой probe (хост токен
  не передавал и kernel не вызывал).
- **Write-guard отказ после успешного acquire (105-LEND-GUARD-1/3).**
  Тот же основной буфер A: ordinary `writeGuardCaller` →
  `LEND_OPEN mode=shared token=10` (acquire успешен) →
  `KERNEL_ENTER sharedWriteAttempt token=10 delta=7` → guard
  `LEND_DENY_WRITE buf=<main> token=10 reason=shared-token` →
  `LINK_KERNEL_RETURN … result=-12 kernelOutcome=3` →
  `LINK_GUARD_DENIED … kernelOutcome=3 outcome=3 payload=0` →
  `RESULT write_guard_denied outcome=3 payload=0`; токен 10 освобождён
  ровно один раз. Снимок после вызова равен A (элемент 0 по-прежнему 10,
  не 17 — запись не выполнена; write check предшествует вычислению
  значения, read внутри value-выражения не выполнялся). В интервале нет
  ни `LEND_DENY_READ`, ни `LEND_DENY_ACQUIRE`.
- **Жизненный цикл.** Opens/closes ровно: mutable 1, shared 2, shared 3,
  shared 4, mutable 5, mutable 6, shared 7, mutable 8, shared 9, shared
  10, shared 11 — одиннадцать выдач ordinary callers/probe-контролей,
  каждая закрыта ровно один раз (ordinary callers — в `finally`, включая
  оба guard-denied вызова); ровно четыре guard deny на прогон (2 acquire
  + 1 read buf-mismatch + 1 write shared-token), deny release нет;
  `LINK_RELEASE` с `token=0` нет. После reuse `0xDEADBEEF` владелец
  освобождает основной буфер (`OWNER_FREED`), затем другой (`OTHER_FREED`
  — последнее событие перед `RUN_OK`); доступов после free нет. После
  обоих guard-отказов тот же ordinary `sharedCaller` на A даёт
  `outcome=0 payload=360` (scope корректно закрыт повторно).
- Usage-негатив: аргумент хосту → exit 2 (`runs/run-usage.log`).
  Неподдержанные пробы компилятора 4/4 exit 1 без выходов
  (`logs/probe-u-*.log`).

Различающие пары у получателя (одно число — два исхода, разница только в
каналах): `shared_success_m11 outcome=0 payload=-11` vs
`read_guard_denied outcome=2 payload=0` при одинаковом kernel-internal
`result=-11` (`kernelOutcome=0` против `2`); симметрично
`mutable_success_m12 outcome=0 payload=-12` vs
`write_guard_denied outcome=3 payload=0` при `result=-12`
(`kernelOutcome=0` против `3`). Числовое совпадение само по себе исход не
определяет: payload-сравнений в generated коде нет (§1).

## 5. Доказано выполнением vs не заявляется

Доказано на упражнённом сценарии: ordinary call → entry-traces → guard
acquire (ABI) → при несовместимом borrow ветвь acquire-отказа caller
(`outcome=1`, dummy payload `0`) без kernel-запуска; при действительном
borrow тот же ordinary caller запускает kernel ровно один раз и
доставляет вычисленный payload как успех (`outcome=0`), включая прежние
конфликтные `-11` (shared-сумма) и `-12` (mutable элемент 0) в этом шаге;
read-guard и write-guard отказы **после** успешного acquire и входа в
kernel доставляются хосту теми же ordinary callers как `outcome=2`/`3`
через отдельный kernel-outcome канал, при этом guard отклоняет доступ до
чтения/записи (IR-порядок check раньше вычисления адреса; снимки обоих
буферов неизменны), а приобретённый токен освобождается ровно один раз
после последнего использования. Независимость всех четырёх исходов от
payload опирается на представление (generated сорс/IL: ветви только по
токену и по `kernelOutcome`, ни одного сравнения payload и ни одного
sentinel-литерала в generated/IR) плюс упражнённые payloads
`360`/`15`/`-21`/`-11`/`-12` при `outcome=0` и dummy `0` при `outcome`
`1`/`2`/`3`; перебор всего диапазона `Int` не выполнялся и не нужен для
этого вывода — различение по построению.

Не заявляются и не засчитываются (по PLAN шага 54): async retired-token
discrimination, containment других исключений, статическое
владение/borrow-checker (токен — значение guard-таблицы), concurrent
ABA, cleanup под forced GC, обращение к освобождённой памяти (проверяется
guard до запрещённого доступа, буферы живы на всём протяжении). Сценарий
однопоточный; проверяются перекрывающиеся сроки жизни заимствований и
нарушения границ внутри scope, не гонка. ABI несёт только i64-адреса и
i32 token/len/delta: managed-ссылок через границу нет; память стабильная
unmanaged (`AllocHGlobal`), pinning не нужен и не заявляется.

## 6. Сохранённые неудачи

- `logs/first-failed/verify1.log` (sha256
  `8b4bc76503a3513410d9d7156bff04fb25686fa7a923d7bda78e87a06a512f3f`):
  первый verifier — 179 PASS / 4 FAIL при `RESULT=FAIL checks=183`;
  все 4 отказа — ошибка самого verifier (подсчёт пар `-11`/`-12`
  включал строку `LINK_GUARD_DENIED`, где те же `result=`/`kernelOutcome=`
  повторяются в пояснении отказа; успешный и отказанный `result` при этом
  различались корректно). Кандидат при этом не менялся; runner прошёл с
  первого запуска (`FAILURES=[]`), исправлена только проверка пар в
  `verify54.py` (подсчёт только по строкам `LINK_KERNEL_RETURN`),
  повторный verifier — 183/183 PASS.
- Других неудачных прогонов нет: compiler/probes/opt/llc/gcc/builds/
  inspector/IL/run1/run2/usage — все ожидаемые exit с первого запуска.

## 7. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  для извлечённых `opt`/`llc`/`llvm-config` (как записано в runner env;
  rpath собственных бинарников не требуется); существующий .NET SDK
  10.0.401, gcc 11.4.0, target `x86_64-pc-linux-gnu`; версии и argv каждого
  действия — в `logs/env-*.log` и шапках логов (exit каждого зафиксирован).
  Без provisioning, загрузок и `sudo`.
- Context7 (`/dotnet/runtime`, out-параметры: присваиваются на всех путях;
  `out int` в P/Invoke маршалится как `int*`) консультировался до
  изменения ABI outcome/out-API; codegraph (семантический поиск по C#,
  `csharp`) консультировался первым — изолированный код шага не в индексе,
  семантика установлена компилятором + inspector + IL + исполнением.
- Backward-compatible: изменения только в изолированном прототипе шага 54
  и свидетельствах; артефакты #104 и принятых шагов 26–53 не изменены
  (verifier пинит observation/sample/compiler предшественников, guard
  байт-в-байт равен шагам 46/53); per-step compat vs HEAD и cumulative vs
  task-start `a35bd10c25993937e578e981adc92c2c908fc7a4` PASS, только
  `.pdca/` (`logs/compat-step54.log`, `logs/task-start-compat-step54.log`);
  baseline task-start как в плане (`make verify-frontend` exit 0, 32
  passed — не full gate).
- Воспроизведение: `python3 .pdca/issue-104-105/rv1/step54/run_step54.py`
  (exit 0, `FAILURES=[]`), затем `collect_compat54.py` (exit 0) и
  `verify54.py` (183/183 PASS, exit 0, `logs/verify-step54.log` sha256
  `0988b0759551c9710127444801df9cdd3eaaddf35e6c77cb1feea460b802c993`).
