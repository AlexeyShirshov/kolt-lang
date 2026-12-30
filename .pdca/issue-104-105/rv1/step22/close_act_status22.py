#!/usr/bin/env python3
"""Close accepted ACT for Step 22 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write.
Frozen candidate/measurements unchanged."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step22"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="8e6ed85b6684f35bb1bab9c49a3d9f331871c41e9f5fd6da4c5865f08daf3b11", sha(STATUS)
assert sha(STEP+"/observation-step22.md")=="f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873"
retro=sha(STEP+"/retrospective-step22.md"); acc=sha(STEP+"/check-report-step22-accepted.md"); pkt=sha(STEP+"/retrospective-step22-ready.md")
assert open(STEP+"/retrospective-step22.md").read().rstrip().endswith("**Сигнал: ретроспектива завершена.**")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
i=t.index("22 → basis:"); j=t.index("22 → basis:")+8000
seg=t[i:j]
assert "→ verdict: pending" in seg
seg=seg.replace("→ verdict: pending","→ verdict: accepted (CHECK ses_d47c78c08ffeZUUq3mkUow2qIr at N=22/r=1/n=1/3, first CHECK, no corrective attempts)",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 22 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 22 closed N=22/r=1/n=1/3 (ACT completed))"
t=t[:li]+line+t[lj:]
si=t.index("### Step 22\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 22): ACCEPTED по независимому CHECK (104-SYNC-NATIVE-1..3 met при n=1/3, первый CHECK; подтверждённых дефектов нет). Принятый результат: transition-free синхронный native baseline #104 — LLVM IRBuilder-генератор gen22.cpp строит sync_kernel_batch (i32(i32*,i32,i32,i64*), x86_64-pc-linux-gnu, verifyModule OK), C ABI uint32_t sync_kernel_batch(uint32_t*,uint32_t,int32_t,int64_t*) пригодна для ordinary P/Invoke (тот же шейп, что #62 DllImport; SysV rdi/esi/edx/rcx, возврат eax по objdump), контракт caller storage записан (a минимум min(n,4096) при n>0, workload 4096; p 1+число i%256==255 слотов; x seed carried); CLR-вызов шага не требуется и не выполнялся. Эквивалентность с #62 по фактическим исходникам: 16 случаев × O0/O2 против исполненного неизменённого kernel.c batch и независимого pure-Python пересчёта — возвращённое состояние, checksum всего буфера (hash*31 по 4096), seeds/перенос между batch, позиции/число progress stamps совпадают (значения stamps — CLOCK_MONOTONIC текущего прогона, не сравниваются; при n=4096 seed 1 состояние 315715585, checksum 16052861133302284288, 17 отметок). Замер нс/batch только нативной границы после warmup (reset+x=1, chained), знаменатель — refchain-подтверждённые завершённые batch: pooled медианы O0 n=0/256/4096/65536/1048576 = 54/770/11722/184496/3022483 нс, O2 = 50/412/5872/93127/1484150 нс; harness floor n=0 ~50 нс не вычитается, дисперсия/p99/min-max сохранены. Уровни: opt default<O0>+llc -O0 и default<O2>+llc -O2, host g++ -O2 константа. Evidence: do-report-step22.md; observation-step22.md; check-report-step22-accepted.md (sha256 {acc}); check-independence-actual-runs-step22.md (отдельно); логи run RESULT=PASS, verify 202/202, compat + task-start PASS; первый сбой линковки сохранён и не воспроизводится. Ограничения: высокая уверенность только для проверенных случаев/условий этого хоста; замер не характеризует P/Invoke или GC и не устанавливает универсальный предел различимости; CLR/Kolt-интеграция, итоги GO/NO-GO #104 (104-E5) и весь #105 остаются остатком, #105 не открыт. Ретроспектива припинована дословно (step22/retrospective-step22.md, sha256 {retro}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 22 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step22-boundary.md, boundary/freeze checkpoint логи, исходники генератора/хоста, канонические IR/объекты O0/O2 и рецепт (скрипты), наблюдение/do-report, отчёты CHECK/независимости/пакеты/ретроспективу и логи шага 22 — не status в одиночку; сгенерированные host-бинарники/gen-бинарник, дубли (kernel_ref.o), __pycache__/core/секреты исключены; #62 и принятые входы прежних шагов только hash-check'ятся и повторно не добавляются (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает; исходящие счётчики N=22/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step22/retrospective-step22.md (дословный оригинал ses_d47c78c08ffeZUUq3mkUow2qIr — сессия CHECK; пакет: retrospective-step22-ready.md sha256 {pkt}). Уроки: (1) сборка и диагностика — успешная сборка/линковка каждого хоста как предусловие его запуска; при отказе сохранять исходную ошибку и не запускать зависимые команды (первичный сбой шага 22: у timing-хоста осталась ссылка на batch только режима сверки, вторичная FileNotFoundError runner'а сохранена отдельно); (2) верификация — для ядер с изменяемым состоянием проверять не только одиночные вызовы, но и цепочки: возвращённое состояние, checksum всего буфера и структуру progress stamps, абсолютные timestamps разных запусков не сравнивать; (3) измерения — сохранять сырые длительности и число завершённых batch, пустой batch использовать как ориентир затрат обвязки, а не как поправку или доказательство разрешающей способности. Категории: сборка и диагностика, верификация, измерения. Пределы: результаты только для проверенных размеров/вариантов O0/O2 и условий этого хоста; не характеризуют загрузку из CLR, стоимость P/Invoke или поведение при GC; итоги #104 и требования #105 не оценивались. Сигнал: ретроспектива завершена.
"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step22/retrospective-step22.md → припиненная дословно ретроспектива шага 22 (ses_d47c78c08ffeZUUq3mkUow2qIr; сигнал: ретроспектива завершена; sha256 {retro})
- .pdca/issue-104-105/rv1/step22/{{close_act_status22.py, commit_local22.py}} → closure-запись ACT + локальный автокоммит принятого шага 22 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 22 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step22-boundary.md + boundary/freeze checkpoint логи из rv1/logs + принятые step22/пути (исходники gen22/host22, канонические raw/O0/O2 IR и O0/O2 объекты, наблюдение/do-report, скрипты рецепта-верификатора-compat-bookkeeping, отчёты CHECK/независимости/пакеты/ретроспектива, логи) несмотря на /.pdca/* в .gitignore; host_verify/host_timing/gen22 бинари, kernel_ref.o (дубль эталона), __pycache__/core/секреты исключены; #62 и принятые входы шагов 1-21 только hash-check'ятся и повторно не добавляются. Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d47c78c08ffeZUUq3mkUow2qIr; signal: retrospective of step 22 completed); Step 22 ACT CLOSED accepted — record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate/measurements unchanged; outgoing counters N=22/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 22 authorized and executed immediately after this write with narrow explicit manifest incl. gen/host sources + canonical raw/O0/O2 IR and O0/O2 objects + build/verify/compat scripts and logs + CHECK/independence/packets/retrospective + plan/checkpoint refs (status in commit = this snapshot; #62 and prior accepted inputs hash-checked only, not re-added; host/gen binaries, kernel_ref.o duplicate, __pycache__/core/secrets excluded; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step22/retrospective-step22.md (sha256 {retro}); step22/check-report-step22-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"ACT closed step22 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
