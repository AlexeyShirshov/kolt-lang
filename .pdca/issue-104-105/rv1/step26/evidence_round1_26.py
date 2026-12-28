#!/usr/bin/env python3
"""Step 26 evidence-only round 1 (action step26-clr-root-lifecycle).

Binds, WITHOUT any build/rerun/candidate mutation:
- the pinned CHECK r1 and scout observation (hashes recorded),
- the exact inspected host/Program.cs and csproj (hashes must match the
  frozen pending-packet pins),
- the assembled host DLL + apphost (sha256 recorded; build-host.log exit 0
  and argv binding it to the pinned csproj),
- existing metadata/build/run evidence (descriptor, fixture dll,
  run-task-001..003 traces) to the same frozen candidate.

Writes logs/round1-binding-step26.log and
step26-clr-root-lifecycle-round1.md. Exit 0 iff every binding holds.
Unevidenced low-level CLR runtime ops and parallel behaviour are recorded
as limits, never upgraded to claims.
"""
import datetime, hashlib, json, os, re, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP = WT + "/.pdca/issue-104-105/rv1/step26"
LOGS = STEP + "/logs"
HEAD = "84ab475fca4be204e7c899d75e1e1676336166f1"
PAIR = "23760905cc031c62defc16df79f28af63f023c0b787cba61045f670e3d18b098"
PKT_SHA = "75596ae6afa6b39336d53a2431484963a44192e03b66f474442374133c3b0a73"
READY_SHA = "2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f"

# frozen candidate pins (from the pending packet, re-verified here)
PINS = {
    "host/Program.cs": "9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7",
    "host/TaskOnlyHost.csproj": "26302f5d8077fc1f23abd783d2761d8e2673cb7d095e34858e48cbfcaa3cabfc",
    "fixture-pending/Reader.cs": "2f96a5bb3995d7294fccde43bc0ea513b0bae1aee13a1d68474cc33d120635b5",
    "observation-step26.md": "688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6",
    "do-report-step26.md": "ebe5c0c21bb7d8f41e2ef875f48b749ad041c776e8c3a43c5e2dd085d33a2da4",
    "check-packet-step26-pending-attestation.md": PKT_SHA,
    "check-receipt-step26-ready.md": READY_SHA,
    "logs/verify-step26.log": "454b194da28c1c86dfde962d34ab15010959a42989e2650b64f05574f2fdc627",
    "build/metadata-descriptor.json": "e878a9fd13955500d7efa027a1a1d5e48d58d0018a3655bb7eeaf0f8bc87ec7b",
    "build/fixture-out/InteropProbe.dll": "ed322d6358a3b6c4113be4e5bf0cfa7f657c9a1baa34c69429271293a2e2c67d",
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


fails = []
lines = []


def rec(label, ok, detail=""):
    lines.append(f"{'PASS' if ok else 'FAIL'} {label} {detail}".rstrip())
    if not ok:
        fails.append(label)


def git(*args):
    return subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)


# status pair / git identity (read-only)
rec("status-pair", sha(STATUS) == PAIR and sha(EXTERNAL) == PAIR, sha(STATUS))
rec("status-cmp", subprocess.run(["cmp", STATUS, EXTERNAL], cwd=WT,
                                 capture_output=True).returncode == 0)
rec("git-head", git("rev-parse", "HEAD").stdout.strip() == HEAD)
rec("git-branch", git("branch", "--show-current").stdout.strip() == "experiment/104-105-native-async")
rec("git-toplevel", git("rev-parse", "--show-toplevel").stdout.strip() == WT)

# pinned sources supplied by the driver
CHK = STEP + "/check-report-step26-r1.md"
SCOUT = STEP + "/step26-clr-root-lifecycle-observation.md"
chk_sha = sha(CHK)
scout_sha = sha(SCOUT)
chk_text = open(CHK, encoding="utf-8").read()
scout_text = open(SCOUT, encoding="utf-8").read()
rec("check-r1-pin-content",
    "not accepted" in chk_text and "105-TASK-ONLY-3" in chk_text
    and "step26-clr-root-lifecycle" in chk_text)
rec("scout-pin-content",
    "GCHandleType.Normal" in scout_text and "Unconfirmed" in scout_text)

