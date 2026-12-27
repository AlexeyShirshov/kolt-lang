#!/usr/bin/env python3
"""Step 18 second corrective DO start (fix 2): advance attempt n=2->3/3 at
correction start only (N/r unchanged), bind recurrence CHECK + expert
conclusion, snapshot note. Report-only fix; no runs."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d481fa8eeffecjHp6uiqWj3o46")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="85ffc1f785e1fb1d2c98b64075783fe045aa7c61259c1801639e79d6acfed3af", sha(STATUS)
chk2=sha(STEP+"/check-report-step18-recheck-r1.md"); exp=sha(STEP+"/check-expert-conclusion-step18.md")
obs_n2=sha(STEP+"/observation-step18-n2-superseded.md"); rep_n2=sha(STEP+"/do-report-step18-n2-superseded.md")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
rep("corrective DO at n=2 report-only (CHECK r1 not accepted 104-ISO-TIME-3/report-vs-run-logs confirmed first occurrence, no prior fix/recurrence; n=1 snapshots preserved; no reruns); recheck at n=2 confirmed SAME-KEY recurrence on new assertions (fix 1 failed for this key), expert conclusion pinned, fix-2 correction HELD (n=3 not started in bookkeeping dispatch)",
    "corrective DO at n=2 report-only (CHECK r1 not accepted 104-ISO-TIME-3/report-vs-run-logs confirmed first occurrence, no prior fix/recurrence; n=1 snapshots preserved; no reruns); recheck at n=2 confirmed SAME-KEY recurrence on new assertions (fix 1 failed for this key), expert conclusion pinned, fix-2 correction HELD (n=3 not started in bookkeeping dispatch); second corrective DO at n=3/3 started after expert release (fix 2, report-only, statistics recomputed from saved TIMING lines only)")
rep("Attempt: 2/3 (corrective DO advances n=1→2 at correction start, N=18/r=1 unchanged;",
    "Attempt: 3/3 (second corrective DO advances n=2→3 at fix-2 start per pinned expert conclusion, N=18/r=1 unchanged; corrective DO advances n=1→2 at correction start, N=18/r=1 unchanged;")
rep("recheck at n=2/3 confirmed same-key recurrence (fix 1 failed), expert conclusion pinned (ses_d48108c5cffeJj5srqduPLI94C), next corrective DO held not started here;",
    "recheck at n=2/3 confirmed same-key recurrence (fix 1 failed), expert conclusion pinned (ses_d48108c5cffeJj5srqduPLI94C), next corrective DO held not started here; second corrective DO opened at n=3/3 by fresh sole writer "+SES+" under expert release, report-only, no new runs;")
rep("(пара 237fdc11… остаётся исторической).",
    "(пара 237fdc11… остаётся исторической). Second corrective DO (fix 2) открыт при n=3/3 по pinned expert conclusion (report-only; пересчёт только из сохранённых TIMING-строк, без новых прогонов); после freeze копия финального status — logs/external-checkpoint-copy-corrective2-step18.log, аттестация PENDING primary, status после копии не изменяется.")
i=t.index("\n### Step 18\n"); ei=t.index("## Campaign outcome",i)
sec=t[i:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("recheck при n=2 подтвердил повтор того же ключа после fix 1 (новые утверждения отчёта), expert conclusion припинена, следующая коррекция удержана — n=3 в bookkeeping-диспетче НЕ стартует;",
     "recheck при n=2 подтвердил повтор того же ключа после fix 1 (новые утверждения отчёта), expert conclusion припинена, следующая коррекция удержана — n=3 в bookkeeping-диспетче НЕ стартовала; второй corrective DO открыл n=3/3 по expert release в отдельном диспетче (fix 2, report-only);")
srep("- cycle: `N=18` · revision: `r=1` · attempt: `n=2`",
     "- cycle: `N=18` · revision: `r=1` · attempt: `n=3` (второй corrective DO продвигает попытку к n=3/3 в момент старта fix 2 по pinned expert conclusion, цикл и ревизия без изменений)")
di=sec.index("#### DO result\n")+len("#### DO result\n")
ci=sec.index("#### CHECK record",di)
sec=sec[:di]+f"\nИсправление fix 2 в работе при n=3 (corrective DO по повтору ключа 104-ISO-TIME-3/report-vs-run-logs, expert ses_d48108c5cffeJj5srqduPLI94C): правятся только оставшиеся сводные утверждения отчёта (resume small→large отдельно от entry; точный последовательный порядок без смежности direct/indirect; квант/калибровка, описания эпизодов, повторные агрегаты — каждое сверено с сохранёнными строками logs/corrective-claims-check-step18.log, без новых прогонов). Снимки сохранены: n=1 (observation-step18-n1-superseded.md, do-report-step18-n1-superseded.md) и n=2 (observation-step18-n2-superseded.md sha256 {obs_n2}, do-report-step18-n2-superseded.md sha256 {rep_n2}); pending-пакет/receipt n=1 и recheck receipt n=2 не меняются. Исходный замороженный кандидат n=2: host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; observation n=2 sha256 {obs_n2}; do-report n=2 sha256 {rep_n2}."+sec[ci:]
anchor="\n\n#### ACT record"
ci2=sec.index(anchor)
para=(f"\n\nRecheck (повтор) выполнен (ses_d4819ec69ffeUUn6CI8ftBGKqp; припинен дословно: .pdca/issue-104-105/rv1/step18/check-report-step18-recheck-r1.md, sha256 {chk2}): вердикт `not accepted` при N=18/r=1/n=2/3 — ISO-TIME-1/2 met, ISO-TIME-3 unmet; ключ повторно подтверждён на новых утверждениях после fix 1 (resume 9/12 вместо фактических 10/12; «direct непосредственно перед indirect» против фиксированного порядка direct/small→direct/large→indirect/small→indirect/large); расхождения первого CHECK подтверждены устранёнными. Expert conclusion (ses_d48108c5cffeJj5srqduPLI94C) припинена дословно (.pdca/issue-104-105/rv1/step18/check-expert-conclusion-step18.md, sha256 {exp}): corrective_stats18.py считал entry, но не resume; контрольные значения resume (small 32 нс во всех 12 ячейках, разности 0×1/+1×4/+11×5/+32×1/+44×1 → 10/12); дополнительно сверить квант/калибровку, эпизоды, повторные агрегаты; касание p10–p90 = пересечение. Disposition исполнена стартом fix 2 при n=3/3 в этом диспетче; новый CHECK — после corrective freeze + аттестации, ready receipt до неё не выпускается.")
sec=sec[:ci2]+para+sec[ci2:]
srep("disposition: releases exactly one further corrective DO for this key at n=3/3 in a separate dispatch, no new experimental runs — HELD here, n=3 not started, counters unchanged N=18/r=1/n=2/3",
     "disposition: releases exactly one further corrective DO for this key at n=3/3 in a separate dispatch, no new experimental runs — RELEASED and started at n=3/3 in the fix-2 dispatch (this release is consumed by that single corrective DO; a further recurrence after fix 2 would require a new expert conclusion for that later fix)")
t=t[:i]+sec+t[ei:]
row=f"{NOW} | DO | r1 | n=3 | DO started: second corrective DO for recurrence of 104-ISO-TIME-3/report-vs-run-logs begins (attempt advances 2/3 → 3/3 at fix-2 start; N=18/r=1 unchanged), released by pinned expert conclusion ses_d48108c5cffeJj5srqduPLI94C (check-expert-conclusion-step18.md sha256 {exp}; confirming recheck ses_d4819ec69ffeUUn6CI8ftBGKqp check-report-step18-recheck-r1.md sha256 {chk2}); fix only remaining report assertions against saved TIMING data — resume small->large separately from entry (expert control values), exact sequential order with no direct/indirect adjacency, quantum/calibration, episode descriptions and repeated aggregates each verified from saved logs (logs/corrective-claims-check-step18.log); n=1 and n=2 snapshots preserved (observation n2 sha256 {obs_n2}, do-report n2 sha256 {rep_n2}); no C++/IR/object/binary/raw-log changes, no new experimental runs; n=4 not authorized | .pdca/status/issue-104-105.md (§Step 18); step18/check-expert-conclusion-step18.md; step18/check-report-step18-recheck-r1.md\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"fix2 started utc={NOW} chk2={chk2} exp={exp} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} counters=N=18/r=1/n=3/3")
