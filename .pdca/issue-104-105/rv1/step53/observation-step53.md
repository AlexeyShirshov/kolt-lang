# Observation — Step 53: однозначный lend-контракт возврата — acquire-denied отделён от успешного `Int`, включая вычисленный `-21` (#105, срез 105-S3)

Статус документа: DO-свидетельство кандидата шага 53 при `N=53/r=1/n=1/3`
для независимого CHECK (`105-LEND-OUTCOME-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step53-boundary.md`
(sha256 `237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698`):
`105-LEND-OUTCOME-1` (для обоих сгенерированных из Kolt callers решение
success или acquire-denied не зависит от численного значения успешного
`Int`; `-21` не исключается из допустимых данных),
`105-LEND-OUTCOME-2` (при действительном shared или mutable borrow
соответствующий kernel выполняется и доставляет вычисленный `-21` как
успех в этом шаге; при несовместимом заимствовании те же обычные callers
доставляют acquire-denied до входа в kernel),
`105-LEND-OUTCOME-3` (shared не пишет, mutable обновляет исходный буфер на
месте; отказ не освобождает чужое действующее заимствование и не выдаёт
новое; фактически приобретённые ресурсы освобождаются однократно).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `1b1ce0c765e951dd3af8ae78e82e29e76efbcece`; шаг 52 закрыт и
не переоткрывается; принят двухканальный исход синхронного mixed call
(outcome отдельным каналом от Int payload на обеих границах, успешные
`-2147483647`/`-2147483648` как данные) — но не для lend. Шаги 50–51
исполнили обе ветви acquire-denied обычных lend callers (`mutableCaller`
под shared borrow; `sharedCaller` под mutable borrow), но возврат `-21`
там был sentinel самого caller, а успешный результат `-21` не показан:
kernel-результаты были `8` (mutable count) и `360` (shared sum). На шаге
53 тот же класс неоднозначности закрывается разделением каналов на
generated lend-границе, а успешный `-21` получается исполнением в этом
шаге на обоих callers. Полный #105 остаётся открытым.

## 0. Выбранное выражение сценария (выбор DO внутри плана)

- Контракт исхода (представление выбирает DO по PLAN): каждый
  сгенерированный `@lend` caller возвращает `Int` payload и присваивает
  отдельный `out int outcome` на каждом пути: `0` = success, `1` =
  acquire-denied. Payload значим только при `outcome=0`; при отказе
  возвращается dummy `0`, который получатель обязан игнорировать, а отказ
  несёт только outcome-канал. Ветвление в generated caller — только по
  acquire-токену (эквивалентно outcome-каналу до входа в kernel); payload
  нигде не сравнивается с кодом или sentinel, и никакое значение `Int`
  (включая `-21`) не исключено из успеха. Это тот же двухканальный приём,
  что принят на шаге 52 для синхронного callback/final return, перенесённый
  на lend caller-границу; Kolt-образец сохраняет формы `Int`-возврата,
  generated managed-граница несёт outcome отдельным каналом (как на шаге 52).
- Образец `samples/lendoutcome.kolt` (sha256
  `b75ebe16930037a4efc7abb2dc4cc5448896f38edd6fe5baeaf66df8ec1fee4c`) —
  преемник принятого образца шага 46/50/51 (`65d80c0d…`): все декларации,
  probe-форвардеры и `sharedRead` (сумма) без изменений; единственное
  изменение — `mutableAdd` после цикла обновления возвращает
  `readU32(buf, 0, token)` (элемент 0 уже обновлённого буфера) вместо
  счётчика `i`: прежний возврат `len` не может дать вычисленный `-21` ни
  при каких данных, а элемент 0 — вычисляемая kernel-данная, зависящая от
  входного буфера и delta. Упражняемый сценарий всегда `len=8` (≥1);
  общий случай `len=0` в этом срезе не заявляется.
- Компилятор `compiler/kolt_lend_outcome.py` (sha256
  `35fbfaf444a3613b0967d5b038d86478ac3866ced43a6174ae4a2757fd93f5e2`;
  преемник принятого `compiler/kolt_reverse.py` шага 51): lend-подмножество,
  guard-проверки и kernel deny-коды (`-11` read / `-12` write) без
  изменений; трассы generated `@lend` caller
  (`LINK_ENTER/LINK_ACQUIRE/LINK_REFUSAL/LINK_KERNEL_ENTER/
  LINK_KERNEL_RETURN/LINK_RELEASE`, как на шагах 50–51) сохранены с
  добавлением outcome/payload в события отказа и успеха; добавлены только
  outcome-присваивания и новая сигнатура ordinary callers. Прежняя ветвь
  `return -21` удалена полностью.
- Guard `guard/lendguard.c` байт-в-байт неизменён от шага 46
  (sha256 `4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806`);
  `guard/kernel_trace.c` — принятая трасса шага 51 (sha256
  `13be0fcad4c4b0eb887ca970837f11d161ba5b50a3983b61b8094bd5da66791c`),
  без изменений.
- Хост (`host/Program.cs` sha256
  `5e92064b0f7870a281a9b34d4741ecf734b8b6fd48e013f3a1c067c86070d14f`) —
  только владелец буфера и вызывающий generated-обёрток: один
  `AllocHGlobal` буфер, переполнение владельцем между фазами только при
  отсутствии активного borrow. Конфликтующие borrow удерживаются хостом
  (`probeAcquireMutable` / `probeAcquireShared`) исключительно как способ
  держать scope живым; сам конфликтующий acquire происходит внутри
  ordinary caller (хост вызывает каждый ordinary caller ровно 3 раза:
  отказ, обычный успех, успех `-21`). Живость удержанного borrow после
  отказа доказывается тем же токеном: zero-delta mutable probe write
  (возвращает элемент 0, значения не меняет) для mutable; shared probe
  read для shared. Хост-вывод (`RESULT … outcome=… payload=…`) связывает
  режим доступа, решение acquire, вход в kernel, исход и payload у
  получателя в одном процессе на одном адресе буфера.

## 1. Сгенерированные артефакты

Из образца сгенерировано (runner exit 0, `logs/build-compiler.log`,
`logs/build-opt-verify.log`, `logs/build-llc.log`):

- LLVM IR `build/lendbuf.ll` (sha256
  `9963725a4e228ca77b4b8260e34ec4c16e5bb77ef903ea3dd6783fa48eb0d7ba`,
  target `x86_64-pc-linux-gnu`, `opt -passes=verify` exit 0): guard call
  sites acquire_shared 1, acquire_mutable 1, release 1, check_read **3**
  (sharedRead loop + mutableAdd loop + mutableAdd возврат-элемент0),
  check_write 1; ровно по одному
  `call void @lend_trace_kernel_shared(i64 %buf, i32 %token)` при входе в
  `sharedRead` (до guard read-check) и
  `call void @lend_trace_kernel_mutable(i64 %buf, i32 %token, i32 %delta)`
  при входе в `mutableAdd`. Литерала `-21` в IR нет (kernel deny-блоки
  возвращают только `-11`/`-12`).
- `build/generated/LendGenerated.cs` (sha256
  `e71cf739c722015fa14c31fa344b908441b71c049cd8901f19fa83b05b01b334`):
  сигнатуры `sharedCaller(long buf, int len, out int outcome)` и
  `mutableCaller(long buf, int len, int delta, out int outcome)`; оба
  caller исполняют `LINK_ENTER` → acquire → `LINK_ACQUIRE token=`; при
  `token==0` — `outcome = 1;`, `LINK_REFUSAL … outcome=1 payload=0
  kernelLaunched=false tokenReleased=false`, `return 0` (dummy) **до**
  `try`; kernel (`LINK_KERNEL_ENTER` → `Native_*` →
  `LINK_KERNEL_RETURN … result=… outcome=0`) достижим только после
  успешного токена, `outcome = 0;` перед `return result;`;
  `Native_releaseLend(token)` — только в `finally` (ровно один вызов на
  caller). Литерала `-21` и сравнений payload (`result ==`/`result !=`)
  в generated C# нет; ветвь отказа зависит только от `token==0` в сорсе
  и в IL (verifier §7).
- `build/lendbuf-capability.json` (sha256
  `10750069531a5c376433d06992a75732022989d3329786031e5551b3a2056e9e`):
  `sharedCaller` = `@lend(shared)` → `sharedRead`,
  `mutableCaller` = `@lend(mutable)` → `mutableAdd`, kernel deny-коды
  read `-11` / write `-12` (managed payload sentinel отсутствует),
  `lend_outcome_codes = {success: 0, acquire_denied: 1}` и текстовый
  `lend_outcome_contract` (branch basis token/outcome only, payload never
  compared, dummy 0 meaningless, no successful Int excluded), плюс
  `kernel_trace_call_sites = {lend_trace_kernel_mutable: 1,
  lend_trace_kernel_shared: 1}`.
- `build/kernel.o` (sha256
  `0522eab27d198f519fc4273403d31b61d324fe6703c655f0b855206cdd2ca94c`):
  `nm -u` — ровно `lend_acquire_shared/lend_acquire_mutable/lend_release/
  lend_check_read/lend_check_write/lend_trace_kernel_mutable/
  lend_trace_kernel_shared`. `build/liblendbuf.so` (sha256
  `d70be8dead6044b259601b7b58e123c61a7f4c9cc28db54e21bcd952be220fb2`)
  экспортирует ядра и guard/trace.

## 2. Guard и kernel-трассы

Guard (неизменённый файл шага 46): mutable-acquire при любом активном
borrow на том же буфере отказывает событием
`LEND_DENY_ACQUIRE mode=mutable … reason=borrow-active` и возвращает 0;
shared-acquire при активном mutable — `… mode=shared …
reason=mutable-active`, возвращает 0; токены не переиспользуются в
процессе; сценарий single-threaded. Вызов guard через ABI (acquire внутри
ordinary caller) — не вход в kernel: вход в kernel наблюдаем отдельно как
`KERNEL_ENTER sharedRead/mutableAdd` из IR и `LINK_KERNEL_ENTER
caller=… target=…` из generated caller. Kernel deny-коды `-11`/`-12`
внутри native kernel (read/write check после входа) outcome-контрактом
шага 53 не затрагиваются и этим шагом не заявляются (см. §5).
`kernel_trace.c` — только sink трасс, guard-логику не меняет.

## 3. Исполненные метаданные

Инспектор по исполненным сборкам (`logs/inspector-generated.log`,
`logs/inspector-host.log`, exit 0): все пять `Native_*` —
`PInvokeImpl rva=0`, `UnmanagedCallConvAttribute` + reflection
`DllImportAttribute`, `suppress-typeref-count=0` в обеих сборках; у хоста
собственных `Native_*` нет. Generated/host/sample не содержат
`SuppressGCTransition`. IL-дампы (`logs/il-inspect-generated.log`,
`logs/il-inspect-host.log`): в сегментах обоих ordinary callers
refusal-трасса предшествует kernel-enter-трассе, присутствует `out`
параметр `outcome` (byref), release присутствует в обоих caller;
verifier дополнительно проверяет отсутствие `-21` load в сегменте
`sharedCaller`.

## 4. Runtime-сценарии (runs/run1.log и run2.log, идентичные траектории)

Хост: `Marshal.AllocHGlobal(32)`; паттерны владельца: A =
`[10,20,30,40,50,60,70,80]` (сумма 360) и B = `[-21,0,0,0,0,0,0,0]`
(сумма `-21`). В каждом прогоне один адрес буфера во всех
snapshot-событиях владельца и во всех guard/kernel-событиях (регистр hex
различается — verifier нормализует); адреса между процессами различаются
(ASLR), нормализованные траектории run1/run2 совпадают; host CHECK 27/27
PASS, `RUN_OK`, exit 0.

- **Shared acquire-denied (105-LEND-OUTCOME-2, отказ).** При удержанном
  mutable-токене 1 на том же адресе: `LINK_ENTER caller=sharedCaller`
  → guard `LEND_DENY_ACQUIRE mode=shared reason=mutable-active` →
  `LINK_ACQUIRE token=0` → `outcome=1` →
  `LINK_REFUSAL … outcome=1 payload=0 kernelLaunched=false
  tokenReleased=false` → `RESULT shared_caller_denied outcome=1
  payload=0`. В интервале удержанного mutable scope нет ни
  `KERNEL_ENTER sharedRead`, ни `LINK_KERNEL_ENTER caller=sharedCaller`,
  ни открытия shared-токена; снимок после попытки байт-в-байт равен A.
  Тот же mutable-токен после отказа: zero-delta `probeWrite` возвращает
  `10` (элемент 0 паттерна A; единственный `KERNEL_ENTER mutableAdd
  token=1 delta=0`) — borrow жив и по-прежнему mutable, снимок неизменен;
  штатное закрытие `probeRelease(tokM)==1` ровно один раз.
- **Shared успехи (105-LEND-OUTCOME-1/2/3).** Тот же ordinary
  `sharedCaller` после закрытия: `RESULT shared_caller_after_close
  outcome=0 payload=360` (сумма A; снимок равен A — shared не пишет).
  После переполнения B владельцем: `RESULT shared_success_m21 outcome=0
  payload=-21` — вычисленная сумма B доставлена как успешные данные
  (не отказ: outcome отделён каналом, kernel-entry ровно один на вызов,
  `LINK_KERNEL_RETURN result=-21 outcome=0`); снимок равен B.
- **Mutable acquire-denied (105-LEND-OUTCOME-2, отказ).** При удержанном
  shared-токене 4 на B: `LINK_ENTER caller=mutableCaller delta=100` →
  guard `LEND_DENY_ACQUIRE mode=mutable reason=borrow-active` →
  `LINK_REFUSAL … outcome=1 payload=0 kernelLaunched=false
  tokenReleased=false` → `RESULT mutable_caller_denied outcome=1
  payload=0`. В интервале удержанного shared scope нет ни
  `KERNEL_ENTER mutableAdd`, ни `LINK_KERNEL_ENTER
  caller=mutableCaller`, ни открытия mutable-токена; снимок равен B.
  Тот же shared-токен после отказа: `probeRead` возвращает `-21` (сумма
  B) — borrow жив; штатное закрытие ровно один раз.
- **Mutable успехи (105-LEND-OUTCOME-1/2/3).** После переполнения A:
  `mutableCaller(delta=-31)` → `RESULT mutable_success_m21 outcome=0
  payload=-21` (элемент 0 после обновления буфера на месте;
  `LINK_KERNEL_RETURN result=-21 outcome=0`); снимок владельца по тому же
  адресу `[-21,-11,-1,9,19,29,39,49]` (A−31 — обновление на месте, не
  копия: ядро буфер не возвращает). Обычный контроль:
  `mutableCaller(delta=5)` → `outcome=0 payload=15`, снимок A+5
  `[15,25,35,45,55,65,75,85]`.
- **Жизненный цикл.** Opens/closes ровно: mutable 1, shared 2, shared 3,
  shared 4, mutable 5, mutable 6 (3 из них — выданные ordinary callers,
  освобождены ровно по одному разу в `finally`); ровно два guard deny на
  прогон (сами acquire); deny read/write/release нет; `LINK_RELEASE` с
  `token=0` нет — невыданные токены не освобождаются; отказ не закрывает
  чужое действующее borrow (первый `LEND_CLOSE` — штатное закрытие
  удержанного токена после liveness-пробы) и не выдаёт новое (в интервалах
  удержанных scope нет `LEND_OPEN` конфликтующего режима). После reuse
  `0xDEADBEEF` владелец освобождает буфер последним событием
  `OWNER_FREED`; доступов после free нет.
- Usage-негатив: аргумент хосту → exit 2 (`runs/run-usage.log`).
  Неподдержанные пробы компилятора 4/4 exit 1 без выходов
  (`logs/probe-u-*.log`).

Различающая пара у получателя: `shared_success_m21 outcome=0 payload=-21`
vs `shared_caller_denied outcome=1 payload=0` (и симметрично для mutable)
— одинаковое числовое значение полезной нагрузки `-21` как данных и
реальный отказ различаются outcome-каналом при неизменном payload-правиле
«payload значим только при outcome=0», а не сравнением с sentinel.

## 5. Доказано выполнением vs не заявляется

Доказано на упражнённом сценарии: ordinary call → entry-traces → guard
acquire (ABI) → при несовместимом borrow ветвь отказа самого caller
(`outcome=1`, dummy payload `0`) без kernel-запуска, без выдачи токена,
без изменения буфера и без освобождения чужого borrow; при действительном
borrow тот же ordinary caller запускает kernel ровно один раз и
доставляет вычисленный `-21` как успех (`outcome=0`) на обоих caller в
этом шаге (shared — сумма B; mutable — элемент 0 после delta `−31`),
shared при этом не пишет, mutable обновляет исходный буфер на месте;
release — exactly-once для выданных токенов и отсутствует для невыданных.
Независимость решения от payload опирается на представление (generated
сорс/IL: ветвь только по токену, присваивания outcome на обоих путях,
ни одного сравнения payload и ни одного `-21` sentinel в generated/IR)
плюс упражнённые payloads `360`/`15`/`10`/`-21` на успехе при `outcome=0`
и dummy `0` при `outcome=1`; перебор всего диапазона `Int` не выполнялся и
не нужен для этого вывода — различение по построению.

Не заявляются и не засчитываются (по PLAN шага 53): различимость других
кодов отказа lend guard (`-11`/`-12` — kernel-internal deny после входа;
outcome-контракт их не меняет, разделяющая способность acquire-outcome к
ним не переносится), async outcome / retired-token discrimination,
containment других исключений, статическое владение/borrow-checker (токен
— значение guard-таблицы), concurrent ABA, cleanup под forced GC.
Сценарий однопоточный; проверяются перекрывающиеся сроки жизни
заимствований, не гонка. ABI несёт только i64-адрес и i32
token/len/delta: managed-ссылок через границу нет; память стабильная
unmanaged (`AllocHGlobal`), pinning не нужен и не заявляется.

## 6. Сохранённые неудачи

- `logs/first-failed/verify1.log` (sha256
  `2e9a5a6e68ce0fddbedcc6ba01b7ddcae5bf82ac49210e95e409820eac1d0027`):
  первый verifier — 113 PASS / 3 FAIL при `RESULT=FAIL checks=116`;
  все 3 отказа — ошибки самого verifier (ожидаемый порядок сорса:
  `outcome = 1;` стоит перед refusal-трассой, а не после; нормализация
  траекторий не исключала строку `exit=… utc_end=…` с меткой времени).
  Кандидат при этом не менялся; runner прошёл с первого запуска
  (`FAILURES=[]`), исправлены только две проверки `verify53.py`,
  повторный verifier — 116/116 PASS. Диагностический скрипт траекторий:
  `diag_traj53.py`.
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
- Context7 (`/dotnet/runtime`, C# `out`-параметр Try-паттерн: out
  присваивается на всех путях, включая отказ) консультировался до
  изменения ABI outcome/out-API; codegraph (семантический поиск по C#,
  `csharp`) консультировался первым — изолированный код шага не в индексе,
  семантика установлена компилятором + inspector + IL + исполнением.
- Backward-compatible: изменения только в изолированном прототипе шага 53
  и свидетельствах; артефакты #104 и принятых шагов 26–52 не изменены
  (verifier пинит observation/sample/compiler/guard предшественников);
  per-step compat vs HEAD и cumulative vs task-start
  `a35bd10c25993937e578e981adc92c2c908fc7a4` PASS, только `.pdca/`
  (`logs/compat-step53.log`, `logs/task-start-compat-step53.log`); baseline
  task-start как в плане (`make verify-frontend` exit 0, 32 passed — не
  full gate).
- Воспроизведение: `python3 .pdca/issue-104-105/rv1/step53/run_step53.py`
  (exit 0, `FAILURES=[]`), затем `collect_compat53.py` (exit 0) и
  `verify53.py` (116/116 PASS, exit 0, `logs/verify-step53.log` sha256
  `201ce0b7fc1dcbcfd4d30ba2dc51535a0b137c57bc85c3316458fd059089bab6`).
