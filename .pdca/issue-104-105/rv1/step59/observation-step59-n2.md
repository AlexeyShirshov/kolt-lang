# Observation — Step 59 corrective (n=2): освобождение rooted handle только после окончания обеих попыток (#105, GC-overlap срез)

Статус документа: DO-свидетельство corrective-кандидата шага 59 (`N=59/r=1/n=2/3`) для независимого recheck CHECK (`105-GC-OVERLAP-1..3`); вердикт не выносится. Исходный n=1 кандидат и его свидетельства сохранены без изменений в `n1-snapshots/` (manifest sha256 `95eb7bdc6cd01aca9798064c1a32951a2520efce52716b9113e546455bcc675d`) и как `observation-step59.md` на месте; этот документ описывает только дефект, исправление и перепрогоны n=2. Неизменные протокол/bridge/IR и доказанные свойства GC/единственного resume описаны в n=1 observation §1–§2 и здесь не переутверждаются заново, а переподтверждены исправленными трассами.

Критерии и дефект: `plan-step59-boundary.md` sha256 `00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611`; CHECK r1 (`ses_d4546c03bffeGv8B8bQcI2nn0R`, дословно `check-report-step59-r1.md` sha256 `030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1`) принял `105-GC-OVERLAP-1/2` (`met`) и не принял `105-GC-OVERLAP-3` (`unmet`) из-за подтверждённого дефекта `105-GC-OVERLAP-3/root-release-before-both-attempts-end` (первое наблюдение n=1/3, предыдущих исправлений по ключу нет — история проверена до правки: ключ в статусе отсутствовал, Defect history шага 59 была `none`). Маршрут CHECK → DO corrective, не дозапрос свидетельств неизменного кандидата.

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

## 1. Дефект n=1 (сохранённый baseline)

В обеих n=1 трассах generated resume-сегмент после `TASK_RESULT_EXTRACT` вызывал bridge release (`BRIDGE_ENTER op=release`), и host `OnReleaseCallback` немедленно освобождал rooted handle: `TASK_RELEASE_CALLBACK ret=1 liveRoots=0 releaseCount=1` — строго до `OWNERSHIP_RESUME_RELEASED`, возврата из trampoline (`CLR_CONTINUATION_AFTER_TRAMPOLINE`) и возврата teardown из bridge wait. Поздний `HOST_RELEASE_PROBE` показывал лишь итоговый счётчик. Снимок: `n1-snapshots/logs/run-gc-own-resume-seed{7,0}.log`.

## 2. Исправление (только host, режим gc-own-resume)

Компилятор (`72128018…626c1d`), мост (`b855b9cd…57490`), canonical IR (`541373ca…31b`) и native lib (`6397c896…bb32`) байт-в-байт неизменны от n=1/шага 36. Изменён только `host/Program.cs` (sha256 `4fcf8ba92f815108969de4cba4daa1cec89c4b6092373bebf1b7fc1f460f1226`, адаптация `adapt_host59_n2.py`):

- В режиме `gc-own-resume` `OnReleaseCallback` больше не освобождает rooted handle: печатает `TASK_RELEASE_CALLBACK_DEFERRED ret=1 deferred=true bridge_release_callbacks=1 liveRoots=1 releaseCount=0`, ставит `_gcOverlapHandleDeferred=true` и возвращает 1 сгенерированному сегменту, который после release-вызова handle не обращается (extract уже выполнен; далее только stage 2/3 и ownership release). Rooted entry остаётся в `Table` с живым `GCHandle` до фактического освобождения владельцем цикла.
- После `HOST_OWN_TEARDOWN_JOINED` (т.е. после возврата trampoline `continuationAfter=1` и после возврата teardown из wait + join потока) loop-owner A выполняет единственное фактическое `ReleaseHandle(handle)` и печатает `HOST_GCOVERLAP_HANDLE_RELEASE first=1 deferredCallbackSeen=1 joined=True closeRet=2 ownershipState=3 continuationEnter=1 continuationAfter=1 liveRoots=0 releaseCount=1`. Только после этого идут штатные destroy child/parent и token release.
- Прочие режимы (own-resume, gc, late, after и др.) не изменены: deferral действует только при `_mode == "gc-own-resume"`; их трассы/регрессии воспроизведены без изменений поведения.

