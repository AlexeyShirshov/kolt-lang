#!/usr/bin/env python3
"""Close accepted ACT for Step 21 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write.
Frozen observation/report unchanged (non-blocking caveat is ACT
metadata only)."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step21"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="f30f2b8d27bc15c5ab8d6e1cf9f5128eec3d088410caa9b6f5a8eaca2f66cca3", sha(STATUS)
assert sha(STEP+"/observation-step21.md")=="a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792"
retro=sha(STEP+"/retrospective-step21.md"); acc=sha(STEP+"/check-report-step21-accepted.md"); pkt=sha(STEP+"/retrospective-step21-ready.md")
assert open(STEP+"/retrospective-step21.md").read().rstrip().endswith("**Сигнал завершения: ретроспектива шага 21 завершена.**")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
i=t.index("21 → basis:"); j=t.index("21 → basis:")+5000
seg=t[i:j]
assert "→ verdict: pending" in seg
seg=seg.replace("→ verdict: pending","→ verdict: accepted (CHECK ses_d47d5b735ffeKwOpyc3Na61l5m at N=21/r=1/n=1/3, first CHECK, no corrective attempts)",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 21 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 21 closed N=21/r=1/n=1/3 (ACT completed))"
t=t[:li]+line+t[lj:]
si=t.index("### Step 21\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 21): ACCEPTED по независимому CHECK (104-LOC-1 и 104-WORKER-1 met при n=1/3, первый CHECK; блокирующих дефектов нет). Принятый результат: раздельный handwritten LOC для принятой версии шага 17 (O0/direct/small) по правилу физическая непустая не-комментарная строка — генератор IR 267 (step17/src/gen17.cpp), runtime glue 858 (step17/src/host.cpp), каждый файл один раз, целые принятые версии (не минимальный срез ячейки); измерительная обвязка внутри glue включена в итог и показана отдельно (--wrap-диапазон 50 code; tracing-вызовы 113 объединение, без вычитания); сгенерированный IR/машинный/сторонний код исключён, дедупликация по размер+sha256 (по одной копии); worker-pool caveat — реальное чтение (шаги 17/20) доказывает pending-возврат и loop-thread доставку callback, hook (шаги 15/18) измеряет только пару entry/resume без uv_fs_read (медиана O0/direct/small 64 нс, поле таймера 21 нс) и не измеряет очередь, файловый вызов на worker или полное время чтения. Неблокирующее замечание CHECK — ACT-метаданные только: фраза «неизмерены и не равны нулю» в observation сильнее свидетельств, ненулевое значение не установлено; замороженный отчёт не правится, таблица/итог корректно оставляют величины неизмеренными без приписывания LLVM. Evidence: do-report-step21.md; observation-step21.md; loc-manifest21.json; check-report-step21-accepted.md (sha256 {acc}); check-independence-actual-runs-step21.md (отдельно); логи count 28/28, verify 45/45, compat + task-start PASS. Ограничения: LOC ограничены припиненными версиями файлов и правилом; задержка worker pool, выводы об ABI, GO/NO-GO/интеграция и синхронный baseline #62 не установлены и остаются остатком #104; #105 не открыт. Ретроспектива припинована дословно (step21/retrospective-step21.md, sha256 {retro}; сигнал: ретроспектива шага 21 завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 21 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step21-boundary.md, boundary/freeze checkpoint логи, наблюдение/do-report/манифест LOC, счётчик/верификатор/compat и bookkeeping-скрипты, отчёты CHECK/независимости/ready+pending пакеты/ретроспективу и логи шага 21 — не status в одиночку; принятые входы шагов 9/10/15/17/18/19/20 только hash-check'ятся и повторно не добавляются; __pycache__/бинарники/core/секреты/посторонние пути исключены (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает; исходящие счётчики N=21/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step21/retrospective-step21.md (дословный оригинал ses_d47d5b735ffeKwOpyc3Na61l5m — сессия CHECK; пакет: retrospective-step21-ready.md sha256 {pkt}). Уроки: (1) воспроизводимость — вместе с итогом LOC указывать версию, единицу и границы подсчёта; встроенную измерительную обвязку показывать отдельно и явно отмечать, входит ли она в итог; (2) интерпретация измерений — для каждого числа называть путь и границы интервала, сверять формулировки с таблицей: «не измерено» не означает ни ноль, ни доказанное ненулевое значение. Категории: воспроизводимость, интерпретация измерений. Пределы: выводы только по закреплённым файлам и сохранённым трассам; задержка worker pool, выводы об ABI и целесообразность интеграции не установлены; новых проверок в ретроспективе не было. Сигнал завершения: ретроспектива шага 21 завершена.
"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step21/retrospective-step21.md → припиненная дословно ретроспектива шага 21 (ses_d47d5b735ffeKwOpyc3Na61l5m; сигнал: ретроспектива шага 21 завершена; sha256 {retro})
- .pdca/issue-104-105/rv1/step21/{{close_act_status21.py, commit_local21.py}} → closure-запись ACT + локальный автокоммит принятого шага 21 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 21 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step21-boundary.md + boundary/freeze checkpoint логи из rv1/logs + step21/файлы шага 21 целиком, кроме __pycache__ (наблюдение/do-report/манифест LOC/скрипты счётчика-верификатора-compat-bookkeeping/отчёты CHECK/независимости/пакеты/ретроспектива/логи) несмотря на /.pdca/* в .gitignore; provisioning log и принятые входы шагов 9/10/15/17/18/19/20 только hash-check'ятся и повторно не добавляются. Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d47d5b735ffeKwOpyc3Na61l5m; signal: retrospective of step 21 completed); Step 21 ACT CLOSED accepted — record completed with ACT record + Lessons learned + this closure event in one update; non-blocking CHECK caveat preserved as ACT metadata only, frozen observation unchanged; outgoing counters N=21/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 21 authorized and executed immediately after this write with narrow explicit manifest incl. observation/do-report/LOC manifest + counter/verify/compat scripts and logs + CHECK/independence/packets/retrospective + plan/checkpoint refs (status in commit = this snapshot; prior accepted inputs hash-checked only, not re-added; __pycache__/binaries/core/secrets excluded; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step21/retrospective-step21.md (sha256 {retro}); step21/check-report-step21-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"ACT closed step21 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
