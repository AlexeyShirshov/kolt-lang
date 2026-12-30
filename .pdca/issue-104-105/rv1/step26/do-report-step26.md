# DO report — Step 26 (Task-only срез #105)

DO-свидетельство (не вердикт) при `N=26/r=1/n=1/3`, overlay pdca-dotnet
(наследует pdca-coder). Полный отчёт: `observation-step26.md` в этом каталоге.

## Что сделано

- Изолированный компилятор `compiler/kolt_task_native.py` (sha256
  `0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537`):
  документированный поднабор из двух форм — прежняя целочисленная форма
  шага 25 без изменения семантики и Task-only форма
  (`import InteropProbe.Reader`, `val task = Reader.ReadAsync()`,
  `return task`). Вызов компилируется только при metadata-descriptor’е,
  разрешающем точную декларацию `InteropProbe.Reader.ReadAsync(): Task<int>`
  (инспектор на `System.Reflection.Metadata` по обеим сборкам; raw blob
  отличается только assembly-local строкой TypeRef 15 против 14,
  разрешённый тип один — `Task\`1`/`System.Threading.Tasks`/I4).
- Сгенерированный native-код: `build/obtain-task.ll` →
  `opt -passes=verify` exit 0 → `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0
  (`T obtainTask`, `U kolt_clr_reader_read_async`) → `libtask.so` с мостом
  `bridge/bridge.c` (только форвард callback’а; тела Kolt в нём нет).
- Управляемая fixture `fixture-pending/` (та же метаданная декларация, тело
  возвращает удерживаемый pending Task; преемник шага 24, артефакт шага 24
  hash-checked неизменен) и managed-адаптер/host `host/` (единственное место
  вызова `Reader.ReadAsync()`; сильный `GCHandle` коренит Task за opaque id).

## Прогоны (каждый — отдельный лог с argv/exit/UTC под `logs/`)

- Canonical call ×3 свежих процесса: exit 0 каждый; порядок
  `invocations 0→1` строго внутри generated-вызова, возврат при
  `state=Pending` строго до `HOST_COMPLETING_GATE`, pending после
  форсированного GC тем же handle, после gate тот же handle `Completed`
  result=35 (managed-observer, не await), release первый=1/второй=0 счётчик 1,
  запрос после release `Missing`.
- Same-path чувствительность: тот же `sensitivity/work/task.kolt`, байт-
  идентичные argv, меняется только тело; вызов: invocations=1/bridge=1,
  `return 0`: invocations=0/bridge=0 без `BRIDGE_ENTER`.
- Целочисленный срез новым компилятором: v1/v2 на (7,5),(0,0) = 19/−7 и 51/11.
- Negative ×6 exit 1 unsupported без выхода: suspend, await, чужой член,
  Int-использование, нет descriptor’а, поддельный descriptor.
- Verifier: 49/49 PASS exit 0 (`logs/verify-step26.log` sha256
  `454b194da28c1c86dfde962d34ab15010959a42989e2650b64f05574f2fdc627`);
  первый проход 47/49 сохранён (два дефекта verifier’а, кандидат не менялся).
- Compat + task-start PASS (backward-compatible, дельта только `.pdca/`).
- Первые неудачи runner’а (привязка к raw blob) сохранены в
  `logs/first-runner-failed/`.

## Границы (не заявляется)

Нет suspension inference, await continuation, ожидания/polling на пути
получения, миграции между потоками, completed fast-path, failure/cancel,
гонок и смешанного прототипа; handle-цикл наблюдался один на процесс без
churn-стресса. Production compiler/frontend/backend/stdlib, штатная сборка и
существующие тесты не изменялись; provisioning/downloads/sudo не выполнялись;
коммита до CHECK нет.
