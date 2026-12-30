#!/usr/bin/env python3
"""Step 42 corrective open n=1->n=2 at start of substantive correction.
Records CHECK r1 (not accepted) verbatim pin + scout endpoints observation,
defect keys step42-no-mark-classification (confirmed), step42-iteration-bound-endpoints
(unverified, evidence action round 1), step42-report-numeric-consistency (confirmed),
all first confirmed at n=1, no prior fixes (history grep counts verified 0 before
this write by the corrective script caller; asserted here against pre-write text).
Snapshots already preserved (manifest checked). N/r unchanged."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
S42=WT+"/.pdca/issue-104-105/rv1/step42"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
CHK=sha(S42+"/check-report-step42-r1.md")
SCOUT=sha(S42+"/step42-iteration-bound-endpoints-observation.md")
MAN=sha(S42+"/n1-snapshots/manifest.log")
assert sha(S42+"/n1-snapshots/status-n1-frozen.md")=="4da599addc6be0bf70ea2b4b7b0b0afbf9c5d85fd7fed64f125a5414c4926816"
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD and SES.startswith("ses_"), (top,head,SES)
t=open(STATUS,encoding="utf-8").read()
for key in ("step42-no-mark-classification","step42-iteration-bound-endpoints","step42-report-numeric-consistency"):
    assert key not in t, key
i=t.index("### Step 42\n")
pre, seg = t[:i], t[i:]
j=seg.index("#### ACT record")
head_seg, tail_seg = seg[:j], seg[j:]
def rep(old,new):
    global head_seg
    assert old in head_seg, old[:200]
    head_seg=head_seg.replace(old,new,1)
rep("- cycle: `N=42` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=41→42",
    f"- cycle: `N=42` · revision: `r=1` · attempt: `n=2` (corrective DO started at n=2 after CHECK `not accepted` (ses_d463e4ee1ffeebyftAf1It4Gxw, check-report-step42-r1.md sha256 {CHK}) on first-occurrence keys at n=1 with no prior CHECK fixes (history verified before this write): confirmed `step42-no-mark-classification` and `step42-report-numeric-consistency`, unverified `step42-iteration-bound-endpoints` (evidence action `step42-iteration-bound-endpoints` round 1, scout ses_d463bef70ffetbCzpA2vD2Zsfk, pinned step42-iteration-bound-endpoints-observation.md sha256 {SCOUT}); 105-GC-PROGRESS-1/2 met preserved, 105-GC-PROGRESS-3 unmet; n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 {MAN}); ACT-boundary advance N=41→42")
rep("not run: DO not finished (candidate freeze pending)",
    f"CHECK выполнен (ses_d463e4ee1ffeebyftAf1It4Gxw; припинен дословно: step42/check-report-step42-r1.md sha256 {CHK}): вердикт `not accepted` при N=42/r=1/n=1/3 — 105-GC-PROGRESS-1 met, 105-GC-PROGRESS-2 met, 105-GC-PROGRESS-3 unmet; находки: confirmed `step42-no-mark-classification` (блокирующая), unverified `step42-iteration-bound-endpoints` (блокирующая; evidence action раунд 1, scout припинен дословно: step42/step42-iteration-bound-endpoints-observation.md sha256 {SCOUT}), confirmed `step42-report-numeric-consistency` (отчётность); все ключи — первое подтверждение при n=1, прежних исправлений нет, история проверена до записи. Маршрут CHECK→DO corrective при n=2 (пересчёт только на сохранённых трассах/артефактах, без перепрогона серии и без изменений ядер/таймингов). Независимость CHECK actual-run фиксируется primary/driver отдельно. Коммит — только после повторного независимого CHECK.")
assert "#### Defect history\n\nnone\n" in tail_seg
tail_seg=tail_seg.replace("#### Defect history\n\nnone\n",
    f"#### Defect history\n\nstep42-no-mark-classification | first confirmed Step 42 CHECK r1 at N=42/r=1/n=1 (105-GC-PROGRESS-3 unmet; no prior fixes) | fixes applied: corrective DO at n=2 pending (reclassify no-mark windows from saved traces) | evidence: step42/check-report-step42-r1.md sha256 {CHK} | last recurrence/escalation: pending recheck at n=2\nstep42-iteration-bound-endpoints | first recorded Step 42 CHECK r1 at N=42/r=1/n=1 as unverified (105-GC-PROGRESS-3 unmet; no prior fixes) | fixes applied: evidence action round 1 at n=2 pending (endpoint enumeration from saved traces) ; scout observation sha256 {SCOUT} | last recurrence/escalation: pending recheck at n=2\nstep42-report-numeric-consistency | first confirmed Step 42 CHECK r1 at N=42/r=1/n=1 (report numerics; no prior fixes) | fixes applied: corrective DO at n=2 pending (correct quantiles/clock maxima/stampcost units vs machine outputs) | evidence: step42/check-report-step42-r1.md sha256 {CHK} | last recurrence/escalation: pending recheck at n=2\n",1)
old_phase="   Phase: DO   Cycle: 42   Plan revision: r1   Attempt: 1/3 (Step 42 opened at n=1 by fresh sole writer "+SES+" under N=42/r=1/n=1/3, manual;"
assert old_phase in pre, pre[pre.index("Phase:")-50:pre.index("Phase:")+300]
pre=pre.replace(old_phase,
    "   Phase: DO   Cycle: 42   Plan revision: r1   Attempt: 2/3 (Step 42 corrective DO at n=2 started (keys step42-no-mark-classification + step42-report-numeric-consistency confirmed and step42-iteration-bound-endpoints unverified, all first at n=1, no prior fixes; evidence action step42-iteration-bound-endpoints round 1); Step 42 opened at n=1 by fresh sole writer "+SES+" under N=42/r=1/n=1/3, manual;",1)
t=pre+head_seg+tail_seg
row1=(f"{NOW} | CHECK | r1 | n=1 | CHECK report recorded (ses_d463e4ee1ffeebyftAf1It4Gxw; pinned verbatim step42/check-report-step42-r1.md sha256 {CHK}): verdict not accepted at N=42/r=1/n=1/3 — 105-GC-PROGRESS-1 met, 105-GC-PROGRESS-2 met, 105-GC-PROGRESS-3 unmet (confirmed keys step42-no-mark-classification, step42-report-numeric-consistency and unverified key step42-iteration-bound-endpoints, all first occurrences at n=1, no prior CHECK fixes, history verified before this write); route CHECK->DO corrective at n=2 (report correction + evidence action step42-iteration-bound-endpoints round 1 on saved traces only, no timing-series rerun, kernels/artifacts/raw logs unchanged) with scout observation pinned verbatim step42/step42-iteration-bound-endpoints-observation.md sha256 {SCOUT} (ses_d463bef70ffetbCzpA2vD2Zsfk); executor verify 113/113 and compat vs a35bd10 noted by CHECK; no commit before recheck acceptance | step42/check-report-step42-r1.md; step42/step42-iteration-bound-endpoints-observation.md; .pdca/status/issue-104-105.md (§Step 42)\n")
row2=(f"{NOW} | DO | r1 | n=2 | corrective DO started at n=2 (recording-time row): advance n=1->2/3 only at start of the substantive correction, N/r unchanged; n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 {MAN}, incl. observation/do-report/packet/ready receipt/analysis/logs/sources/build artifacts/status 4da599ad...4926816 snapshot + pinned CHECK/scout); scope: endpoint recomputation from preserved traces for every affected native-forced window (no-mark, one-mark and boundary-adjacent windows enumerated with mark indices/timestamps, batch start/end and calibration intervals from points.bin/events/anchors/clocks, no summary-only claims); strict iteration lower bounds justified under mark semantics (stamps after 256..65536 completed iterations + final after-loop stamp, boundary inclusion/exclusion accounted) or explicitly downgraded to counted-mark evidence / not established per window and for any summary median not justified; no-mark windows reclassified honestly (absence of strictly counted marks is not proof of no iterations; inconclusive where a partial 256-block or boundary/calibration uncertainty could hide progress); report numeric consistency corrected against machine outputs (managed-forced inner-duration quantiles, per-cell clock-binding maxima, stampcost per-mark units); corrected summaries identify provenance, raw traces/logs and original analysis preserved; re-verification on saved artifacts only; no candidate kernel/timing changes, no timing-series rerun | step42/n1-snapshots/manifest.log; step42/check-report-step42-r1.md; step42/step42-iteration-bound-endpoints-observation.md\n")
if not t.endswith("\n"): t+="\n"
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective n=2 opened utc={NOW} chk={CHK} scout={SCOUT} manifest={MAN} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
