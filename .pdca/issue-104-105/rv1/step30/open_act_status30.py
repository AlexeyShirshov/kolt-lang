#!/usr/bin/env python3
"""Step 30 ACT-open bookkeeping (accepted at first CHECK n=1/3;
candidate unchanged). Pins accepted CHECK + separate independence,
aligns Step 30 phase DO->ACT, keeps record OPEN pending the mandatory
retrospective (packet ready), preserves counters/candidate/history and
DT_TEXTREL as non-blocking ACT metadata. No Step 31 opening, no commit,
no external refresh in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step30"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="23821e10b73408c46caf888862addb9f81aade60"
PAIR="4b1851ef56c62ec3af6435882b971e3686b86b88fea80ceedfd7514b7853b90c"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step30-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step30.md")
RETRO=sha(STEP+"/retrospective-step30-ready.md")
OBS="5745cdafd8e270ced0f056e872bbeb353c4aee7fe497f71d692051002f39f24e"
DO="3d861463ffc5307efeec07895ac82bdac5729c011a228c160f8a8ec92e3fa050"
PKT="a51a26366897067dbf42cadc5eddbfef2d771b71a0f4162daad6b21d62678781"
READY="d06b03ba764ea8f461d1febc0e703bf98e05c1a29476d3c53412115757a5ccf6"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step30.md")==OBS
assert sha(STEP+"/compiler/kolt_handoff_native.py")=="333996acd993391860449edae7c8d0665f88ce262b0bea19400478ab060f786b"
assert sha(STEP+"/host/Program.cs")=="8ca39b8373641ee65e0d6d0a7696a05712c0d78146d25f15927994bab02d0de5"
assert sha(STEP+"/check-receipt-step30-ready.md")==READY
assert sha(STEP+"/check-packet-step30-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep("same-executable predicate PASS); overlay pdca-dotnet)",
    "same-executable predicate PASS); CHECK accepted (ses_d471210e8ffeASJbOeZWvb1pvm at N=30/r=1/n=1/3; 105-CLR-HANDOFF-1..3 met; DT_TEXTREL confirmed non-blocking, no candidate defect); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
anchor=f"Step 30 candidate FROZEN pending attestation (observation-step30.md sha256 {OBS}; do-report-step30.md sha256 {DO}; check-packet-step30-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step30.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1275409/1275409; mtimes 2026-12-28 00:14:44 +0500 / 00:14:53 +0500; log: logs/external-checkpoint-copy-freeze-step30.log); ready receipt check-receipt-step30-ready.md sha256 {READY} собран packaging-only после аттестации; CHECK (ses_d471210e8ffeASJbOeZWvb1pvm) принял шаг 30 — 105-CLR-HANDOFF-1..3 met на неизменённом кандидате при n=1/3 (after/before/inline порядки: в каждом та же frame resume ровно один раз после ack через единую cmpxchg claim-точку, seed+35; DT_TEXTREL confirmed неблокирующее, дефектов кандидата нет); независимость actual-run аттестована отдельно (check-independence-actual-runs-step30.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 31 не открыт и не выбран.",1)
marker="### Step 30\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`",
     "- phase: `ACT` · record: `open` · outcome: `accepted`")
srep("\n#### ACT record\n", f"""
CHECK accepted выполнен (ses_d471210e8ffeASJbOeZWvb1pvm; припинен дословно accepted verdict: .pdca/issue-104-105/rv1/step30/check-report-step30-accepted.md, sha256 {ACC}): вердикт `accepted` при N=30/r=1/n=1/3 — приняты три управляемых порядка CLR handoff (outcome после ack, до ack и inline во время регистрации), #105 целиком не принят; 105-CLR-HANDOFF-1 met (after 5 запусков и before 3, все exit 0; в after сначала ack, затем continuation получила claim и возобновила тот же frame на B, пока A жив и выполнил три loop-dispatch при pending; в before публикация outcome=1/acked=0/claim=0, тот же frame возрос на стороне ack только после подтверждения yield; везде один resume и seed+35; трассы исключают libuv wakeup/выделенный поток/Kolt scheduler/синхронное ожидание/polling как доставку resume, loop-affine cleanup на A), 105-CLR-HANDOFF-2 met (inline 3 запуска exit 0; тот же Task pending при выборе ветки await, continuation вошла и вернулась на OS-потоке регистрации до выхода из регистрации, публикация отложила resume, затем реальный yield+ack+единственное возобновление; fastcompleted/obtain exit 0 без handoff, результат 42 сам по себе предикат не удовлетворил; ложный зачёт за fast path или callback другого потока опровергнут порядком событий, идентичностью Task и OS TID), 105-CLR-HANDOFF-3 met (IR pre/lowered связывает обе entry с одной claim-функцией: два seq_cst флага и один cmpxchg перед resume — синхронизация, а не только счётчик трассы; во всех 11 запусках один claim/вход в продолжение/извлечение/handle release, по одному destroy и token release; повтор до retirement не возобновил frame, после retirement обе entry отказали до разыменования token); verify_step30.py rerun CHECK exit 0 (241/241), target x86_64-pc-linux-gnu + pinned LLVM 14.0.0, production/build/tests без изменений от HEAD и task-start; confirmed неблокирующее DT_TEXTREL (link exit 0; библиотека работает на проверенном target, переносимость не установлена) — ACT metadata, не дефект кандидата; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step30/check-independence-actual-runs-step30.md (sha256 {IND}) — Executor ses_d471a5c14ffeq4xmDoQL5NzSd5 pdca-executor opencode-go/muse-ember-1.1#max 103 assistant records, 0 errors vs CHECK ses_d471210e8ffeASJbOeZWvb1pvm pdca-check openai/gpt-6.2-sol#high 7 records, 0 errors; no alternate model/variant or failover in either session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=30/r=1/n=1/3, первый CHECK, без corrective attempts; подтверждённых дефектов кандидата нет). Record остаётся OPEN pending retrospective; пакет retrospective-step30-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 30 scope inputs (без check.md/overlay). DT_TEXTREL сохранён как confirmed неблокирующее ACT metadata (link-migrationawait.log, exit 0; переносимость не установлена). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 31 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-inline/host/host-completed/host-pending/host-inline/inspector источники, after/before/inline/fastcompleted/obtain/sensitivity/regression свидетельства, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step30/{run_step30.py, verify_step30.py, collect_compat30.py, handoff_predicate30.py, open_status30.py, build_packet30.py, freeze_status30.py, copy_checkpoint_freeze30.py, splice_verify30.py, runs_block30.txt, diag_after30.py}"
assert cf_anchor in sec, "changed-files anchor"
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step30/{{check-report-step30-accepted.md, check-independence-actual-runs-step30.md, check-receipt-step30-ready.md}} → припиненные дословно accepted вердикт CHECK (ses_d471210e8ffeASJbOeZWvb1pvm) + отдельная actual-run независимость + ready receipt после аттестации freeze-пары (bookkeeping, кандидат без изменений)\n"
     f"- .pdca/issue-104-105/rv1/step30/{{retrospective-step30-ready.md, build_retro_packet30.py, make_ready30.py, open_act_status30.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики ready/ACT-open (record OPEN, продукт без изменений)")
