# Observation — Step 46: scoped `lend` / `lend mutable` над стабильным unmanaged buffer (#105, срез 105-S3)

Статус документа: DO-свидетельство кандидата шага 46 при `N=46/r=1/n=1/3`
для независимого CHECK (`105-LEND-1..3`); вердикт не выносится.

Критерии — `.pdca/issue-104-105/rv1/plan-step46-boundary.md`
(sha256 `a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf`):
`105-LEND-1` (shared-сценарий читает исходный буфер в пределах scope, не
меняя его; shared-доступ не даёт права записи/mutable-доступа;
свидетельство границы доступа, а не отсутствие видимого конфликта),
`105-LEND-2` (mutable-сценарий исключителен в пределах scope;
сгенерированный код меняет данные на месте; владелец после завершения
видит ожидаемые изменения в том же буфере; несовместимый доступ не
допускается; события/идентичность storage/значения отличают запись от
копии или возврата результата без записи), `105-LEND-3` (заимствование
не передаёт владение и не сохраняет доступ после scope; после
последнего использования владелец может переиспользовать/освободить
storage; проверенные runtime-ограничения явно отделены от недоказанных
статических гарантий; проверка запрета после scope не требует доступа
к освобождённой памяти).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `3d3bd3a5c9374cef69a9064e598bd59b0e039f22`; шаг 45 закрыт и
не переоткрывается; полный #105 остаётся открытым.

## 0. Выбранное выражение контрактов (выбор DO внутри плана)

Экспериментальный синтаксис прототипа (не production-требование):

- `@lend(shared)` / `@lend(mutable)` на `@managed`-функции: компилятор
  оборачивает её единственный native-вызов в scope — acquire токена в
  generated C# до доступа, передачу токена скрытым параметром
  `token` native-ядра, release в `finally`. В Kolt-вызове токен не
  пишется: его поставляет lend-scope.
- В `@native`-телах доступ к буферу — только intrinsics
  `readU32(buf, i, token)` / `writeU32(buf, i, token, value)`;
  компилятор эмитит guard-check **перед** доступом (§2).
- Probes злоупотребления — отдельные сгенерированные
  `@managed`-форвардеры с явным токеном (`probeRead/probeWrite/
  probeAcquireShared/probeAcquireMutable/probeRelease`): misuse
  инициирует хост-лоадер, отказывает сгенерированный код. Рукописный
  хост — только владелец буфера (alloc/fill/snapshot/reuse/free) и
  вызовы generated-обёрток; ядра и caller'ы из Kolt-образца, не из хоста.

## 1. Kolt-образец и компилятор прототипа

Образец `samples/lendbuf.kolt` (sha256
`65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef`):
`@native acquireShared/acquireMutable/releaseLend` (тонкие вызовы
`LendGuard.*`), `@native sharedRead` (цикл суммирования через
`readU32`), `@native mutableAdd` (цикл `writeU32(buf,i,token,
readU32(buf,i,token)+delta)` — запись на месте через тот же указатель),
`@lend(shared) @managed sharedCaller`, `@lend(mutable) @managed
mutableCaller`, семь plain `@managed` probe-форвардеров.

Компилятор `compiler/kolt_lend.py` (sha256
`e1da337cc0b2814e187a1a6d59460a77de8c534109ebb1237c8900ff02171a77`) —
изолированный преемник формы шага 40 для этого подмножества: типы
`Ptr`→i64/long и `Int`→i32/int; native-тела — var/assign/`+=`, циклы
`while (i < len)`, Int-арифметика, native-вызовы, intrinsics выше;
managed-тело — ровно один whole-return native-вызов с форвардом
собственных параметров (для `@lend` — минус скрытый `token`).
`writeU32` проверяет право записи **до** вычисления value-аргумента,
чтобы read-modify-write не маскировал отказ записи отказом чтения
(сохранённый прогон runner2, §6). Всё за пределами подмножества —
exit 1 `unsupported[...]`, без IR и без generated source
(атомарная запись только после полной валидации). Пробы 4/4
(`logs/probe-u-*.log`): `u-await` (await), `u-unannotated`,
`u-managed-local` (локал в `@managed`), `u-arg-mismatch` (порядок
аргументов managed-форварда).

