# Evidence-only round 1 — `step26-clr-root-lifecycle` (Step 26, #105 Task-only)

Действие CHECK r1 `step26-clr-root-lifecycle`, раунд 1: только сбор доказательств
на неизменённом замороженном кандидате (`N=26/r=1/n=1/3`); без сборок, без
перепрогонов, без новой попытки, без правок кандидата. Вердикт принадлежит
recheck CHECK; этот документ вердикт не предрешает.

## Припиненные источники (дословно, как поставлены драйвером)

- CHECK r1 (`ses_d4765c474ffeXUR43BqCyf2DrD`, вердикт `not accepted`:
  `105-TASK-ONLY-1` met, `105-TASK-ONLY-2` met, `105-TASK-ONLY-3` unverified —
  выживание после GC не изолирует корень адаптера от ссылок fixture, а
  `Missing`/`liveRoots=0` не отличают освобождение CLR-корня от удаления записи
  таблицы с утечкой `GCHandle`; дефект реализации не установлен):
  `check-report-step26-r1.md` (sha256 `babd8bc61aa9414ca59c0b491a36a7b8422c15d1ee21fe9b2e3d14075b8b6af6`).
- Scout-наблюдение (`ses_d47645c65ffeKOwZTCIKDBhJx8`: ID связан с корнем именно
  возвращённого Task по исходнику; повторный release защищён проверкой таблицы;
  lock не наблюдается; отдельной трассы CLR handle нет):
  `step26-clr-root-lifecycle-observation.md` (sha256 `3dc809fbe0b49da0ac07c9d7596474b36e2eb146f9bd2f59894a182d4f6f4ad7`).

## Независимая привязка этого диспетча (`logs/round1-binding-step26.log`, sha256 `de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f`)

Скрипт `evidence_round1_26.py` read-only сверил (все пункты PASS в логе):

- freeze-пару status/external (sha256 `23760905cc031c62defc16df79f28af63f023c0b787cba61045f670e3d18b098`, cmp exit 0), HEAD
  `84ab475f…`, ветку и toplevel;
- что хранимый `host/Program.cs` — именно осмотренный scout’ом файл:
  sha256 `9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7` совпадает с пином pending-пакета, как и
  csproj, fixture, observation, do-report, packet, ready receipt и verify-лог;
- собранный адаптер: `build/host-out/TaskOnlyHost.dll` sha256 `16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e` рядом
  с apphost, из которого запускались трассы; `build-host.log` exit 0 с argv
  сборки именно замороженного `host/TaskOnlyHost.csproj` в `build/host-out/`;
  argv всех трёх `run-task-*.log` — тот же apphost;
- якоря исходника в пронумерованных строках: вызов `Reader.ReadAsync()` →
  `GCHandle.Alloc(task, GCHandleType.Normal)` → запись той же переменной `task`
  в `Entry{Root, Task, TaskId}` и возврат её id; в `Release` запись удаляется
  из таблицы до `e.Root.Free()`, отсутствующий id возвращает 0 до любого Free —
  т.е. второй release по построению не может освободить тот же корень снова;
- уже записанные трассы трёх прогонов (без перепрогона): `sameAsLast=True`,
  pending при возврате и после forced GC, `Completed result=35` тем же handle,
  первый release `ret=1`, второй `ret=0` при неизменном `releaseCount=1`,
  затем `Missing`, `RESULT=OK` — в каждом из трёх процессов;
- metadata-доказательство без изменений: descriptor с разрешённой идентичностью
  `Task\`1`/`System.Threading.Tasks`/I4 (`000015123d0108`).

## Пределы (не переоцениваются)

- Отдельной трассы низкоуровневых операций CLR `GCHandle.Alloc/Free` в
  сохранённом свидетельстве нет и в этом раунде не создавалось: привязка —
  пин-точный исходник адаптера плюс семантические события собранного адаптера
  в уже записанных трассах. Выживание после GC само по себе не изолирует корень
  адаптера от ссылок fixture (finding CHECK r1); идентичность корня установлена
  по той же локальной переменной `task` в единственном месте вызова.
- Синхронизации/lock вокруг таблицы в исходнике не наблюдается; конкурентный
  `Release` этим свидетельством не установлен и не заявляется.
- Остальные проверки (`105-TASK-ONLY-1/2`, метаданные, сборки, same-path,
  int-срез, compat) не повторялись: они приняты по сохранённым логам
  замороженного кандидата.
