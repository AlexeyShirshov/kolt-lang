#!/usr/bin/env python3
"""Step 32 ACT-open bookkeeping (accepted at first CHECK n=1/3;
candidate unchanged). Pins accepted CHECK + separate independence,
aligns Step 32 phase DO->ACT, keeps record OPEN pending the mandatory
retrospective (packet ready), preserves counters/candidate/history and
DT_TEXTREL as non-blocking ACT metadata. No Step 33 opening, no commit,
no external refresh in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step32"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="531a2aa4e2dee710e9e758b7106fb40aabcd8e94"
PAIR="5561901c5beaa8f80be07879dc467ca1cf0b8daa36e7b9fa207affb075094ac4"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step32-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step32.md")
RETRO=sha(STEP+"/retrospective-step32-ready.md")
OBS="fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c"
DO="8576432bdfcb6f4c8b6ea6c1332ce5f58d1cc0f450beabd26a6cbccc3292926a"
PKT="cb756bb884f281097b5297936840e8078e0b2bf5aa43429d17b99a8b01b995b3"
READY="16730d8341857816e0c1cb517413b79e920deaef4eed7a886f7aeed2fc6c3ed9"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step32.md")==OBS
assert sha(STEP+"/compiler/kolt_cancel_native.py")=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
assert sha(STEP+"/host/Program.cs")=="057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9"
assert sha(STEP+"/fixture-cancel/Reader.cs")=="c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5"
assert sha(STEP+"/check-receipt-step32-ready.md")==READY
assert sha(STEP+"/check-packet-step32-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep("cancel predicate PASS); overlay pdca-dotnet)",
    "cancel predicate PASS); CHECK accepted (ses_d46f5bdcaffee1LYJfloBhs0wq at N=32/r=1/n=1/3; 105-CANCEL-1..3 met; DT_TEXTREL confirmed non-blocking, no candidate defect); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
anchor=f"Step 32 opened at n=1 by fresh sole writer {SES} под N=32/r=1/n=1/3 против этой пары. Step 32 candidate FROZEN pending attestation (observation-step32.md sha256 {OBS}; do-report-step32.md sha256 {DO}; check-packet-step32-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step32.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1387681/1387681; mtimes 2026-12-28 00:45:16 +0500 / 00:45:16 +0500; log: logs/external-checkpoint-copy-freeze-step32.log); ready receipt check-receipt-step32-ready.md sha256 {READY} собран packaging-only после аттестации; CHECK (ses_d46f5bdcaffee1LYJfloBhs0wq) принял шаг 32 — 105-CANCEL-1..3 met на неизменённом кандидате при n=1/3 (один сценарий ack→cancel: тот же Task Pending→Canceled после подтверждения yield, запрос сам по себе не засчитан, ровно один терминальный canceled код 32031, без результата и без managed-исключения через C ABI; ресурсы удерживались до фактического завершения отмены; DT_TEXTREL confirmed неблокирующее, дефектов кандидата нет); независимость actual-run аттестована отдельно (check-independence-actual-runs-step32.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 33 не открыт и не выбран.",1)
marker="### Step 32\n"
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
CHECK accepted выполнен (ses_d46f5bdcaffee1LYJfloBhs0wq; припинен дословно accepted verdict: .pdca/issue-104-105/rv1/step32/check-report-step32-accepted.md, sha256 {ACC}): вердикт `accepted` при N=32/r=1/n=1/3 — принят только сценарий ack→cancel, #105 целиком не принят; 105-CANCEL-1 met (4 cancel-запуска exit 0; трасса связывает Task/token/frame: await вернул управление при pending, loop выполнил три независимые операции, после подтверждения yield тот же Task перешёл в Canceled, continuation напрямую вызвала native trampoline, та же frame возобновилась один раз), 105-CANCEL-2 met (все 4 запуска: один исход kind=3/code=32031 через native ABI, trampoline вернулся штатно, Task.Result не читался, stderr пуст; на той же native-библиотеке fault дал kind=2/code=31031, success — kind=0 и значения 42/35), 105-CANCEL-3 met (handle/token/обе frame связаны трассой: до запроса отмены освобождений не было, handle освобождён ровно один раз после чтения терминального Canceled, child/parent уничтожены по одному на владельце loop после возврата trampoline, затем token освобождён один раз, повторный resume и обе retired-пробы отклонены; команды/версии/target/exit codes сохранены); финальный verifier 132/132 exit 0, первый проход 131/132 — сбой записи свидетельства (отсутствие снимка собственного запуска), не дефект кандидата; DT_TEXTREL confirmed неблокирующее (link exit 0; переносимость не установлена) — ACT metadata, не дефект кандидата; production/build/tests без изменений от HEAD и task-start; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step32/check-independence-actual-runs-step32.md (sha256 {IND}) — Executor ses_d46fd8b54ffeaTfnY80z6zRxF6 pdca-executor opencode-go/muse-ember-1.1#max 111 assistant records, 0 errors vs CHECK ses_d46f5bdcaffee1LYJfloBhs0wq pdca-check openai/gpt-6.2-sol#high 7 records, 0 errors; no alternate model/variant or failover in either session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=32/r=1/n=1/3, первый CHECK, без corrective attempts; подтверждённых дефектов кандидата нет). Record остаётся OPEN pending retrospective; пакет retrospective-step32-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 32 scope inputs (без check.md/overlay). DT_TEXTREL сохранён как confirmed неблокирующее ACT metadata (link-migrationawait.log, exit 0; переносимость не установлена). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 33 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/host/host-completed/host-fault/host-cancel/inspector источники, cancel/faultreg/after/fastcompleted/obtain/sensitivity/regression свидетельства, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step32/{run_step32.py, verify_step32.py, collect_compat32.py, cancel_predicate32.py, open_status32.py, scaffold32.py, adapt_runner32.py, adapt_verify32.py, fix_adapt32.py, make_packet32.py, build_packet32.py, verify_packet32.py, freeze_status32.py, copy_checkpoint_freeze32.py}"
assert cf_anchor in sec, "changed-files anchor"
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step32/{{check-report-step32-accepted.md, check-independence-actual-runs-step32.md, check-receipt-step32-ready.md}} → припиненные дословно accepted вердикт CHECK (ses_d46f5bdcaffee1LYJfloBhs0wq) + отдельная actual-run независимость + ready receipt после аттестации freeze-пары (bookkeeping, кандидат без изменений)\n"
     f"- .pdca/issue-104-105/rv1/step32/{{retrospective-step32-ready.md, build_retro_packet32.py, make_retro32_transform.py, make_ready32.py, make_ready32_transform.py, open_act_status32.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики ready/ACT-open (record OPEN, продукт без изменений)")
sec=sec[:j2]+add+sec[j2:]
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step32.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     f"Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step32.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 {PAIR}, cmp exit 0, 1387681/1387681); ready receipt собран packaging-only; CHECK accepted при n=1/3, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned; DT_TEXTREL confirmed неблокирующее); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 33 не открыт.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d46f5bdcaffee1LYJfloBhs0wq; step-32 cancel slice accepted at N=32/r=1/n=1/3 — accepted only the ack->cancel ordering, #105 whole preserved; 105-CANCEL-1 met (4 CancelHost cancel runs exit 0; generated Kolt await returned at pending, loop ran three independent operations before the cancellation request, after yield confirmation the same Task handle=1/taskId=1 transitioned to Canceled, its CLR continuation directly called the native trampoline with the same token, same frame resumed once after the single atomic claim), 105-CANCEL-2 met (all 4 runs exit 0 with one terminal kind=3/code=32031 outcome, no Task.Result or fault extraction, trampoline returned normally; same native library fault gave kind=2/code=31031 and success kind=0 values 42/35), 105-CANCEL-3 met (no releases before the cancellation request; handle released exactly once after the terminal Canceled state was read, both frames destroyed once each on the loop owner then token released once; repeat resume and both retired-token entries refused; order confirmed in all four runs, commands/versions/target x86_64-pc-linux-gnu/exits preserved); final verifier 132/132 exit 0 (first pass 131/132 exit 1 was an evidence-recording failure — its own snapshot missing — preserved, candidate unchanged); DT_TEXTREL confirmed non-blocking (link exit 0, portability not established), no candidate defects; no production/build/test changes vs HEAD/task-start; migration-under-cancellation/other orderings/races/late callbacks/ABA/GC-stress/measurements/mixed prototype uncredited; route CHECK->ACT); actual-run independence pinned separately (DO ses_d46fd8b54ffeaTfnY80z6zRxF6 muse-ember-1.1#max 111 records 0 errors vs CHECK ses_d46f5bdcaffee1LYJfloBhs0wq gpt-6.2-sol#high 7 records 0 errors, no failover) | step32/check-report-step32-accepted.md (sha256 {ACC}); step32/check-independence-actual-runs-step32.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 32 (accepted cancellation scope recorded: 105-CANCEL-1..3 met at first CHECK n=1, no corrective attempts; DT_TEXTREL preserved as confirmed non-blocking ACT metadata; record stays OPEN pending retrospective; Step 32 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 32 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 33 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/host/host-completed/host-fault/host-cancel/inspector sources, cancel/faultreg/after/fastcompleted/obtain/sensitivity/regression evidence, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step32/retrospective-step32-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 32)\n"
assert t.endswith("\n")
t=t+row_act if False else t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step32 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
