#!/usr/bin/env python3
"""Evidence-only regression-receipt round 1 bookkeeping for Step 28.
Pin corrective-recheck CHECK, record the one-identical-predicate
red/green receipt on preserved traces. No candidate/build/counter changes."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
PAIR="d9e7d7b519c80b9d1c42ba0ebc79996cbcca96a4c6e62ee13582f23673302fb1"
HEAD="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_")
assert sha(STATUS)==PAIR and sha(EXT)==PAIR
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD
CHK=sha(STEP+"/check-report-step28-corrective-recheck.md")
PRED=sha(STEP+"/regression_loop_dispatch28.py")
SUMM=sha(STEP+"/logs/regression-summary.log")
REDLOG=sha(STEP+"/logs/regression-red-old-001.log")
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
# Steps index
rep("comparable red/green); overlay pdca-dotnet)",
    f"comparable red/green); corrective recheck not accepted evidence-only (behavior confirmed, 105-PENDING-1 unverified only for missing same-executable regression receipt; action step28-pending-loop-dispatch-regression-receipt round 1); regression evidence FROZEN pending attestation (logs/regression-summary.log sha256 {SUMM}; predicate regression_loop_dispatch28.py sha256 {PRED}; red exit 1 missing dispatch, green 5x exit 0; candidate unchanged, no builds/reruns); overlay pdca-dotnet)")
# Checkpoint append
anchor="Corrective freeze шага 28 (n=2): исправленный кандидат (observation sha256 83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6; host Program.cs sha256 ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118) заморожен после corrective-записи fix 1; копия этого финального status в тот же внешний путь выполняется сразу после записи; доказательство — logs/external-checkpoint-copy-freeze-step28.log; аттестация пары PENDING primary, до неё reliance нет и финальный ready receipt не выпускается; status после копии не изменяется."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Corrective-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1159798/1159798; mtimes 2026-12-27 23:38:46 +0500 / 23:38:50 +0500; log: logs/external-checkpoint-copy-freeze-step28.log); corrective recheck (ses_d473c3ed5ffed37RVyXbXnDzwj) `not accepted` evidence-only при n=2/3 (исправление поведения подтверждено, дефект не воспроизводится, нового дефекта нет, 105-PENDING-2..4 met, 105-PENDING-1 unverified только по отсутствию одной исполняемой регрессионной проверки red-vs-green по §Code evidence requirements); evidence-only раунд 1 (action step28-pending-loop-dispatch-regression-receipt) выполнен одним идентичным предикатом на сохранённых трассах без пересборок/перепрогонов (regression-summary sha256 {SUMM}); resume для recheck #2 — свежая primary attestation regression-пары, ready receipt только после неё.",1)
# DO result append after corrective frozen paragraph
rep("Кандидат заморожен pending primary attestation + CHECK (recheck).",
    f"Кандидат заморожен pending primary attestation + CHECK (recheck). Evidence-only раунд 1 (action step28-pending-loop-dispatch-regression-receipt; кандидат/счётчики без изменений, пересборок и перепрогонов нет): один и тот же исполняемый предикат regression_loop_dispatch28.py (sha256 {PRED}; evidence helper, не deliverable; без режимного флага, вход — сохранённая трасса) применён к сопоставимым трассам — RED run-red-old-001.log: exit 1, FAIL именно по `missing required owner-loop dispatch: count=0 expected=3` (остальные проверки PASS); GREEN run-pending-001/002/003/seed0/seed10: exit 0 PASS каждый (3 bound dispatch-события между ACK и gate, результаты пересчитаны из замороженной libpendingawait.so sha256 067dc548…5dae). Лог на случай: logs/regression-<case>.log (argv/UTC/exit/stdout/stderr + хеши трассы/предиката/библиотеки), сводка logs/regression-summary.log sha256 {SUMM} RESULT=PASS (red отклонён по dispatch, green принят).")
# CHECK record append corrective recheck paragraph
rep("recheck — после свежей primary attestation corrective freeze-пары.",
    f"recheck — после свежей primary attestation corrective freeze-пары.\n\nCORRECTIVE RECHECK выполнен (тот же CHECK ses_d473c3ed5ffed37RVyXbXnDzwj; припинен дословно: .pdca/issue-104-105/rv1/step28/check-report-step28-corrective-recheck.md, sha256 {CHK}): вердикт `not accepted` при N=28/r=1/n=2/3 — исправление поведения подтверждено (в пяти прогонах поток-владелец обработал по три независимые работы после yield и до gate того же pending Task; исходный хост с теми же аргументами/библиотекой exit 0 и 42, но 0 таких работ), дефект step28-pending-loop-dispatch-absent не воспроизводится, нового дефекта нет, 105-PENDING-2 met, 105-PENDING-3 met, 105-PENDING-4 met, 105-PENDING-1 unverified ТОЛЬКО по обязательному регрессионному свидетельству §Code evidence requirements (отдельные verifier PASS-отсутствие/PASS-наличие не равны зафиксированному отказу той же исполняемой проверки на исходной версии); маршрут CHECK→DO evidence-only раунд 1 (action step28-pending-loop-dispatch-regression-receipt). Раунд выполнен одним идентичным предикатом на сохранённых трассах (RED exit 1 именно missing dispatch; GREEN 5×exit 0; logs/regression-summary.log sha256 {SUMM}); кандидат/счётчики без изменений, коммита нет; recheck #2 — после свежей primary attestation regression-пары. Миграция A→B и отложенные требования #105 не засчитаны.")
# Defect history recurrence note
rep("step28-pending-loop-dispatch-round1.md (sha256 dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37) | last recurrence: none; escalation: n/a (first fix)",
    f"step28-pending-loop-dispatch-round1.md (sha256 dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37; regression receipt logs/regression-summary.log sha256 {SUMM}) | last recurrence: none (not reproduced at corrective recheck n=2; regression receipt round1 recorded); escalation: n/a (first fix)")
# Changed files bullets after corrective logs bullet
marker="- .pdca/issue-104-105/rv1/step28/logs/* (corrective)"
i=t.index(marker); j=t.index("\n", i)
add=(f"\n- .pdca/issue-104-105/rv1/step28/{{check-report-step28-corrective-recheck.md, regression_loop_dispatch28.py, run_regression_receipt28.py, regression_status28.py}} → припиненный дословно corrective-recheck CHECK (ses_d473c3ed5ffed37RVyXbXnDzwj; поведение подтверждено, не хватает одной исполняемой регрессионной проверки) + evidence-only предикат (один предикат без режимного флага на сохранённую трассу; artifact-bound результаты) и его wrapper/статус-скрипты\n"
     f"- .pdca/issue-104-105/rv1/step28/logs/regression-*.log → regression receipt round 1: per-case argv/UTC/exit/stdout/stderr с хешами трасс/предиката/библиотеки; RED exit 1 missing dispatch, GREEN 5×exit 0; regression-summary.log RESULT=PASS")
t=t[:j]+add+t[j:]
row1=f"{NOW} | CHECK | r1 | n=2 | corrective recheck verdict pinned verbatim (ses_d473c3ed5ffed37RVyXbXnDzwj; verdict not accepted at N=28/r=1/n=2 — behavior fix confirmed (owner thread processed 3 independent works after yield and before gate in 5 runs; original host same argv/library exit 0 result 42 with 0 such works), defect step28-pending-loop-dispatch-absent not reproduced, no new defect, 105-PENDING-2 met, 105-PENDING-3 met, 105-PENDING-4 met, 105-PENDING-1 unverified ONLY for the mandatory same-executable regression receipt per Code evidence requirements (separate verifier PASS-absent/PASS-present is not a recorded failure of the same predicate on the original); route CHECK->DO evidence-only round 1 action step28-pending-loop-dispatch-regression-receipt; candidate/counters unchanged, no commit) | step28/check-report-step28-corrective-recheck.md (sha256 {CHK})\n"
row2=f"{NOW} | DO | r1 | n=2 | evidence-only round 1 (action step28-pending-loop-dispatch-regression-receipt; candidate/counters unchanged, no builds/reruns/new attempt/commit): one identical executable predicate regression_loop_dispatch28.py sha256 {PRED} (evidence helper, not a deliverable change; no mode flag; case = preserved trace) applied to RED logs/run-red-old-001.log -> exit 1 FAIL specifically 'missing required owner-loop dispatch: count=0 expected=3' (all other checks PASS), and to GREEN logs/run-pending-001/002/003/seed0/seed10.log -> exit 0 PASS each (3 bound dispatch events between ACK and gate, results recomputed from frozen libpendingawait.so sha256 067dc548…5dae); per-case logs/regression-*.log with exact argv/UTC/exits/stdout/stderr and trace/predicate/library hashes; summary logs/regression-summary.log sha256 {SUMM} RESULT=PASS; frozen for recheck pending fresh primary attestation of the regression checkpoint pair, no ready receipt before attestation; CHECK not run in this dispatch | step28/logs/regression-summary.log (sha256 {SUMM}); step28/regression-red-old-001.log (sha256 {REDLOG}); step28/regression_loop_dispatch28.py (sha256 {PRED}); logs/external-checkpoint-copy-regression-step28.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"regression round1 recorded ses={SES} utc={NOW} pre_sha={PAIR} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} chk={CHK} pred={PRED} summ={SUMM}")
