#!/usr/bin/env python3
"""Open accepted ACT for Step 23: pin dual accepted CHECK + independence,
record BOTH accepted scopes, phase DO->ACT, record stays OPEN pending
retrospective. #105 NOT opened, campaign NOT done. Frozen candidate
unchanged. No product change, no next step, no commit yet, no external
refresh this dispatch."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="618ad3493e247a19afd2e20f825b7a47f31a525052a9a8d620cf53c8e661fdf4", sha(STATUS)
assert sha(STEP+"/final-report-104.md")=="d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8"
acc=sha(STEP+"/check-report-step23-accepted.md"); indep=sha(STEP+"/check-independence-actual-runs-step23.md"); pkt=sha(STEP+"/retrospective-step23-ready.md")
assert acc=="8e9958e3e4998d45d331697f57437980cfeaae429dda1ad5a6c476909d2727e4", acc
assert indep=="322cdae3a0f6fc72e23254fae591a6a85d76d55ad3c502616072db59bb019c86", indep
assert pkt=="4b22ccae149cdf0f305ce5e03e2c6566ed70b51b7f01888b4bab0df8ed357386", pkt
t=open(STATUS,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
li=t.index("Current step: 23 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert "Phase: DO" in line
line=line.replace("Phase: DO","Phase: ACT",1)
t=t[:li]+line+t[lj:]
si=t.index("### Step 23\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `open` · outcome: `pending`")
srep("\n#### ACT record\n",
 f"\nCHECK выполнен recheck'ом (ses_d47b962c1ffesih9R5a2mPF7sb; припинен дословно dual-verdict: .pdca/issue-104-105/rv1/step23/check-report-step23-accepted.md, sha256 {acc}): вердикт `accepted` при N=23/r=1/n=2/3 по ОБОИМ scope — (A) шаг 23: 104-O4 met (callee-allocated 40/72 B align 8; внутри цели 1 frame allocation/read без смены ABI при indirect O0/O2 exit 0, matrix 321/321 x3; destroy vs .cleanup различены, слияние из отсутствия символа не выводится, sync C ABI отделён), 104-E5 met (GO прототип / NO-GO production обоснованы; 39–76 ч-д — оценка с допущениями/исключениями, не срок; observed vs static отделены, terminal destroy трактован корректно); находки первого CHECK по ключам 104-O4/outlined-cleanup-attribution и 104-E5/terminal-destroy-guard — повторение `refuted`, fix 1 подтверждён по обоим; новых блокирующих дефектов нет. (B) полный gate #104 accepted: все ID 104-ST1..104-N2 met по принятым свидетельствам (standalone генератор/verify/lowering/object, реальное чтение success/reject-injection/async/cancel, allocations 300x40B PLT-scope, LOC 267/858, O0/O2+direct/indirect матрица 321/321, hook timing 54–152 нс без causal attribution, stack covered+UNKNOWN, handoff оба порядка, sync baseline n=4096 11722/5872 нс/batch native-only); пределы CHECK: нет production ABI, static ownership safety, stack upper bound, causal indirect cost или CLR behaviour; реальный немедленный отказ libuv и cancel-гонка вне проверенных сценариев. Маршрут CHECK → ACT; #105 открывается только отдельным PLAN-решением после ACT, кампания не завершена. Независимость actual-run (отдельно, literal primary attestation): step23/check-independence-actual-runs-step23.md (sha256 {indep}) — DO ses_d47be6d36ffepTo1w0gEMG56tR pdca-executor opencode-go/muse-ember-1.1#max 94 assistant records vs CHECK ses_d47b962c1ffesih9R5a2mPF7sb pdca-check openai/gpt-6.2-sol#high 18 records (initial + recheck); 0 errors в обеих сессиях, no alternate model/variant or failover.\n\n#### ACT record\n")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"\nACT открыт для Step 23 (оба accepted scope записаны: (A) итоговый отчёт #104 по 104-O4/104-E5 и (B) полный gate #104 по всем исходным требованиям; record остаётся OPEN pending retrospective; retrospective-ready пакет: retrospective-step23-ready.md sha256 {pkt} — только act.md §Retrospective дословно + exact scope inputs, без candidate-check contract/overlay; кандидат/counters/defect history сохранены, замороженный кандидат не меняется, продукт не меняется, #105 НЕ открывается и кампания done НЕ помечается, коммита до retrospective closure нет, внешнего refresh в этом диспетче нет; последующий локальный автокоммит принятого шага 23 — только после retrospective closure narrow-манифестом, включающим исправленный final-report и снимки n=1, do-report, скрипты/логи, отчёты CHECK обоих раундов + независимость + retrospective, plan/checkpoint refs, не status в одиночку; push/PR запрещены без свежего show+approve).\n\n"+sec[aj:]
gi=sec.index("#### Git state")
add=f"""- .pdca/issue-104-105/rv1/step23/{{check-report-step23-accepted.md, check-independence-actual-runs-step23.md}} → припиненные дословно dual accepted вердикт recheck (A+B, ses_d47b962c1ffesih9R5a2mPF7sb) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step23/{{retrospective-step23-ready.md, build_retro_packet23.py, open_act_status23.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики (ACT open, продукт без изменений)
"""
sec=sec[:gi]+add+"\n"+sec[gi:]
t=t[:si]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=2 | accepted dual verdict pinned verbatim on recheck (ses_d47b962c1ffesih9R5a2mPF7sb; (A) step report accepted — 104-O4 met callee-allocated 40/72B align8 1 alloc/read within-target indirect O0/O2 no extra alloc/ABI change, 104-E5 met scoped GO prototype/NO-GO production 39-76 person-days estimate not deadline; both first-CHECK findings recurrence refuted, fix 1 confirmed (cleanup attribution + terminal destroy guard); no new blocking defects. (B) full #104 gate accepted — all original IDs 104-ST1..104-N2 met on accepted evidence; route CHECK->ACT; #105 only by separate PLAN decision after ACT, campaign not done); actual-run independence pinned separately (DO muse-ember-1.1#max 94 records vs CHECK gpt-6.2-sol#high 18 records, 0 errors, no failover) | step23/check-report-step23-accepted.md (sha256 {acc}); step23/check-independence-actual-runs-step23.md (sha256 {indep})\n"
row2=f"{NOW} | ACT | r1 | n=2 | ACT opened for Step 23 (BOTH accepted scopes recorded: step report + full #104 gate; record stays OPEN pending retrospective; Step 23 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, frozen candidate unchanged, no product change, #105 NOT opened, campaign not marked done, no next step opened/chosen, no commit yet (later autocommit after retrospective closure must include corrected final-report + n=1 snapshots, do-report, scripts/logs/reports incl. both CHECK rounds + independence + retrospective, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step23/retrospective-step23-ready.md (sha256 {pkt}); .pdca/status/issue-104-105.md (§Step 23)\n"
assert t.endswith("\n"); t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step23 utc={NOW} acc={acc} indep={indep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
