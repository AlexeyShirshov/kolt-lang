#!/usr/bin/env python3
"""Evidence-only round 1 bookkeeping for Step 28: pin CHECK r1, record the
loop-dispatch investigation limits on the unchanged frozen candidate.
No product/candidate/counter changes, no runs, no commit."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
PAIR="163f8b823f95e349c8a9be251712947685df6dbbe9de7b5aeac5b74c83d9db99"
HEAD="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR and sha(EXT)==PAIR
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD, (top,head)
CHK=sha(STEP+"/check-report-step28-r1.md")
OBS1=sha(STEP+"/step28-pending-loop-dispatch-round1.md")
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# 1. Steps index: append round-1 outcome to the step28 evidence locator
rep("verify 124/124 PASS, compat PASS); overlay pdca-dotnet)",
    f"verify 124/124 PASS, compat PASS); CHECK r1 not accepted evidence-only (105-PENDING-1 unverified loop-dispatch; 105-PENDING-2..4 met; action step28-pending-loop-dispatch round 1); evidence round1 FROZEN pending attestation (step28-pending-loop-dispatch-round1.md sha256 {OBS1}; check-report-step28-r1.md sha256 {CHK}; candidate unchanged, no new runs); overlay pdca-dotnet)")
# 2. Checkpoint: append attested + round1 resume sentence
anchor="status после копии не изменяется до свежей аттестации."
assert t.count(anchor)>=1
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1135804/1135804; mtimes 2026-12-27 23:27:50 +0500 / 23:27:54 +0500; log: logs/external-checkpoint-copy-freeze-step28.log) — superseding 9ba9e49f… pair; CHECK (ses_d473c3ed5ffed37RVyXbXnDzwj) r1 not accepted evidence-only (105-PENDING-1 unverified: LOOP_PROGRESS markers are Task/token checks, not event-loop work dispatch; 105-PENDING-2..4 met; no product defect confirmed); evidence-only раунд 1 (action step28-pending-loop-dispatch) выполнен read-only расследованием на неизменённом кандидате: в замороженном хосте между yield ack (Program.cs:442-444) и gate (Program.cs:459) нет механизма диспетча; единственный путь — изменение хоста (required deliverable), поэтому работа остановлена с точными пределами, подмены хоста нет; resume для recheck — свежая primary attestation round1-пары, ready recheck receipt только после неё.",1)
# 3. DO result (step28): append round1 paragraph after the frozen summary end
rep("все остальные требования #105 сохранены. Вердикт принадлежит CHECK.",
    f"все остальные требования #105 сохранены. Вердикт принадлежит CHECK. Evidence-only раунд 1 (action step28-pending-loop-dispatch; кандидат/счётчики без изменений, прогоны не повторялись): read-only расследование замороженного хоста (Program.cs sha256 80223112…7b0e; libpendingawait.so 067dc548…5dae; PendingPendingHost e11ac5a7…93dc2; run-pending-001.log 0b2f0440…902a0a) показало, что между HOST_YIELD_ACK (Program.cs:442-444) и Reader.CompletePending (Program.cs:459) поток-владелец выполняет только диагностический цикл LOOP_PROGRESS (Program.cs:445-454); поисками Queue/Timer/SynchronizationContext/Post/Send/Run/Dispatch по замороженному хосту и мосту механизма диспетча не найдено, единственный wait — _doneEvent.Wait после gate. Рассмотренные маршруты: существующие моды (диспетча нет), отдельный probe-хост (подмена хоста, запрещено), внешнее инструментарование процесса (работа шима/отладчика, не цикла кандидата), повторы с внешней паузой (окна ожидания нет) — ни один не даёт честного candidate-bound наблюдения без изменения замороженного хоста. Точный вывод: запрошенная трасса требует существенного изменения required deliverable (новый хост-режим с реальной обработкой не связанной с resume работы циклом на потоке-владельце до gate), поэтому evidence-only работа остановлена с пределами в step28-pending-loop-dispatch-round1.md (sha256 {OBS1}); дефект реализации не подтверждён, 105-PENDING-1 остаётся unverified только в loop-dispatch части. Кандидат заморожен для recheck pending fresh primary attestation, ready receipt до неё не выпускается.")
# 4. CHECK record (step28): replace the not-run line (anchor: step28-only
# following ACT/Lessons/Changed-files context)
old_check=("not run: DO not finished (candidate freeze pending)\n\n#### ACT record\n\npending\n\n"
           "#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n"
           "#### Defect history\n\nnone\n\n#### Changed files\n\n"
           "- .pdca/status/issue-104-105.md → открытие шага 28")
assert t.count(old_check)==1, t.count(old_check)
new_check_tail=("\n\n#### ACT record\n\npending\n\n"
           "#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n"
           "#### Defect history\n\nnone\n\n#### Changed files\n\n"
           "- .pdca/status/issue-104-105.md → открытие шага 28")
t=t.replace(old_check,
    f"CHECK r1 выполнен (ses_d473c3ed5ffed37RVyXbXnDzwj; припинен дословно: .pdca/issue-104-105/rv1/step28/check-report-step28-r1.md, sha256 {CHK}): вердикт `not accepted` при N=28/r=1/n=1/3 — 105-PENDING-1 unverified (реальная приостановка, регистрация, один is_completed запрос и подтверждение yield подтверждены, но три LOOP_PROGRESS показывают только проверки состояния Task/токена, а не обработку работы циклом событий), 105-PENDING-2 met (continuation→C ABI trampoline тем же токеном, frame-указатели совпадают с yield, прямой resume без очереди loop, повтор stage 9 отклонён), 105-PENDING-3 met (seed-frame spill/reload в lowered IR, 35 того же Task, пять прогонов 42/35/45), 105-PENDING-4 met (сильный handle до извлечения, один release, destroy’ы и token release по одному разу после done, команды/версии/target сохранены); подтверждённого дефекта реализации нет — обязательный пробел доказательства в loop-dispatch; маршрут CHECK→DO evidence-only раунд 1 (action step28-pending-loop-dispatch). Evidence-only раунд 1 выполнен read-only на неизменённом кандидате и остановлен с точными пределами: требуемая трасса достижима только изменением замороженного хоста (required deliverable), подмены хоста и продуктовой работы в раунде нет (step28-pending-loop-dispatch-round1.md sha256 {OBS1}); кандидат/счётчики/история дефектов без изменений, коммита нет; recheck — после свежей primary attestation round1-пары. Обязательная миграция A→B не засчитана." + new_check_tail,1)
# 5. Changed files: append bullets after the step28 logs bullet line
marker="- .pdca/issue-104-105/rv1/step28/logs/*"
i=t.index(marker); j=t.index("\n", i)
add=(f"\n- .pdca/issue-104-105/rv1/step28/{{check-report-step28-r1.md, step28-pending-loop-dispatch-round1.md}} → припиненный дословно CHECK r1 (ses_d473c3ed5ffed37RVyXbXnDzwj; 105-PENDING-1 unverified loop-dispatch, 105-PENDING-2..4 met) + evidence-only раунд 1: read-only расследование замороженного хоста/моста/трасс, рассмотренные маршруты и точный стоп с пределами (требуется изменение хоста required deliverable; подмены хоста нет); кандидат без изменений")
t=t[:j]+add+t[j:]
# 6. Progress log rows
row1=f"{NOW} | CHECK | r1 | n=1 | CHECK r1 pinned verbatim (ses_d473c3ed5ffed37RVyXbXnDzwj; verdict not accepted at N=28/r=1/n=1/3 — 105-PENDING-1 unverified (LOOP_PROGRESS entries show only Task/token state checks, not event-loop work processing while the same Task is pending), 105-PENDING-2 met, 105-PENDING-3 met, 105-PENDING-4 met; no product defect confirmed, evidence gap only; route CHECK->DO evidence-only round 1 action step28-pending-loop-dispatch; candidate/counters unchanged, no commit, other runs not repeated) | step28/check-report-step28-r1.md (sha256 {CHK})\n"
row2=f"{NOW} | DO | r1 | n=1 | evidence-only round 1 (action step28-pending-loop-dispatch; candidate/counters unchanged, no builds/reruns/new attempt/commit): read-only investigation of the frozen candidate (host Program.cs sha256 80223112…7b0e pending window lines 442-459 contains only the LOOP_PROGRESS diagnostic cycle; no Queue/Timer/SynchronizationContext/dispatch mechanism in host or bridge; preserved traces show only Task/token checks between HOST_YIELD_ACK and HOST_COMPLETING_GATE) and of permitted routes (existing modes have no dispatch; a separate probe host would substitute the host; external LD_PRELOAD/debugger/signal instrumentation would enact work outside the candidate loop; repeats cannot create a dispatch that the frozen code does not contain); exact conclusion recorded: the requested trace requires a substantive change to the frozen host (required deliverable — a pending mode that processes real unrelated work on the loop-owner thread between yield acknowledgement and gate opening), so evidence-only work stops here with honest limits, no substitute host and no product work; frozen for recheck pending fresh primary attestation of the round1 checkpoint pair, no ready recheck receipt before attestation; CHECK not run in this dispatch | step28/step28-pending-loop-dispatch-round1.md (sha256 {OBS1}); step28/check-report-step28-r1.md (sha256 {CHK}); logs/external-checkpoint-copy-round1-step28.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"round1 recorded ses={SES} utc={NOW} pre_sha={PAIR} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} chk={CHK} obs1={OBS1}")