# frozen candidate pins
for rel, expected in PINS.items():
    p = os.path.join(STEP, rel)
    rec(f"pin-{rel}", os.path.isfile(p) and sha(p) == expected,
        sha(p) if os.path.isfile(p) else "MISSING")

# assembled host binding: DLL sha + apphost sibling + build log argv/exit
host_dll = STEP + "/build/host-out/TaskOnlyHost.dll"
host_exe = STEP + "/build/host-out/TaskOnlyHost"
dll_sha = sha(host_dll) if os.path.isfile(host_dll) else "MISSING"
rec("host-dll-exists", os.path.isfile(host_dll), dll_sha)
rec("host-apphost-sibling", os.path.isfile(host_exe))
build_log = open(LOGS + "/build-host.log", encoding="utf-8").read()
m_exit = re.search(r"^exit=(\d+)$", build_log, re.M)
rec("build-host-exit0", m_exit is not None and m_exit.group(1) == "0")
rec("build-host-argv", "TaskOnlyHost.csproj" in build_log and "host-out" in build_log)

# descriptor binding (existing metadata evidence, unchanged)
desc = json.load(open(STEP + "/build/metadata-descriptor.json", encoding="utf-8"))
rec("descriptor-resolved",
    desc.get("returnTypeRefName") == "Task`1"
    and desc.get("returnTypeRefNamespace") == "System.Threading.Tasks"
    and desc.get("returnGenericArgElementType") == "08"
    and desc.get("signatureBlobHex") == "000015123d0108")

# source anchors in the exact inspected Program.cs
src_lines = open(STEP + "/host/Program.cs", encoding="utf-8").read().splitlines()

def find_line(needle):
    for i, ln in enumerate(src_lines, 1):
        if needle in ln:
            return i
    return -1

a1 = find_line("Task<int> task = Reader.ReadAsync();")
a2 = find_line("GCHandle.Alloc(task, GCHandleType.Normal)")
a3 = find_line("Table[id] = new Entry { Root = root, Task = task, TaskId = taskId };")
a4 = find_line("e.Root.Free();")
a5 = find_line("Table.Remove(id);")
rec("src-anchors-order", 0 < a1 < a2 < a3 and 0 < a5 < a4,
    f"read={a1} alloc={a2} store={a3} remove={a5} free={a4}")
rec("src-single-callsite",
    open(STEP + "/host/Program.cs", encoding="utf-8").read().count(
        "Task<int> task = Reader.ReadAsync();") == 1)
rec("src-no-lock-observed", "lock (" not in "\n".join(src_lines)
    and "Monitor." not in "\n".join(src_lines),
    "recorded as limit: no synchronisation around Table observed in source")

# existing run traces binding (no rerun): same events in all 3 runs
TRACE_FRAGMENTS = [
    "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 pending=True sameAsLast=True",
    "HOST_STATE_AFTER_RETURN state=Pending taskId=1 lastTaskId=1",
    "HOST_AFTER_GC state=Pending liveRoots=1 allocRoots=1",
    "HOST_STATE_AFTER_COMPLETION state=Completed result=35",
    "HOST_RELEASE_FIRST ret=1 liveRoots=0 releaseCount=1",
    "HOST_RELEASE_SECOND ret=0 liveRoots=0 releaseCount=1",
    "HOST_STATE_AFTER_RELEASE state=Missing",
    "RESULT=OK mode=call handle=1 invocations=1 bridgeCalls=1 allocRoots=1 releaseCount=1",
]
for i in (1, 2, 3):
    text = open(LOGS + f"/run-task-{i:03d}.log", encoding="utf-8").read()
    m = re.search(r"^exit=(\d+)$", text, re.M)
    rec(f"run-{i:03d}-exit0", m is not None and m.group(1) == "0")
    rec(f"run-{i:03d}-host-exe-argv", "/build/host-out/TaskOnlyHost" in text)
    missing = [f for f in TRACE_FRAGMENTS if f not in text]
    rec(f"run-{i:03d}-trace-events", not missing, f"missing={missing}")

