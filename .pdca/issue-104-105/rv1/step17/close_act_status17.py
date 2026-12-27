#!/usr/bin/env python3
"""Close accepted ACT for Step 17 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="3c43d5452424eb9c7257d5e30526e0c1a27621729c01c529ab7c42c0b42ffb86", sha(STATUS)
retro=sha(STEP+"/retrospective-step17.md"); acc=sha(STEP+"/check-report-step17-accepted.md"); pkt=sha(STEP+"/retrospective-step17-ready.md")
assert open(STEP+"/retrospective-step17.md").read().rstrip().endswith("**Ретроспектива завершена.**")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
# Steps line step17 verdict
i=t.index("17 → basis:"); j=t.index("17 → basis:")+4000
seg=t[i:j]
assert "→ verdict: pending" in seg
seg=seg.replace("→ verdict: pending","→ verdict: accepted (recheck CHECK ses_d4832176cffeZZ0enJ2Z58rs0o at N=17/r=1/n=2/3; first CHECK not accepted at n=1/3, corrective fix 1 applied, no new runs)",1)
t=t[:i]+seg+t[j:]
# cumulative line20 append closed
li=t.index("Current step: 17 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 17 closed N=17/r=1/n=2/3 (ACT completed))"
t=t[:li]+line+t[lj:]
si=t.index("### Step 17\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
# ACT record slice
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 17, corrective attempt): ACCEPTED по независимому recheck (104-INDIRECT-MATRIX-1..4 met; первый CHECK при n=1 `not accepted` только по атрибуции сохранённого состояния в сравнительном отчёте и языку слияния cleanup). Принятый результат: исправленный CANDIDATE (gen17/host/IR/объекты/executable/fixture/сырые логи неизменны с первой заморозки; observation исправлен sha256 9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b, прежний снимок n=1 observation-step17-n1-superseded.md sha256 43ee9334…d17c сохранён); матрица O0/O2 × direct/indirect × small/large с фактическим lowering в обоих вариантах, indirect entry call в машинном коде при O0 и O2, storage неизвестной цели у самой цели; в каждой ячейке 1 frame-аллокация и 40 (small)/72 (large) запрошенных байт на успешное измеренное чтение, layout 40/72 B align 8 отдельно; атрибуция исправлена (кадр: seed + сырые adapter_live_word large; производные после resume; merger cleanup не заявляется). Evidence: do-report-step17.md; observation-step17.md (+ n1 superseded snapshot); check-report-step17-r1.md; check-report-step17-accepted.md (sha256 {acc}); check-independence-actual-runs-step17.md; транспортные receipt/handoff n=1/n=2 сохранены (stale `incl. expected` во wrapper — историческая упаковочная помета, не evidence); логи runs 001–003/probe/verify/compat. Ограничения: suspend/resume timing, native stack, полный учёт затрат, sync baseline #62 и #105 НЕ проверялись и шагом 17 не заявляются. Ретроспектива припинована дословно (step17/retrospective-step17.md, sha256 {retro}; сигнал: «Ретроспектива завершена») и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 17 выполняется сразу после closure-записи узким манифестом, включающим исходники генератора/хоста, исправленное наблюдение (+ прежний снимок n=1), канонические IR/объекты run-001 и воспроизводимый рецепт со свидетельствами (скрипты, отчёты CHECK/независимости/receipt/handoff, логи с трассами/метриками, retrospective-ready пакет), plan/boundary+freeze+corrective ссылки, provisioning log (уже tracked, только hash-check), этот status — не status в одиночку; сгенерированные executable хостов, дубли run-002/003 объектов, probes-бинарники, core dumps и посторонние пути в манифест не входят (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает; исходящие счётчики N=17/r=1/n=2/3 сохранены). Внешнего refresh в этом closure-диспетче нет.

"""+sec[aj:]
# Lessons slice
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step17/retrospective-step17.md (дословный оригинал ses_d4832176cffeZZ0enJ2Z58rs0o — сессия CHECK; пакет: retrospective-step17-ready.md sha256 {pkt}). Уроки: (1) анализ компилятора — отдельно исходное live state, записанные в кадр значения и вычисления после resume; пару «запись в кадр → чтение/пересчёт» для каждого вывода о сохранении; отсутствие символа — наблюдение, не доказательство механизма; (2) упаковка свидетельств — после содержательной правки сверять повторяющиеся формулировки в отчёте и handoff с одним источником; (3) передача — при отказе чтения сохранять точный вызов и симптом, не выводя причину из текста отказа; доступность подтверждать через драйвера без повтора отклонённой операции. Категории: анализ компилятора, упаковка свидетельств, передача. Пределы: одна нагрузка, две цели, LLVM 14/x86-64; suspend/resume timing, native stack, полный учёт затрат, baseline #62 и #105 не исследовались. (Checker-perspective предел о невозможности по видимому вызову установить точную причину первоначального отказа сохранён в ретроспективе дословно; отдельная живая диагностика primary о malformed path остаётся в припиненном handoff и здесь не переприсваивается.) Сигнал завершения: «Ретроспектива завершена».

"""+sec[lj2:]
# Changed files append before Git state
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step17/retrospective-step17.md → припиненная дословно ретроспектива шага 17 (ses_d4832176cffeZZ0enJ2Z58rs0o; сигнал «Ретроспектива завершена»; sha256 {retro})
- .pdca/issue-104-105/rv1/step17/{{close_act_status17.py, commit_local.py}} → closure-запись ACT + локальный автокоммит принятого шага 17 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
# Git state append closure+autocommit note at end of section (before section end)
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 17 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step17-boundary.md + boundary/freeze/corrective checkpoint логи из rv1/logs + step17/пути шага 17 (исходники gen17/host; исправленное наблюдение и снимок n=1; канонические build/run-001 IR/объекты/input.txt и ir/ pre/post как durable accepted artifacts; скрипты run/verify/probe/compat/open/freeze/packet/receipt/handoff/retro/advance/close/commit, observation/do-report/пакеты/отчёты CHECK/независимости/ретроспектива, логи) несмотря на /.pdca/* в .gitignore; provisioning log уже tracked в HEAD и только hash-check'ится; ранее принятые входы не добавляются повторно; сгенерированные executable хостов (build/**/host-*), дубли run-002/003, probes-бинарники, core dumps и посторонние пути исключены. Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=2 | retrospective pinned verbatim (ses_d4832176cffeZZ0enJ2Z58rs0o; signal: Ретроспектива завершена); Step 17 ACT CLOSED accepted (incl. corrective attempt) — record completed with ACT record + Lessons learned + this closure event in one update; outgoing counters N=17/r=1/n=2/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 17 authorized and executed immediately after this write with narrow explicit manifest incl. generator/host sources + corrected observation (+ n1 superseded snapshot) + canonical run-001 IR/objects + reproducible recipe/scripts/logs/reports + plan/provisioning(hash-check only)/boundary+freeze+corrective refs + source-bound transport handoff (status in commit = this snapshot; generated host executables/duplicate run-002/003 objects/probe binaries/core/secrets and prior accepted inputs excluded; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | step17/retrospective-step17.md (sha256 {retro}); step17/check-report-step17-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"ACT closed step17 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
