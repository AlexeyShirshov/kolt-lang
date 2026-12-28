#!/usr/bin/env python3
"""Step 31 ACT-open bookkeeping (accepted at first CHECK n=1/3;
candidate unchanged). Pins accepted CHECK + separate independence,
aligns Step 31 phase DO->ACT, keeps record OPEN pending the mandatory
retrospective (packet ready), preserves counters/candidate/history and
DT_TEXTREL as non-blocking ACT metadata. No Step 32 opening, no commit,
no external refresh in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step31"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="2b7842d99d3b11150af07331fc7fc73db97de8f4"
PAIR="eabedd85fd82d8f2e0d1d29cdbcd37b272504fd28bdaebe28c6d3b402a1f4e00"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step31-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step31.md")
RETRO=sha(STEP+"/retrospective-step31-ready.md")
OBS="d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8"
DO="c507abc1e916c840071a8cc8e264ccca9e4901b02b80cde7dfd346331e5cea89"
PKT="38a58cadbe2b7c0566c113684ad310197e59cae9dc764eae2d794f73c327bac4"
READY="f51ade87aefee0f9cafa928a473a3e0bc0f536efefa1f03e133a0256c6a08052"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step31.md")==OBS
assert sha(STEP+"/compiler/kolt_fault_native.py")=="0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0"
assert sha(STEP+"/host/Program.cs")=="042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a"
assert sha(STEP+"/fixture-fault/Reader.cs")=="102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289"
assert sha(STEP+"/check-receipt-step31-ready.md")==READY
assert sha(STEP+"/check-packet-step31-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep("fault predicate PASS); overlay pdca-dotnet)",
    "fault predicate PASS); CHECK accepted (ses_d4705134cffe50hk8cHQKwnrtW at N=31/r=1/n=1/3; 105-FAULT-1..3 met; DT_TEXTREL confirmed non-blocking, no candidate defect); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
anchor=f"Step 31 candidate FROZEN pending attestation (observation-step31.md sha256 {OBS}; do-report-step31.md sha256 {DO}; check-packet-step31-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step31.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1330866/1330866; mtimes 2026-12-28 00:28:31 +0500 / 00:28:37 +0500; log: logs/external-checkpoint-copy-freeze-step31.log); ready receipt check-receipt-step31-ready.md sha256 {READY} собран packaging-only после аттестации; CHECK (ses_d4705134cffe50hk8cHQKwnrtW) принял шаг 31 — 105-FAULT-1..3 met на неизменённом кандидате при n=1/3 (один сценарий ack→fault: тот же Task Pending→Faulted после подтверждения yield, ровно один терминальный fault код 31031, без managed-исключения через C ABI; DT_TEXTREL confirmed неблокирующее, дефектов кандидата нет); независимость actual-run аттестована отдельно (check-independence-actual-runs-step31.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 32 не открыт и не выбран.",1)
marker="### Step 31\n"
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
CHECK accepted выполнен (ses_d4705134cffe50hk8cHQKwnrtW; припинен дословно accepted verdict: .pdca/issue-104-105/rv1/step31/check-report-step31-accepted.md, sha256 {ACC}): вердикт `accepted` при N=31/r=1/n=1/3 — принят только сценарий ack→fault, #105 целиком не принят; 105-FAULT-1 met (4 fault-запуска exit 0; трасса связывает Task/token/frame: await вернул управление при pending, loop выполнил три независимые операции, после подтверждения yield тот же Task перешёл в Faulted, continuation напрямую вызвала native trampoline, та же frame возобновилась один раз), 105-FAULT-2 met (все 4 запуска: код 31031 связан с сохранённым InvalidOperationException fixture, один исход faultKind=2, trampoline вернулся штатно, Task.Result не читался, stderr пуст; два success-контроля на том же бинаре/библиотеке дали 42/35 faultKind=0; antecedent Faulted + конкретное исключение исключают отмену как источник наблюдаемого исхода, Canceled не проверялась), 105-FAULT-3 met (handle/token/обе frame связаны трассой: данные ошибки извлечены до единственного освобождения handle, child/parent уничтожены по одному на владельце loop после возврата trampoline, повторный вход frame не возобновил, обе retired-пробы отклонены; команды/версии/target/exit codes сохранены); финальный verifier 91/91 exit 0, два ранних отказа — выбор областей verifier, не runtime; DT_TEXTREL confirmed неблокирующее (link exit 0; переносимость не установлена) — ACT metadata, не дефект кандидата; production/build/tests без изменений от HEAD и task-start; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step31/check-independence-actual-runs-step31.md (sha256 {IND}) — Executor ses_d470c04f8ffepuYeOQem3eu1zX pdca-executor opencode-go/muse-ember-1.1#max 111 assistant records, 0 errors vs CHECK ses_d4705134cffe50hk8cHQKwnrtW pdca-check openai/gpt-6.2-sol#high 10 records, 0 errors; no alternate model/variant or failover in either session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=31/r=1/n=1/3, первый CHECK, без corrective attempts; подтверждённых дефектов кандидата нет). Record остаётся OPEN pending retrospective; пакет retrospective-step31-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 31 scope inputs (без check.md/overlay). DT_TEXTREL сохранён как confirmed неблокирующее ACT metadata (link-migrationawait.log, exit 0; переносимость не установлена). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 32 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/host/host-completed/host-fault/inspector источники, fault/after/fastcompleted/obtain/sensitivity/regression свидетельства, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step31/{run_step31.py, verify_step31.py, collect_compat31.py, fault_predicate31.py, open_status31.py, scaffold31.py, adapt_host31.py, make_packet31.py, build_packet31.py, freeze_status31.py, copy_checkpoint_freeze31.py}"
assert cf_anchor in sec, "changed-files anchor"
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step31/{{check-report-step31-accepted.md, check-independence-actual-runs-step31.md, check-receipt-step31-ready.md}} → припиненные дословно accepted вердикт CHECK (ses_d4705134cffe50hk8cHQKwnrtW) + отдельная actual-run независимость + ready receipt после аттестации freeze-пары (bookkeeping, кандидат без изменений)\n"
     f"- .pdca/issue-104-105/rv1/step31/{{retrospective-step31-ready.md, build_retro_packet31.py, make_ready31.py, make_ready31_transform.py, open_act_status31.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики ready/ACT-open (record OPEN, продукт без изменений)")
sec=sec[:j2]+add+sec[j2:]
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step31.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     f"Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step31.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 {PAIR}, cmp exit 0, 1330866/1330866); ready receipt собран packaging-only; CHECK accepted при n=1/3, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned; DT_TEXTREL confirmed неблокирующее); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 32 не открыт.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d4705134cffe50hk8cHQKwnrtW; step-31 fault slice accepted at N=31/r=1/n=1/3 — accepted only the ack->fault ordering, #105 whole preserved; 105-FAULT-1 met (4 FaultHost fault runs exit 0; generated Kolt await returned at pending, loop ran three independent operations, fixture transitioned the same Task to Faulted only after yield confirmation, CLR continuation directly called the native trampoline, same frame resumed once), 105-FAULT-2 met (all 4 runs code 31031 bound to the fixture stored InvalidOperationException, one faultKind=2 ABI outcome, trampoline returned normally, Task.Result never read, stderr empty; two success controls same binary/library gave 42/35 faultKind=0; antecedent Faulted + concrete exception exclude cancellation as source of the observed outcome, Canceled handling not tested), 105-FAULT-3 met (handle/token/both frames bound by trace: error data extracted before the single handle release, child+parent destroyed once each on loop owner after trampoline return, re-entry did not resume, both retired probes refused; commands/versions/target x86_64-pc-linux-gnu/exits preserved); final verifier 91/91 exit 0 (two early failures preserved, verifier region selection not runtime); DT_TEXTREL confirmed non-blocking (link exit 0, portability not established), no candidate defects; no production/build/test changes vs HEAD/task-start; before/inline preserved in Step 30 artifacts not re-verified on fault binary; cancellation/other fault orderings/migration on fault path/races/ABA/GC-stress/measurements/mixed prototype uncredited; route CHECK->ACT); actual-run independence pinned separately (DO ses_d470c04f8ffepuYeOQem3eu1zX muse-ember-1.1#max 111 records 0 errors vs CHECK ses_d4705134cffe50hk8cHQKwnrtW gpt-6.2-sol#high 10 records 0 errors, no failover) | step31/check-report-step31-accepted.md (sha256 {ACC}); step31/check-independence-actual-runs-step31.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 31 (accepted fault scope recorded: 105-FAULT-1..3 met at first CHECK n=1, no corrective attempts; DT_TEXTREL preserved as confirmed non-blocking ACT metadata; record stays OPEN pending retrospective; Step 31 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 31 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 32 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/host/host-completed/host-fault/inspector sources, fault/after/fastcompleted/obtain/sensitivity/regression evidence, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step31/retrospective-step31-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 31)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step31 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