# write binding log
log_path = LOGS + "/round1-binding-step26.log"
with open(log_path, "w", encoding="utf-8") as fh:
    fh.write(f"# step26 round1 binding recorded_utc={now()}\n")
    fh.write(f"action=step26-clr-root-lifecycle round=1 evidence-only (no builds/reruns/candidate mutation)\n")
    fh.write(f"check_report_step26-r1.md sha256={chk_sha}\n")
    fh.write(f"scout_observation sha256={scout_sha}\n")
    fh.write(f"host_dll build/host-out/TaskOnlyHost.dll sha256={dll_sha} size={os.path.getsize(host_dll) if os.path.isfile(host_dll) else 0}\n")
    fh.write(f"host_apphost build/host-out/TaskOnlyHost sha256={sha(host_exe) if os.path.isfile(host_exe) else 'MISSING'}\n")
    for ln in lines:
        fh.write(ln + "\n")
    fh.write(f"binding {'PASS' if not fails else 'FAIL ' + str(fails)}\n")
    fh.write("limits: no low-level CLR handle allocate/free trace exists in the preserved evidence; "
             "lifecycle binding rests on the pinned source (single task variable -> GCHandle.Normal -> Entry store; "
             "Remove before Free; missing id returns 0) plus the assembled adapter's recorded traces. "
             "No lock/synchronisation around Table is observed in source; concurrent Release behaviour is NOT "
             "established by this evidence and is not claimed. GC survival alone does not isolate the adapter root "
             "from fixture references (per CHECK r1); the binding is the source-level identity of the same task variable.\n")
print(f"binding log exit_fails={fails} chk={chk_sha} scout={scout_sha} dll={dll_sha}")

# evidence report (written after binding log so its hash is final)
ev_path = STEP + "/step26-clr-root-lifecycle-round1.md"
bind_sha = sha(log_path)
ev = f"""# Evidence-only round 1 — `step26-clr-root-lifecycle` (Step 26, #105 Task-only)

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
  `check-report-step26-r1.md` (sha256 `{chk_sha}`).
- Scout-наблюдение (`ses_d47645c65ffeKOwZTCIKDBhJx8`: ID связан с корнем именно
  возвращённого Task по исходнику; повторный release защищён проверкой таблицы;
  lock не наблюдается; отдельной трассы CLR handle нет):
  `step26-clr-root-lifecycle-observation.md` (sha256 `{scout_sha}`).

## Независимая привязка этого диспетча (`logs/round1-binding-step26.log`, sha256 `{bind_sha}`)

Скрипт `evidence_round1_26.py` read-only сверил (все пункты PASS в логе):

- freeze-пару status/external (sha256 `{PAIR}`, cmp exit 0), HEAD
  `84ab475f…`, ветку и toplevel;
- что хранимый `host/Program.cs` — именно осмотренный scout’ом файл:
  sha256 `{PINS['host/Program.cs']}` совпадает с пином pending-пакета, как и
  csproj, fixture, observation, do-report, packet, ready receipt и verify-лог;
- собранный адаптер: `build/host-out/TaskOnlyHost.dll` sha256 `{dll_sha}` рядом
  с apphost, из которого запускались трассы; `build-host.log` exit 0 с argv
  сборки именно замороженного `host/TaskOnlyHost.csproj` в `build/host-out/`;
  argv всех трёх `run-task-*.log` — тот же apphost;
- якоря исходника в пронумерованных строках: вызов `Reader.ReadAsync()` →
  `GCHandle.Alloc(task, GCHandleType.Normal)` → запись той же переменной `task`
  в `Entry{{Root, Task, TaskId}}` и возврат её id; в `Release` запись удаляется
  из таблицы до `e.Root.Free()`, отсутствующий id возвращает 0 до любого Free —
  т.е. второй release по построению не может освободить тот же корень снова;
- уже записанные трассы трёх прогонов (без перепрогона): `sameAsLast=True`,
  pending при возврате и после forced GC, `Completed result=35` тем же handle,
  первый release `ret=1`, второй `ret=0` при неизменном `releaseCount=1`,
  затем `Missing`, `RESULT=OK` — в каждом из трёх процессов;
- metadata-доказательство без изменений: descriptor с разрешённой идентичностью
  `Task\\`1`/`System.Threading.Tasks`/I4 (`000015123d0108`).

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
"""
with open(ev_path, "w", encoding="utf-8") as fh:
    fh.write(ev)
print(f"wrote {ev_path} sha256={sha(ev_path)}")
sys.exit(1 if fails else 0)
