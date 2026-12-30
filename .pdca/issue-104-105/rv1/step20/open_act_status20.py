#!/usr/bin/env python3
"""Open accepted ACT for Step 20: pin accepted CHECK + independence in
status, phase DO->ACT, record stays OPEN pending retrospective. No product
change, no next step, no commit yet, no external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step20"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="c692ecd52c84350dca8c30d69b82a3d31868c68ac91d0fae89e0eb3c20628e8b", sha(STATUS)
acc=sha(STEP+"/check-report-step20-accepted.md"); indep=sha(STEP+"/check-independence-actual-runs-step20.md"); pkt=sha(STEP+"/retrospective-step20-ready.md")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
li=t.index("Current step: 20 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert "Phase: DO" in line
line=line.replace("Phase: DO","Phase: ACT",1)
t=t[:li]+line+t[lj:]
si=t.index("### Step 20\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `open` · outcome: `pending`")
srep("\n#### ACT record\n",
 f"\nCHECK выполнен (ses_d47e38777ffeGEqidf5dXwKeoX; припинен дословно: .pdca/issue-104-105/rv1/step20/check-report-step20-accepted.md, sha256 {acc}): вердикт `accepted` при N=20/r=1/n=1/3 — 104-READ-ALLOC-1 met (три запуска host20 exit 0, 73/73 каждый; трассы подтверждают реальный submit, pending-возврат, callback 20 B, однократные cleanup/resume/destroy; знаменатель 100 подтверждённых чтений на серию, прогрев и open/close исключены; переиспользуемое хранилище описано), 104-READ-ALLOC-2 met (verify 58/58; пересчёт трёх сырых трасс: по 100 выделений кадра, 4000 запрашиваемых байт, 100 освобождений на серию; остальные категории и неатрибутированные в окнах — 0; отсутствие двойного счёта сверено с сырыми событиями; встроенные request/buffer не включены в запрашиваемые байты), 104-READ-ALLOC-3 met (разброса нет; dropped 10→10 после прогрева; probe semantics 13/13 — положительный контроль вне loop thread, запуск без preload = отсутствие трассы, не ноль); дефектов кандидата не подтверждено, сравнение с baseline a35bd10c… без изменений production/тестов; маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step20/check-independence-actual-runs-step20.md (sha256 {indep}) — DO ses_d47ebe0bdffe3nyH6tkkxyjWyr opencode-go/muse-ember-1.1#max 85 records vs CHECK ses_d47e38777ffeGEqidf5dXwKeoX openai/gpt-6.2-sol#high 8 records; 0 errors, no alternate model/variant or failover.\n\n#### ACT record\n")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+"\nACT открыт для Step 20 (accepted outcome записан; record остаётся OPEN pending retrospective; retrospective-ready пакет: retrospective-step20-ready.md sha256 "+pkt+" — только act.md §Retrospective дословно + exact scope inputs, без check.md/overlay; кандидат/counters/defect history сохранены, продукт не меняется, следующий шаг не открывается, коммита до ретроспективы нет, внешнего refresh в этом диспетче нет).\n\n"+sec[aj:]
gi=sec.index("#### Git state")
add=f"""- .pdca/issue-104-105/rv1/step20/{{check-report-step20-accepted.md, check-independence-actual-runs-step20.md}} → припиненные дословно accepted вердикт (ses_d47e38777ffeGEqidf5dXwKeoX) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step20/{{retrospective-step20-ready.md, build_retro_packet20.py, open_act_status20.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики (ACT open, продукт без изменений)
"""
sec=sec[:gi]+add+"\n"+sec[gi:]
t=t[:si]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d47e38777ffeGEqidf5dXwKeoX; READ-ALLOC-1..3 met, no confirmed candidate defects, pre-freeze tooling first-failures only; route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 85 records vs CHECK gpt-6.2-sol#high 8 records, 0 errors, no alternate model/variant or failover) | step20/check-report-step20-accepted.md (sha256 {acc}); step20/check-independence-actual-runs-step20.md (sha256 {indep})\n"
row2=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 20 (accepted outcome recorded; record stays OPEN pending retrospective; Step 20 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include host20/interposer sources, observation/do-report, canonical run-001 IR/object and reproducible recipe/evidence incl. scripts/logs/reports/traces, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step20/retrospective-step20-ready.md (sha256 {pkt}); .pdca/status/issue-104-105.md (§Step 20)\n"
assert t.endswith("\n"); t=t+row1+row2
open(STATUS,"w").write(t)
print(f"ACT opened step20 utc={NOW} acc={acc} indep={indep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
