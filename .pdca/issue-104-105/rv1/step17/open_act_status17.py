#!/usr/bin/env python3
"""Open accepted ACT for Step 17: pin accepted recheck + independence in
status, phase DO->ACT, record stays OPEN pending retrospective. No product
change, no next step, no commit yet."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049"
acc=sha(STEP+"/check-report-step17-accepted.md"); indep=sha(STEP+"/check-independence-actual-runs-step17.md"); pkt=sha(STEP+"/retrospective-step17-ready.md")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
# line20 phase
li=t.index("Current step: 17 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert "Phase: DO" in line
line=line.replace("Phase: DO","Phase: ACT",1)
t=t[:li]+line+t[lj:]
si=t.index("### Step 17\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `open` · outcome: `pending`")
# CHECK record append accepted paragraph before ACT record heading
srep("\n#### ACT record\n",
 f"\nRecheck выполнен (ses_d4832176cffeZZ0enJ2Z58rs0o; припинен дословно: .pdca/issue-104-105/rv1/step17/check-report-step17-accepted.md, sha256 {acc}): вердикт `accepted` при N=17/r=1/n=2/3 — 104-INDIRECT-MATRIX-1 met (lowering в обоих вариантах, 8 ячеек ×3 прогона 321/321, одинаковое чтение/resume/cleanup), MATRIX-2 met (callq *%rax во входной обёртке при O0 и O2 отдельно от resume-диспетчеризации; кадр выделяет цель), MATRIX-3 met (исправленный observation верно различает исходный IR/поля кадра/вычисления после resume; коды ячеек 943→244, 1699→562, 980→252, 1736→570 B; слияние .cleanup больше не заявляется), MATRIX-4 met (24 исполнения: по 100 выделений/освобождений на 100 чтений, 1/чтение, 40 B small / 72 B large без разброса, layout 40/72 align 8); находка retained-state-attribution подтверждена на n=1, исправление №1 проверено на n=2, повторение опровергнуто; устаревшая фраза `incl. expected` в handoff-обёртке (строка 515) — историческая упаковочная помета, как accepted evidence не использовалась; маршрут CHECK → ACT; транспортная блокировка recheck (malformed path без сегмента .pdca/issue-104-105) разрешена primary confirmation без расширения прав и без изменения кандидата/пакетов. Независимость actual-run (записана отдельно literal primary attestation): step17/check-independence-actual-runs-step17.md (sha256 {indep}) — DO ses_d48382fb1ffeEfaJUO1xwf6Hh3 opencode-go/muse-ember-1.1#max 124 records vs CHECK ses_d4832176cffeZZ0enJ2Z58rs0o openai/gpt-6.2-sol#high 24 records, 0 errors, no failover.\n\n#### ACT record\n")
# ACT record slice pending -> opened
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+"\nACT открыт для Step 17 (accepted outcome incl. corrective attempt записан; record остаётся OPEN pending retrospective; retrospective-ready пакет: retrospective-step17-ready.md sha256 "+pkt+" — только act.md §Retrospective дословно + exact scope inputs, без check.md/overlay; кандидат/counters/defect history/транспортная история сохранены, продукт не меняется, следующий шаг не открывается, коммита до ретроспективы нет, внешнего refresh в этом диспетче нет).\n\n"+sec[aj:]
srep("last recurrence: pending recheck — fix applied at n=2, recurrence to be judged by recheck on corrected docs",
     "last recurrence: none — fix CONFIRMED at recheck n=2 (check-report-step17-accepted.md sha256 "+acc+"), recurrence refuted; escalation: n/a (first fix)")
# Changed files append bullets before Git state heading in section
gi=sec.index("#### Git state")
add=f"""- .pdca/issue-104-105/rv1/step17/{{check-report-step17-accepted.md, check-independence-actual-runs-step17.md}} → припиненные дословно accepted-recheck вердикт (ses_d4832176cffeZZ0enJ2Z58rs0o) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step17/{{retrospective-step17-ready.md, build_retro_packet17.py, open_act_status17.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики (ACT open, продукт без изменений)
"""
sec=sec[:gi]+add+"\n"+sec[gi:]
t=t[:si]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=2 | accepted recheck verdict pinned verbatim (ses_d4832176cffeZZ0enJ2Z58rs0o; MATRIX-1..4 met, finding retained-state-attribution confirmed at n=1 and corrected at n=2 with recurrence refuted, executable/raw-log hashes unchanged so prior runs apply, stale incl.-expected wrapper phrase historical packaging note not used as evidence; route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 124 records incl. corrective vs CHECK gpt-6.2-sol#high 24 records incl. transport episode, 0 errors, no failover) | step17/check-report-step17-accepted.md (sha256 {acc}); step17/check-independence-actual-runs-step17.md (sha256 {indep})\n"
row2=f"{NOW} | ACT | r1 | n=2 | ACT opened for Step 17 (accepted outcome recorded incl. corrective attempt; record stays OPEN pending retrospective; Step 17 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history/transport history (malformed-path episode + source-bound handoff) preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include host/generator sources, corrected observation + n=1 snapshots, canonical run-001 IR/objects and reproducible recipe/evidence, not status alone), no external checkpoint refresh this dispatch | step17/retrospective-step17-ready.md (sha256 {pkt}); .pdca/status/issue-104-105.md (§Step 17)\n"
assert t.endswith("\n"); t=t+row1+row2
open(STATUS,"w").write(t)
print(f"ACT opened step17 utc={NOW} acc={acc} indep={indep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
