#!/usr/bin/env python3
"""Step 59 corrective open: advance attempt n=1->2/3 at start of substantive
correction for confirmed defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end
(first confirmed at n=1/3 by CHECK ses_d4546c03bffeGv8B8bQcI2nn0R, no prior fix;
history verified before editing: key count in status was 0; n=1 snapshots
preserved before this write in n1-snapshots/). N/r unchanged (59/r=1).
Records the literal CHECK (pinned verbatim check-report-step59-r1.md) in the
Step 59 CHECK record and defect history."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="3213a1e1f9ebca838cc5398a1ec4518bf9353486"
PAIR="fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34"
CHK="030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD and SES.startswith("ses_"), (top,head,SES)
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(WT+"/.pdca/issue-104-105/rv1/step59/check-report-step59-r1.md")==CHK
t=open(STATUS,encoding="utf-8").read()
assert "105-GC-OVERLAP-3/root-release-before-both-attempts-end" not in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
def rep_in_step59(old,new,cnt=1):
    global t
    i=t.index("### Step 59\n")
    seg=t[i:]
    n=seg.count(old)
    assert n==cnt, (n, old[:200])
    j=t.index(old,i)
    t=t[:j]+new+t[j+len(old):]
rep("   Phase: DO   Cycle: 59   Plan revision: r1   Attempt: 1/3 (Step 59 opened at n=1 by fresh sole writer ses_d454d272cffe5ZBglPmRfVZfKQ under N=59/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 59   Plan revision: r1   Attempt: 2/3 (Step 59 corrective DO at n=2 started by sole writer {SES} (fix 1 for defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end, first confirmed at n=1/3 by CHECK, no prior fix; n=1 snapshots preserved in step59/n1-snapshots/ incl. both gc-own traces); Step 59 opened at n=1 by fresh sole writer ses_d454d272cffe5ZBglPmRfVZfKQ under N=59/r=1/n=1/3, manual;")
rep_in_step59("attempt: `n=1` (ACT-boundary advance N=58→59",
              "attempt: `n=2` (corrective DO fix 1 for defect `105-GC-OVERLAP-3/root-release-before-both-attempts-end`, first confirmed at n=1/3 by CHECK ses_d4546c03bffeGv8B8bQcI2nn0R, no prior fix; n=1 snapshots preserved; ACT-boundary advance N=58→59")
rep_in_step59("not run: DO not finished (candidate freeze pending)",
    f"CHECK выполнен (ses_d4546c03bffeGv8B8bQcI2nn0R; припинен дословно: .pdca/issue-104-105/rv1/step59/check-report-step59-r1.md, sha256 {CHK}): вердикт `not accepted` при N=59/r=1/n=1/3 — 105-GC-OVERLAP-1 met, 105-GC-OVERLAP-2 met, 105-GC-OVERLAP-3 unmet (подтверждённый дефект 105-GC-OVERLAP-3/root-release-before-both-attempts-end: rooted handle освобождён generated release-callback'ом до OWNERSHIP_RESUME_RELEASED/возврата trampoline/возврата teardown из ожидания в обеих трассах seed7/seed0; frame/token после join освобождены корректно, retired-доступ отклонён) → маршрут CHECK → DO corrective substantive fix; corrective DO at n=2/3 started (fix 1: отсрочить фактическое освобождение rooted handle до после trampoline return и teardown join, сохранив forced GC внутри overlap и единственный resume), recheck CHECK pending after freeze attestation; счётчики при corrective start N=59/r=1/n=2/3, N/r неизменны")
rep_in_step59("#### Defect history\n\nnone",
    "#### Defect history\n\n- `105-GC-OVERLAP-3/root-release-before-both-attempts-end` — first confirmed at n=1/3 by CHECK ses_d4546c03bffeGv8B8bQcI2nn0R (rooted handle released by the generated release callback before both attempts ended in both gc-own traces; `check-report-step59-r1.md` sha256 "+CHK+"); observed revisions/attempts: n=1 (r1) confirmed; prior fix count: 0; fix 1 applied at n=2/3: defer the actual rooted-handle release in gc-own-resume mode until after trampoline return and teardown wait/join (host OnReleaseCallback records the generated release request without freeing; loop-owner A performs the single actual ReleaseHandle after HOST_OWN_TEARDOWN_JOINED, before frame/token cleanup); evidence/logs pointers: `n1-snapshots/` (n=1 candidate+traces preserved, manifest sha256 95eb7bdc…), corrective rerun logs under `logs/`; last recurrence/escalation outcome: pending recheck CHECK (no recurrence claimed by DO)")
row=(f"{NOW} | DO | r1 | n=2 | corrective DO at n=2/3 started (same defect key 105-GC-OVERLAP-3/root-release-before-both-attempts-end, first occurrence confirmed at n=1/3 by CHECK ses_d4546c03bffeGv8B8bQcI2nn0R, no prior fix; expert conclusion not required — first confirmed occurrence with the exact fix route prescribed by CHECK: release ordering, not an evidence re-gather on the unchanged candidate); verified history before editing (status defect-key count was 0 before this write, Step 59 Defect history was none, n=1 candidate frozen at attested pair sha256 {PAIR}); preserved n=1 snapshots BEFORE substantive correction in step59/n1-snapshots/ (26 files + manifest.log sha256 95eb7bdc6cd01aca9798064c1a32951a2520efce52716b9113e546455bcc675d incl. both n=1 gc-own traces showing TASK_RELEASE_CALLBACK liveRoots=0 before OWNERSHIP_RESUME_RELEASED, n=1 host/runner/verifier/predicate/packet/ready copies); literal CHECK pinned verbatim step59/check-report-step59-r1.md sha256 {CHK} and recorded in Step 59 CHECK record + Defect history by this write; advance n=1->2/3 only at start of substantive correction, N=59/r=1 unchanged, sole writer {SES}; scope: fix release ordering in the isolated Step 59 scenario — the rooted Task handle must be released exactly once only after both attempts have ended (after callback/trampoline return and teardown wait/join completion), token/frame cleanup only after join and last permitted use; preserve proven forced-GC-inside-overlap and callback-wins single-resume behavior; rerun affected gc-own-resume targets (seeds 7/0) and necessary success/regression controls on the corrected build with actual release events ordered after both attempt boundaries, unchanged results, exactly-once releases, no retired-token access; pinned LLVM14/user-local environment recorded exactly, no provisioning/downloads/sudo; no commit before acceptance | step59/check-report-step59-r1.md; step59/n1-snapshots/manifest.log; step59/logs/run-gc-own-resume-seed7.log; step59/logs/run-gc-own-resume-seed0.log\n")
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened corrective step59 n=2 utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
