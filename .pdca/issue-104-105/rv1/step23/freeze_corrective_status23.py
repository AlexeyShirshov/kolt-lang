#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47be6d36ffepTo1w0gEMG56tR")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
REP=sha(STEP+"/final-report-104.md"); DO=sha(STEP+"/do-report-step23.md"); PKT=sha(STEP+"/check-packet-step23-corrective-pending-attestation.md")
VER=sha(STEP+"/logs/verify-step23.log"); CHK=sha(STEP+"/check-report-step23-r1.md")
assert REP=="d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8", REP
assert DO=="88f09768db2967bf3598be8d0f6c452e3139752c69555ba7475fac2fe0b9bcfd", DO
assert PKT=="70515aca8c575c9ac24fad36e019cc886ea9473931c44a778faf4a3874d81d0a", PKT
assert VER=="cbc0831f544ddb36e51d6d491aa24dd3a34d887b327359b6da05b5bd0edfb0ac", VER
assert CHK=="b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19", CHK
assert sha(STEP+"/final-report-104-n1-superseded.md")=="614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
assert "corrective DO opened at n=2/3" in t and "Attempt: 2/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:200]
    t=t.replace(old,new,cnt)
# 1 Steps index corrective frozen insertion
rep("corrective DO at n=2 report-only, n=1 snapshots preserved) → evidence: .pdca/issue-104-105/rv1/step23/ (candidate FROZEN",
    f"corrective DO at n=2 report-only, n=1 snapshots preserved; corrective fixes applied (cleanup attribution + terminal destroy guard), corrected candidate FROZEN pending fresh attestation (final-report-104.md sha256 {REP}; do-report-step23.md sha256 {DO}; check-packet-step23-corrective-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 117/117 PASS)) → evidence: .pdca/issue-104-105/rv1/step23/ (candidate FROZEN")
# 2 Current step tail
rep(f"Step 23 corrective DO opened at n=2/3 report-only by fresh sole writer {SES} (first fixes, outgoing n=1 preserved, n1 snapshots preserved))\nNext-step seed:",
    f"Step 23 corrective DO opened at n=2/3 report-only by fresh sole writer {SES} (first fixes, outgoing n=1 preserved, n1 snapshots preserved); corrected candidate FROZEN pending attestation (final-report sha256 {REP[:8]}…{REP[-8:]}; verify 117/117 PASS))\nNext-step seed:")