## 3. Исправленные трассы (105-GC-OVERLAP-1..3 переподтверждены)

```
gc-own-resume seed7 (лог run-gc-own-resume-seed7.log sha256 63755aee568118f72e43d66855ffdc5087f9aae13c4b5e4fce1f7b519a51bbe1, exit 0, stderr пуст):
A: HOST_GCOVERLAP_OBSERVED ... ownershipState=1 continuationEnter=1 continuationAfter=0
   teardownReturned=0 liveRoots=1 claim=1 (тот же Task/token/child/parent, snapshots как в n=1)
A: HOST_GCOVERLAP_COLLECT_RETURNED gen2BeforeCollect=0 gen2After=1 gen2Delta=1
   totalMemoryBeforeCollect=658720 totalMemoryAfter=208328 gcCompleted=1 (forced GC внутри overlap, как в n=1)
B: OWN_RESUME_INSIDE_RELEASED gcOverlapCompleted=1 gcGen2Delta=1
   → TASK_RESULT_EXTRACT result=35
   → BRIDGE_ENTER op=release → TASK_RELEASE_CALLBACK_DEFERRED ret=1 deferred=true
     bridge_release_callbacks=1 liveRoots=1 releaseCount=0   (handle НЕ освобождён)
   → BRIDGE_EXIT op=release ret=1 → stage2/stage3 (result=42)
   → OWNERSHIP_RESUME_RELEASED seq=4 HELD→DONE
   → CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=42
TD: OWNERSHIP_TEARDOWN_WAIT_RETURNED seq=3 waited=1 → ATTEMPT_RETURN closeRet=2
A: HOST_OWN_TEARDOWN_JOINED joined=True closeRet=2 ownershipState=3 continuationAfter=1
   → HOST_GCOVERLAP_HANDLE_RELEASE first=1 deferredCallbackSeen=1 joined=True
     continuationAfter=1 liveRoots=0 releaseCount=1          (ЕДИНСТВЕННОЕ фактическое освобождение)
   → HOST_DESTROY_CHILD destroy_count=1 → HOST_DESTROY_PARENT destroy_count=2
   → TOKEN_RELEASE ret=1 then ret=0 → retired probes -2147483648 (без retired-доступа)
   → HOST_RELEASE_PROBE second_ret=0 liveRoots=0 releaseCount=1
   → RESULT=OK mode=gc-own-resume result=42 destroys=2 releaseCount=1
     gcCompleted=1 gcGen2Delta=1 ownTeardownRet=2 ownershipStateAfterResume=3
seed0: та же последовательность, result=35, gen2 0→1 (лог sha256 d670707b15ffd7882be8f110cfea298c251fc765748a3ab6f2ba377f06923bf2)
```

По критериям: overlap/GC (1) и единственный resume с результатом `seed+35` (2) воспроизведены байт-в-байт по значениям n=1 (те же token-связи Task/token/frame, distinct TIDs A/TD/B, bridge seq acquire1<held2<wait3<release4); порядок освобождения (3) исправлен — фактическое событие освобождения rooted handle теперь строго после обеих границ попыток (`CLR_CONTINUATION_AFTER_TRAMPOLINE` и `OWNERSHIP_TEARDOWN_WAIT_RETURNED`/`HOST_OWN_TEARDOWN_JOINED`) и до destroy child, ровно один раз (`first=1`, второй probe `second_ret=0`), при неизменных результатах 42/35 и отсутствии retired-доступа.

## 4. Контроли и предикат

