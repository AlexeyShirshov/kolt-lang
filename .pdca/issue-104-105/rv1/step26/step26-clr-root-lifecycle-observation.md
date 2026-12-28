## Answer

- **Непрозрачный ID связан с корнем именно `Task`, возвращённого `Reader.ReadAsync()`.** В callback сначала выполняется `Task<int> task = Reader.ReadAsync()`, затем `GCHandle.Alloc(task, GCHandleType.Normal)`, а та же переменная `task` записывается в `Entry` вместе с корнем и `TaskId`. Callback возвращает ID этой записи. Это подтверждает исходник адаптера; это **не трасса низкоуровневых операций CLR handle**.
- **Связь подтверждена наблюдением на собранном адаптере:** трасса показывает `pending=True sameAsLast=True`, после возврата — `state=Pending taskId=1 lastTaskId=1`, и после принудительного GC — `state=Pending liveRoots=1 allocRoots=1`. В той же трассе первый release возвращает `1`, счётчик становится `1`, повторный возвращает `0`, счётчик остаётся `1`.
- **Повторный release защищён проверкой таблицы:** первый вызов удаляет ID до `e.Root.Free()`; повторный не находит ID и сразу возвращает `0`. В `Program.cs` синхронизации/lock вокруг таблицы не видно; гонки или конкурентный release этими свидетельствами не проверяются.

## Pointers

- `.pdca/issue-104-105/rv1/step26/host/Program.cs:32-43` — `Entry` содержит `GCHandle Root`, `Task<int> Task`, `TaskId`; таблица и счётчики.
- `host/Program.cs:59-74` — callback вызывает `Reader.ReadAsync()`, создаёт `GCHandleType.Normal` для локальной переменной `task`, сохраняет тот же объект в таблице и возвращает ID.
- `host/Program.cs:90-100` — release: отсутствующий ID возвращает `0`; найденная запись удаляется, её root освобождается, счётчик увеличивается.
- `host/Program.cs:147-163` — проверки ID, Task ID, pending-состояния и удержания после forced GC.
- `host/Program.cs:183-199` — first/second release и последующий `Missing`.
- `.pdca/issue-104-105/rv1/step26/logs/run-task-001.log:20,27,31,38-45` — фактическая трасса: `sameAsLast=True`; pending после возврата и GC; первый release `ret=1`; второй `ret=0`; `releaseCount=1`.
- `logs/task-summary.log:1-4` — три запуска, каждый с `exit=0`, `allocRoots=1`, `releaseCount=1`.
- `.pdca/issue-104-105/rv1/step26/observation-step26.md:64-109,154-158` — описание fixture/метаданных и порядка трасс; первичные строки запуска приведены выше.

## Unconfirmed

- Codegraph не нашёл скрытый файл `host/Program.cs` в индексе при запросе symbol navigation; исходник сверил непосредственно по файлу.
- Нет отдельной трассы CLR handle allocate/free; подтверждение — исходник плюс семантические события собранного адаптера.
- Трассы не устанавливают поведение при конкурентных вызовах `Release`, поскольку lock/синхронизация не наблюдается.

## Contradictions

- Не обнаружены.
