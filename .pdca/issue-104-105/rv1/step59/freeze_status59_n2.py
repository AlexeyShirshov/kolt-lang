#!/usr/bin/env python3
import datetime, hashlib, os, re, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step59"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="3213a1e1f9ebca838cc5398a1ec4518bf9353486"
PRE="93f647a677ab36aae0e71ea4dcb429e17b9aea1bd7a5d06dc8ef9007d73a925c"
OBS1="ca5f437ec489975e0e1418ba2e3696dcb93587b83112b70310a22973e04c19ae"
DO1="f609c17c69547b5a8d5290ca332dbe0b309159dc39514dacde7d8b8378c52513"
PKT1="cdf306b54d77465ff1a5a333de7b0ded3f70b895553ad8c273cb777c5435bc8a"
PAIR1="fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PRE, sha(STATUS)
OBS=sha(STEP+"/observation-step59-n2.md"); DO=sha(STEP+"/do-report-step59-n2.md"); PKT=sha(STEP+"/check-packet-step59-n2-pending-attestation.md")
VER=sha(STEP+"/logs/verify-step59.log"); REG=sha(STEP+"/logs/regression-own-summary.log")
vm=re.search(r"RESULT=PASS ((\d+)/(\d+))", open(STEP+"/logs/verify-step59.log",encoding="utf-8").read())
assert vm, "verify RESULT line"
VCOUNT=vm.group(1)
assert VCOUNT=="327/327", VCOUNT
HOST=sha(STEP+"/host/Program.cs")
assert HOST=="4fcf8ba92f815108969de4cba4daa1cec89c4b6092373bebf1b7fc1f460f1226", HOST
assert sha(STEP+"/compiler/kolt_own_native.py")=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
assert sha(STEP+"/bridge/bridge.c")=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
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
rep(f"→ evidence: .pdca/issue-104-105/rv1/step59/ (candidate FROZEN pending primary attestation (observation-step59.md sha256 {OBS1}; do-report-step59.md sha256 {DO1}; check-packet-step59-pending-attestation.md sha256 {PKT1}, PENDING attestation, not a ready receipt; verify 323/323 PASS, compat PASS, gc-overlap predicate PASS); overlay pdca-dotnet)",
    f"→ evidence: .pdca/issue-104-105/rv1/step59/ (corrective candidate FROZEN pending primary attestation (observation-step59-n2.md sha256 {OBS}; do-report-step59-n2.md sha256 {DO}; check-packet-step59-n2-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS, gc-overlap predicate PASS with deferred-release ordering; n=1 preserved in n1-snapshots/); overlay pdca-dotnet)")
rep(f"Step 59 candidate FROZEN pending attestation (observation sha256 {OBS1[:8]}…{OBS1[-8:]}; verify 323/323 PASS; compat PASS);",
    f"Step 59 corrective candidate FROZEN pending attestation (observation-n2 sha256 {OBS[:8]}…{OBS[-8:]}; verify {VCOUNT} PASS; compat PASS; n=1 candidate preserved in n1-snapshots/);")
rep_in_step59(
 f"modified this dispatch (Step 59 opening + freeze; boundary pair attested pre-open sha256 56f570b6…e1645830, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 58; Step 59 candidate FROZEN pending attestation (observation-step59.md sha256 {OBS1}; do-report-step59.md sha256 {DO1}; check-packet-step59-pending-attestation.md sha256 {PKT1}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — step59/logs/external-checkpoint-copy-freeze-step59.log; аттестация пары PENDING primary, до неё reliance нет, ready receipt не выпускается; status после копии не изменяется до свежей аттестации.",
 f"modified this dispatch (Step 59 opening + freeze n=1 + corrective n=2 freeze; boundary pair attested pre-open sha256 56f570b6…0df7e1645830, n=1 freeze pair attested pre-corrective sha256 {PAIR1[:8]}…{PAIR1[-8:]}, cmp exits 0), tracked в HEAD {HEAD} как принятый шаг 58; Step 59 corrective candidate FROZEN pending attestation (observation-step59-n2.md sha256 {OBS}; do-report-step59-n2.md sha256 {DO}; check-packet-step59-n2-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — step59/logs/external-checkpoint-copy-freeze-step59-n2.log; аттестация пары PENDING primary, до неё reliance нет, ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации.")