- Полный runner перевыполнен на исправленной сборке: gc-own-resume ×2, own-resume/own-teardown шага 36, gc шага 35, late шага 34, cancel/fault/after/race регрессии, fastcompleted, obtain — все exit 0, stderr пуст, `failures=[]` (`logs/own-summary.log` sha256 `9cb1032015043c37250e08f9d5c6e065d6d2fc14a414f70defea43adda846fe6`). В own-resume (не gc) deferred-ветка не активируется: немедленный `TASK_RELEASE_CALLBACK` сохранён как в n=1 — дефект относился к критерию шага 59 для gc-own сценария.
- Предикат (`own_predicate59.py` sha256 `4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26`) для gc-own-resume дополнительно требует: ровно один `TASK_RELEASE_CALLBACK_DEFERRED` с `liveRoots=1 releaseCount=0`, ноль немедленных `TASK_RELEASE_CALLBACK`, ровно один `HOST_GCOVERLAP_HANDLE_RELEASE` с `first=1 continuationAfter=1 joined=True liveRoots=0 releaseCount=1` и причинный порядок deferred < ownership-release < wait-returned < joined < handle-release < destroy. Итог receipts прежний: 15 accept / 27 reject (`logs/regression-own-summary.log` sha256 `8f96940d4e501a583d33aea8e7e7e4456bd2f444eebbe0b462053949f63cbc4b`) — gc-own-трассы принимаются только под своим режимом, кросс-режимные отклоняются.
- Чувствительность call/cancel vs nocall, int-срез 19/-7 и 51/11, 10 unsupported/binding проб exit 1 — без изменений (`logs/sensitivity-summary.log`, `logs/int-summary.log`, `logs/unsupported-summary.log`).

## 5. Сохранённые неудачи n=2

- **Runner, попытка 1**: exit 1 только на predicate receipts gc-own-resume (runtime-трассы уже были корректны): предикат ожидал `deferred=True`, host печатает литерал `deferred=true`. Снимки — `logs/first-failed/runner-n2-attempt1/`. Исправление только предиката (`fix_predicate59_n2.py`), runner перезапущен полностью, финально exit 0 `failures=[]` (runner sha256 `a15ebe97f9e21e9f784c492ac76f7af7e8950bbbd7b76346847316d9a82258fb`).
- **Verifier, первый проход n=2**: 325/327 — та же регистровая несогласованность (`deferred=True` vs `true`) в новой проверке `handle-released-after-both-attempts` по обоим seed. Снимок — `logs/first-failed/verify-step59-n2-firstpass.log` sha256 `058f22c4ec782f2005e02016015e815a66e4084f52619802a1d5d3a3a442f82d`. Исправление только verifier (`fix_verify59_n2_firstpass.py`), кандидат не менялся. Финал: 327/327 PASS exit 0 (`logs/verify-step59.log` sha256 `506e15881bcbb68ccf02de958f5d5c22fdaf37742954786b715dd782c12579ad`; verifier sha256 `bdbe9faed8bbe57122d41ad1be079d29cf5347834ee017f3705cb596fba15e7d`).

## 6. Среда, совместимость, границы

Pinned user-local LLVM 14 абсолютными путями с записанным `LD_LIBRARY_PATH` (точные argv/cwd/exit/UTC/target в `logs/`), dotnet 10.0.401, gcc 11.4.0; новых .NET API исправление не вводило (только host-порядок событий на уже использованных API), Context7/MS Learn по GC API n=1 остаётся применимым, codegraph — первым по production C# (production не тронут). Compatibility: `logs/compat-step59.log` + `logs/task-start-compat-step59.log` PASS (backward-compatible; tracked delta только `.pdca/`). Артефакты шагов 24–36 hash-checked неизменны; n=1 кандидат шага 59 сохранён в `n1-snapshots/`.

**Не заявляется** (как в n=1): второй порядок под forced GC, конкурентный ABA, другие межпоточные комбинации, одновременное resume/destroy, общая GC-нагрузка, миграция, измерения/смешанный прототип; порядок немедленного release в не-gc режимах этим исправлением не пересматривается (вне критерия шага 59). Полный #105 остаётся открытым; вердикт принадлежит recheck CHECK.
