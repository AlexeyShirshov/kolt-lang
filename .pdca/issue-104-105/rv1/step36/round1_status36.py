#!/usr/bin/env python3
"""Step 36 evidence-only round-1 status bookkeeping (candidate unchanged).

Pins CHECK r1 verdict + scout observation verbatim (already persisted),
records ownership-record-lifetime binding evidence (no builds/reruns) and
freezes the evidence round pending fresh primary attestation. Counters
N=36/r=1/n=1/3 unchanged; no new attempt; defect history unchanged
(finding is unverified, no product defect confirmed).
Holds on any pin/status mismatch before writing."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step36"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="1bfac8f95ab788ebdbb5db333193346bb4626e38"
PAIR="a059b0b193153b5e0470aeea092ee650ea63993a1f9bb99a2ec25cb79b439711"
OBS="3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73"
DO="8b3aa7320b1f4119f94cd61efa083b82c5cfb6ba33f7ffa615090c65461d8952"
PKT="efa8971b3278f1c81bc2814425b82892928ecde758f5b0163d4d2a26eb8bb957"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
CHK=sha(STEP+"/check-report-step36-r1.md")
SCOUT=sha(STEP+"/scout-step36-ownership-record-lifetime.md")
EV=sha(STEP+"/step36-ownership-record-lifetime-round1.md")
BIND=sha(STEP+"/logs/round1-binding-step36.log")
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step36.md")==OBS
assert sha(STEP+"/do-report-step36.md")==DO
assert sha(STEP+"/check-packet-step36-pending-attestation.md")==PKT
assert sha(STEP+"/bridge/bridge.c")=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
assert sha(STEP+"/host/Program.cs")=="1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7"
assert sha(STEP+"/compiler/kolt_own_native.py")=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# 1 Steps index step36 evidence segment
rep(f"check-packet-step36-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 293/293 PASS, compat PASS, own predicate PASS); overlay pdca-dotnet)",
    f"check-packet-step36-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 293/293 PASS, compat PASS, own predicate PASS); CHECK r1 not accepted evidence-only (105-TEARDOWN-RACE-1/2 met, 105-TEARDOWN-RACE-3 unverified; action step36-ownership-record-lifetime round 1 on unchanged candidate); evidence round1 FROZEN pending primary attestation (step36-ownership-record-lifetime-round1.md sha256 {EV}; check-report-step36-r1.md sha256 {CHK}; scout observation sha256 {SCOUT}); overlay pdca-dotnet)")
# 2 Checkpoint/Git-state freeze sentence (global first occurrence in Step36 Git state)
anchor=f"Step 36 candidate FROZEN pending attestation (observation-step36.md sha256 {OBS}; do-report-step36.md sha256 {DO}; check-packet-step36-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step36.log; аттестация пары PENDING primary, до неё reliance нет, ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1623619/1623619; mtimes 2026-12-28 01:49:45 +0500 / 01:49:48 +0500; log: logs/external-checkpoint-copy-freeze-step36.log); CHECK r1 (ses_d46bb17eeffekpW2znXS7KP72q) `not accepted` evidence-only — 105-TEARDOWN-RACE-1 met, 105-TEARDOWN-RACE-2 met, 105-TEARDOWN-RACE-3 unverified (traces show exactly-once destroys/token/handle release, liveRoots=0 and retired refusal before exit, but the separate ownership record lives to process end and neither traces nor the 293/293 report distinguish a preallocated-store record without operation resources from a separately acquired resource remaining after both attempts; no product defect confirmed); маршрут CHECK→DO только сбор доказательств, действие step36-ownership-record-lifetime раунд 1, счётчики N=36/r=1/n=1/3 неизменны, кандидат неизменён. Evidence round1 FROZEN pending attestation (step36-ownership-record-lifetime-round1.md sha256 {EV}; binding log sha256 {BIND}; check-report-step36-r1.md sha256 {CHK}; scout observation sha256 {SCOUT}); round1-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-round1-step36.log; аттестация пары PENDING primary, до неё reliance нет и ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации.",1)
# scoped Step 36 section edits
marker="### Step 36\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
srep("\n#### CHECK record\n", f"""
Evidence-only раунд 1 (действие шага CHECK `step36-ownership-record-lifetime`; кандидат/счётчики без изменений, сборок и перепрогонов не было): дословно припинены verdict CHECK r1 (ses_d46bb17eeffekpW2znXS7KP72q; `not accepted` — 105-TEARDOWN-RACE-1/2 met, 105-TEARDOWN-RACE-3 unverified по удержанию ресурса сохраняемой ownership-записью, дефект реализации не установлен) и scout-наблюдение (ses_d46b995daffenkZlvZM2BKJN1e). Executor независимо пересчитал пины замороженного кандидата (bridge b855b9cd…, host 1a372264…, compiler 72128018…, observation 3057135b…, packet efa8971b…, verify c652fea2… — все match) и связал их с сохранёнными трассами без перепрогонов: ownership-запись — `struct {{void *token; int state;}}` в статическом массиве `g_ownership[128]` (bridge.c:146,170–174), регистрация пишет только pointer-value+OPEN (:239), heap-объекта операции не создаёт; запись удерживает только pointer-value и state (нет GCHandle/Task/continuation/frame полей), решения gate — по реестрам значений указателей. Отдельно приобретённые ресурсы операции наблюдаются освобождёнными до выхода в обоих режимах: GCHandle root (Alloc host:340/Table:341 → Remove+Root.Free :748–749; own-resume TASK_RELEASE_CALLBACK ret=1 liveRoots=0 releaseCount=1 log:95, second=0 :146; own-teardown HOST_OWN_HANDLE_RELEASE first=1 liveRoots=0 :85, second=0 в OBSERVED :99), token-аллокация (calloc bridge:441 → retire-then-free :703; first/second=1/0 в обоих режимах), frames (destroys=2 на A). Пределы записаны без переоценки: нет heap-census/низкоуровневой трассы CLR handle-таблицы, static-массивы живут весь процесс по устройству прототипа, ABA/переиспользование адреса и общая потокобезопасность вне проверенных путей не заявляются, объект Task остаётся у fixture-владельца (не заявлялась его немедленная сборка). Evidence: `step36-ownership-record-lifetime-round1.md` (sha256 {EV}); `logs/round1-binding-step36.log` (sha256 {BIND}); `check-report-step36-r1.md` (sha256 {CHK}); `scout-step36-ownership-record-lifetime.md` (sha256 {SCOUT}). Кандидат не менялся (пины сверены до записи); вердикт принадлежит recheck CHECK.

