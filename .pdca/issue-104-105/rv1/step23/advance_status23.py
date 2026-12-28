#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47be6d36ffepTo1w0gEMG56tR")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
PAIR="4b662c7c67b4f411c50fcc4cc5e07f1baf6a6c3e3f6e3801f7282c66cfc2f705"
REP="614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9"
DO1="9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594"
CHK="b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19"
HEAD="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/final-report-104.md")==REP
assert sha(STEP+"/final-report-104-n1-superseded.md")==REP
assert sha(STEP+"/do-report-step23-n1-superseded.md")==DO1
assert sha(STEP+"/check-report-step23-r1.md")==CHK
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
# exact history/recurrence verification BEFORE any write
assert t.count("104-O4/outlined-cleanup-attribution")==0, "key1 pre-existing"
assert t.count("104-E5/terminal-destroy-guard")==0, "key2 pre-existing"
assert "104-INDIRECT-MATRIX-3/retained-state-attribution" in t  # distinct Step17 key preserved
assert "Step 17 closed N=17/r=1/n=2/3" in t
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new,cnt)
# 1 Steps index step23 credited segment
rep("→ verdict: pending → evidence: .pdca/issue-104-105/rv1/step23/ (candidate FROZEN",
    "→ verdict: pending (recheck; CHECK r1 not accepted at n=1/3 on 104-O4/outlined-cleanup-attribution + 104-E5/terminal-destroy-guard, both first occurrence Step 23, Step 17 key distinct, corrective DO at n=2 report-only, n=1 snapshots preserved) → evidence: .pdca/issue-104-105/rv1/step23/ (candidate FROZEN") 
# 2 Current step Attempt field
rep("Attempt: 1/3 (Step 23 opened at n=1",
    "Attempt: 2/3 (corrective DO advances n=1→2 at correction start for 104-O4/outlined-cleanup-attribution + 104-E5/terminal-destroy-guard, both first occurrence Step 23, N/r unchanged; Step 23 opened at n=1")
tail_old=f"; Step 23 candidate FROZEN pending attestation (final-report sha256 {REP[:8]}…{REP[-8:]}; verify 108/108 PASS; compat PASS))\nNext-step seed:"
rep(tail_old, f"; Step 23 candidate FROZEN pending attestation (final-report sha256 {REP[:8]}…{REP[-8:]}; verify 108/108 PASS; compat PASS); Step 23 corrective DO opened at n=2/3 report-only by fresh sole writer {SES} (first fixes, outgoing n=1 preserved, n1 snapshots preserved))\nNext-step seed:")
# 3 Checkpoint append (unique Step23 freeze anchor)
anchor=f"Step 23 candidate FROZEN pending attestation (final-report-104.md sha256 {REP}; do-report-step23.md sha256 {DO1}; check-packet-step23-pending-attestation.md sha256 d23ee03b6cb613a8ff634157ac2abc6462b4be60ca0b43f3c301ea148bfa7455, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step23.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert anchor in t
t=t.replace(anchor, anchor+f" Primary attestation затем получена (sha256 {PAIR}, cmp exit 0, 891086/891086), ready receipt шага 23 при n=1 собран packaging-диспетчем (check-receipt-step23-ready.md sha256 fdbc61ae367d5c95d1f641d736e2ea5b5843b4ccbefb82bbbcbff004360b82c3, сохранён без изменений); CHECK r1 (ses_d47b962c1ffesih9R5a2mPF7sb) при n=1/3 `not accepted` по двум новым ключам — коррекция открыта этой записью при n=2/3, #104 gate и #105 не предрешены.",1)
# 4 Step 23 cycle line
rep("`N=23` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=22→N=23 записан outgoing writer'ом шага 22 до открытия;",
    "`N=23` · revision: `r=1` · attempt: `n=2` (ACT-boundary advance N=22→N=23 записан outgoing writer'ом шага 22 до открытия; Step 23 opened n=1, CHECK r1 при n=1/3 `not accepted` (ключи 104-O4/outlined-cleanup-attribution и 104-E5/terminal-destroy-guard confirmed, оба — первое возникновение на шаге 23, grep по status до записи: 0 вхождений; стабильный ключ шага 17 104-INDIRECT-MATRIX-3/retained-state-attribution отличен, fix 1 применён на шаге 17 при n=2, рецидив опровергнут recheck'ом — same-key recurrence нет, hold не требуется); corrective DO продвигает попытку к n=2/3 в момент старта коррекции по маршруту CHECK → DO, цикл и ревизия PLAN не меняются;")
