#!/usr/bin/env python3
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d481fa8eeffecjHp6uiqWj3o46")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="c76b581b352e6427b5d39ae53f04c257a25c2812df951c0a866e9faa18be4e71", sha(STATUS)
chk=sha(STEP+"/check-report-step18-r1.md")
obs_n1=sha(STEP+"/observation-step18-n1-superseded.md"); rep_n1=sha(STEP+"/do-report-step18-n1-superseded.md")
t=open(STATUS).read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,cnt)
# 1) Steps index segment (step 18): append corrective note after frozen note
rep("candidate FROZEN pending primary attestation (host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; observation sha256 aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8)",
    "candidate FROZEN pending primary attestation (host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; observation sha256 aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8); corrective DO at n=2 report-only (CHECK r1 not accepted 104-ISO-TIME-3/report-vs-run-logs confirmed first occurrence, no prior fix/recurrence; n=1 snapshots preserved; no reruns)")
# 2) Current step line: attempt 1/3 -> 2/3 at correction start
rep("Attempt: 1/3 (Step 18 opened at n=1 by fresh sole writer "+SES+" under N=18/r=1/n=1/3, manual; Step 18 candidate FROZEN pending attestation;",
    "Attempt: 2/3 (corrective DO advances n=1→2 at correction start, N=18/r=1 unchanged; Step 18 opened at n=1 by fresh sole writer "+SES+" under N=18/r=1/n=1/3, manual; CHECK r1 not accepted at n=1/3 (104-ISO-TIME-3/report-vs-run-logs confirmed, first fix); corrective DO opened at n=2 report-only, no counter reset; Step 18 candidate FROZEN pending attestation;")
# 3) Checkpoint: append corrective sentence after step18 frozen sentence
rep("Step 18 candidate FROZEN pending attestation (host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; observation sha256 aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8; do-report sha256 a3f7793696ae51e4f429a1898f76d77dab2cabad27268eaf7909da20f96a29a5); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step18.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации.",
    "Step 18 candidate FROZEN pending attestation (host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; observation sha256 aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8; do-report sha256 a3f7793696ae51e4f429a1898f76d77dab2cabad27268eaf7909da20f96a29a5); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step18.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации. Corrective freeze шага 18 (n=2): исправленный кандидат (observation/do-report, ключ 104-ISO-TIME-3/report-vs-run-logs, fix 1) будет заморожен после corrective-записи; копия финального status в тот же внешний путь выполняется сразу после записи; доказательство — logs/external-checkpoint-copy-corrective-step18.log; аттестация пары PENDING primary, до неё reliance нет и финальный ready receipt не выпускается; status после копии не изменяется.")
# 4) Step 18 slice edits
i=t.index("\n### Step 18\n")
sl=t[i:]
def reps(old,new):
    global sl
    assert old in sl, old[:140]
    sl=sl.replace(old,new,1)
reps("- cycle: `N=18` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=17→N=18 записан outgoing writer'ом шага 17 до открытия; Step 17 closed N=17/r=1/n=2/3, Steps 1–17 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)",
     "- cycle: `N=18` · revision: `r=1` · attempt: `n=2` (ACT-boundary advance N=17→N=18 записан outgoing writer'ом шага 17 до открытия; Step 18 opened n=1, CHECK r1 при n=1/3 `not accepted` (104-ISO-TIME-3 unmet, ключ 104-ISO-TIME-3/report-vs-run-logs confirmed, первое возникновение — grep по status до записи: 0 прежних вхождений/фиксов/рецидивов); corrective DO продвигает попытку к n=2/3 в момент старта коррекции по маршруту CHECK → DO, цикл и ревизия PLAN не меняются; Step 17 closed N=17/r=1/n=2/3, Steps 1–17 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)")
