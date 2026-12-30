#!/usr/bin/env python3
"""Step 17 corrective advance: record outgoing CHECK r1 (verbatim pinned)
and start corrective DO at n=2 (attempt advances at correction start,
N=17/r=1 unchanged). Reconciles stale cumulative summary line from the
authoritative Step 17 record/progress. Product untouched."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d48382fb1ffeEfaJUO1xwf6Hh3")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
PAIR="9c6de795f935cd3d1c9e76d9c07b3bce2c086605eec4a41d436e8f21a01855f6"
assert sha(STATUS)==PAIR and sha(EXT)==PAIR, (sha(STATUS),sha(EXT))
check_sha=sha(STEP+"/check-report-step17-r1.md")
obs_n1=sha(STEP+"/observation-step17-n1-superseded.md")
dorep_n1=sha(STEP+"/do-report-step17-n1-superseded.md")
t=open(STATUS).read()
assert "104-INDIRECT-MATRIX-3/retained-state-attribution" not in t
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,cnt)
# --- Campaign Steps line segment for step 17 ---
i=t.index("17 → basis:"); j=t.index("→ verdict:",i)
seg=t[i:j]
seg=seg.replace("candidate FROZEN pending primary attestation (host sha256",
  "candidate n=1 FROZEN then CHECK r1 not accepted (104-INDIRECT-MATRIX-3 unmet, key 104-INDIRECT-MATRIX-3/retained-state-attribution first occurrence, no prior fix/recurrence in history); corrective DO at n=2 report-only (host sha256",1)
t=t[:i]+seg+t[j:]
# --- Cumulative summary line (Current step...): reconcile Phase/Attempt from step record ---
li=t.index("Current step: 17 (opened")
lj=t.index("\n",li)
line=t[li:lj]
assert "Phase: ACT" in line and "Attempt: 2/3 (boundary ACT record advances N=4→N=5" in line
line=line.replace("Phase: ACT","Phase: DO",1)
line=line.replace("Attempt: 2/3 (boundary ACT record advances N=4→N=5",
  "Attempt: 2/3 (corrective DO advances n=1→2 at correction start, N=17/r=1 unchanged; boundary ACT record advances N=4→N=5",1)
line=line.replace("Step 17 candidate FROZEN pending attestation)",
  "Step 17 CHECK r1 not accepted at n=1/3 (104-INDIRECT-MATRIX-3/retained-state-attribution confirmed, first fix); corrective DO opened at n=2/3 report-only — summary reconciled from authoritative Step 17 record/progress (opening/freeze rows at n=1), no counter reset)",1)
t=t[:li]+line+t[lj:]
# --- Step 17 section slices ---
si=t.index("### Step 17\n"); ei=t.index("## Campaign outcome",si)
sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- cycle: `N=17` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=16→N=17 записан outgoing writer'ом шага 16 до открытия; Step 16 closed N=16/r=1/n=2/3, Steps 1–16 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)",
     "- cycle: `N=17` · revision: `r=1` · attempt: `n=2` (ACT-boundary advance N=16→N=17 записан outgoing writer'ом шага 16 до открытия; Step 17 opened n=1, CHECK r1 при n=1/3 `not accepted` (104-INDIRECT-MATRIX-3 unmet, ключ 104-INDIRECT-MATRIX-3/retained-state-attribution confirmed, первое возникновение — grep по status до записи: 0 прежних вхождений/фиксов/рецидивов); corrective DO продвигает попытку к n=2/3 в момент старта коррекции по маршруту CHECK → DO, цикл и ревизия PLAN не меняются; Step 16 closed N=16/r=1/n=2/3, Steps 1–16 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)")
# DO result slice
di=sec.index("#### DO result\n")+len("#### DO result\n")
ci=sec.index("#### CHECK record",di)
sec=sec[:di]+f"\nCorrective DO at n=2 in progress (report-only): correct the retained-state attribution in observation-step17.md + do-report-step17.md (source-IR values vs physical frame fields vs rematerialization at O0/O2) and the unsupported .cleanup merge language; preserve n=1 snapshots observation-step17-n1-superseded.md (sha256 {obs_n1}) and do-report-step17-n1-superseded.md (sha256 {dorep_n1}); no source/IR/object/fixture/raw-log changes, no new runs (executable inputs unchanged, hashes re-verified at advance). Исходный кандидат n=1 (observation sha256 {obs_n1}) отклонён первым CHECK только по атрибуции сохранённого состояния в сравнительном отчёте и формулировке слияния cleanup; критерии MATRIX-1/2/4 были met.\n\n"+sec[ci:]
# CHECK record slice
ki=sec.index("#### CHECK record\n")+len("#### CHECK record\n")
ai=sec.index("#### ACT record",ki)
sec=sec[:ki]+f"\nCHECK выполнен (ses_d4832176cffeZZ0enJ2Z58rs0o; припинован дословно: .pdca/issue-104-105/rv1/step17/check-report-step17-r1.md, sha256 {check_sha}): вердикт `not accepted` при N=17/r=1/n=1/3 — 104-INDIRECT-MATRIX-1 met, 104-INDIRECT-MATRIX-2 met, 104-INDIRECT-MATRIX-3 unmet (находка 104-INDIRECT-MATRIX-3/retained-state-attribution confirmed: отчёт приписывал кадру %expected и производные live.acc, тогда как small сохраняет seed (+41 в .resume при обоих уровнях), large сохраняет seed и восемь необработанных adapter_live_word (+seed в .resume); отдельно отсутствие тела .cleanup при O2 не доказывает слияние), 104-INDIRECT-MATRIX-4 met; маршрут CHECK → corrective DO → новый CHECK, новых прогонов не требуется при неизменных исполняемых входах. Сводный заголовок кампании (Phase/Attempt) расходился с записью шага/журналом n=1 — reconciled этой записью без сброса счётчиков. Новый CHECK по исправленному кандидату pending; ready receipt до primary attestation corrective freeze-пары не выпускается.\n\n"+sec[ai:]
# Defect history slice (step17: `none` line)
srep("#### Defect history\n\nnone\n",
     f"#### Defect history\n\n`104-INDIRECT-MATRIX-3/retained-state-attribution` | observed N=17/r=1/n=1 (first CHECK r1, confirmed; no earlier fix/recurrence — key absent from status history before correction, grep count 0) | fixes applied: 0 at advance (corrective DO started; fix applied on corrected comparison docs — count updated at freeze) | evidence: step17/check-report-step17-r1.md (sha256 {check_sha}); step17/logs/run-step17-run-001.log:519–546,598–655,769–774,1013–1041,1625–1628,1675–1717,1795–1807,1846–1870 | last recurrence: pending recheck\n")
t=t[:si]+sec+t[ei:]
# Progress rows
row1=f"{NOW} | CHECK | r1 | n=1 | outgoing attempt preserved: CHECK r1 pinned verbatim (ses_d4832176cffeZZ0enJ2Z58rs0o; verdict not accepted — MATRIX-1/2/4 met, MATRIX-3 unmet on confirmed 104-INDIRECT-MATRIX-3/retained-state-attribution, first occurrence at n=1, history before this write: key grep count 0, no earlier fix/recurrence; route CHECK→DO substantive report correction, reuse preserved raw logs, no reruns, counters advance only at corrective DO start; stale cumulative summary Phase/Attempt reconciled from authoritative Step 17 record + opening/freeze progress rows, no reset); candidate files unchanged at advance (status pair sha256 {PAIR} verified pre-write) | step17/check-report-step17-r1.md (sha256 {check_sha})\n"
row2=f"{NOW} | DO | r1 | n=2 | DO started: first corrective DO for 104-INDIRECT-MATRIX-3/retained-state-attribution begins (attempt advances 1/3 → 2/3 at correction start; N=17/r=1 unchanged); correct only observation/do-report retained-state attribution (source values vs physical frame fields vs rematerialization O0/O2) + unsupported cleanup-merge language; n=1 snapshots preserved (observation-superseded sha256 {obs_n1}, do-report-superseded sha256 {dorep_n1}); no C++/IR/object/binary/fixture/raw-log changes, no new runs, preserved raw evidence reused | .pdca/status/issue-104-105.md (§Step 17); step17/check-report-step17-r1.md\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w").write(t)
print(f"advanced step17 corrective utc={NOW} check_sha={check_sha} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
