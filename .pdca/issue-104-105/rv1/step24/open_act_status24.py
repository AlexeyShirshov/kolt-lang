#!/usr/bin/env python3
"""Open accepted ACT for Step 24: pin accepted CHECK + independence,
record accepted diagnostic scope, phase DO->ACT, record stays OPEN pending
retrospective. Step 25 NOT opened, campaign NOT done. Frozen candidate
unchanged. No product change, no commit yet, no external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step24"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="d46f49cca366a6eb2b5f226e737fdd293544ce56289ffc76fce1098471a1fd2e", sha(STATUS)
assert sha(STEP+"/observation-step24.md")=="e5aea46c671fb2995b6b1f978474d2aa90313f682ca5cde6b551c8ca466d7b9e"
acc=sha(STEP+"/check-report-step24-accepted.md"); indep=sha(STEP+"/check-independence-actual-runs-step24.md"); pkt=sha(STEP+"/retrospective-step24-ready.md")
assert acc=="7cab66bdd1bbe1d6045ea4eaef0a9749f5c54f395775b43f5c35d727af73564d", acc
assert indep=="e8df78e14dd8f68de209ed931a18b7ef8bd8454985aefdb19c5c0422b8bd394d", indep
assert pkt=="ce2b8689237deaacdbb4b0351471bb18b234e30594d7bbe01dd5ba49ad4c8b60", pkt
t=open(STATUS,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
li=t.index("Current step: 24 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert "Phase: DO" in line
line=line.replace("Phase: DO","Phase: ACT",1)
t=t[:li]+line+t[lj:]
si=t.index("### Step 24\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `open` · outcome: `pending`")
srep("\n#### ACT record\n",
 f"\nCHECK выполнен (ses_d4787e242ffeiQYy654bamxyFc; припинен дословно verdict: .pdca/issue-104-105/rv1/step24/check-report-step24-accepted.md, sha256 {acc}): вердикт `accepted` при N=24/r=1/n=1/3 — принят ТОЛЬКО диагностический шаг 24, не #105 целиком; 105-BASE-1 met (входы различают получение без await / await с seed / прямой вызов; отклонения синтаксиса указаны; fixture+inspector exit 0, метаданные подтверждают точную декларацию, но не связывание), 105-BASE-2 met (21/21 прогонов: 6 exit 0, 15 диагностических exit 1; получение и task.await без вызова прошли frontend, task.await() отклонён KFE0002, в direct-caller отказ внутри callee; следующая граница для прошедших — недоступный binder test-s exit 1 / java exit 127), 105-BASE-3 met (первый подтверждённый пробел — синтаксис member-вызова для await-образца, отдельно указано, что нужно для связывания; dll2klib/bir2cir как managed-поддержка, ABI #104 как основа будущего native-пути, не доказательство); находки: синтаксический отказ подтверждён, интерпретация как CLR-binding error refuted; KSE0008/KSE0017, фактическое связывание и вывод suspension остаются `unverified` (нужен запуск binder'а) и не блокер этого диагностического шага; native lowering/исполнение/миграция той же корутины/гонки/смешанный синхронный прототип не засчитаны; подтверждённых дефектов кандидата нет; маршрут CHECK → ACT. Независимость actual-run (отдельно, literal primary attestation): step24/check-independence-actual-runs-step24.md (sha256 {indep}) — DO ses_d47a6a95fffeQ2LM7S8s5wV62S pdca-executor opencode-go/muse-ember-1.1#max 80 assistant records vs CHECK ses_d4787e242ffeiQYy654bamxyFc pdca-check openai/gpt-6.2-sol#high 7 records; 0 errors в обеих сессиях, no alternate model/variant or failover.\n\n#### ACT record\n")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"\nACT открыт для Step 24 (accepted scope записан: только диагностический шаг 24 по 105-BASE-1..3; record остаётся OPEN pending retrospective; retrospective-ready пакет: retrospective-step24-ready.md sha256 {pkt} — только act.md §Retrospective дословно + exact scope inputs, без candidate-check contract/overlay; кандидат/counters/defect history сохранены, замороженный кандидат не меняется, продукт не меняется, Step 25 НЕ открывается и кампания done НЕ помечается, коммита до retrospective closure нет, внешнего refresh в этом диспетче нет; последующий локальный автокоммит принятого шага 24 — только после retrospective closure narrow-манифестом, включающим observation/do-report/samples/fixture/inspector, скрипты/логи, CHECK+независимость+retrospective, plan/checkpoint refs, не status в одиночку; push/PR запрещены без свежего show+approve).\n\n"+sec[aj:]
gi=sec.index("#### Git state")
add=f"""- .pdca/issue-104-105/rv1/step24/{{check-report-step24-accepted.md, check-independence-actual-runs-step24.md}} → припиненные дословно accepted вердикт CHECK (ses_d4787e242ffeiQYy654bamxyFc) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step24/{{retrospective-step24-ready.md, build_retro_packet24.py, open_act_status24.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики (ACT open, продукт без изменений)
"""
sec=sec[:gi]+add+"\n"+sec[gi:]
t=t[:si]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d4787e242ffeiQYy654bamxyFc; ONLY diagnostic step 24 accepted at N=24/r=1/n=1/3, not #105 whole — 105-BASE-1 met, 105-BASE-2 met (21/21 runs: 6 exit0, 15 diagnostic exit1; obtain + task.await-no-call pass frontend, task.await() KFE0002 syntax, direct-caller refusal inside callee; next boundary binder unavailable test-s exit1/java exit127), 105-BASE-3 met (member-call syntax first confirmed gap for await sample, binding needs stated separately; dll2klib/bir2cir as managed support, #104 ABI as basis not proof); syntax refusal confirmed, CLR-binding-error interpretation refuted; KSE0008/KSE0017/actual binding/suspension inference unverified (needs binder run) not a blocker for this diagnostic step; no confirmed candidate defects; native lowering/execution/cross-thread/races/mixed sync not credited; route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 80 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover) | step24/check-report-step24-accepted.md (sha256 {acc}); step24/check-independence-actual-runs-step24.md (sha256 {indep})\n"
row2=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 24 (accepted diagnostic scope recorded: 105-BASE-1..3 met, diagnosis only; record stays OPEN pending retrospective; Step 24 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, frozen candidate unchanged, no product change, Step 25 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/samples/fixture/inspector, scripts/logs/reports incl. verdict+independence+retrospective, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step24/retrospective-step24-ready.md (sha256 {pkt}); .pdca/status/issue-104-105.md (§Step 24)\n"
assert t.endswith("\n"); t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step24 utc={NOW} acc={acc} indep={indep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
