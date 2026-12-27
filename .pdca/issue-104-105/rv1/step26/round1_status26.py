#!/usr/bin/env python3
"""Step 26 evidence-only round-1 status bookkeeping (candidate unchanged).

Pins CHECK r1 verdict + scout observation verbatim (already persisted),
records CLI root-lifecycle binding evidence (no builds/reruns) and freezes
the evidence round pending fresh primary attestation. Counters
N=26/r=1/n=1/3 unchanged; no new attempt; defect history unchanged
(finding is unverified, no product defect confirmed).
Holds on any pin/status mismatch before writing."""
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step26"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d476c309cffehcgp4mmVAYy3T3")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="84ab475fca4be204e7c899d75e1e1676336166f1"
PAIR="23760905cc031c62defc16df79f28af63f023c0b787cba61045f670e3d18b098"
OBS="688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6"
DO="ebe5c0c21bb7d8f41e2ef875f48b749ad041c776e8c3a43c5e2dd085d33a2da4"
PKT="75596ae6afa6b39336d53a2431484963a44192e03b66f474442374133c3b0a73"
READY="2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
CHK=sha(STEP+"/check-report-step26-r1.md")
SCOUT=sha(STEP+"/step26-clr-root-lifecycle-observation.md")
EV=sha(STEP+"/step26-clr-root-lifecycle-round1.md")
BIND=sha(STEP+"/logs/round1-binding-step26.log")
assert SES=="ses_d476c309cffehcgp4mmVAYy3T3", SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step26.md")==OBS
assert sha(STEP+"/do-report-step26.md")==DO
assert sha(STEP+"/check-packet-step26-pending-attestation.md")==PKT
assert sha(STEP+"/check-receipt-step26-ready.md")==READY
assert sha(STEP+"/host/Program.cs")=="9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7"
assert sha(STEP+"/build/host-out/TaskOnlyHost.dll")=="16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# 1 Steps index step26 evidence segment
rep(f"check-packet-step26-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 49/49 PASS, compat PASS); overlay pdca-dotnet)",
    f"check-packet-step26-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 49/49 PASS, compat PASS); CHECK r1 not accepted evidence-only (105-TASK-ONLY-1/2 met, 105-TASK-ONLY-3 unverified; action step26-clr-root-lifecycle round 1 on unchanged candidate); evidence round1 FROZEN pending primary attestation (step26-clr-root-lifecycle-round1.md sha256 {EV}; check-report-step26-r1.md sha256 {CHK}; scout observation sha256 {SCOUT}); overlay pdca-dotnet)")
# 2 Current step tail
rep(f"; Step 26 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 49/49 PASS; compat PASS))\nNext-step seed:",
    f"; Step 26 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 49/49 PASS; compat PASS); CHECK r1 not accepted evidence-only (105-TASK-ONLY-3 unverified; route CHECK->DO round1 step26-clr-root-lifecycle; counters unchanged); evidence round1 FROZEN pending attestation (evidence sha256 {EV[:8]}…{EV[-8:]}))\nNext-step seed:")
