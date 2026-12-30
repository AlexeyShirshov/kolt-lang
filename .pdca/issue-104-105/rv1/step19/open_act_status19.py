#!/usr/bin/env python3
"""Open accepted ACT for Step 19: pin accepted CHECK + independence in
status, phase DO->ACT, record stays OPEN pending retrospective. No product
change, no next step, no commit yet, no external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step19"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="6ef35be50a81666804a96243a30f9113e920f6d8957f810598e0643a9e215783", sha(STATUS)
acc=sha(STEP+"/check-report-step19-accepted.md"); indep=sha(STEP+"/check-independence-actual-runs-step19.md"); pkt=sha(STEP+"/retrospective-step19-ready.md")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
li=t.index("Current step: 19 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert "Phase: DO" in line
line=line.replace("Phase: DO","Phase: ACT",1)
t=t[:li]+line+t[lj:]
si=t.index("### Step 19\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `open` · outcome: `pending`")
srep("\n#### ACT record\n",
 f"\nCHECK выполнен (ses_d47f4ee81ffeDkVhrRLh42wHQK; припинен дословно: .pdca/issue-104-105/rv1/step19/check-report-step19-accepted.md, sha256 {acc}): вердикт `accepted` при N=19/r=1/n=1/3 — 104-STACK-1 met (run_stack 437/437 ×3 exit 0; во всех 8 ячейках возврат при незавершённой операции, один успешный resume и один destroy с free того же кадра; выделенные .resume/.destroy в обоих уровнях; входной косвенный вызов `callq *%rax` отдельно от диспетчеризации продолжения; wrong-seed проба expected-negative), 104-STACK-2 met (exe-дизассемблер отделяет собственные кадры от глубины цепочки; O0 indirect entry 8+24+8+56+8=104 B, O2 destroy 8 B до __wrap_free; непокрытые ветви отмечены, неизвестные вклады за обёртками не обнулены), 104-STACK-3 met (verify 257/257; отдельные максимумы относительно RSP перед вызовом: entry 72–104 B, resume 56–120 B, destroy 8–120 B; 2000 measured после 500 warmup на прогон, разброс нулевой; persistent frame 40/72 B align 8 отдельно); дефектов кандидата не подтверждено, первоначальные сбои — инструменты сбора/сверки, итоговые проверки на тех же exe; маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step19/check-independence-actual-runs-step19.md (sha256 {indep}) — DO ses_d47fd0cfdffe1kkEOxFOcoOW9v opencode-go/muse-ember-1.1#max 83 records vs CHECK ses_d47f4ee81ffeDkVhrRLh42wHQK openai/gpt-6.2-sol#high 12 records; 0 errors, no failover.\n\n#### ACT record\n")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+"\nACT открыт для Step 19 (accepted outcome записан; record остаётся OPEN pending retrospective; retrospective-ready пакет: retrospective-step19-ready.md sha256 "+pkt+" — только act.md §Retrospective дословно + exact scope inputs, без check.md/overlay; кандидат/counters/defect history сохранены, продукт не меняется, следующий шаг не открывается, коммита до ретроспективы нет, внешнего refresh в этом диспетче нет).\n\n"+sec[aj:]
gi=sec.index("#### Git state")
add=f"""- .pdca/issue-104-105/rv1/step19/{{check-report-step19-accepted.md, check-independence-actual-runs-step19.md}} → припиненные дословно accepted вердикт (ses_d47f4ee81ffeDkVhrRLh42wHQK) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step19/{{retrospective-step19-ready.md, build_retro_packet19.py, open_act_status19.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики (ACT open, продукт без изменений)
"""
sec=sec[:gi]+add+"\n"+sec[gi:]
t=t[:si]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d47f4ee81ffeDkVhrRLh42wHQK; STACK-1..3 met, no confirmed candidate defects, tooling first-failures only; route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 83 records vs CHECK gpt-6.2-sol#high 12 records, 0 errors, no failover) | step19/check-report-step19-accepted.md (sha256 {acc}); step19/check-independence-actual-runs-step19.md (sha256 {indep})\n"
row2=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 19 (accepted outcome recorded; record stays OPEN pending retrospective; Step 19 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include host source, observation/do-report, canonical run-001 IR/objects and reproducible recipe/evidence incl. scripts/logs/reports, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step19/retrospective-step19-ready.md (sha256 {pkt}); .pdca/status/issue-104-105.md (§Step 19)\n"
assert t.endswith("\n"); t=t+row1+row2
open(STATUS,"w").write(t)
print(f"ACT opened step19 utc={NOW} acc={acc} indep={indep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
