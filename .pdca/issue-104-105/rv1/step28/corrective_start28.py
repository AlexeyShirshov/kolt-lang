#!/usr/bin/env python3
"""Corrective DO start for Step 28 key step28-pending-loop-dispatch-absent:
pin recheck CHECK, advance attempt n=1->2 at actual correction start,
record defect-history row (fix 1 in progress, applied count 0), progress
rows. No product change in this script."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
PAIR="b0770302ca3a0b357a53d6ee368ff22b7e8557aab4e604717d4eda7e2928b1f0"
HEAD="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
KEY="step28-pending-loop-dispatch-absent"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_")
assert sha(STATUS)==PAIR and sha(EXT)==PAIR
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD
CHK=sha(STEP+"/check-report-step28-recheck.md")
OLDHOST=sha(STEP+"/sensitivity/preserved/red-old-host/Program.cs")
OLDBIN=sha(STEP+"/sensitivity/preserved/red-old-host/PendingPendingHost")
assert OLDHOST=="802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e"
assert OLDBIN=="e11ac5a7e7eb2e1cd69cc3228a42191995a7e0ac4df8880c774adc2fa2193dc2"
t=open(STATUS,encoding="utf-8").read()
# history confirmed by search before this dispatch: key absent, no prior fix/recurrence
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# Campaign Phase/attempt line
rep(f"   Phase: DO   Cycle: 28   Plan revision: r1   Attempt: 1/3 (Step 28 opened at n=1 by fresh sole writer {SES} under N=28/r=1/n=1/3, manual; ",
    f"   Phase: DO   Cycle: 28   Plan revision: r1   Attempt: 2/3 (corrective DO advances n=1→2 at correction start for {KEY}, first occurrence Step 28 (CHECK r1 unverified at n=1, recheck confirmed unmet at n=1), no prior fix/recurrence, N/r unchanged; Step 28 opened at n=1 by fresh sole writer {SES} under N=28/r=1/n=1/3, manual; ")
# Steps index append
rep("candidate unchanged, no new runs); overlay pdca-dotnet)",
    f"candidate unchanged, no new runs); CHECK recheck not accepted (105-PENDING-1 unmet, confirmed defect {KEY} first occurrence, no prior fix; corrective DO at n=2 in progress); overlay pdca-dotnet)")
# Checkpoint append
anchor="ready recheck receipt только после неё."
assert t.count(anchor)>=1
t=t.replace(anchor, anchor+f" Recheck затем `not accepted` при n=1/3 (105-PENDING-1 unmet; подтверждённый блокирующий дефект {KEY}, первое подтверждение); corrective DO (n=2/3) выполняет единственное исправление — реальную обработку не связанной с resume работы циклом на потоке-владельце между yield и gate; маршрут и критерии неизменны, миграция A→B не засчитывается.",1)
# Step 28 cycle line attempt
rep("`N=28` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=27→N=28 записан outgoing writer'ом шага 27 до открытия;",
    f"`N=28` · revision: `r=1` · attempt: `n=2` (corrective DO advance n=1→2 at correction start for {KEY}, first occurrence Step 28, N/r unchanged; ACT-boundary advance N=27→N=28 записан outgoing writer'ом шага 27 до открытия;")
# DO result append corrective-started sentence
rep("Кандидат заморожен для recheck pending fresh primary attestation, ready receipt до неё не выпускается.",
    f"Кандидат заморожен для recheck pending fresh primary attestation, ready receipt до неё не выпускается. Corrective DO (n=2, fix 1 по ключу {KEY}) начат на фактическом старте коррекции: в pending-моду хоста добавляется реальная обработка очереди не связанных с resume работ циклом на потоке-владельце после HOST_YIELD_ACK и до gate (не маршрут доставки resume; direct continuation→trampoline, frame/seed/результат и lifetime неизменны); comparable red — сохранённый снимок старого хоста sensitivity/preserved/red-old-host/ (Program.cs sha256 {OLDHOST}, PendingPendingHost {OLDBIN}).")
# CHECK record append recheck paragraph (anchor includes following ACT heading)
old_chk_tail="recheck — после свежей primary attestation round1-пары. Обязательная миграция A→B не засчитана.\n\n#### ACT record"
assert t.count(old_chk_tail)==1, t.count(old_chk_tail)
t=t.replace(old_chk_tail,
    "recheck — после свежей primary attestation round1-пары. Обязательная миграция A→B не засчитана.\n\n"
    f"RECHECK выполнен (тот же CHECK ses_d473c3ed5ffed37RVyXbXnDzwj; припинен дословно: .pdca/issue-104-105/rv1/step28/check-report-step28-recheck.md, sha256 {CHK}): вердикт `not accepted` при N=28/r=1/n=1 (recheck при n=1/3) — 105-PENDING-1 unmet (подтверждённый блокирующий дефект {KEY}, первое подтверждение, предыдущих исправлений нет: замороженный хост не обрабатывает события между yield и gate, повтор того же кандидата это не исправит), 105-PENDING-2 met, 105-PENDING-3 met, 105-PENDING-4 met; маршрут CHECK→DO corrective, следующая попытка того же шага и ревизии (n=2 при старте коррекции); для повторного CHECK нужен сопоставимый прогон red (исходный кандидат) vs green (исправленный); миграция A→B и отложенные требования #105 не засчитаны.\n\n#### ACT record",1)
# Defect history (step28 section): none -> row
old_def="none\n\n#### Changed files\n\n- .pdca/status/issue-104-105.md → открытие шага 28"
assert t.count(old_def)==1, t.count(old_def)
t=t.replace(old_def,
    f"- `{KEY}` | observed N=28/r=1/n=1 (CHECK r1 unverified, recheck confirmed unmet; first occurrence) | fixes applied: 0 (corrective DO started at n=2, fix 1 in progress) | evidence: check-report-step28-r1.md (sha256 0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f); check-report-step28-recheck.md (sha256 {CHK}); step28-pending-loop-dispatch-round1.md (sha256 dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37) | last recurrence: none; escalation: n/a (first fix)\n\n#### Changed files\n\n- .pdca/status/issue-104-105.md → открытие шага 28",1)
# Changed files: append bullets after round1 bullet line
marker="- .pdca/issue-104-105/rv1/step28/{check-report-step28-r1.md, step28-pending-loop-dispatch-round1.md}"
i=t.index(marker); j=t.index("\n", i)
add=(f"\n- .pdca/issue-104-105/rv1/step28/{{check-report-step28-recheck.md, sensitivity/preserved/red-old-host/, corrective_start28.py}} → припиненный дословно recheck CHECK (ses_d473c3ed5ffed37RVyXbXnDzwj; 105-PENDING-1 unmet, дефект {KEY} подтверждён) + сохранённый снимок исходного кандидата для comparable red (Program.cs sha256 {OLDHOST}, PendingPendingHost {OLDBIN}) + стартовая bookkeeping-запись corrective n=2")
t=t[:j]+add+t[j:]
# Progress rows
row1=f"{NOW} | CHECK | r1 | n=1 | recheck verdict pinned verbatim (ses_d473c3ed5ffed37RVyXbXnDzwj; verdict not accepted at N=28/r=1/n=1 — 105-PENDING-1 unmet (confirmed blocking defect {KEY}, first confirmation, no prior fixes: frozen host processes no events between yield acknowledgement and Task completion, rerun of same candidate cannot fix it), 105-PENDING-2 met, 105-PENDING-3 met, 105-PENDING-4 met; route CHECK->DO corrective, next attempt of same step and revision; A->B migration and deferred #105 requirements uncredited) | step28/check-report-step28-recheck.md (sha256 {CHK})\n"
row2=f"{NOW} | DO | r1 | n=2 | DO started corrective: Step 28 attempt advances n=1->2 at actual correction start for {KEY} (first fix, no prior fix/recurrence in history — defect-history row recorded with applied count 0, fix in progress; N=28/r=1 unchanged, same frozen PLAN/criteria/permissions; adjudged met proofs reused where unchanged); implementing only real event-loop processing of work unrelated to resume delivery on the loop-owner thread during the same Task pending interval (after HOST_YIELD_ACK, before gate), preserving direct CLR continuation->native trampoline resume of the same generated frame, seed/result/lifetime and prior controls, no A->B scope; comparable red snapshot preserved (sensitivity/preserved/red-old-host/ Program.cs {OLDHOST}, PendingPendingHost {OLDBIN}); Context7 consulted before new queue/pump APIs, codegraph consulted for existing C# (production frontend untouched); no commit before acceptance, no push/PR/fetch/provisioning/publication | step28/check-report-step28-recheck.md (sha256 {CHK}); .pdca/status/issue-104-105.md (§Step 28)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective start recorded ses={SES} utc={NOW} pre_sha={PAIR} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} chk={CHK}")
