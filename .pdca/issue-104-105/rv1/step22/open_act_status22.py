#!/usr/bin/env python3
"""Open accepted ACT for Step 22: pin accepted CHECK + independence in
status, phase DO->ACT, record stays OPEN pending retrospective. Frozen
candidate unchanged. No product change, no next step, no commit yet, no
external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step22"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="0d051f086873ab992bb995be7f1b1785e902d0c416d11369229a1b08b4bf15e0", sha(STATUS)
acc=sha(STEP+"/check-report-step22-accepted.md"); indep=sha(STEP+"/check-independence-actual-runs-step22.md"); pkt=sha(STEP+"/retrospective-step22-ready.md")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
li=t.index("Current step: 22 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert "Phase: DO" in line
line=line.replace("Phase: DO","Phase: ACT",1)
t=t[:li]+line+t[lj:]
si=t.index("### Step 22\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `open` · outcome: `pending`")
srep("\n#### ACT record\n",
 f"\nCHECK выполнен (ses_d47c78c08ffeZUUq3mkUow2qIr; припинен дословно: .pdca/issue-104-105/rv1/step22/check-report-step22-accepted.md, sha256 {acc}): вердикт `accepted` при N=22/r=1/n=1/3 — 104-SYNC-NATIVE-1 met (журнал связывает IRBuilder-генератор, верификацию IR и выпуск O0/O2 PIC-объектов с нативными вызовами host_verify_o{{0,2}} verify exit 0; sync_kernel_batch отдельный глобальный символ в обоих объектах, эталонный batch линкуется отдельно; дизассемблирование подтверждает SysV AMD64 ABI; сигнатура и контракт буферов записаны; это пригодность ABI для ordinary P/Invoke, не загрузка из CLR; run-step22.log:164-398, observation:14-43), 104-SYNC-NATIVE-2 met (16 исполненных случаев на O0 и O2 включая две цепочки с переносом состояния; возвращённые значения и checksum всех 4096 элементов совпали с исполненным C-эталоном #62 и пересчётом из исходных правил; при n=4096 seed 1 состояние 315715585, checksum 16052861133302284288, 17 отметок; сравнивались позиции/число progress stamps, не абсолютное время; verify-{{o0,o2}}.log, verify-step22.log:51-86), 104-SYNC-NATIVE-3 met (30 нативных запусков после прогрева, все exit 0: по три серии на пять размеров для O0 и O2; число завершённых вызовов проверено по сырым записям, финальные состояния/checksum совпали с refchain; при n=4096 медианы O0/O2 11722/5872 нс/batch по 6000 вызовов на вариант; разброс указан; 54/50 нс при n=0 характеризуют обвязку и не вычитаются; LLVM 14.0.0/target/команды/уровни оптимизации записаны; run-step22.log:399-471, verify-step22.log:87-252); backward-compatible подтверждён сравнениями с HEAD и стартовым baseline; первый сбой линковки сохранён в журнале и не воспроизводится; подтверждённых дефектов нет; маршрут CHECK → ACT; пределы CHECK: высокая уверенность только для проверенных случаев/условий хоста, замер не характеризует P/Invoke/GC и не устанавливает универсальный предел различимости, CLR-вызов/GO-NO-GO #104/#105 не приняты. Независимость actual-run (записана отдельно literal primary attestation): step22/check-independence-actual-runs-step22.md (sha256 {indep}) — DO ses_d47cd6d4bffeOHvZNz1oTGDRJ9 opencode-go/muse-ember-1.1#max 85 records vs CHECK ses_d47c78c08ffeZUUq3mkUow2qIr openai/gpt-6.2-sol#high 6 records; 0 errors в обеих сессиях, no alternate model/variant or failover.\n\n#### ACT record\n")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+"\nACT открыт для Step 22 (accepted outcome записан; record остаётся OPEN pending retrospective; retrospective-ready пакет: retrospective-step22-ready.md sha256 "+pkt+" — только act.md §Retrospective дословно + exact scope inputs, без check.md/overlay; кандидат/counters/defect history сохранены, замороженные измерения не меняются, продукт не меняется, следующий шаг не открывается, коммита до ретроспективы нет, внешнего refresh в этом диспетче нет).\n\n"+sec[aj:]
gi=sec.index("#### Git state")
add=f"""- .pdca/issue-104-105/rv1/step22/{{check-report-step22-accepted.md, check-independence-actual-runs-step22.md}} → припиненные дословно accepted вердикт (ses_d47c78c08ffeZUUq3mkUow2qIr) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step22/{{retrospective-step22-ready.md, build_retro_packet22.py, open_act_status22.py, pin_reports22.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики (ACT open, продукт без изменений)
"""
sec=sec[:gi]+add+"\n"+sec[gi:]
t=t[:si]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d47c78c08ffeZUUq3mkUow2qIr; 104-SYNC-NATIVE-1 met ABI/generator binding, 104-SYNC-NATIVE-2 met 16 cases x O0/O2 state+hash+stamps vs #62, 104-SYNC-NATIVE-3 met 30 timed runs refchain-confirmed medians n=4096 11722/5872 ns/batch; backward-compatible confirmed; no confirmed candidate defects; first link failure preserved not reproduced; route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 85 records vs CHECK gpt-6.2-sol#high 6 records, 0 errors, no alternate model/variant or failover) | step22/check-report-step22-accepted.md (sha256 {acc}); step22/check-independence-actual-runs-step22.md (sha256 {indep})\n"
row2=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 22 (accepted outcome recorded; record stays OPEN pending retrospective; Step 22 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history and frozen measurements preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include src/IR/objects, observation/do-report, scripts/logs/reports incl. verdict+independence+retrospective, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step22/retrospective-step22-ready.md (sha256 {pkt}); .pdca/status/issue-104-105.md (§Step 22)\n"
assert t.endswith("\n"); t=t+row1+row2
open(STATUS,"w").write(t)
print(f"ACT opened step22 utc={NOW} acc={acc} indep={indep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