Сгенерировано из образца: LLVM IR `build/lendbuf.ll` (sha256
`198fe60868d9e2e5f968be81aadf7fdd606840bb2f386828034fa26e72601295`;
`opt -passes=verify` exit 0, target
`x86_64-pc-linux-gnu`), `build/generated/LendGenerated.cs` (sha256
`6d02a5a6a3c4b12d254ec3bacec7d9fec9d91649a7bb82ea1a3533076ef11b1c`) +
csproj, `build/lendbuf-capability.json` (12 функций; guard call sites:
acquire_shared 1, acquire_mutable 1, release 1, check_read 2,
check_write 1 — без деклараций; deny-коды read −11, write −12,
acquire-denied в managed −21).

## 2. Guard и сгенерированные проверки доступа

`guard/lendguard.c` (sha256
`4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806`) —
runtime-поддержка прототипа (не Kolt-ядро): таблица токенов одного
буфера; shared-acquire отказывается при активном mutable
(`reason=mutable-active`), mutable-acquire — при любом активном
borrow (`reason=borrow-active`); `lend_check_write` пропускает только
активный mutable-токен того же буфера (`reason=shared-token` для
shared, `reason=not-active-token` для закрытого/неизвестного);
`lend_check_read` — активный токен того же буфера (shared или mutable).
События в stderr: `LEND_OPEN/LEND_CLOSE/LEND_DENY_*` с `buf/token/mode`.
Токены выдаются последовательно и не переиспользуются в процессе;
потоков/конкурентности сценарий не утверждает (single-threaded).

В IR каждая `readU32/writeU32` эмитит вызов проверки до load/store:
deny-блок `ret i32 -11/-12` **без обращения к памяти**. `nm -u`
`build/kernel.o`: неопределённые символы — ровно пять guard-функций
(нет malloc/free). Библиотека `build/liblendbuf.so` (sha256
`a2dc62e3fbc3df203bb7dfd74945aa158bf11ccac1afc1025b05bc6f8357d5fb`)
экспортирует Kolt-ядра и guard.

## 3. Generated managed и исполненные метаданные

Generated `LendGenerated.cs`: пять extern с дословным
`[DllImport("liblendbuf.so", EntryPoint="<fn>", CallingConvention=Cdecl)]`
+ `[UnmanagedCallConv(CallConvs=[CallConvCdecl])]` (ordinary P/Invoke,
без подавления GC-перехода; `SuppressGCTransition` отсутствует в
generated/host/sample, inspector: `suppress-typeref-count=0` в обеих
сборках). `sharedCaller/mutableCaller` (IL хоста/generated):
acquire → `try { return Native_<kernel>(buf,len,token[,delta]) }`
`finally { Native_releaseLend(token) }`; acquire-отказ (токен 0) →
`return -21` без доступа (этот путь обычными caller'ами не упражняется:
они вызываются при свободном буфере; сам отказ acquire упражнён
probe-путями, §4).

Инспектор по исполненным метаданным (`logs/inspector-generated.log`,
`logs/inspector-host.log`, exit 0): все пять `Native_*` —
`PinvokeImpl rva=0`, метаданные несут `UnmanagedCallConvAttribute`,
reflection-вид восстанавливает `DllImportAttribute`; все обёртки —
managed (`pinvokeImplBit2000=False`). IL-дампы
(`logs/il-inspect-*.log`): generated-методы вызывают
acquire/release/ядра.

## 4. Runtime-сценарии (runs/run1.log и run2.log, идентичные траектории)

Хост (`host/Program.cs` sha256
`d2b7d6aa8374218e9145de0ef90efce480ffd6f285a74034cd96e3ec3e300231`) —
владелец: `Marshal.AllocHGlobal(32)`, паттерн
`[10,20,30,40,50,60,70,80]`, снимки `Marshal.ReadInt32` по тому же
адресу (`OWNER_ALLOC/SNAPSHOT addr=`). В каждом прогоне один адрес
буфера во всех snapshot-событиях владельца и во всех guard-событиях
native (`buf=0x…`, регистр различается — verifier нормализует);
адреса между процессами различаются (ASLR), траектории значений и
событий совпадают.