sec=sec[:j2]+add+sec[j2:]
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step30.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     f"Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step30.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 {PAIR}, cmp exit 0, 1275409/1275409); ready receipt собран packaging-only; CHECK accepted при n=1/3, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned; DT_TEXTREL confirmed неблокирующее); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 31 не открыт.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d471210e8ffeASJbOeZWvb1pvm; step-30 CLR-handoff slice accepted at N=30/r=1/n=1/3 — 105-CLR-HANDOFF-1 met (after x5 + before x3 exit 0; after ack first then continuation claimed and resumed same frame on B while A alive with 3 loop dispatches while pending; before publication outcome=1/acked=0/claim=0, same suspended frame resumed on ack side only after yield confirmation; one resume seed+35 throughout; libuv/dedicated-thread/Kolt-scheduler/sync-wait/polling excluded as delivery, loop-affine cleanup on A), 105-CLR-HANDOFF-2 met (inline x3 exit 0; same Task pending at await-branch selection, continuation entered/returned on registration OS thread before registration exit, publication deferred resume, then genuine yield+ack+single resume; fastcompleted/obtain exit 0 without handoff, result 42 alone did not satisfy predicate; false credit as fast path or other-thread callback refuted by event order/Task identity/OS TID), 105-CLR-HANDOFF-3 met (generated+lowered IR tie both entries to one claim function: two seq_cst flags + one cmpxchg before resume; all 11 runs one claim/continuation-entry/extraction/handle-release, one destroy per frame, one token release; pre-retirement repeat did not resume, post-retirement both entries refused before token dereference); CHECK rerun verify_step30.py exit 0 (241/241), x86_64-pc-linux-gnu + pinned LLVM 14.0.0, no production/build/test changes vs HEAD and task-start; one confirmed non-blocking DT_TEXTREL finding (link exit 0, portability not established), no candidate defects in slice; step-29 migration credit NOT transferred to before/inline; races/cancel-release-destroy/ABA/failure/GC-stress/metrics/mixed prototype uncredited, #105 whole preserved; route CHECK->ACT); actual-run independence pinned separately (DO ses_d471a5c14ffeq4xmDoQL5NzSd5 muse-ember-1.1#max 103 records 0 errors vs CHECK ses_d471210e8ffeASJbOeZWvb1pvm gpt-6.2-sol#high 7 records 0 errors, no failover) | step30/check-report-step30-accepted.md (sha256 {ACC}); step30/check-independence-actual-runs-step30.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 30 (accepted CLR-handoff scope recorded: 105-CLR-HANDOFF-1..3 met at first CHECK n=1, no corrective attempts; DT_TEXTREL preserved as confirmed non-blocking ACT metadata; record stays OPEN pending retrospective; Step 30 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 30 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 31 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-inline/host/host-completed/host-pending/host-inline/inspector sources, after/before/inline/fastcompleted/obtain/sensitivity/regression evidence, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step30/retrospective-step30-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 30)\n"
assert t.endswith("\n")
t=t+row_act if False else t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step30 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
