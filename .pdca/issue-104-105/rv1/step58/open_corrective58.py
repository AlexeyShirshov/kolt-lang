#!/usr/bin/env python3
"""Step 58 corrective open: advance attempt n=1->2/3 at start of substantive
correction for confirmed defect 105-SYNC-CONTAIN-2/callback-fault-diagnostic
(first confirmed at n=1/3, no prior fix; verified in history before editing).
N/r unchanged (58/r=1). n=1 snapshots preserved before this write."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "6fe6470f5170045f29fd5507e88dc31d06967f9d"
ROUND1_PAIR = "35016620fc9544b85d6c252cecfea429d8cba6028095ad8a66820fbcdad33da7"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert top == WT and head == HEAD and SES.startswith("ses_"), (top, head, SES)
assert sha(STATUS) == ROUND1_PAIR, sha(STATUS)
t = open(STATUS, encoding="utf-8").read()
def rep(old, new, cnt=1):
    global t
    assert t.count(old) == cnt, (t.count(old), old[:200])
    t = t.replace(old, new, cnt)
def rep_in_step58(old, new, cnt=1):
    global t
    i = t.index("### Step 58\n")
    seg = t[i:]
    n = seg.count(old)
    assert n == cnt, (n, old[:200])
    j = t.index(old, i)
    t = t[:j] + new + t[j + len(old):]

rep("   Phase: DO   Cycle: 58   Plan revision: r1   Attempt: 1/3 (Step 58 opened at n=1 by fresh sole writer ses_d456052fcffedMWmVOgt0PNMeO under N=58/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 58   Plan revision: r1   Attempt: 2/3 (Step 58 corrective DO at n=2 started by sole writer {SES} (fix 1 for defect 105-SYNC-CONTAIN-2/callback-fault-diagnostic, first confirmed at n=1/3 by recheck CHECK, no prior fix; n=1 snapshots preserved in step58/n1-snapshots/ incl. negative diagnostic trace); Step 58 opened at n=1 by fresh sole writer ses_d456052fcffedMWmVOgt0PNMeO under N=58/r=1/n=1/3, manual;")
rep_in_step58("attempt: `n=1` (ACT-boundary advance N=57→58",
              "attempt: `n=2` (corrective DO fix 1 for defect `105-SYNC-CONTAIN-2/callback-fault-diagnostic`, first confirmed at n=1/3, no prior fix; n=1 snapshots preserved; ACT-boundary advance N=57→58")
rep_in_step58("#### Defect history\n\nnone",
              "#### Defect history\n\n- `105-SYNC-CONTAIN-2/callback-fault-diagnostic` — first confirmed at n=1/3 by recheck CHECK ses_d455bc17fffeN9NfYz56q6xR8H (conversion interrupted at Message read inside generated adapter catch, SIGABRT exit=-6, no native return; evidence `evidence-round1/runs/run-diag-seed41-badmessage.log`); observed revisions/attempts: n=1 (r1) confirmed; prior fix count: 0; fix 1 applied at n=2/3: protected Message diagnostic read on the conversion path in the generated adapter (compiler/kolt_unifiedfault_native.py successor emission); evidence/logs pointers: `evidence-round1/` (n=1 negative baseline), `n1-snapshots/manifest.log` sha256 0107a29e…, corrective rerun logs under `logs/` + `evidence-round2/`; last recurrence/escalation outcome: pending recheck CHECK (no recurrence claimed by DO)")
row = (f"{NOW} | DO | r1 | n=2 | corrective DO at n=2/3 started (same defect key 105-SYNC-CONTAIN-2/callback-fault-diagnostic, first occurrence confirmed at n=1/3 by recheck CHECK, no prior fix; expert conclusion not required — first confirmed occurrence with the exact fix route prescribed by CHECK: do not read Message unsafely on the conversion path); verified history before editing (status Defect history for Step 58 was none, n=1 candidate frozen, round-1 pair sha256 {ROUND1_PAIR} attested); preserved n=1 snapshots BEFORE substantive correction in step58/n1-snapshots/ (12 files + manifest.log sha256 0107a29e796af13f094c7d0a5affcdd264198871ab2d2b4299d59dba44528f51 incl. negative seed-41 diagnostic trace sha256 0082adf0… and n=1 compiler/generated/verify/packet copies); advance n=1->2/3 only at start of substantive correction, N=58/r=1 unchanged, sole writer {SES}; scope: fix generated synchronous callback adapter so diagnostic handling inside the catch cannot interrupt conversion to fault (ordinary callback exception whose overridden Message getter throws a second ordinary exception must still produce fault outcome 1 before C-ABI return, native refusal with no success branch, exactly one caller refusal after normal native return, exactly-once handle release before exit; outcome/payload separation and successful paths preserved); keep preserved negative n=1 diagnostic as comparable regression baseline, rerun same seed-41 diagnostic scenario on corrected build plus affected Format/InvalidOperation targets and success/extreme/missing controls; pinned LLVM14, no provisioning/downloads/sudo; no commit before acceptance | step58/n1-snapshots/manifest.log; step58/evidence-round1/runs/run-diag-seed41-badmessage.log; step58/evidence-round1/evidence-report-step58-round1.md\n")
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened corrective step58 n=2 utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