_a=sl.index("#### DO result\n\n")+len("#### DO result\n\n")
_b=sl.index("\n\n#### CHECK record",_a)
sl=sl[:_a]+"Исправление в работе при n=2 (corrective DO по находке 104-ISO-TIME-3/report-vs-run-logs): правится только сравнительный отчёт (observation/do-report + выравнивание brief в builder'ах пакетов); исходники/IR/объекты/executables/сырые логи неизменны, новых экспериментальных прогонов нет, статистика пересчитана из сохранённых TIMING-строк (logs/corrective-stats-step18.log). Снимки n=1 сохранены (observation-step18-n1-superseded.md sha256 "+obs_n1+", do-report-step18-n1-superseded.md sha256 "+rep_n1+"); pending-пакет и ready receipt n=1 сохранены без изменений. Замороженный кандидат n=1: host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; do-report n=1 sha256 a3f7793696ae51e4f429a1898f76d77dab2cabad27268eaf7909da20f96a29a5; observation n=1 sha256 aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8."+sl[_b:]
reps("not run: DO not finished (candidate freeze pending)",
     "CHECK выполнен (ses_d4819ec69ffeUUn6CI8ftBGKqp; припинован дословно: .pdca/issue-104-105/rv1/step18/check-report-step18-r1.md, sha256 "+chk+"): вердикт `not accepted` при N=18/r=1/n=1/3 — 104-ISO-TIME-1 met, 104-ISO-TIME-2 met, 104-ISO-TIME-3 unmet (находка 104-ISO-TIME-3/report-vs-run-logs confirmed: отчёт утверждал расхождение direct/indirect не более 11 нс во всех прогонах и почти полное перекрытие p10–p90, тогда как run-003 O0/large даёт 152 против 86 нс при непересекающихся интервалах 130–195,1 и 75–88 нс, O2/large 97 против 76 нс; O2/direct/small run-003 медиана указана 65 вместо 64 нс); маршрут CHECK → corrective DO → новый CHECK, новых прогонов не требуется при неизменных исполняемых входах. Сводный заголовок кампании (Phase/Attempt) расходился с записью шага/журналом n=1 — reconciled этой записью без сброса счётчиков. Новый CHECK по исправленному кандидату pending; ready receipt до primary attestation corrective freeze-пары не выпускается.")
reps("#### Defect history\n\nnone",
     "#### Defect history\n\n`104-ISO-TIME-3/report-vs-run-logs` | observed N=18/r=1/n=1 (first CHECK r1, confirmed; no earlier fix/recurrence — key absent from status history before correction, grep count 0) | fixes applied: 1 (n=2 corrective DO: observation/do-report comparative conclusions corrected against all 24 saved distributions + builders brief aligned; n=1 snapshots preserved) | evidence: step18/check-report-step18-r1.md (sha256 "+chk+"); step18/logs/corrective-stats-step18.log (recomputed from saved TIMING lines, no reruns); logs/run-step18-run-003.log (O0/large 152 vs 86; O2/direct/small pair median 64.0, mean 65.3) | last recurrence: pending recheck at n=2; escalation: n/a (first fix)")
t=t[:i]+sl
row1=f"{NOW} | CHECK | r1 | n=1 | outgoing attempt preserved: CHECK r1 pinned verbatim (ses_d4819ec69ffeUUn6CI8ftBGKqp; verdict not accepted — ISO-TIME-1/2 met, ISO-TIME-3 unmet on confirmed 104-ISO-TIME-3/report-vs-run-logs, first occurrence at n=1, history before this write: key grep count 0, no earlier fix/recurrence; route CHECK→DO substantive report correction, reuse preserved raw logs, no reruns, counters advance only at corrective DO start; stale cumulative summary Phase/Attempt reconciled from authoritative Step 18 record + opening/freeze progress rows, no reset); candidate files unchanged at advance (status pair sha256 c76b581b352e6427b5d39ae53f04c257a25c2812df951c0a866e9faa18be4e71 verified pre-write) | step18/check-report-step18-r1.md (sha256 {chk})\n"
row2=f"{NOW} | DO | r1 | n=2 | DO started: first corrective DO for 104-ISO-TIME-3/report-vs-run-logs begins (attempt advances 1/3 → 2/3 at correction start; N=18/r=1 unchanged); correct only observation/do-report comparative conclusions against all 24 saved distributions (separate observed differences from causal interpretations, disclose fixed order) + builder brief alignment; n=1 snapshots preserved (observation-superseded sha256 {obs_n1}, do-report-superseded sha256 {rep_n1}); no C++/IR/object/binary/fixture/raw-log changes, no new experimental runs, statistics recomputed from saved TIMING lines (logs/corrective-stats-step18.log) | .pdca/status/issue-104-105.md (§Step 18); step18/check-report-step18-r1.md\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w").write(t)
print(f"advanced step18 to n=2 ses={SES} utc={NOW} chk={chk} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