- **Shared (105-LEND-1).** `sharedCaller` → `LEND_OPEN shared token=1`,
  сумма 360 (значение исходной памяти: паттерн прочитан, не вычислен —
  native возвращает только скалярную сумму, буфер не возвращается),
  `LEND_CLOSE token=1`; снимок после == init байт-в-байт.
  Граница, а не отсутствие конфликта: при удержанном shared-токене 2
  `probeWrite(...,7)` → `LEND_DENY_WRITE reason=shared-token`, код −12,
  снимок неизменен; `probeRead` тем же токеном → 360 (shared чтение
  разрешено); `probeAcquireMutable` при удержанном shared → 0
  (`LEND_DENY_ACQUIRE mode=mutable reason=borrow-active`).
- **Mutable/exclusive (105-LEND-2).** При удержанном mutable-токене 3:
  `probeAcquireShared` → 0 (`reason=mutable-active`),
  `probeAcquireMutable` → 0 (`reason=borrow-active`); `probeWrite(+7)`
  тем токеном → 8 итераций, снимок владельца по тому же адресу
  `[17,27,37,47,57,67,77,87]` — запись на месте, не копия и не
  возвращённый результат (ядро не возвращает буфер; изменилась именно
  память владельца). Обычный путь: `mutableCaller(+100)` →
  `LEND_OPEN/CLOSE mutable token=4`, снимок `[117,…,187]` = init+107;
  повторный `sharedCaller` читает новую сумму 1216 из того же буфера.
- **Закрытие/переиспользование (105-LEND-3).** После `LEND_CLOSE`
  токена 2: stale `probeWrite` → −12 (`not-active-token`), stale
  `probeRead` → −11, снимок неизменен. После close токена 3: stale
  `probeWrite` → −12, снимок = init+7. Все stale-пробы идут при живом
  (не освобождённом) буфере: отказ доказан по токену до обращения к
  памяти, освобождённой памяти не требуется. Затем владелец пишет
  sentinel `0xDEADBEEF` в элемент 0 (`OWNER_REUSE … elem0=0xDEADBEEF`),
  читает его обратно и только потом `FreeHGlobal` (`OWNER_FREED`);
  после освобождения доступов нет. Итого: opens/closes
  1=shared(1), 2=shared(2), 3=mutable(3), 4=mutable(4), 5=shared(5);
  deny_write 3, deny_read 1, deny_acquire 3; host-CHECK 24/24 PASS,
  `RUN_OK`, exit 0 в обоих прогонах.
- Usage-негатив: аргумент хосту → exit 2 (`runs/run-usage.log`).

## 5. Доказанные runtime-ограничения vs недоказанные статические гарантии

Доказано выполнением (guard в сгенерированном пути): shared-токен не
пишет; mutable-токен пишет только свой буфер на месте; второй borrow,
несовместимый с активным (shared при mutable, mutable при любом),
отказывается в acquire; закрытый токен не читает и не пишет;
отказы происходят до load/store; владелец после scope видит ровно
записанные значения по тому же адресу и может переиспользовать и
освободить storage.

Не доказано и не заявляется: статическая гарантия владения (нет
borrow-checker; токен — целочисленное значение guard-таблицы, его
подделка кодом вне сгенерированных ядер не является предметом
сценария — прямой указатель в native-коде вне intrinsics guard не
остановит); защита при конкурентных потоках/ABA (сценарий
single-threaded, токены не переиспользуются в процессе, но гонки не
упражнялись); безопасность при отмене/исключениях на отказных путях;
полная eligibility-приёмка регионов; cleanup под forced GC.
Путь `return -21` в generated caller'ах не упражнялся (см. §3).
Второй одновременный shared-acquire guard разрешает по коду, но
сценарием не упражнялся и не заявляется.

