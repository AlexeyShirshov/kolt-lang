# DO report — Step 28 (pending await срез #105)

DO-свидетельство (не вердикт) при `N=28/r=1/n=1/3`, overlay pdca-dotnet
(наследует pdca-coder). Полный отчёт: `observation-step28.md` в этом каталоге.

## Что сделано

- Изолированный компилятор `compiler/kolt_pending_native.py` (sha256
  `eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387`):
  прямой await lowering’ится в настоящую LLVM-корутину (ramp
  `llvm.coro.*`, `coroutine.presplit`): pending-ветвь регистрирует CLR
  continuation на opaque token, затем `coro.suspend` и возврат handle —
  без ожидания и polling; completed-ветвь сохраняет fast path шага 27.
  Propagated caller — tail-call ramp с тем же токеном (suspend при не-done
  child, публикация результата при resume). Экспортируемый trampoline
  `@kolt_resume_token`: claim token ровно один раз, `coro.resume(child)` затем
  `coro.resume(parent)`, возврат результата; повтор отклоняется stage=9.
  Capability выводится из await и пропагируется на caller без разметки;
  поднабор: один await на функцию, один propagated tail-call parent.
- Цепочка: generated pre-lowering IR (sha256 `5eedcf98…ee4d6`) →
  `opt --enable-new-pm=0 -coro-early -coro-split -coro-elide -coro-cleanup`
  → verify → lowered IR с outlined `.resume/.destroy/.cleanup` и frame-слотами
  (seed — слот 4 child-frame) → `llc` → `libpendingawait.so` с мостом
  (token_create/register_continuation/resume_trace). Все стадии exit 0.
- Fixture-pending — преемник шагов 26/27 (gate удерживает Task до
  `CompletePending(35)`); resolved metadata identity
  `Task`1/System.Threading.Tasks/I4` одна на completed/pending/step24.

## Прогоны (каждый — отдельный лог с argv/exit/UTC под `logs/`)

- Canonical pending ×3 (seed=7) + seed0/seed10: exit 0. Задача создана внутри
  generated-вызова pending (`completed=False`, `sameAsLast=True`); один
  is_completed запрос; continuation зарегистрирована при
  `antecedentCompleted=False`; оба ramp’а вернули handle с done=0; host
  подтвердил yield, сделал 3 LOOP_PROGRESS при `Pending/tokenDone=0/claim=0`,
  лишь затем complete gate. CLR continuation на CLR worker напрямую вызвала
  trampoline (trace 1/2/3): child resume извлёк 35 тем же handle и сложил с
  перезагруженным из frame seed, parent resume опубликовал 42; claim=1,
  continuationEnter=1, reprobe trampoline отклонён stage=9 без re-entry.
  Результат 42/35/45 — runtime seed + 35 из того же Task. Loop-affine шаги —
  на потоке-владельце loop во всех прогонах. Миграция A→B не засчитывается
  (поток continuation лишь записан).
- Fastcompleted-контроль того же модуля: done сразу, register=0, claim=0,
  continuation нет, результат 42.
- Obtain-контроль: handle к pending Task, мосты 1/0/0/0/0, token не создаётся,
  GC-выживание, release 1 затем 0.
- Same-path чувствительность: call-тело — полный pending-маршрут
  (invocations=1, result=42); const-тело — invocations=0/bridgeRead=0/result=42
  без BRIDGE_ENTER и без coro в IR (оговорка: режим host различается).
- Целочисленный срез: v1/v2 на (7,5),(0,0) = 19/−7 и 51/11.
- Negative ×10 exit 1 unsupported без выхода (вкл. два await и suspending call).
- Verifier: 124/124 PASS exit 0 (`logs/verify-step28.log` sha256
  `96cfcbdabdf2bf596e68c747fbbf79716108478818faeccb464e2ecf11bae506`);
  первый проход 122/124 сохранён (дефекты verifier’а, кандидат не менялся).
- Compat + task-start PASS (backward-compatible, tracked-дельта только `.pdca/`).
- Первые неудачи сохранены: new-PM opt-имена (probe log), smoke host-сборки
  CS0136/CS0117 (first-smoke-failed.log), первый прогон раннера
  (first-runner-failed/, дефекты раннера, кандидат не менялся).

## Границы (не заявляется)

Нет обязательной миграции A→B, раннего/inline completion, гонок
completion/register/resume/destroy, failure/cancel, GC-стрессов и измерений;
один контролируемый порядок с gate после yield ack; поднабор ограничен одним
await и одним tail-call parent. Production compiler/frontend/backend/stdlib,
штатная сборка и существующие тесты не изменялись; provisioning/downloads/sudo
не выполнялись; коммита до CHECK нет.
