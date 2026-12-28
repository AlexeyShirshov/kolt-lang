#!/usr/bin/env python3
"""Open accepted ACT for Step 21: pin accepted CHECK + independence in
status, phase DO->ACT, record stays OPEN pending retrospective. Record
CHECK's non-blocking caveat as ACT metadata only; frozen candidate
unchanged. No product change, no next step, no commit yet, no external
refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step21"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="e2734527f8df2c39799e22105925d61e62a751ba3febd7a89145a1f1487f8dfe", sha(STATUS)
acc=sha(STEP+"/check-report-step21-accepted.md"); indep=sha(STEP+"/check-independence-actual-runs-step21.md"); pkt=sha(STEP+"/retrospective-step21-ready.md")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
li=t.index("Current step: 21 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert "Phase: DO" in line
line=line.replace("Phase: DO","Phase: ACT",1)
t=t[:li]+line+t[lj:]
si=t.index("### Step 21\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `open` · outcome: `pending`")
srep("\n#### ACT record\n",
 f"\nCHECK выполнен (ses_d47d5b735ffeKwOpyc3Na61l5m; припинен дословно: .pdca/issue-104-105/rv1/step21/check-report-step21-accepted.md, sha256 {acc}): вердикт `accepted` при N=21/r=1/n=1/3 — 104-LOC-1 met (принятая версия шага 17 O0/direct/small: генератор IR 267 = 346−32−47, runtime glue 858 = 943−48−37, каждый исходник один раз; измерительная обвязка явно включена и показана отдельно; сгенерированный/машинный/сторонний код исключён; count_loc21 exit 0, 28/28), 104-WORKER-1 met (трассы шагов 17/20 подтверждают возврат управления хосту до callback и доставку на loop-потоке; шаг 18 измеряет другую величину — медиана пары entry/resume 64 нс ×3 серии O0/direct/small с hook без uv_fs_read; ни цифра, ни порядок событий реального чтения не измеряют очередь пула, длительность файлового вызова на worker или полное время чтения; verify_step21 exit 0, 45/45); блокирующих дефектов нет; маршрут CHECK → ACT. Неблокирующее замечание CHECK записано как ACT-метаданные только (кандидат не меняется): фраза «неизмерены и не равны нулю» (observation строки 249–258) сильнее свидетельств — ненулевое значение не установлено; «не измерено» означает ни ноль, ни доказанное ненулевое значение. Независимость actual-run (записана отдельно literal primary attestation): step21/check-independence-actual-runs-step21.md (sha256 {indep}) — DO ses_d47dac4a5ffehHM0Rg3BpDJpVd opencode-go/muse-ember-1.1#max 59 records vs CHECK ses_d47d5b735ffeKwOpyc3Na61l5m openai/gpt-6.2-sol#high 6 records; 0 errors, no alternate model/variant or failover.\n\n#### ACT record\n")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+"\nACT открыт для Step 21 (accepted outcome записан; неблокирующее замечание CHECK — ACT-метаданные только, замороженный отчёт/кандидат без изменений; record остаётся OPEN pending retrospective; retrospective-ready пакет: retrospective-step21-ready.md sha256 "+pkt+" — только act.md §Retrospective дословно + exact scope inputs, без check.md/overlay; кандидат/counters/defect history сохранены, продукт не меняется, следующий шаг не открывается, коммита до ретроспективы нет, внешнего refresh в этом диспетче нет).\n\n"+sec[aj:]
gi=sec.index("#### Git state")
add=f"""- .pdca/issue-104-105/rv1/step21/{{check-report-step21-accepted.md, check-independence-actual-runs-step21.md}} → припиненные дословно accepted вердикт (ses_d47d5b735ffeKwOpyc3Na61l5m) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step21/{{retrospective-step21-ready.md, build_retro_packet21.py, open_act_status21.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики (ACT open, продукт без изменений)
"""
sec=sec[:gi]+add+"\n"+sec[gi:]
t=t[:si]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d47d5b735ffeKwOpyc3Na61l5m; 104-LOC-1 met 267/858, 104-WORKER-1 met delivery-vs-hook separation, no blocking defects; non-blocking caveat recorded: 'not measured and not equal to zero' phrasing stronger than evidence, nonzero not established — ACT metadata only, candidate unchanged; route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 59 records vs CHECK gpt-6.2-sol#high 6 records, 0 errors, no alternate model/variant or failover) | step21/check-report-step21-accepted.md (sha256 {acc}); step21/check-independence-actual-runs-step21.md (sha256 {indep})\n"
row2=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 21 (accepted outcome recorded; non-blocking CHECK caveat as ACT metadata only; record stays OPEN pending retrospective; Step 21 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, frozen report unchanged, no product change, no next step opened/chosen, no commit yet (later autocommit must include observation/do-report/manifest, scripts/logs/reports incl. verdict+independence+retrospective, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step21/retrospective-step21-ready.md (sha256 {pkt}); .pdca/status/issue-104-105.md (§Step 21)\n"
assert t.endswith("\n"); t=t+row1+row2
open(STATUS,"w").write(t)
print(f"ACT opened step21 utc={NOW} acc={acc} indep={indep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