#### CHECK record
""")
srep("not run: DO not finished (candidate freeze pending)",
     f"CHECK r1 выполнен (ses_d46bb17eeffekpW2znXS7KP72q; припинен дословно verdict: .pdca/issue-104-105/rv1/step36/check-report-step36-r1.md, sha256 {CHK}): вердикт `not accepted` при N=36/r=1/n=1/3 — 105-TEARDOWN-RACE-1 met (оба режима после подтверждённого yield, перекрытие на разных OS-потоках, тот же Task/token/frame; в own-teardown callback входит до закрытия права), 105-TEARDOWN-RACE-2 met (callback-win: teardown видит RESUME_HELD и ждёт, один прямой resume 42/35; teardown-win: stage12 отказ claim=0/resume_count=0, порядок gate/ветки отказа статикой), 105-TEARDOWN-RACE-3 unverified (exactly-once destroys/token/handle и liveRoots=0 наблюдались, но сохраняемая ownership-запись живёт до конца процесса и не различены preallocated-store без ресурсов операции и оставшийся отдельно приобретённый ресурс); finding step36-ownership-record-lifetime блокирует приёмку как unverified, дефект реализации не подтверждён; маршрут CHECK→DO только сбор доказательств, действие step36-ownership-record-lifetime раунд 1; счётчики не менять, коммит только после приёмки. Evidence-only раунд 1 выполнен на неизменённом кандидате (см. DO result выше; scout-наблюдение ses_d46b995daffenkZlvZM2BKJN1e sha256 {SCOUT}); recheck не запускался.")
cf_anchor="compat + task-start PASS, hashes-step36)"
assert cf_anchor in sec
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step36/{{check-report-step36-r1.md, scout-step36-ownership-record-lifetime.md, step36-ownership-record-lifetime-round1.md, evidence_round1_36.py, round1_status36.py}} → припиненные дословно CHECK r1 (not accepted, evidence-only) и scout-наблюдение + evidence раунда 1 step36-ownership-record-lifetime (binding пинов bridge/host/compiler к уже записанным трассам; кандидат без изменений)
- .pdca/issue-104-105/rv1/step36/logs/{{round1-binding-step36.log}} → binding-лог раунда 1 (хеши/строки исходников и трасс по сохранённым свидетельствам, без сборок и перепрогонов)""")
# (Git-state attested/round1 text already appended globally via anchor #2 above)
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | CHECK r1 pinned verbatim (ses_d46bb17eeffekpW2znXS7KP72q): verdict not accepted at N=36/r=1/n=1/3 — 105-TEARDOWN-RACE-1 met, 105-TEARDOWN-RACE-2 met, 105-TEARDOWN-RACE-3 unverified (exactly-once destroys/token/handle release, liveRoots=0 and retired refusal observed, but the separate ownership record lives to process end and tracks do not distinguish a preallocated-store record holding no operation resources from a separately acquired resource remaining after both attempts); finding step36-ownership-record-lifetime blocks acceptance as unverified, no product defect confirmed; route CHECK->DO evidence-only round 1 action step36-ownership-record-lifetime; candidate/counters/defect history unchanged, attempt not spent, commit only after acceptance | step36/check-report-step36-r1.md (sha256 {CHK})\n"
row_do=f"{NOW} | DO | r1 | n=1 | evidence-only round 1 (action step36-ownership-record-lifetime; candidate/counters unchanged, no builds/reruns/new attempt/commit): pinned CHECK r1 + scout observation verbatim; independently recomputed frozen pins (bridge b855b9cd…, host 1a372264…, compiler 72128018…, observation 3057135b…, packet efa8971b…, verify c652fea2…, all match) and bound preserved traces without reruns; ownership record is static scalar bookkeeping (struct token-pointer+state in preallocated g_ownership[128], bridge.c:146,170–174,239, no per-operation heap object, no GCHandle/Task/frame fields, pointer-value gate lookups only); separately acquired operation resources observed released before exit in both modes (GCHandle root Alloc host:340 -> Remove/Free :748–749, own-resume release callback log:95 liveRoots=0/releaseCount=1 second=0, own-teardown HOST_OWN_HANDLE_RELEASE log:85; token calloc bridge:441 -> retire-then-free :703 first/second 1/0 both modes; frames destroys=2 on A); limits recorded without overclaim (no heap census or low-level CLR handle-op trace, static bridge arrays live for process by design, ABA/pointer-reuse and general registry safety outside tested paths not claimed, Task object remains with fixture owner and its immediate collection not claimed); frozen for recheck pending fresh primary attestation of new checkpoint pair, no ready recheck receipt before attestation; CHECK not run in this dispatch | step36/step36-ownership-record-lifetime-round1.md (sha256 {EV}); logs/round1-binding-step36.log (sha256 {BIND}); step36/scout-step36-ownership-record-lifetime.md (sha256 {SCOUT}); logs/external-checkpoint-copy-round1-step36.log (written at copy)\n"
assert t.endswith("\n")
t=t+row_check+row_do
open(STATUS,"w",encoding="utf-8").write(t)
print(f"round1 status recorded ses={SES} utc={NOW} chk_sha={CHK} scout_sha={SCOUT} ev_sha={EV} bind_sha={BIND} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