ABI несёт только i64-адрес и i32 token/len/delta: managed-ссылок через
границу нет, поэтому rooted-handle ветка критериев вакуумна; память
стабильная unmanaged (`AllocHGlobal`), pinning не нужен и не
заявляется; о movable CLR storage и GC-безопасности/необходимости из
#34 ничего не утверждается.

## 6. Сохранённые неудачи

- `logs/first-failed/runner1/`: первая сборка generated упала
  (`CallConvCdecl` без `using System.Runtime.CompilerServices`) —
  исправлен emitted using в компиляторе; данные прогонов не тронуты.
- `logs/first-failed/runner2/`: stale-write проба возвращала −11
  (read-check в RMW раньше write-check) — компилятор переставлен на
  write-check-first (§1); снимки событий сохранены.
- `logs/first-failed/verify1.log` и `logs/diag-verify46.log`:
  первый verifier-учёт падал на собственных ошибках подсчёта
  (декларации в guard call sites, `(\w+)` на reason с дефисом,
  метаданный список атрибутов вместо reflection-DllImport) —
  диагноз `diag_verify46.py`, исправлены verifier/учёт компилятора,
  продукт не менялся.
- `logs/first-failed/runner3-pre-symmetric-probe/`: успешный прогон
  до добавления симметричной exclusivity-пробы (mutable-acquire при
  shared) — заменён расширенным сценарием, траектории прежних проб
  сохранены verifier'ом.

## 7. Среда, совместимость, воспроизведение

- Pinned user-local LLVM 14 абсолютными путями +
  `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  в env-логах (opt 14.0.0); gcc 11.4.0; dotnet SDK 10.0.401,
  target `x86_64-pc-linux-gnu`, AMD Ryzen 7 5800HS, nproc=8.
  Без provisioning/downloads/sudo.
- Context7 пере-вызван перед кодом (`/dotnet/runtime`:
  `Marshal.AllocHGlobal/FreeHGlobal` — caller-owned unmanaged lifetime;
  ordinary `DllImport`/Cdecl/`CallConvCdecl`). Codegraph по C#
  consulted первой (semantic search; новый изолированный код в индексе
  отсутствует, семантика установлена компилятором, инспекторами
  метаданных/IL и исполнением).
- Совместимость: `collect_compat46.py` exit 0 PASS (tracked vs HEAD —
  только статус; untracked вне `.pdca/` нет; кумулятивно от
  `a35bd10c25993937e578e981adc92c2c908fc7a4` вне `.pdca/` нет).
  Baseline `make verify-frontend` 32 passed зафиксирован в PLAN,
  этим шагом не перезапускался. Принятые артефакты шагов 26–45 и
  оригиналы #104/#105 hash-checked неизменны (verify пины PLAN/scouts).
- Verify: `verify46.py` exit 0, **59/59 PASS**
  (`logs/verify-step46.log` sha256
  `a6506ef84496d8bf2c75a190dcdf40c39aa659987bb00dfee3cbf18ac038f4b8`):
  пины, IR guard-сайты/deny-коды, provenance generated, исполненные
  метаданные/IL, nm-символы, 4 пробы + usage, полные траектории
  обоих прогонов (адресная идентичность, снимки, токены 1–5, deny-множества,
  порядок жизненного цикла), git-дельта.

```bash
python3 .pdca/issue-104-105/rv1/step46/run_step46.py        # exit 0 FAILURES=[] (env, compiler, 4 probes, opt/llc/gcc, generated+host+inspector builds/IL, run1+run2, usage=2)
python3 .pdca/issue-104-105/rv1/step46/collect_compat46.py  # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step46/verify46.py           # exit 0 59/59 (logs/verify-step46.log)
```

## 8. Пределы и не-заявки

Доказан только выбранный экспериментальный контракт на одной машине,
одном рантайме, одном буфере, одном потоке, двух идентичных прогонах.
Не заявляются и не засчитываются: static ownership, полная
eligibility-приёмка, containment исключений на отказных ABI-путях,
concurrent ABA, cleanup под forced GC, production-синтаксис владения,
movable CLR storage, GC-безопасность/необходимость (#34), crossover
и полная 105-S2. Принятые результаты шагов 26–45 сохраняют свои
границы; #105 целиком открыт.
