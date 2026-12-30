# DO report — Step 30: CLR handoff вокруг регистрации и yield

- Кандидат: изолированный эксперимент в `.pdca/issue-104-105/rv1/step30/`
  (компилятор `compiler/kolt_handoff_native.py`, мост `bridge/bridge.c`,
  host `host/Program.cs`, фикстуры completed/pending/inline, samples).
  Production, штатная сборка и существующие тесты не изменялись
  (backward-compatible; compat от HEAD и от task-start `a35bd10c…` PASS).
- Реализовано для `105-CLR-HANDOFF-1..3`: фактический Kolt `await` с реальным
  CLR Task через native C ABI trampoline и opaque token; протоколы
  `@kolt_resume_token`/`@kolt_token_ack_yield` → единственная internal
  claim-функция с одним cmpxchg (seq_cst flags outcome/acked, deferred
  stage4/5, claimed stage6 origin=1/2, refused stage9, retired stage10);
  три управляемых порядка — after-ack (5 прогонов), before-ack (3),
  inline-в-регистрации (3) — каждый: та же frame resume ровно один раз
  после ack, seed+35 (42 при seed=7), probe_before/after в той же
  frame/token, extract ровно один, live-reprobe refused, token release
  1/0, retired-пробы обеих entry `INT_MIN` с неизменным claim-снапшотом.
- Контроли: completed fast path (`result=42 claim=0 outcome=0 acked=0`,
  без регистрации/claim) и Task-only obtain (`bridges 1/0/0/0/0`) отдельно,
  без handoff-кредита; same-executable предикат принимает pending-трассы и
  отклоняет контроли; same-path чувствительность call/nocall; int-срез
  19/-7 и 51/11; 10 unsupported/binding проб exit 1.
- Прогоны: runner `run_step30.py` exit 0, `failures=[]` (первый прогон
  exit 1 сохранён в `logs/first-failed/` — completed-host compile guard,
  runner marker prefix и предикатная строка; кандидат после первого
  прогона менялся только host `#if`-охранами gate-вызовов для
  completed-сборки). Verifier `verify_step30.py` 241/241 PASS exit 0
  (первый проход 239/240 — поиск internal-секции в самом verifier,
  снимок сохранён; кандидат при этом не менялся).
- Среда: pinned user-local LLVM 14 абсолютными путями с записанным
  `LD_LIBRARY_PATH`, dotnet 10.0.401, gcc 11.4.0; Context7 консультировался
  до interop-кода, codegraph — первым по C#-символам. Точные argv/exit/
  версии/target — в `logs/`.
- Не заявляется: миграция на раннем/inline пути (доказательство миграции —
  только принятый шаг 29), общая атомарность вне управляемых порядков,
  гонки/cancel/ошибки/GC-стресс, измерения, смешанный прототип. Полный
  #105 целиком не принят; вердикт принадлежит CHECK.
- Git: коммита нет (политика — только принятый шаг после CHECK);
  push/PR/fetch/remote/tracking не выполнялись.