# 3 Checkpoint anchor (freeze sentence)
anchor=f"Step 26 candidate FROZEN pending attestation (observation-step26.md sha256 {OBS}; do-report-step26.md sha256 {DO}; check-packet-step26-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step26.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1027470/1027470; mtimes 2026-12-27 22:42:52 +0500 / 22:42:52 +0500; log: logs/external-checkpoint-copy-freeze-step26.log); CHECK r1 (ses_d4765c474ffeXUR43BqCyf2DrD) `not accepted` evidence-only — 105-TASK-ONLY-1 met, 105-TASK-ONLY-2 met, 105-TASK-ONLY-3 unverified (GC survival does not isolate adapter root from fixture references; Missing/liveRoots do not distinguish CLR-root free from table removal with leaked GCHandle; no product defect confirmed); маршрут CHECK→DO только сбор доказательств, действие step26-clr-root-lifecycle раунд 1, счётчики N=26/r=1/n=1/3 неизменны, кандидат неизменён. Evidence round1 FROZEN pending attestation (step26-clr-root-lifecycle-round1.md sha256 {EV}; binding log sha256 {BIND}; check-report-step26-r1.md sha256 {CHK}; scout observation sha256 {SCOUT}); round1-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-round1-step26.log; аттестация пары PENDING primary, до неё reliance нет и ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации.",1)
# 4-7 Step 26 section scoped edits
marker="### Step 26\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
# 4 DO result: append round-1 paragraph before CHECK record heading
srep("\n#### CHECK record\n", f"""
Evidence-only раунд 1 (действие шага CHECK `step26-clr-root-lifecycle`; кандидат/счётчики без изменений, сборок и перепрогонов не было, прочие проверки не повторялись): дословно припинены verdict CHECK r1 (ses_d4765c474ffeXUR43BqCyf2DrD; `not accepted` — 105-TASK-ONLY-1/2 met, 105-TASK-ONLY-3 unverified по изоляции корня, дефект реализации не установлен) и scout-наблюдение (ses_d47645c65ffeKOwZTCIKDBhJx8). Executor независимо связал замороженный кандидат с уже записанными событиями: sha256 `host/Program.cs` (9fc25b69…03c7) и csproj совпадают с пинами pending-пакета; собранный `build/host-out/TaskOnlyHost.dll` sha256 16c5d854…0665e с apphost из argv трёх трасс, `build-host.log` exit 0 по тем же argv; в исходнике единственная переменная `task`: `Reader.ReadAsync()` → `GCHandle.Alloc(task, Normal)` → запись той же переменной в Entry с возвратом её id; `Release` удаляет запись до `Root.Free()`, отсутствующий id возвращает 0 (второй release не может освободить корень снова); во всех трёх сохранённых трассах sameAsLast=True, pending после возврата и forced GC, Completed/result=35, release 1→0 при releaseCount=1, затем Missing. Пределы записаны без переоценки: отдельной трассы низкоуровневых CLR handle allocate/free нет, lock вокруг таблицы в исходнике не наблюдается (конкурентный Release не установлен), GC-выживание само по себе корень не изолирует. Evidence: `step26-clr-root-lifecycle-round1.md` (sha256 {EV}); `logs/round1-binding-step26.log` (sha256 {BIND}); `check-report-step26-r1.md` (sha256 {CHK}); `step26-clr-root-lifecycle-observation.md` (sha256 {SCOUT}). Кандидат не менялся (пины сверены до записи); вердикт принадлежит recheck CHECK.

#### CHECK record
""")
# 5 CHECK record line within Step 26 section
srep("not run: DO not finished (candidate freeze pending)",
     f"CHECK r1 выполнен (ses_d4765c474ffeXUR43BqCyf2DrD; припинен дословно verdict: .pdca/issue-104-105/rv1/step26/check-report-step26-r1.md, sha256 {CHK}): вердикт `not accepted` при N=26/r=1/n=1/3 — 105-TASK-ONLY-1 met (компиляция/opt/llc/линковка exit 0, метаданные подтвердили точную сигнатуру, same-path тело с вызовом 1+1 против return 0 — 0+0), 105-TASK-ONLY-2 met (во всех трёх запусках return при Pending до gate; обычный call/ret без suspension/ожидания/polling/continuation), 105-TASK-ONLY-3 unverified (ID/идентичность/result=35/release 1→0/Missing наблюдались, но GC-выживание не изолирует корень адаптера от ссылок fixture, а Missing/liveRoots=0 не отличают освобождение CLR-корня от удаления записи с утечкой GCHandle); finding 105-TASK-ONLY-3/clr-root-lifecycle блокирует приёмку как unverified, дефект реализации не подтверждён; совместимость с task-start и арифметический срез подтверждены этим CHECK; маршрут CHECK→DO только сбор доказательств, действие step26-clr-root-lifecycle раунд 1; счётчики не менять, коммит только после приёмки. Evidence-only раунд 1 выполнен на неизменённом кандидате (см. DO result выше; scout-наблюдение ses_d47645c65ffeKOwZTCIKDBhJx8 sha256 {SCOUT}); recheck не запускался.")
