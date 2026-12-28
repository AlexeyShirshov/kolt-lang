#!/usr/bin/env python3
"""Step 41 corrective open n=1->n=2 at start of report correction.
Records CHECK r1 (not accepted) verbatim pin, defect key
step41-baseline-overhead-attribution (first confirmed at n=1, no prior fix),
evidence-only round 1 for BASE-1 (unverified, not a confirmed defect),
BASE-3 met. N/r unchanged. Snapshots already preserved (manifest checked)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
CHK=sha(S41+"/check-report-step41-r1.md")
OBS_SCOUT=sha(S41+"/step41-kernel-equivalence-allocation-observation.md")
MAN=sha(S41+"/n1-snapshots/manifest.log")
assert sha(S41+"/n1-snapshots/status-n1-frozen.md")=="451ae165c828e2bb715cf6251184be0c53691adbffb6c4f99bf257f9b8f077a0"
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD and SES.startswith("ses_"), (top,head,SES)
t=open(STATUS,encoding="utf-8").read()
i=t.index("### Step 41\n")
pre, seg = t[:i], t[i:]
j=seg.index("#### ACT record")
head_seg, tail_seg = seg[:j], seg[j:]
def rep(old,new):
    global head_seg
    assert old in head_seg, old[:200]
    head_seg=head_seg.replace(old,new,1)
rep("- cycle: `N=41` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=40→41",
    f"- cycle: `N=41` · revision: `r=1` · attempt: `n=2` (corrective DO started at n=2 after CHECK `not accepted` (ses_d4652d135ffe7dQfk0611pVAvL, check-report-step41-r1.md sha256 {CHK}) on confirmed first-occurrence key at n=1 with no prior CHECK fixes: step41-baseline-overhead-attribution (105-SYNC-BASE-2 unmet; 105-SYNC-BASE-1 unverified — evidence-only action step41-kernel-equivalence-allocation round 1 by scout ses_d4650f191ffesVc3DAwTGVrEpt, pinned step41-kernel-equivalence-allocation-observation.md sha256 {OBS_SCOUT}, not a confirmed defect; 105-SYNC-BASE-3 met preserved); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 {MAN}); ACT-boundary advance N=40→41")
rep("not run: DO not finished (candidate freeze pending)",
    f"CHECK выполнен (ses_d4652d135ffe7dQfk0611pVAvL; припинен дословно: step41/check-report-step41-r1.md sha256 {CHK}): вердикт `not accepted` при N=41/r=1/n=1/3 — 105-SYNC-BASE-1 unverified, 105-SYNC-BASE-2 unmet (ключ step41-baseline-overhead-attribution, первое подтверждение при n=1, прежних исправлений нет), 105-SYNC-BASE-3 met; маршрут CHECK→DO corrective при n=2 (только отчёт/сводка/verifier-привязки и evidence-only представление эквивалентности/аллокаций; без перемеров и без изменения ядер/артефактов/таймингов) + evidence-only раунд 1 `step41-kernel-equivalence-allocation` (scout ses_d4650f191ffesVc3DAwTGVrEpt; припинен дословно: step41/step41-kernel-equivalence-allocation-observation.md sha256 {OBS_SCOUT}). Независимость CHECK actual-run фиксируется primary/driver отдельно (в DO-диспетче не заявляется). Коммит — только после повторного независимого CHECK.")
assert "#### Defect history\n\nnone\n" in tail_seg
tail_seg=tail_seg.replace("#### Defect history\n\nnone\n",
    f"#### Defect history\n\nstep41-baseline-overhead-attribution | first confirmed Step 41 CHECK r1 at N=41/r=1/n=1 (105-SYNC-BASE-2 unmet; no prior fixes) | fixes applied: corrective DO at n=2 pending (report attribution correction only) | evidence: step41/check-report-step41-r1.md sha256 {CHK}; step41/observation-step41.md (n=1 snapshot in n1-snapshots/) | last recurrence/escalation: pending recheck at n=2\n",1)
# campaign-level Phase line (in pre-segment)
old_phase="   Phase: DO   Cycle: 41   Plan revision: r1   Attempt: 1/3 (Step 41 opened at n=1 by fresh sole writer "+SES+" under N=41/r=1/n=1/3, manual;"
assert old_phase in pre, pre[pre.index("Phase:")-50:pre.index("Phase:")+300]
pre=pre.replace(old_phase,
    "   Phase: DO   Cycle: 41   Plan revision: r1   Attempt: 2/3 (Step 41 corrective DO at n=2 started (report attribution correction, key step41-baseline-overhead-attribution first confirmed at n=1, no prior fix; evidence-only round 1 step41-kernel-equivalence-allocation for 105-SYNC-BASE-1 unverified, not a confirmed defect); Step 41 opened at n=1 by fresh sole writer "+SES+" under N=41/r=1/n=1/3, manual;",1)
t=pre+head_seg+tail_seg
row1=(f"{NOW} | CHECK | r1 | n=1 | CHECK report recorded (ses_d4652d135ffe7dQfk0611pVAvL; pinned verbatim step41/check-report-step41-r1.md sha256 {CHK}): verdict not accepted at N=41/r=1/n=1/3 — 105-SYNC-BASE-1 unverified, 105-SYNC-BASE-2 unmet (key step41-baseline-overhead-attribution, first occurrence, no prior CHECK fixes), 105-SYNC-BASE-3 met; route CHECK->DO corrective at n=2 (report/summary/verifier bindings only, no timing reruns, kernels/artifacts/results unchanged) plus evidence-only round 1 step41-kernel-equivalence-allocation for BASE-1 (scout ses_d4650f191ffesVc3DAwTGVrEpt pinned verbatim step41/step41-kernel-equivalence-allocation-observation.md sha256 {OBS_SCOUT}; BASE-1 was unverified, not a confirmed defect); executor verify 46/46 and compat vs a35bd10 noted by CHECK; no commit before recheck acceptance | step41/check-report-step41-r1.md; step41/step41-kernel-equivalence-allocation-observation.md; .pdca/status/issue-104-105.md (§Step 41)\n")
row2=(f"{NOW} | DO | r1 | n=2 | corrective DO started at n=2 (recording-time row): advance n=1->2/3 only at start of the report correction, N/r unchanged; n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 {MAN}, incl. observation/do-report/packet/ready receipt/analysis/logs/sources/build artifacts/status 451ae165...f077a0 snapshot); scope: BASE-2 attribution wording (batch0 +5.943 ns/call is the P/Invoke-path vs native-only-control median difference; residual includes P/Invoke plumbing and caller-loop differences, inseparable, not isolated CLR transition cost; batches 16/256/4096 stay INCONCLUSIVE), exact allocation boundary binding (managed current-thread counters zero in measured intervals; native measured interval is only the batch call loop, preserved IR/object evidence shows no allocator calls in batch body, no runtime native allocation counter/full native-path observation), denominator clarification (iters = calls per repeat 200000/50000/8000/300; n=31 managed reps, 62 native-only rows = repetition counts); no timing reruns, measured kernels/artifacts/results unchanged, raw logs and original analysis snapshot preserved; inspection/hash recomputation against saved artifacts only | step41/n1-snapshots/manifest.log; step41/check-report-step41-r1.md; step41/step41-kernel-equivalence-allocation-observation.md\n")
if not t.endswith("\n"): t+="\n"
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective n=2 opened utc={NOW} chk={CHK} scout={OBS_SCOUT} manifest={MAN} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
