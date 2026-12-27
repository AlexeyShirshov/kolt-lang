#!/usr/bin/env python3
"""Close accepted ACT for Step 24 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write.
Only diagnostic step accepted; #105 whole NOT accepted, campaign NOT done.
Frozen candidate unchanged. No Step 25 opening/external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step24"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="f4d715021b45c1268b058f0819e881bb34235cb47ec688c251af4d45c4734448", sha(STATUS)
assert sha(STEP+"/observation-step24.md")=="e5aea46c671fb2995b6b1f978474d2aa90313f682ca5cde6b551c8ca466d7b9e"
retro=sha(STEP+"/retrospective-step24.md"); acc=sha(STEP+"/check-report-step24-accepted.md"); pkt=sha(STEP+"/retrospective-step24-ready.md")
assert retro=="3d93aca444eba45fbcb2c61bc94713101848edc7595465b18bfdf2c44a7d3332", retro
assert "ретроспектива завершена" in open(STEP+"/retrospective-step24.md",encoding="utf-8").read()
t=open(STATUS,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
i=t.index("24 → basis:"); j=i+12000
seg=t[i:j]
old_v="→ verdict: pending → evidence: .pdca/issue-104-105/rv1/step24/"
assert old_v in seg
seg=seg.replace(old_v,"→ verdict: accepted (CHECK ses_d4787e242ffeiQYy654bamxyFc at N=24/r=1/n=1/3; ONLY diagnostic step accepted, 105-BASE-1..3 met; #105 whole NOT accepted) → evidence: .pdca/issue-104-105/rv1/step24/",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 24 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 24 closed N=24/r=1/n=1/3 (ACT completed); #105 whole not accepted (diagnosis only), campaign not done)"
t=t[:li]+line+t[lj:]
si=t.index("### Step 24\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 24): ACCEPTED по независимому CHECK (ses_d4787e242ffeiQYy654bamxyFc при n=1/3, первый CHECK accepted, corrective попыток нет). Принят ТОЛЬКО диагностический шаг 24, не #105 целиком: 105-BASE-1 met (три формы различены; отклонения от предложенного синтаксиса указаны; fixture+inspector exit 0 и метаданные подтверждают точную декларацию InteropProbe.Reader.ReadAsync(): Task<int>, но не связывание компилятором), 105-BASE-2 met (21/21 прогонов frontend parse/--dump-ast/check: 6 exit 0, 15 диагностических exit 1; получение без await и task.await без вызова прошли frontend, task.await() отклонён KFE0002 на синтаксисе, в direct-caller отказ внутри callee; для прошедших входов следующая граница — недоступный semantic binder test-s exit 1 / java exit 127), 105-BASE-3 met (первый подтверждённый пробел для await-образца — синтаксис member-вызова; отдельно указано, что нужно для проверки связывания; dll2klib/bir2cir описаны как managed-поддержка, ABI #104 — как основа будущего native-пути, не доказательство). Пределы принятого (по CHECK): KSE0008/KSE0017, фактическое связывание и вывод suspension остаются unverified (нужен запуск semantic binder на тех же входах с этой fixture) и не блокер этого диагностического шага; native lowering, исполнение, миграция той же корутины, гонки и смешанный синхронный прототип не засчитаны; подтверждённых дефектов кандидата нет. Ретроспектива припинована дословно (step24/retrospective-step24.md, sha256 {retro}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 24 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step24-boundary.md, boundary/freeze checkpoint логи, observation/do-report, образцы .kolt, исходники fixture/inspector, скрипты, логи/метаданные свидетельств, отчёт CHECK, независимость, пакеты/receipts и retrospective — не status в одиночку; transient compiled .NET binaries (dll/pdb) и obj/bin/out-кэш исключены при сохранённых reproducible исходниках/скриптах/логах; __pycache__/core/секреты исключены; принятые артефакты #104 только hash-check'ятся и повторно не добавляются (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=24/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step24/retrospective-step24.md (дословный оригинал ses_d4787e242ffeiQYy654bamxyFc — сессия CHECK в retrospective mode; пакет: retrospective-step24-ready.md sha256 {pkt}). Уроки: (1) диагностика по этапам — парные пробы (получение Task / task.await без вызова / task.await() с вызовом, прямой вызывающий) локализуют границу точнее одной пробы; ни успешный check, ни точная CLR-сигнатура по метаданным не доказывают связывание; (2) готовность инструментария — доступность binder проверять в начале эксперимента и явно отделять сбой среды (Kolt.Semantic.dll отсутствует, java exit 127) от отказа компилятора; KSE0008/KSE0017 остаются прогнозами, не наблюдениями; (3) устойчивость проверки свидетельств — exit codes и хеши проверять по структурированным записям, дословность обязательных цитат — отдельно (первый verifier 72/80 на формате/текстовых совпадениях при прошедших метаданных и запусках). Категории: диагностика по этапам, готовность инструментария, устойчивость проверки свидетельств. Пределы: анализ ограничен frontend-диагностикой; связывание, вывод suspension, native lowering и исполнение не наблюдались; новых проверок не проводилось. Сигнал: ретроспектива завершена.
"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step24/retrospective-step24.md → припиненная дословно ретроспектива шага 24 (ses_d4787e242ffeiQYy654bamxyFc; сигнал: ретроспектива завершена; sha256 {retro})
- .pdca/issue-104-105/rv1/step24/{{close_act_status24.py, commit_local24.py}} → closure-запись ACT + локальный автокоммит принятого шага 24 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
old_git="ready receipt до неё не выпускается."
pos=sec.rfind(old_git)
assert pos>=0
sec=sec[:pos]+old_git+" ACT closure: ретроспектива припинована дословно, record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 24 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step24-boundary.md + boundary/freeze checkpoint логи из rv1/logs + принятые step24/пути (observation, do-report, образцы, исходники fixture/inspector, скрипты, логи/метаданные, пакеты/receipts, отчёт CHECK/независимость/ретроспектива) несмотря на /.pdca/* в .gitignore; transient compiled .NET binaries и bin/obj/out-кэш, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах; принятые артефакты #104 только hash-check'ятся и повторно не добавляются. Внешнего refresh в этом диспетче нет, следующее шаг/PLAN-решение executor не открывает."+sec[pos+len(old_git):]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 24 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d4787e242ffeiQYy654bamxyFc; signal: ретроспектива завершена); Step 24 ACT CLOSED accepted DIAGNOSTIC scope only (105-BASE-1..3 met; #105 whole NOT accepted, binding/suspension/native unverified and not credited); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=24/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 24 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/samples/fixture+inspector sources/scripts/logs/metadata evidence + check/independence/retrospective/packets/receipts (transient compiled .NET binaries and bin/obj/out cache excluded, reproducible sources/scripts/logs persist; status in commit = this snapshot; #104 accepted inputs hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests, GitHub issue status untouched) | step24/retrospective-step24.md (sha256 {retro}); step24/check-report-step24-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step24 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
