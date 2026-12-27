#!/usr/bin/env python3
"""Close accepted ACT for Step 25 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write.
Only the synchronous slice accepted; #105 whole NOT accepted, campaign
NOT done. Frozen candidate unchanged. No Step 26 opening/external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step25"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="a838561ca0c01723ce968f90786d4bcfe03596f162c0f84359996560e91b4311", sha(STATUS)
assert sha(STEP+"/observation-step25.md")=="9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26"
assert sha(STEP+"/compiler/kolt_native.py")=="55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da"
retro=sha(STEP+"/retrospective-step25.md"); acc=sha(STEP+"/check-report-step25-accepted.md"); pkt=sha(STEP+"/retrospective-step25-ready.md")
assert retro=="510a373824469189c280fbaaf7294aef9bf72afd6857b180409a3b950f976a8b", retro
assert acc=="b783aad6d5094bf2ae0ada514e486010a2545e595cc1d611ea12cbd564ce9e01", acc
assert "ретроспектива шага 25 завершена" in open(STEP+"/retrospective-step25.md",encoding="utf-8").read()
t=open(STATUS,encoding="utf-8").read()
i=t.index("25 → basis:")
j=t.index("→ evidence: .pdca/issue-104-105/rv1/step25/", i)
seg=t[i:j]
old_v="→ verdict: pending "
assert old_v in seg
seg=seg.replace(old_v,"→ verdict: accepted (recheck CHECK ses_d477a064dffedrK3qbAR6ODGyK at N=25/r=1/n=1/3; 105-SRC-NATIVE-1..3 met on unchanged candidate; first CHECK not accepted evidence-only, round 1 same-path proof closed the sole gap) ",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 25 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 25 closed N=25/r=1/n=1/3 (ACT completed); accepted synchronous slice only, #105 whole not accepted, campaign not done)"
t=t[:li]+line+t[lj:]
si=t.index("### Step 25\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `accepted`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 25): ACCEPTED по независимому recheck CHECK (ses_d477a064dffedrK3qbAR6ODGyK при n=1/3; первый CHECK r1 not accepted evidence-only по 105-SRC-NATIVE-2/body-only-same-path, раунд 1 закрыл пробел на неизменённом кандидате без расхода попытки и без правок). Принят только первый исполняемый синхронный срез шага 25, не #105 целиком: 105-SRC-NATIVE-1 met (фактическая .kolt Int-функция → сгенерированный LLVM IR → native объект → native вызов с runtime-аргументами; opt/llc/gcc exit 0; 13 native-запусков exit 0 совпали с независимым вычислением), 105-SRC-NATIVE-2 met (same-path контроль: одинаковые пути входа/выхода, команды, сигнатура, C-хост и аргументы (7, 5); замена только тела изменила операции IR mul3/sub7→mul5/add11 и результат свежей сборки 19→51; все 12 команд exit 0), 105-SRC-NATIVE-3 met (поднабор/ограничения/рецепт для LLVM 14.0.0 и x86_64-pc-linux-gnu зафиксированы; пять неподдерживаемых входов exit 1 unsupported без .ll). Пределы принятого (по CHECK): переполнение не проверялось; Task/await, CLR interop, suspension inference, межпоточное возобновление той же корутины, гонки и смешанный синхронный прототип остаются открытыми требованиями #105 и не засчитаны; дефект реализации не подтверждён. Ретроспектива припинована дословно (step25/retrospective-step25.md, sha256 {retro}; сигнал: ретроспектива шага 25 завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 25 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step25-boundary.md, boundary/freeze/round1 checkpoint логи, observation/do-report, компилятор, .kolt-образцы, canonical IR/objects/hosts, скрипты, логи свидетельств (включая round1 same-path), пакеты/receipts, отчёты CHECK r1+accepted, независимость и retrospective — не status в одиночку; временные host-исполняемые файлы, дубликаты round1/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты #104 и исходный замороженный кандидат только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=25/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step25/retrospective-step25.md (дословный оригинал ses_d477a064dffedrK3qbAR6ODGyK — сессия CHECK в retrospective mode; пакет: retrospective-step25-ready.md sha256 {pkt}). Уроки: (1) дизайн эксперимента — если нужно доказать зависимость от тела исходника, с первой пробы менять только тело (одинаковые пути/команды/C-хост/аргументы); сравнение двух разных файлов полезно для разнообразия, но не заменяет такой контроль (первое сравнение меняло тело и пути одновременно); (2) переиспользование доказательств — сохранять точные команды, exit-коды и привязку журналов к кандидату, тогда при пробеле повторяется только недостающая проверка, а не весь набор (неизменность кандидата позволила переиспользовать 13 native-результатов и добавить только same-path раунд без расхода попытки). Категории: дизайн эксперимента, переиспользование доказательств. Пределы: наблюдения относятся к синхронному целочисленному срезу; переполнение, Task/await, CLR interop и межпоточное возобновление не установлены; новых проверок ретроспектива не проводила. Сигнал: ретроспектива шага 25 завершена.
"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step25/retrospective-step25.md → припиненная дословно ретроспектива шага 25 (ses_d477a064dffedrK3qbAR6ODGyK; сигнал: ретроспектива шага 25 завершена; sha256 {retro})
- .pdca/issue-104-105/rv1/step25/{{close_act_status25.py, commit_local25.py}} → closure-запись ACT + локальный автокоммит принятого шага 25 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
old_git="ready recheck receipt до неё не выпускается."
pos=sec.rfind(old_git)
assert pos>=0
sec=sec[:pos]+old_git+" ACT closure: ретроспектива припинована дословно, record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 25 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step25-boundary.md + boundary/freeze/round1 checkpoint логи из rv1/logs + принятые step25/пути (observation, do-report, компилятор, .kolt-образцы, canonical IR/objects/hosts, скрипты, логи свидетельств включая round1 same-path preserved снимки, пакеты/receipts, отчёты CHECK r1/accepted, независимость, retrospective) несмотря на /.pdca/* в .gitignore; временные native-исполняемые файлы (build/native-*, round1/work/, preserved native-compute), дубликаты рабочей области, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты #104 только hash-check'ятся и повторно не добавляются. Внешнего refresh в этом диспетче нет, следующее шаг/PLAN-решение executor не открывает."+sec[pos+len(old_git):]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 25 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d477a064dffedrK3qbAR6ODGyK; signal: ретроспектива шага 25 завершена); Step 25 ACT CLOSED accepted synchronous-slice scope only (105-SRC-NATIVE-1..3 met; #105 whole NOT accepted, Task/await/CLR/suspension/cross-thread remain open, overflow not checked); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=25/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 25 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/.kolt samples/canonical IR+objects+hosts/scripts/logs (incl. round1 same-path preserved snapshots + logs)/packets/receipts/check reports/independence/retrospective (temporary host executables, round1/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; #104 accepted inputs hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step25/retrospective-step25.md (sha256 {retro}); step25/check-report-step25-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step25 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
