#!/usr/bin/env python3
"""Step 18 recurrence bookkeeping ONLY (no correction started, counters stay
N=18/r=1/n=2/3): append recurrence + expert-conclusion binding rows for key
104-ISO-TIME-3/report-vs-run-logs to status per act.md Durable state, in order:
recurrence event, expert consultation/conclusion event (disposition held).
Candidate/report/raw logs untouched; no external checkpoint copy."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="237fdc113601d577aba42bd6bc122785a7871deb3f6bec7c0e17510ffe028e9f", sha(STATUS)
chk2=sha(STEP+"/check-report-step18-recheck-r1.md")
exp=sha(STEP+"/check-expert-conclusion-step18.md")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
# 1) Steps index step18 segment
rep("corrective DO at n=2 report-only (CHECK r1 not accepted 104-ISO-TIME-3/report-vs-run-logs confirmed first occurrence, no prior fix/recurrence; n=1 snapshots preserved; no reruns)",
    "corrective DO at n=2 report-only (CHECK r1 not accepted 104-ISO-TIME-3/report-vs-run-logs confirmed first occurrence, no prior fix/recurrence; n=1 snapshots preserved; no reruns); recheck at n=2 confirmed SAME-KEY recurrence on new assertions (fix 1 failed for this key), expert conclusion pinned, fix-2 correction HELD (n=3 not started in bookkeeping dispatch)")
# 2) Campaign Current step attempt parenthetical
rep("corrective DO opened at n=2 report-only, no counter reset; corrected candidate FROZEN pending fresh attestation (observation sha256 b4d1f8a7bfe38128de203c81bc9616e2212b10bf7847ab3cb911787c50a054b4);",
    "corrective DO opened at n=2 report-only, no counter reset; corrected candidate FROZEN pending fresh attestation (observation sha256 b4d1f8a7bfe38128de203c81bc9616e2212b10bf7847ab3cb911787c50a054b4); recheck at n=2/3 confirmed same-key recurrence (fix 1 failed), expert conclusion pinned (ses_d48108c5cffeJj5srqduPLI94C), next corrective DO held not started here;")
# 3) Checkpoint corrective-freeze sentence tail
rep("Corrective freeze шага 18 (n=2): исправленный кандидат (observation sha256 b4d1f8a7bfe38128de203c81bc9616e2212b10bf7847ab3cb911787c50a054b4, ключ 104-ISO-TIME-3/report-vs-run-logs, fix 1) заморожен после corrective-записи; копия финального status в тот же внешний путь выполняется сразу после записи; доказательство — logs/external-checkpoint-copy-corrective-step18.log; аттестация пары PENDING primary, до неё reliance нет и финальный ready receipt не выпускается; status после копии не изменяется.",
    "Corrective freeze шага 18 (n=2): исправленный кандидат (observation sha256 b4d1f8a7bfe38128de203c81bc9616e2212b10bf7847ab3cb911787c50a054b4, ключ 104-ISO-TIME-3/report-vs-run-logs, fix 1) заморожен после corrective-записи; копия финального status в тот же внешний путь выполняется сразу после записи; доказательство — logs/external-checkpoint-copy-corrective-step18.log; аттестация пары PENDING primary, до неё reliance нет и финальный ready receipt не выпускается; status после копии не изменяется. Recurrence bookkeeping (без старта коррекции): recheck при n=2 подтвердил тот же ключ на новых утверждениях (fix 1 не закрыл ключ), expert conclusion припинена; коррекция удержана до отдельного диспетча, n=3 здесь не стартует, внешний checkpoint в этом bookkeeping-диспетче не обновляется (пара 237fdc11… остаётся исторической).")
# 4) Step 18 slice: current-state attempt note
i=t.index("\n### Step 18\n"); ei=t.index("## Campaign outcome",i)
sec=t[i:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("цикл и ревизия PLAN не меняются; Step 17 closed N=17/r=1/n=2/3",
     "цикл и ревизия PLAN не меняются; recheck при n=2 подтвердил повтор того же ключа после fix 1 (новые утверждения отчёта), expert conclusion припинена, следующая коррекция удержана — n=3 в bookkeeping-диспетче НЕ стартует; Step 17 closed N=17/r=1/n=2/3")
# 5) Step 18 slice: CHECK record append recheck paragraph before ACT record
anchor="\n\n#### ACT record"
ci=sec.index(anchor)
para=(f"\n\nRecheck выполнен (ses_d4819ec69ffeUUn6CI8ftBGKqp; припинен дословно: .pdca/issue-104-105/rv1/step18/check-report-step18-recheck-r1.md, sha256 {chk2}): вердикт `not accepted` при N=18/r=1/n=2/3 — 104-ISO-TIME-1 met, 104-ISO-TIME-2 met, 104-ISO-TIME-3 unmet; главные расхождения первого CHECK исправлены (непересекающиеся интервалы показаны, медиана 64 нс возвращена, атрибуции нет), но ключ `104-ISO-TIME-3/report-vs-run-logs` **подтверждён повторно на новых утверждениях после fix 1**: (а) observation заявляет resume_ns large−small ≤11 нс в 9 из 12, по сохранённым строкам — 10 из 12 (превышения только run-002 O0/indirect +32 и run-003 O0/direct +44); (б) observation утверждает direct-процесс «непосредственно» перед indirect, тогда как зафиксированный порядок direct/small → direct/large → indirect/small → indirect/large (между сопоставляемыми — ещё один запуск). Маршрут CHECK → DO; коррекция в этом bookkeeping-диспетче НЕ стартует (см. expert disposition ниже); новых измерений не требуется, n остаётся 2/3 до отдельного corrective DO диспетча.\n\nExpert conclusion по этому повтору припинена дословно (ses_d48108c5cffeJj5srqduPLI94C; .pdca/issue-104-105/rv1/step18/check-expert-conclusion-step18.md, sha256 {exp}): причина пропуска — corrective_stats18.py:47–66 считал small→large только для entry, не для resume; контрольные значения: медианы resume small — 32 нс во всех 12 ячейках (не 32–33), large 32–76 нс, разности large−small 0×1/+1×4/+11×5/+32×1/+44×1 → ≤11 нс в 10/12 (entry также 10/12, но исключения другие: +44/+22 — не смешивать); CHECK дополнительно: отдельно сверить утверждения о кванте/калибровке, описания эпизодов и повторные агрегаты (скрипт интерпретации автоматически не подтверждает); касание границ p10–p90 считается пересечением. Disposition: заключение разрешает ровно одну дальнейшую корректирующую DO по этому ключу (старт при n=3/3 в отдельном диспетче), без новых экспериментальных прогонов; в настоящем bookkeeping-диспетче коррекция удержана, счётчики не меняются.")
sec=sec[:ci]+para+sec[ci:]
# 6) Step 18 slice: defect history tail -> recurrence + escalation outcome
srep("last recurrence: pending recheck at n=2 — fix 1 applied on corrected docs, recurrence to be judged by recheck; escalation: n/a (first fix)",
     f"last recurrence: CONFIRMED at recheck n=2 (ses_d4819ec69ffeUUn6CI8ftBGKqp, check-report-step18-recheck-r1.md sha256 {chk2}; fix 1 (applied n=2) failed for this key on new assertions: resume_ns large-small ≤11ns claimed 9/12 vs actual 10/12, direct 'immediately before indirect' vs fixed order direct/small→direct/large→indirect/small→indirect/large; first-CHECK discrepancies confirmed fixed) | escalation: expert ses_d48108c5cffeJj5srqduPLI94C consulted for this recurrence (scout ses_d48104b59ffegBmRdm0cwuQf12: corrective_stats18.py:47-66 computed entry small→large but not resume = root cause of the miss); conclusion pinned verbatim check-expert-conclusion-step18.md sha256 {exp} — control values resume small median 32ns in all 12 cells, large-small diffs 0x1/+1x4/+11x5/+32x1/+44x1 (≤11ns 10/12; entry 10/12 with different exceptions +44/+22, do not conflate), separately verify quantum/calibration, episode and repeated-aggregate assertions, p10-p90 touching = overlap; disposition: releases exactly one further corrective DO for this key at n=3/3 in a separate dispatch, no new experimental runs — HELD here, n=3 not started, counters unchanged N=18/r=1/n=2/3")
t=t[:i]+sec+t[ei:]
row1=f"{NOW} | CHECK | r1 | n=2 | recurrence confirmed for 104-ISO-TIME-3/report-vs-run-logs after fix 1 (failed fix: n=2 corrective report applied; confirming CHECK ses_d4819ec69ffeUUn6CI8ftBGKqp at N=18/r=1/n=2/3, verdict not accepted — ISO-TIME-1/2 met, ISO-TIME-3 unmet on remaining assertions: resume_ns large-small <=11ns claimed 9/12 vs actual 10/12 from saved logs (exceptions run-002 O0/indirect +32, run-003 O0/direct +44), and direct 'immediately before indirect' contradicted by fixed order direct/small->direct/large->indirect/small->indirect/large; first-CHECK discrepancies confirmed resolved; route CHECK->DO, no new measurements needed) | step18/check-report-step18-recheck-r1.md (sha256 {chk2})\n"
row2=f"{NOW} | ACT | r1 | n=2 | bookkeeping only (no correction started): expert consultation for this recurrence pinned (ses_d48108c5cffeJj5srqduPLI94C; scout ses_d48104b59ffegBmRdm0cwuQf12 root cause: corrective_stats18.py:47-66 computed small->large for entry but not resume; control values: resume small medians 32ns in all 12 cells not 32-33, large 32-76ns, large-small diffs 0x1/+1x4/+11x5/+32x1/+44x1 so <=11ns is 10/12, entry also 10/12 with different exceptions +44/+22 not to be conflated; CHECK additionally: separately verify quantum/calibration assertions (observation:53, do-report:83-86), episode descriptions (observation:58) and repeated aggregates (do-report:70-88,143-156) — script does not auto-confirm interpretations; p10-p90 boundary touching counts as overlap); disposition: conclusion releases exactly one further corrective DO for this key (start at n=3/3 in separate dispatch, no new experimental runs) — held here, attempt stays n=2/3, candidate/report/raw logs untouched, no tests/reruns, no external checkpoint copy in this dispatch (pair 237fdc11... remains historical), no commit/push/PR/publication | step18/check-expert-conclusion-step18.md (sha256 {exp}); step18/check-report-step18-recheck-r1.md (sha256 {chk2})\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w").write(t)
print(f"pinned recurrence+expert utc={NOW} chk2={chk2} exp={exp} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} counters=N=18/r=1/n=2/3 unchanged")
