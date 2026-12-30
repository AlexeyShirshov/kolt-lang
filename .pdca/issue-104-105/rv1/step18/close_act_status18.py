#!/usr/bin/env python3
"""Close accepted ACT for Step 18 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="96fb1832ed2519226e0b7bf9078018c14f2700aab3ceb447fe8bd55d76d3c85b", sha(STATUS)
retro=sha(STEP+"/retrospective-step18.md"); acc=sha(STEP+"/check-report-step18-accepted.md"); pkt=sha(STEP+"/retrospective-step18-ready.md")
assert open(STEP+"/retrospective-step18.md").read().rstrip().endswith("**Сигнал завершения: ретроспектива завершена, отчёт готов к сохранению.**")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
i=t.index("18 → basis:"); j=t.index("18 → basis:")+5000
seg=t[i:j]
assert "→ verdict: pending" in seg
seg=seg.replace("→ verdict: pending","→ verdict: accepted (recheck #2 CHECK ses_d4819ec69ffeUUn6CI8ftBGKqp at N=18/r=1/n=3/3; first CHECK not accepted at n=1/3, recheck not accepted at n=2/3 on recurring key, fix 1 + fix 2 applied under expert release, no new experimental runs)",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 18 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 18 closed N=18/r=1/n=3/3 (ACT completed))"
t=t[:li]+line+t[lj:]
si=t.index("### Step 18\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 18, обе corrective попытки): ACCEPTED по независимому recheck #2 (104-ISO-TIME-1..3 met при n=3/3; первый CHECK при n=1 `not accepted` по выводу о разбросе, recheck при n=2 `not accepted` по подтверждённому тому же ключу на новых утверждениях после fix 1, mandatory expert ses_d48108c5cffeJj5srqduPLI94C, fix 2 при n=3 — повтор опровергнут). Принятый результат: дважды исправленный CANDIDATE (host/IR/объекты/executables/сырые логи неизменны с первой заморозки; observation исправлен дважды — снимок n=1 sha256 aee8d229… и снимок n=2 sha256 b4d1f8a7… сохранены); восемь ячеек принятой матрицы шага 17 с hook-завершением после acknowledgement без uv_fs_read/libuv worker; по 2000 подтверждённых пар на ячейку ×3 серии (48000 пар), медианы пар 54–152 нс (23/24 процесса в 54–97 нс, процесс-эпизод 152 нс сохранён); entry/resume раздельно, gap и destroy исключены из pair; наблюдаемые различия не приписаны ни оптимизации, ни режиму вызова (фиксированный порядок, причина разброса не установлена). Evidence: do-report-step18.md; observation-step18.md (+ n=1/n=2 снимки); check-report-step18-r1.md; check-report-step18-recheck-r1.md; check-expert-conclusion-step18.md; check-report-step18-accepted.md (sha256 {acc}); check-independence-actual-runs-step18.md; логи runs 001–003/corrective-stats/corrective-claims-check/verify/probe/compat. Ограничения: native stack, полный учёт затрат чтения, sync baseline #62 и #105 шагом 18 НЕ проверялись и не заявляются. Ретроспектива припинована дословно (step18/retrospective-step18.md, sha256 {retro}; сигнал: «ретроспектива завершена, отчёт готов к сохранению») и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 18 выполняется сразу после closure-записи узким манифестом, включающим исходник хоста, дважды исправленное наблюдение (+ снимки n=1/n=2), канонические IR/объекты run-001 и воспроизводимый рецепт со свидетельствами (скрипты, отчёты CHECK/expert/независимости/receipt'ы, логи с сырыми TIMING-строками, retrospective), plan и checkpoint-логи boundary/freeze/corrective/corrective2, этот status — не status в одиночку; сгенерированные executable хостов, дубли run-002/003 объектов, probes-бинарники, core dumps и посторонние пути в манифест не входят (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает; исходящие счётчики N=18/r=1/n=3/3 сохранены). Внешнего refresh в этом closure-диспетче нет.

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step18/retrospective-step18.md (дословный оригинал ses_d4819ec69ffeUUn6CI8ftBGKqp — сессия CHECK; пакет: retrospective-step18-ready.md sha256 {pkt}). Уроки: (1) отчётность — сверять каждое числовое утверждение с конкретной метрикой, знаменателем и исключениями; одинаковые 10/12 для entry и resume скрывали разные исключения; порядок запусков приводить прямо из лога; (2) дизайн эксперимента — описательные сравнения при фиксированном порядке пригодны, если предел указан явно; для причинного вывода порядок следует чередовать/рандомизировать заранее, а не объяснять межпроцессный разброс постфактум. Категории: отчётность, дизайн эксперимента. Пределы: замеры характеризуют только данный стенд; причина разброса, эффекты оптимизации и режима вызова, задержка реального чтения и native stack не установлены; новых проверок в ретроспективе не было. Сигнал завершения: «ретроспектива завершена, отчёт готов к сохранению».

"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step18/retrospective-step18.md → припиненная дословно ретроспектива шага 18 (ses_d4819ec69ffeUUn6CI8ftBGKqp; сигнал «ретроспектива завершена, отчёт готов к сохранению»; sha256 {retro})
- .pdca/issue-104-105/rv1/step18/{{close_act_status18.py, commit_local18.py}} → closure-запись ACT + локальный автокоммит принятого шага 18 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 18 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step18-boundary.md + boundary/freeze/corrective/corrective2 checkpoint логи из rv1/logs + step18/пути шага 18 (исходник host; дважды исправленное наблюдение и снимки n=1/n=2; канонические build/run-001 IR/объекты; скрипты run/verify/probe/compat/corrective/open/freeze/packet/receipt/retro/close/commit, observation/do-report/пакеты/отчёты CHECK/expert/независимости/ретроспектива, логи с сырыми строками) несмотря на /.pdca/* в .gitignore; provisioning log и принятые входы шагов 9/10/15/17 только hash-check'ятся и повторно не добавляются; сгенерированные executable хостов (build/**/host-*), дубли run-002/003, probes-бинарники, core dumps и посторонние пути исключены. Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=3 | retrospective pinned verbatim (ses_d4819ec69ffeUUn6CI8ftBGKqp; signal: ретроспектива завершена, отчёт готов к сохранению); Step 18 ACT CLOSED accepted (incl. both corrective attempts + mandatory expert) — record completed with ACT record + Lessons learned + this closure event in one update; outgoing counters N=18/r=1/n=3/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 18 authorized and executed immediately after this write with narrow explicit manifest incl. host source + twice-corrected observation (+ n=1/n=2 snapshots) + canonical run-001 IR/objects + reproducible recipe/scripts/logs/reports incl. corrective logs + plan/checkpoint refs (status in commit = this snapshot; generated host executables/duplicate run-002/003 objects/probe binaries/core/secrets and prior accepted inputs excluded; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | step18/retrospective-step18.md (sha256 {retro}); step18/check-report-step18-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"ACT closed step18 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