# 6 Changed files: append after the step26 logs bullet
cf_anchor="- .pdca/issue-104-105/rv1/step26/logs/* → свидетельства (env/tool-identity с пинами шагов 24/25, metadata-инспекторы+descriptor, compile/opt/llc/nm/objdump/link, 3 canonical трассы, same-path чувствительность с preserved снимками, int-прогоны, 6 negative проб, verify 49/49 + first-failed, compat + task-start PASS)"
assert cf_anchor in sec
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step26/{{check-report-step26-r1.md, step26-clr-root-lifecycle-observation.md, step26-clr-root-lifecycle-round1.md, evidence_round1_26.py}} → припиненные дословно CHECK r1 (not accepted, evidence-only) и scout-наблюдение + evidence раунда 1 step26-clr-root-lifecycle (binding пинов host/Program.cs и собранного DLL к уже записанным трассам; кандидат без изменений)
- .pdca/issue-104-105/rv1/step26/logs/{{round1-binding-step26.log}} → binding-лог раунда 1 (хеши/cmp/argv/exit по сохранённым свидетельствам, без сборок и перепрогонов)""")
# 7 Git state paragraph within Step 26
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step26.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     "Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step26.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 23760905…e3d18b098, cmp exit 0, 1027470/1027470); CHECK r1 `not accepted` evidence-only, раунд 1 выполнен на неизменённом кандидате при неизменных счётчиках N=26/r=1/n=1/3 (без сборок/перепрогонов/коммита); round1-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-round1-step26.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready recheck receipt до неё не выпускается.")
t=head_sec+sec
# 8 Progress rows
row_check=f"{NOW} | CHECK | r1 | n=1 | CHECK r1 pinned verbatim (ses_d4765c474ffeXUR43BqCyf2DrD): verdict not accepted at N=26/r=1/n=1/3 — 105-TASK-ONLY-1 met, 105-TASK-ONLY-2 met, 105-TASK-ONLY-3 unverified (GC survival does not isolate adapter root from fixture references; Missing/liveRoots=0 do not distinguish CLR-root free from table removal with leaked GCHandle); finding 105-TASK-ONLY-3/clr-root-lifecycle blocks acceptance as unverified, no product defect confirmed; route CHECK->DO evidence-only round 1 action step26-clr-root-lifecycle; candidate/counters/defect history unchanged, attempt not spent, commit only after acceptance | step26/check-report-step26-r1.md (sha256 {CHK})\n"
row_do=f"{NOW} | DO | r1 | n=1 | evidence-only round 1 (action step26-clr-root-lifecycle; candidate/counters unchanged, no builds/reruns/new attempt/commit): pinned CHECK r1 + scout observation verbatim; independently bound exact inspected host/Program.cs sha256 9fc25b69…03c7 (matches frozen packet pin) and assembled build/host-out/TaskOnlyHost.dll sha256 16c5d854…0665e (build-host.log exit 0, same apphost in all 3 trace argvs) plus existing metadata/run evidence; source anchors show the single task variable Reader.ReadAsync()->GCHandle.Alloc(Normal)->Entry store returning its id, Release removes before Free and missing id returns 0; preserved traces in all 3 runs (sameAsLast=True, Pending after return and forced GC, Completed/result=35, release 1 then 0 with count 1, Missing); limits recorded without overclaim (no low-level CLR handle-op trace, no lock around Table observed/concurrent Release not established, GC survival alone does not isolate the root); frozen for recheck pending fresh primary attestation of new checkpoint pair, no ready recheck receipt before attestation; CHECK not run in this dispatch | step26/step26-clr-root-lifecycle-round1.md (sha256 {EV}); logs/round1-binding-step26.log (sha256 {BIND}); step26/step26-clr-root-lifecycle-observation.md (sha256 {SCOUT}); logs/external-checkpoint-copy-round1-step26.log (written at copy)\n"
assert t.endswith("\n")
t=t+row_check+row_do
open(STATUS,"w",encoding="utf-8").write(t)
print(f"round1 status recorded ses={SES} utc={NOW} chk_sha={CHK} scout_sha={SCOUT} ev_sha={EV} bind_sha={BIND} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