rep_in_step59("recheck CHECK pending after freeze attestation;",
    f"corrective candidate FROZEN pending attestation (observation-step59-n2.md sha256 {OBS}); recheck CHECK pending after fresh primary attestation of the corrective freeze pair;")
# DO result span replace within Step 59 segment
i=t.index("### Step 59\n")
j=t.index("Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step59/observation-step59.md", i)
k=t.index("\n\n#### CHECK record", j)
new_do=(f"Corrective-кандидат заморожен pending primary attestation + recheck CHECK: .pdca/issue-104-105/rv1/step59/observation-step59-n2.md (sha256 {OBS}); do-report-step59-n2.md (sha256 {DO}); check-packet-step59-n2-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). "
"Дефект 105-GC-OVERLAP-3/root-release-before-both-attempts-end (CHECK r1 при n=1/3, fix 1 при n=2): host host/Program.cs (sha256 "+HOST+") в режиме gc-own-resume больше не освобождает rooted handle в generated release-callback — запрос записывается TASK_RELEASE_CALLBACK_DEFERRED (liveRoots=1 releaseCount=0), единственное фактическое ReleaseHandle выполняет A после HOST_OWN_TEARDOWN_JOINED (после trampoline return continuationsAfter=1 и teardown wait/join) с печатью HOST_GCOVERLAP_HANDLE_RELEASE; компилятор/мост/IR/lib байт-в-байт как в n=1. "
"Перепрогоны на исправленной сборке: gc-own-resume seed7/seed0 exit 0 с порядком DEFERRED < OWNERSHIP_RESUME_RELEASED < AFTER_TRAMPOLINE < WAIT_RETURNED < JOINED < HANDLE_RELEASE(first=1 liveRoots=0 releaseCount=1) < HOST_DESTROY_CHILD, результаты 42/35, forced gen2 GC внутри overlap сохранён (gen2Delta=1), destroys=2/tokenRelease 1/0/retired INT_MIN, HOST_RELEASE_PROBE до выхода; регрессии own/gc/late/cancel/fault/after/race без изменений поведения; предикат own_predicate59.py с deferred/handle проверками (15 accept/27 reject, logs/regression-own-summary.log sha256 "+REG+"). "
f"Сохранённые dev-неудачи n=2: runner попытка 1 (predicate receipts — deferred=true литерал; снимки logs/first-failed/runner-n2-attempt1/, фикс только предиката) и verifier первый проход n=2 ({VCOUNT} после фикса; первый проход 325/327, снимок logs/first-failed/verify-step59-n2-firstpass.log, фикс только verifier); финально runner exit 0 failures=[], verifier {VCOUNT} PASS exit 0 (logs/verify-step59.log sha256 {VER}). Compat + task-start PASS backward-compatible только .pdca/. n=1 кандидат сохранён в n1-snapshots/ (manifest sha256 95eb7bdc…). Второй порядок под GC, ABA, прочие межпоточные комбинации, одновременное resume/destroy, миграция/измерения НЕ заявляются. Вердикт принадлежит recheck CHECK.")
t=t[:j]+new_do+t[k:]
rep_in_step59("external-checkpoint-copy-freeze-step59)",
"""external-checkpoint-copy-freeze-step59)
- .pdca/issue-104-105/rv1/step59/observation-step59-n2.md + do-report-step59-n2.md + check-report-step59-r1.md → corrective-отчёт (порядок освобождения после обеих попыток), DO-отчёт n=2 и дословный CHECK r1 (not accepted, OVERLAP-3 unmet)
- .pdca/issue-104-105/rv1/step59/n1-snapshots/ → сохранённый n=1 кандидат и обе n=1 трассы с немедленным освобождением (manifest.log)
- .pdca/issue-104-105/rv1/step59/{host/Program.cs (corrective deferred release), own_predicate59.py, run_step59.py, verify_step59.py, adapt_*59_n2.py, fix_*59_n2.py, open_corrective59.py, snapshot_n1_59.py, build_packet59_n2.py, freeze_status59_n2.py, copy_checkpoint_freeze59_n2.py} → corrective-дельта и bookkeeping n=2; логи шага 59 перезаписаны перепрогонами n=2 (gc-own трассы с DEFERRED/HANDLE_RELEASE, verify 327/327, compat PASS, first-failed сохранения runner/verifier n=2)""")
row1=f"{NOW} | DO | r1 | n=2 | source-dependent evidence recorded (recording-time row; per-log UTC inside logs): opened corrective Step 59 against attested n=1 freeze pair sha256 {PAIR1[:8]}…{PAIR1[-8:]}; confirmed defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end fixed in host only for gc-own-resume (host host/Program.cs sha256 {HOST[:8]}…{HOST[-8:]}): generated release callback now records TASK_RELEASE_CALLBACK_DEFERRED (ret=1 deferred=true bridge_release_callbacks=1 liveRoots=1 releaseCount=0) without freeing the rooted handle, and loop-owner A performs the single actual ReleaseHandle after HOST_OWN_TEARDOWN_JOINED (continuationAfter=1 + joined=True) printing HOST_GCOVERLAP_HANDLE_RELEASE first=1, before destroys/token release; compiler/bridge/IR/lib byte-identical to n=1 (72128018…/b855b9cd…/541373ca…/6397c896…); corrected traces order DEFERRED < OWNERSHIP_RESUME_RELEASED < CLR_CONTINUATION_AFTER_TRAMPOLINE < OWNERSHIP_TEARDOWN_WAIT_RETURNED < HOST_OWN_TEARDOWN_JOINED < HOST_GCOVERLAP_HANDLE_RELEASE < HOST_DESTROY_CHILD in both seeds, results unchanged 42 (seed7) / 35 (seed0), forced gen2 GC inside overlap preserved (gen2Delta=1 0->1, retention snapshots identical), destroys=2/tokenRelease 1/0/retired probes INT_MIN/HOST_RELEASE_PROBE liveRoots=0 releaseCount=1 before exit, no immediate TASK_RELEASE_CALLBACK in gc-own traces (own-resume regression retains its n=1 immediate release outside this mode); full runner rerun on corrected build exit 0 failures=[] (gc-own-resume x2 + own/gc/late/cancel/faultreg/after/race regressions + fastcompleted/obtain, stderr empty); predicate with deferred/handle-release checks 15 accept/27 reject; sensitivity/int/unsupported unchanged (call vs nocall, 19/-7 and 51/11, 10 probes exit 1); pinned LLVM14 absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; preserved pre-freeze n=2 dev failures (runner attempt 1 exit 1 predicate receipts only — deferred=true literal expectation, snapshots logs/first-failed/runner-n2-attempt1/, predicate-only fix fix_predicate59_n2.py then full rerun; verifier first pass at n=2 325/327 — same literal in the new handle-after-both-attempts check, snapshot logs/first-failed/verify-step59-n2-firstpass.log, verifier-only fix fix_verify59_n2_firstpass.py, candidate unchanged); final verify_step59 {VCOUNT} PASS exit 0 (logs/verify-step59.log sha256 {VER}); compat + task-start-compat PASS backward-compatible confined to .pdca/; Steps 24-36 artifacts hash-checked unchanged, n=1 candidate preserved in n1-snapshots/ (manifest sha256 95eb7bdc6cd01aca9798064c1a32951a2520efce52716b9113e546455bcc675d); packet verified complete (full check.md + coder/dotnet sections + PLAN verbatim + end marker, build_packet59_n2 exit 0, 291 pins); no claim for second ordering under GC, ABA, other interthread combinations, simultaneous resume/destroy, GC stress/migration/measurements, #105 whole preserved | step59/logs/own-summary.log; regression-own-summary.log; sensitivity-summary.log; int-summary.log; unsupported-summary.log; metadata-blob-compare.log; verify-step59.log; compat-step59.log; task-start-compat-step59.log; observation-step59-n2.md; check-report-step59-r1.md; n1-snapshots/manifest.log\n"
row2=f"{NOW} | DO | r1 | n=2 | Step 59 corrective candidate FROZEN pending attestation (observation-n2 sha256 {OBS}; do-report-n2 sha256 {DO}; check-packet-n2 sha256 {PKT} — PENDING, not a ready receipt; verify {VCOUNT} PASS, compat PASS, gc-overlap predicate PASS with deferred-release ordering); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready recheck receipt before attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/GitHub-status | step59/do-report-step59-n2.md; step59/check-packet-step59-n2-pending-attestation.md; step59/logs/external-checkpoint-copy-freeze-step59-n2.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen corrective step59 n=2 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} obs={OBS} do={DO} pkt={PKT} ver={VER} reg={REG} vcount={VCOUNT}")
