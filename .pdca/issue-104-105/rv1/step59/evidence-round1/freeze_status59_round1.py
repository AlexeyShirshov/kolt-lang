#!/usr/bin/env python3
"""Step 59 evidence-only round 1 freeze: record recheck CHECK (pinned
verbatim), predicate rejection of both preserved n=1 traces and the
order readout. Candidate/counters unchanged (N=59/r=1/n=2/3)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step59"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="3213a1e1f9ebca838cc5398a1ec4518bf9353486"
PAIR="1b515fc0e2afbe5cc5af910c0e0df2c87fe247f301e959478752493209106272"
CHK2="187fe538a1d791bd4a8ca000afdf9379daf9b5bf66db7b4ce8732e760f06ab2a"
OBS2="6ba665b5dd837e1f1a8c52f4005080dbea4a23f8bcbe8dffc82fadbc18d41b30"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/check-report-step59-n2-recheck.md")==CHK2
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
EV=sha(STEP+"/evidence-round1/evidence-report-step59-round1.md")
PRED=sha(STEP+"/own_predicate59.py")
assert PRED=="4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26", PRED
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
def rep_in_step59(old,new,cnt=1):
    global t
    i=t.index("### Step 59\n"); seg=t[i:]
    n=seg.count(old); assert n==cnt, (n, old[:200])
    j=t.index(old,i); t=t[:j]+new+t[j+len(old):]
rep("gc-overlap predicate PASS with deferred-release ordering; n=1 preserved in n1-snapshots/)",
    f"gc-overlap predicate PASS with deferred-release ordering; evidence-round1 (step59-root-release-baseline-predicate, evidence-only) frozen pending recheck attestation (evidence-report-step59-round1.md sha256 {EV}; frozen predicate rejects both preserved n=1 traces exit 1); n=1 preserved in n1-snapshots/)")
rep_in_step59(f"corrective candidate FROZEN pending attestation (observation-step59-n2.md sha256 {OBS2}); recheck CHECK pending after fresh primary attestation of the corrective freeze pair;",
    f"recheck CHECK выполнен (ses_d4546c03bffeGv8B8bQcI2nn0R; припинен дословно: .pdca/issue-104-105/rv1/step59/check-report-step59-n2-recheck.md, sha256 {CHK2}): вердикт `not accepted` при N=59/r=1/n=2/3 только по строке pdca-coder §Code evidence requirements (`unverified` — нет квитанции, что тот же исполняемый тест отклоняет сохранённый n=1 именно из-за преждевременного освобождения); критерии 105-GC-OVERLAP-1..3 `met` на исправленных трассах, замечание 105-GC-OVERLAP-3/root-release-before-both-attempts-end `refuted` для n=2 → маршрут CHECK → DO только сбор свидетельств (действие step59-root-release-baseline-predicate, раунд 1; счётчики не менять, положительные квитанции n=2 переиспользовать) -> evidence-only round 1 выполнен и FROZEN pending recheck attestation (evidence-report-step59-round1.md sha256 {EV}); recheck CHECK pending;")
rep_in_step59("измерения НЕ заявляются. Вердикт принадлежит recheck CHECK.",
    f"измерения НЕ заявляются. Evidence-only round 1 (step59-root-release-baseline-predicate): тот же замороженный предикат own_predicate59.py (sha256 {PRED}) применён к обеим сохранённым n=1 gc-own-resume трассам (n1-snapshots/logs/run-gc-own-resume-seed{{7,0}}.log) — оба запуска exit 1 с явной причиной immediate TASK_RELEASE_CALLBACK (rooted handle freed before both attempts ended), а отдельный readout из тех же трасс показывает фактический порядок :103 release < :107 ownership-release < :108 trampoline-return < :109 teardown-wait-returned < :114 joined; положительные квитанции n=2 переиспользованы без перезапуска приложения; кандидат/счётчики/bindings неизменны (evidence-round1/logs/bindings-before.log = bindings-after.log по значениям). Отчёт: evidence-round1/evidence-report-step59-round1.md sha256 {EV}. Вердикт принадлежит recheck CHECK.")
rep_in_step59("ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации.",
    "ready recheck receipt не выпускается; evidence-round1 (evidence-only, кандидат/счётчики неизменны) включён в эту заморозку; status после копии не изменяется до свежей аттестации.")
rep_in_step59("first-failed сохранения runner/verifier n=2)",
"""first-failed сохранения runner/verifier n=2)
- .pdca/issue-104-105/rv1/step59/evidence-round1/ → evidence-only round 1 (step59-root-release-baseline-predicate): check-report-step59-n2-recheck.md (дословный recheck CHECK), run_evidence_round1_59.py + root_release_order_readout59.py (замороженный предикат на сохранённых n=1 трассах + readout фактического порядка освобождения :103<:108<:109<:114), evidence-report-step59-round1.md, логи (predicate-n1-seed{7,0} exit 1, order-readout, bindings before/after, summary), freeze/copy скрипты раунда""")
row1=f"{NOW} | DO | r1 | n=2 | evidence-only round 1 recorded (step59-root-release-baseline-predicate; literal recheck CHECK pinned: ses_d4546c03bffeGv8B8bQcI2nn0R not accepted at N=59/r=1/n=2/3 only on the pdca-coder Code-evidence unverified row, defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end refuted behaviorally for n=2, criteria OVERLAP-1..3 met; check-report-step59-n2-recheck.md sha256 {CHK2}); candidate/counters unchanged (N=59/r=1/n=2/3, HEAD {HEAD}, no rebuild/application rerun/candidate edits), already-proven positive n=2 predicate receipts reused without rerunning the application (logs/regression-gc-own-resume-seed7.log sha256 381495bb…, seed0 sha256 44cfe4a4…, both exit 0 PASS on corrected traces); SAME frozen predicate own_predicate59.py sha256 {PRED} applied with exact argv python3 <abs predicate> gc-own-resume <abs n1-snapshots trace> to both preserved n=1 traces: seed7 exit=1 and seed0 exit=1 (logs/predicate-n1-seed7.log sha256 a9e29ba4…, predicate-n1-seed0.log sha256 8649c87b…), diagnostics include the explicit immediate-release reason (rooted handle freed before both attempts ended — the n=1 defect) plus absent deferred/handle-release markers and order violations; separate diagnostic readout root_release_order_readout59.py on the same preserved traces shows the actual early-release order per seed (TASK_RELEASE_CALLBACK :103 liveRoots=0 releaseCount=1 < OWNERSHIP_RESUME_RELEASED :107 < CLR_CONTINUATION_AFTER_TRAMPOLINE :108 < OWNERSHIP_TEARDOWN_WAIT_RETURNED :109 < HOST_OWN_TEARDOWN_JOINED :114; DEFERRED/HANDLE_RELEASE markers absent; logs/order-readout.log sha256 c54803e5…), linking each rejection to the real event order not merely to absent n=2 markers; bindings of host/compiler/bridge/predicate/lib and both trace generations identical before/after (logs/bindings-before.log, bindings-after.log; evidence-summary.log sha256 7e4ceb2e… RESULT=PASS); verdict belongs to recheck CHECK | step59/evidence-round1/evidence-report-step59-round1.md (sha256 {EV}); step59/evidence-round1/logs/predicate-n1-seed7.log; step59/evidence-round1/logs/predicate-n1-seed0.log; step59/evidence-round1/logs/order-readout.log; step59/evidence-round1/logs/evidence-summary.log; step59/check-report-step59-n2-recheck.md\n"
row2=f"{NOW} | DO | r1 | n=2 | Step 59 evidence-round1 FROZEN pending fresh primary attestation before recheck (evidence report sha256 {EV}; frozen predicate rejects both preserved n=1 traces exit 1 with explicit early-release diagnostics + order readout PASS; candidate bindings unchanged, counters N=59/r=1/n=2/3 unchanged); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; CHECK recheck not run in this dispatch; no commit/push/PR/fetch/provisioning/publication | step59/evidence-round1/evidence-report-step59-round1.md; step59/evidence-round1/logs/external-checkpoint-copy-freeze-step59-round1.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen evidence round1 step59 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} ev={EV}")
