#!/usr/bin/env python3
"""Open accepted ACT for Step 18: pin accepted recheck #2 + independence in
status, phase DO->ACT, record stays OPEN pending retrospective. No product
change, no next step, no commit yet, no external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="79b67a07811e416db7894fdbe47e842f01d3b721c6c14698775a1b4457b7e1ae", sha(STATUS)
acc=sha(STEP+"/check-report-step18-accepted.md"); indep=sha(STEP+"/check-independence-actual-runs-step18.md"); pkt=sha(STEP+"/retrospective-step18-ready.md")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
li=t.index("Current step: 18 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert "Phase: DO" in line
line=line.replace("Phase: DO","Phase: ACT",1)
t=t[:li]+line+t[lj:]
si=t.index("### Step 18\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `open` · outcome: `pending`")
srep("\n#### ACT record\n",
 f"\nRecheck #2 выполнен (ses_d4819ec69ffeUUn6CI8ftBGKqp; припинен дословно: .pdca/issue-104-105/rv1/step18/check-report-step18-accepted.md, sha256 {acc}): вердикт `accepted` при N=18/r=1/n=3/3 — 104-ISO-TIME-1 met (24 запуска exit 0, публикация после yield, однократный resume той же frame, lowering+косвенный вход O0/O2, без файлового I/O/libuv worker), ISO-TIME-2 met (verify 278/278, 48000 пар, entry+resume, gap/destroy исключены), ISO-TIME-3 met (observation:36–60 и сводка DO сверены с пересчётом всех 24 распределений corrective-claims-check exit 0; медианы пар 54–152 нс, 23/24 в 54–97 нс; выброс и непересекающиеся интервалы сохранены, условия и фиксированный порядок указаны, наблюдаемое отделено от причинного); ключ 104-ISO-TIME-3/report-vs-run-logs — повтор ОПРОВЕРГНУТ (resume ≤11 нс в 10/12 с исключениями +32/+44; entry 10/12 с другим набором исключений; точный порядок подтверждён во всех трёх сериях; исправления первого CHECK сохранены); маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step18/check-independence-actual-runs-step18.md (sha256 {indep}) — DO ses_d481fa8eeffecjHp6uiqWj3o46 opencode-go/muse-ember-1.1#max 189 records vs CHECK ses_d4819ec69ffeUUn6CI8ftBGKqp openai/gpt-6.2-sol#high 18 records, escalation ses_d48108c5cffeJj5srqduPLI94C openai/gpt-6.3-astra#xhigh 3 records advisory only; 0 errors, no failover.\n\n#### ACT record\n")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+"\nACT открыт для Step 18 (accepted outcome incl. both corrective attempts записан; record остаётся OPEN pending retrospective; retrospective-ready пакет: retrospective-step18-ready.md sha256 "+pkt+" — только act.md §Retrospective дословно + exact scope inputs, без check.md/overlay; кандидат/counters/defect history (incl. recurrence + expert) сохранены, продукт не меняется, следующий шаг не открывается, коммита до ретроспективы нет, внешнего refresh в этом диспетче нет).\n\n"+sec[aj:]
srep("last recurrence: CONFIRMED at recheck n=2",
     "last recurrence: none after fix 2 (recurrence confirmed at recheck n=2 on fix-1 assertions, then refuted at recheck #2 n=3)")
srep("fix 2 applied at n=3, recurrence pending recheck #2 — this expert conclusion is consumed and must not be reused for a later fix",
     f"fix 2 applied at n=3 and CONFIRMED at recheck #2 (check-report-step18-accepted.md sha256 {acc}), recurrence refuted — this expert conclusion is consumed and must not be reused for a later fix")
gi=sec.index("#### Git state")
add=f"""- .pdca/issue-104-105/rv1/step18/{{check-report-step18-accepted.md, check-independence-actual-runs-step18.md}} → припиненные дословно accepted recheck #2 вердикт (ses_d4819ec69ffeUUn6CI8ftBGKqp) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step18/{{retrospective-step18-ready.md, build_retro_packet18.py, open_act_status18.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики (ACT open, продукт без изменений)
"""
sec=sec[:gi]+add+"\n"+sec[gi:]
t=t[:si]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=3 | accepted recheck #2 verdict pinned verbatim (ses_d4819ec69ffeUUn6CI8ftBGKqp; ISO-TIME-1..3 met, key 104-ISO-TIME-3/report-vs-run-logs recurrence REFUTED (resume <=11ns 10/12 exceptions +32/+44, entry 10/12 different exceptions, exact order confirmed all series, first-CHECK fixes retained); route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 189 records incl. both corrective attempts vs CHECK gpt-6.2-sol#high 18 records incl. 2 rechecks, escalation gpt-6.3-astra#xhigh 3 records advisory only, 0 errors, no failover) | step18/check-report-step18-accepted.md (sha256 {acc}); step18/check-independence-actual-runs-step18.md (sha256 {indep})\n"
row2=f"{NOW} | ACT | r1 | n=3 | ACT opened for Step 18 (accepted outcome recorded incl. both corrective attempts; record stays OPEN pending retrospective; Step 18 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect+expert history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include host source, twice-corrected observation + n=1/n=2 snapshots, canonical run-001 IR/objects and reproducible recipe/evidence incl. corrective logs, not status alone), no external checkpoint refresh this dispatch | step18/retrospective-step18-ready.md (sha256 {pkt}); .pdca/status/issue-104-105.md (§Step 18)\n"
assert t.endswith("\n"); t=t+row1+row2
open(STATUS,"w").write(t)
print(f"ACT opened step18 utc={NOW} acc={acc} indep={indep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