# 3 Checkpoint append
anchor="коррекция открыта этой записью при n=2/3, #104 gate и #105 не предрешены."
assert anchor in t
t=t.replace(anchor, anchor+f" Исправленный кандидат FROZEN pending attestation (final-report-104.md sha256 {REP}; do-report-step23.md sha256 {DO}; check-packet-step23-corrective-pending-attestation.md sha256 {PKT}, PENDING attestation); corrective freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-corrective-step23.log; аттестация пары PENDING primary, до неё reliance нет и ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации.",1)
# 4 Step23 DO result replace between markers
start_marker="Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step23/final-report-104.md (sha256 614589cc"
end_marker="принятие отчёта #105 не открывает."
si=t.find(start_marker); ei=t.find(end_marker,si)
assert si>=0 and ei>si
new_do=(f"Исправленный кандидат заморожен pending primary attestation + recheck CHECK (n=2): .pdca/issue-104-105/rv1/step23/final-report-104.md (sha256 {REP}); do-report-step23.md (sha256 {DO}); check-packet-step23-corrective-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). CHECK r1 при n=1/3 `not accepted` (ключи 104-O4/outlined-cleanup-attribution и 104-E5/terminal-destroy-guard confirmed, оба первое возникновение на шаге 23; стабильный ключ шага 17 104-INDIRECT-MATRIX-3/retained-state-attribution отличен — fix 1 там применён, рецидив опровергнут; same-key recurrence нет, hold не применялся); corrective fix 1+1 применены report-only без новых прогонов и без изменений кода/IR/объектов/сырых логов: (1) cleanup attribution — живой блок освобождает destroy-путь (dyn.free→@free(block), post:212,302 шага 9), отдельная .cleanup вызывает @free(null) (post:398), при O2 отсутствие отдельного тела как символа механизмом (слияние/elision) не заявляется; (2) terminal destroy guard — pending frame не входить до подтверждения yield, завершённый done=1 frame (final suspend, ResumeFn обнулён) уничтожается ровно один раз без yield_confirmed (reject seq 12–15 шага 12, completed → destroyed), безусловная форма при yield_confirmed=false снята, model vs runtime разделены. Sweep по повторяющимся местам и матрице покрытия выполнен. Снимки n=1 сохранены (final-report n1 sha256 614589cc…805db9, do-report n1 sha256 9c5ddc56…3594, verify n1 log sha256 c768f17f…ac8d12); ready receipt n=1 сохранён без изменений. Verifier 117/117 PASS (logs/verify-step23.log sha256 {VER}); compat-логи n=1 сохранены на том же HEAD/tracked-status базисе, verifier перепроверил tracked diff при n=2. Вердикт принадлежит recheck CHECK по обоим scope (отчёт 104-O4/104-E5 и отдельный gate по всему оригиналу #104); gate unresolved до recheck, #105 не открыт. {end_marker}")
t=t[:si]+new_do+t[ei+len(end_marker):]
# 5 Defect history fixes applied (both Step23 rows)
old_fix="fixes applied: 1 in progress (n=2 corrective DO report-only)"
assert t.count(old_fix)==2, t.count(old_fix)
t=t.replace(old_fix,"fixes applied: 1 (n=2 corrective DO report-only, applied at corrective freeze; recheck pending)")
# 6 Changed files append corrective bullets
old_cf="- .pdca/issue-104-105/rv1/step23/logs/* → свидетельства (verify 108/108 PASS + first-failed 106/108, compat + task-start PASS)"
assert old_cf in t
rep(old_cf, old_cf+f"""
- .pdca/issue-104-105/rv1/step23/check-report-step23-r1.md → припиненный дословно CHECK r1 (ses_d47b962c1ffesih9R5a2mPF7sb; two-scope not accepted, sha256 {CHK})
- .pdca/issue-104-105/rv1/step23/{{final-report-104-n1-superseded.md, do-report-step23-n1-superseded.md, logs/verify-step23-n1.log}} → сохранённые снимки n=1 (хеши выше); исправленные final-report/do-report и corrective pending-пакет — действующий кандидат n=2
- .pdca/issue-104-105/rv1/step23/{{advance_status23.py, freeze_corrective_status23.py, build_corrective_packet23.py, copy_checkpoint_correct23.py}} → corrective bookkeeping-скрипты; verify при n=2 — 117/117 PASS (logs/verify-step23.log)""")
# 7 Git state corrective freeze sentence (unique capital anchor in Step23 git paragraph)
old_git="Freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step23.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается."
assert old_git in t
rep(old_git, f"Freeze-копия этого status в designated external path выполнена после freeze-записи n=1 (лог: logs/external-checkpoint-copy-freeze-step23.log, пара attested primary sha256 4b662c7c…cfc2f705); Corrective freeze (n=2): исправленный кандидат (final-report sha256 {REP}) заморожен этой записью; копия финального status в designated external path выполняется сразу после записи (лог: logs/external-checkpoint-copy-corrective-step23.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready recheck receipt до неё не выпускается.")
# 8 Progress rows
row1=f"{NOW} | DO | r1 | n=2 | corrective evidence recorded (recording-time row; per-log UTC inside logs): first fixes applied report-only for 104-O4/outlined-cleanup-attribution + 104-E5/terminal-destroy-guard (no new runs; code/IR/objects/raw logs hash-unchanged; n=1 snapshots preserved: final-report 614589cc...805db9, do-report 9c5ddc56...3594, verify-n1 c768f17f...ac8d12): cleanup attribution corrected to destroy-path dyn.free @free(block) post:212,302 vs separate .cleanup @free(null) post:398, O2 separate-body absence without merger mechanism; terminal guard corrected to pending-vs-completed distinction (done=1 with yield_confirmed=0 destroyed exactly once seq12-15 step12, completed->destroyed, no unqualified yield_confirmed=false ban claimed as runtime-enforced); sweep of repeated claims/coverage matrix + do-report/verify bindings; verify_step23 117/117 PASS exit 0 (108 prior + 9 corrective checks appended to logs/verify-step23.log sha256 {VER}); compat n=1 logs preserved on same HEAD/status-only tracked basis (verifier rechecked diff at n=2); #104 gate unresolved, #105 unopened | step23/logs/verify-step23.log; step23/check-report-step23-r1.md (sha256 {CHK}); step23/final-report-104-n1-superseded.md\n"
row2=f"{NOW} | DO | r1 | n=2 | Step 23 CORRECTED candidate FROZEN pending attestation (final-report sha256 {REP}; do-report sha256 {DO}; corrective check-packet sha256 {PKT} — PENDING, not a ready receipt; verify 117/117 PASS; compat preserved PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready recheck receipt before attestation; recheck CHECK not run; #104 gate unresolved until new independent CHECK of both scopes; no commit/push/PR/fetch/provisioning | step23/do-report-step23.md; step23/check-packet-step23-corrective-pending-attestation.md; logs/external-checkpoint-copy-corrective-step23.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective frozen step23 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
