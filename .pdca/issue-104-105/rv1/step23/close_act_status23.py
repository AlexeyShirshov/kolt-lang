#!/usr/bin/env python3
"""Close accepted ACT for Step 23 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write.
Both accepted scopes preserved. Frozen candidate unchanged.
#105 NOT opened; campaign NOT done."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="290ae9f50813d4a018c004f16e7270c6f7108f2fd1e930a99d92bbb67e68387a", sha(STATUS)
assert sha(STEP+"/final-report-104.md")=="d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8"
retro=sha(STEP+"/retrospective-step23.md"); acc=sha(STEP+"/check-report-step23-accepted.md"); pkt=sha(STEP+"/retrospective-step23-ready.md")
assert retro=="f770fc6b58ddc8803e53a32183cc3667fca67939112cd3866156f1b3a4b8e0fe", retro
assert open(STEP+"/retrospective-step23.md",encoding="utf-8").read().rstrip().endswith("**Ретроспективный анализ завершён.**")
t=open(STATUS,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
i=t.index("23 → basis:"); j=i+12000
seg=t[i:j]
assert "→ verdict: pending (recheck;" in seg
seg=seg.replace("→ verdict: pending (recheck;","→ verdict: accepted (recheck CHECK ses_d47b962c1ffesih9R5a2mPF7sb at N=23/r=1/n=2/3; BOTH scopes accepted — (A) report 104-O4/104-E5 met, (B) full #104 gate accepted; fix 1 confirmed on both keys, recurrence refuted)",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 23 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 23 closed N=23/r=1/n=2/3 (ACT completed); #105 not opened, campaign not done)"
t=t[:li]+line+t[lj:]
si=t.index("### Step 23\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 23): ACCEPTED по независимому recheck CHECK (dual verdict при n=2/3; fix 1 подтверждён по обоим ключам, повторение `refuted`, новых блокирующих дефектов нет). Сохранены ОБА точных accepted scope: (A) Шаг 23 — итоговый отчёт #104 принят: 104-O4 met (callee-allocated frame 40/72 B, alignment 8 B; внутри одной цели 1 frame allocation/read без дополнительной аллокации или смены ABI при indirect O0/O2; destroy-путь и отдельная .cleanup различены — `free(block)` в destroy vs `free(null)` в отдельной .cleanup, слияние из отсутствия символа не выводится; sync C ABI отделён от coroutine ABI), 104-E5 met (GO для изолированного прототипа / NO-GO для production обоснованы; блокеры отделены от рисков; 39–76 человеко-дней — оценочная сумма с допущениями и исключениями, не замер и не срок; наблюдаемое владение отделено от будущих статических гарантий, terminal destroy завершённого кадра трактован корректно). (B) Полный gate #104 принят: все исходные требования 104-ST1..104-N2 met по принятым свидетельствам шагов 2–22 и исправленному отчёту (standalone генератор/verify/lowering/object, реальное чтение и исходы reject-injection/async/cancel, allocations, LOC/worker, O0/O2+direct/indirect матрица, hook timing без causal attribution, stack covered+UNKNOWN, handoff оба порядка, sync baseline native-only). Пределы принятого (по CHECK): уверенность высокая только для проверенных путей на LLVM 14/libuv 1.43.0/x86-64; production ABI, статическая безопасность владения, верхняя граница стека, причинная цена косвенного входа и поведение CLR не установлены; реальный немедленный отказ libuv и гонка поздней отмены через сгенерированную корутину остаются вне проверенных сценариев. Ретроспектива припинована дословно (step23/retrospective-step23.md, sha256 {retro}; сигнал: Ретроспективный анализ завершён) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 23 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step23-boundary.md, boundary/freeze/corrective checkpoint логи, исправленный final-report и снимки n=1, supporting evidence/map (do-report, verify/compat логи и скрипты), отчёты CHECK обоих раундов, независимость, пакеты/receipts и retrospective — не status в одиночку; __pycache__/core/секреты исключены; принятые входы прежних шагов только hash-check'ятся и повторно не добавляются (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 не начат, кампания не помечена done; исходящие счётчики N=23/r=1/n=2/3 сохранены). Внешнего refresh в этом closure-диспетче нет.

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step23/retrospective-step23.md (дословный оригинал ses_d47b962c1ffesih9R5a2mPF7sb — сессия CHECK в retrospective mode; пакет: retrospective-step23-ready.md sha256 {pkt}). Уроки: (1) доказательность — при сведении результатов явно разделять наблюдение и объяснение механизма; если установлен только факт отсутствия символа, сохранять эту оговорку во всех местах, где повторяется вывод, включая таблицу покрытия; (2) моделирование состояний — перед формулировкой запрета для всего жизненного цикла сверять его с терминальными трассами, а не только с успешным pending-путём (решающим оказалось различие между подтверждением yield и уже наступившим завершением). Категории: доказательность, моделирование состояний. Пределы: выводы относятся к отчёту и проверенным путям #104, не к production ABI, статическим гарантиям владения или поведению CLR; новых проверок не проводилось. Сигнал: Ретроспективный анализ завершён.
"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step23/retrospective-step23.md → припиненная дословно ретроспектива шага 23 (ses_d47b962c1ffesih9R5a2mPF7sb; сигнал: Ретроспективный анализ завершён; sha256 {retro})
- .pdca/issue-104-105/rv1/step23/{{close_act_status23.py, commit_local23.py}} → closure-запись ACT + локальный автокоммит принятого шага 23 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
# Git state append (unique Step23 anchor)
old_git="ready recheck receipt до неё не выпускается."
# append after the LAST occurrence in Step23 section (Git state paragraph is near end)
pos=sec.rfind(old_git)
assert pos>=0
sec=sec[:pos]+old_git+" ACT closure: ретроспектива припинована дословно, record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 23 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step23-boundary.md + boundary/freeze/corrective checkpoint логи из rv1/logs + принятые step23/пути (исправленный final-report и снимки n=1, do-report, скрипты, пакеты/receipts обоих раундов, отчёты CHECK/независимости/ретроспектива, логи) несмотря на /.pdca/* в .gitignore; __pycache__/core/секреты исключены; принятые входы шагов 1–22 только hash-check'ятся и повторно не добавляются. Внешнего refresh в этом диспетче нет, следующее шаг/PLAN-решение executor не открывает."+sec[pos+len(old_git):]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 23 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=2 | retrospective pinned verbatim (ses_d47b962c1ffesih9R5a2mPF7sb; signal: Ретроспективный анализ завершён); Step 23 ACT CLOSED accepted with BOTH scopes preserved — (A) final #104 report accepted (104-O4/104-E5 met) AND (B) full #104 gate accepted (all original IDs met); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=23/r=1/n=2/3 kept, #105 NOT opened, campaign NOT done, no next step opened/chosen in this dispatch; local autocommit of accepted Step 23 authorized and executed immediately after this write with narrow explicit manifest incl. corrected final-report + n=1 snapshots, do-report, evidence/map scripts+logs, both CHECK rounds + independence + retrospective, packets/receipts and plan/checkpoint refs (status in commit = this snapshot; prior accepted inputs hash-checked only, not re-added; __pycache__/core/secrets excluded; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests, GitHub issue status untouched) | step23/retrospective-step23.md (sha256 {retro}); step23/check-report-step23-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step23 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