# 5 Step 23 Defect history (unique context with Changed files opening bullet)
old_dh="none\n\n#### Changed files\n\n- .pdca/status/issue-104-105.md → открытие шага 23"
assert t.count(old_dh)==1
new_dh=(f"`104-O4/outlined-cleanup-attribution` | observed N=23/r=1/n=1 (first CHECK r1 ses_d47b962c1ffesih9R5a2mPF7sb, confirmed; no prior fix for this key — related Step 17 stable key 104-INDIRECT-MATRIX-3/retained-state-attribution distinct, first there, fix 1 at Step 17 n=2, recurrence refuted; cleanup-merge wording was secondary in that fix, not this key) | fixes applied: 1 in progress (n=2 corrective DO report-only) | evidence: step23/check-report-step23-r1.md (sha256 {CHK}); step9/observation-step9.md:112-117 (dyn.free post:212,302 vs free(null) post:398); step17/observation-step17.md:94-129,214-228 | last recurrence: none (first observation Step 23)\n"
f"`104-E5/terminal-destroy-guard` (also `104-ST4`) | observed N=23/r=1/n=1 (first CHECK r1, confirmed; no prior fix) | fixes applied: 1 in progress (n=2 corrective DO report-only) | evidence: step23/check-report-step23-r1.md (sha256 {CHK}); step12/observation-step12.md:107-124,144-171 (done=1, yield_confirmed=0, destroy exactly once, no callback/resume); step6/ownership-model-104.md (completed → destroyed) | last recurrence: none (first observation Step 23)\n"
"\n#### Changed files\n\n- .pdca/status/issue-104-105.md → открытие шага 23")
t=t.replace(old_dh,new_dh,1)
# 6 Progress rows
row_chk=f"{NOW} | CHECK | r1 | n=1 | outgoing attempt preserved: CHECK r1 pinned verbatim (ses_d47b962c1ffesih9R5a2mPF7sb; two-scope not accepted — Step 23 report 104-O4/104-E5 unmet on confirmed 104-O4/outlined-cleanup-attribution + 104-E5/terminal-destroy-guard, both FIRST occurrence at Step 23 n=1/3 (history checked before this write: both Step23 keys grep count 0 in status, no prior fix/recurrence; Step 17 stable key 104-INDIRECT-MATRIX-3/retained-state-attribution distinct with fix 1 applied and recurrence refuted — no same-key recurrence, corrective correction NOT held); full-#104 gate separately not accepted (104-ST4/104-E5/104-O4 unmet, all other original IDs met on accepted evidence); route CHECK->DO substantive report correction, saved evidence sufficient, no reruns; counters advance only at corrective DO start below; ready receipt n=1 (sha256 fdbc61ae367d5c95d1f641d736e2ea5b5843b4ccbefb82bbbcbff004360b82c3) preserved unchanged, #105 stays closed | step23/check-report-step23-r1.md (sha256 {CHK})\n"
row_do=f"{NOW} | DO | r1 | n=2 | DO started: first corrective DO for 104-O4/outlined-cleanup-attribution + 104-E5/terminal-destroy-guard begins (attempt advances 1/3 -> 2/3 at correction start; N=23/r=1 unchanged); correct only final-report cleanup/destroy attribution (destroy-path dyn.free of live block vs separate .cleanup free(null); O2 separate-body absence without merger mechanism) and terminal-destroy guard (pending-frame yield confirmation vs completed done=1 final-suspend frame destroyed without yield_confirmed; model vs runtime distinction) + sweep repeated claims/coverage matrix and do-report/verify/packet bindings; n=1 snapshots preserved (final-report n1 sha256 {REP}, do-report n1 sha256 {DO1}); no code/IR/object/binary/raw-log changes, no new runs, accepted saved facts only; #104 gate unresolved until new independent CHECK of both scopes, #105 unopened | .pdca/status/issue-104-105.md (§Step 23); step23/check-report-step23-r1.md (sha256 {CHK})\n"
assert t.endswith("\n")
t=t+row_chk+row_do
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective opened step23 ses={SES} utc={NOW} pre_sha={PAIR} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
