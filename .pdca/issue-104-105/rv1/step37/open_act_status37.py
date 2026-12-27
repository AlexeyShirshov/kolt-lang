#!/usr/bin/env python3
"""Step 37 ACT-open bookkeeping (accepted at n=1/3; candidate unchanged).
Pins accepted CHECK + separate actual-run independence, aligns Step 37
phase DO->ACT, keeps record OPEN pending the mandatory retrospective
(packet ready), preserves counters/candidate/history.
No Step 38 opening, no commit, no external refresh here."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step37"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="5a43431cae97dc75780af9811b8f491644aee68b"
PAIR="8c204f5928363c32ea9dbb80311818f2662e976e60a17b3543e17e3b1c9d6020"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step37-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step37.md")
RETRO=sha(STEP+"/retrospective-step37-ready.md")
OBS="eee86eea580b9b5dd3b9982bede0d541026dacc489d59636492f4c38ee1a7b40"
DOREP="94c906b8a7df5c13c5a2822780d766a3750d9be72ede2d7001e19fe5247b8b67"
PKT="403e08a20b3dd20f319b2ae1ff52e486f6d3eaeda103b90e1169e0f07f79ed39"
READY="51367e4335263140ae865dc8d6cc7e7c7fe869a0873a3a05dc9fc1245702a55c"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step37.md")==OBS
assert sha(STEP+"/compiler/kolt_multi_native.py")=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
assert sha(STEP+"/bridge/bridge.c")=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
assert sha(STEP+"/host/Program.cs")=="00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0"
assert sha(STEP+"/fixture-multi/Reader.cs")=="1d890039ba700e380a27a20cc18d24a61361aa9114a1168b2ee151534d095841"
assert sha(STEP+"/check-receipt-step37-ready.md")==READY
assert sha(STEP+"/check-packet-step37-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep("verify 316/316 PASS, compat PASS, multi predicate PASS); overlay pdca-dotnet)",
    "(verify 316/316 PASS, compat PASS, multi predicate PASS); CHECK accepted (ses_d46a96409ffeoEcH3hLhISJesn at N=37/r=1/n=1/3; 105-MULTI-COMPLETE-1..3 met; independence attested separately); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
marker="### Step 37\n"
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
CHECK accepted выполнен (ses_d46a96409ffeoEcH3hLhISJesn; припинен accepted verdict: .pdca/issue-104-105/rv1/step37/check-report-step37-accepted.md, sha256 {ACC}): вердикт `accepted` при N=37/r=1/n=1/3 — принят только срез concurrent completions двух независимых операций, #105 целиком не принят; 105-MULTI-COMPLETE-1 met (в каждом прогоне две разные Task<int> оставались pending на общем адаптере после обоих подтверждений yield, пока владелец цикла выполнил три dispatch; на двух разных OS-потоках обе доставки вошли в свои frame и получили ownership до первого извлечения результата и возврата из trampoline — последовательная доставка исключена; logs/run-multi-seed{{7,0}}.log), 105-MULTI-COMPLETE-2 met (трассы связывают каждую Task с её token, frame, claim и resume; каждая извлекла своё значение 111/222 и вернула свой результат 118/1122 при seed 7 и 111/1115 при seed 0; у каждой один claim и один resume, повторные вызовы вернули прежний результат без второго resume), 105-MULTI-COMPLETE-3 met (каждый rooted handle освобождён после своего последнего извлечения, итого два освобождения и ноль живых корней; после возврата обеих доставок владелец цикла уничтожил четыре frame ровно по одному разу; cleanup первой операции не изменил наблюдаемое состояние второй; оба token release дали 1/0 при повторе, все четыре обращения с retired token получили отказ; команды/версии/target/exit codes сохранены); прямой путь CLR continuation → C ABI trampoline подтверждён, ожидания стенда управляют перекрытием и наблюдением, а не доставляют результат; loop-affine операции остались на владельце цикла; сравнения с HEAD и стартовым baseline не выявили изменений production-кода, штатной сборки или существующих тестов; блокирующих дефектов в срезе нет, уверенность высокая только для двух наблюдённых прогонов — не доказывают общую потокобезопасность, ABA-безопасность, перекрытие под forced GC или новый сценарий миграции; измерения и смешанный синхронный прототип остаются открытыми; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step37/check-independence-actual-runs-step37.md (sha256 {IND}) — Executor ses_d46b0cd5cffePXPyCwh60lsI1q pdca-executor opencode-go/muse-ember-1.1#max 123 assistant records, 0 errors vs CHECK ses_d46a96409ffeoEcH3hLhISJesn pdca-check openai/gpt-6.2-sol#high 7 records, 0 errors; no alternate model/variant or failover in either session, independence satisfied on actuals.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=37/r=1/n=1/3, без corrective product attempts; блокирующих дефектов кандидата в срезе нет). Record остаётся OPEN pending retrospective; пакет retrospective-step37-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 37 scope inputs (без check.md/overlay). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 38 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/fixture-multi/host/host-completed/host-fault/host-cancel/host-race/host-multi/inspector источники, multi/own/gc/late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression свидетельства, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready/packet receipts, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="external-checkpoint copy log)"
assert cf_anchor in sec, "changed-files anchor"
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step37/{{check-report-step37-accepted.md, check-independence-actual-runs-step37.md, check-receipt-step37-ready.md}} → припиненные accepted вердикт CHECK (ses_d46a96409ffeoEcH3hLhISJesn) + отдельная actual-run независимость + ready receipt после аттестации freeze-пары (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step37/{{retrospective-step37-ready.md, build_retro_packet37.py, adapt_retro37.py, open_act_status37.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики retro/ACT-open (record OPEN, продукт без изменений)""")
srep("status после копии не изменяется до свежей аттестации.",
     f"status после копии не изменяется до свежей аттестации. Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1690697/1690697; mtimes 2026-12-28 02:09:02 +0500 / 02:09:05 +0500; log: step37/logs/external-checkpoint-copy-freeze-step37.log); ready receipt check-receipt-step37-ready.md sha256 {READY} собран packaging-only после аттестации; CHECK (ses_d46a96409ffeoEcH3hLhISJesn) принял шаг 37 — 105-MULTI-COMPLETE-1..3 met на замороженном кандидате при n=1/3 (приняты только две одновременно живые операции с перекрывающимися доставками, каждая только свой результат 118/1122 seed7 и 111/1115 seed0, ровно один claim/resume и exactly-once cleanup на операцию; verifier 316/316; общий реестр/ABA/GC-перекрытие не доказаны); независимость actual-run аттестована отдельно (check-independence-actual-runs-step37.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 38 не открыт и не выбран.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned (ses_d46a96409ffeoEcH3hLhISJesn; step-37 multi-complete slice accepted at N=37/r=1/n=1/3 — accepted only two simultaneously live operations on one shared adapter with genuinely overlapping successful deliveries on distinct OS threads (both yielded+acked before any gate, second ownership acquire and second in-frame entry strictly before first extract/return), each receiving only its own result (seed7 118/1122, seed0 111/1115), exactly one claim/resume and exactly-once cleanup per operation, #105 whole preserved; criteria: 105-MULTI-COMPLETE-1 met (both distinct Tasks pending on the shared adapter after both yield acks through 3 loop dispatches; both deliveries entered their own frames and acquired ownership on distinct OS threads before the first result extraction/trampoline return, excluding sequential delivery), 105-MULTI-COMPLETE-2 met (each Task bound to its token/frame/claim/resume; own extracts 111/222 and own results 118/1122 at seed7, 111/1115 at seed0; one claim/resume each, repeats returned prior result), 105-MULTI-COMPLETE-3 met (each rooted handle released after its last extraction, two releases zero live roots; loop owner destroyed four frames exactly once after both deliveries returned; op1 cleanup did not change op2 observed state; token releases 1/0 on repeat, all four retired accesses refused; commands/versions/target/exits preserved); direct CLR continuation -> C ABI trampoline path confirmed, stand waits govern overlap/observation not delivery, loop-affine operations on loop owner; verdict criteria cover the claimed #105 slice, non-contradictory and judgeable, high confidence for the two observed runs only (general thread-safety, ABA, forced-GC overlap and new migration scenario not proven; measurements/mixed prototype open; #105 whole NOT accepted); HEAD/task-start comparisons confined to .pdca/; route CHECK->ACT; actual-run independence pinned separately (Executor ses_d46b0cd5cffePXPyCwh60lsI1q pdca-executor muse-ember-1.1#max 123 records 0 errors vs CHECK ses_d46a96409ffeoEcH3hLhISJesn pdca-check gpt-6.2-sol#high 7 records 0 errors, no alternate model/variant or failover) | step37/check-report-step37-accepted.md (sha256 {ACC}); step37/check-independence-actual-runs-step37.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 37 (accepted multi-complete scope recorded: 105-MULTI-COMPLETE-1..3 met at n=1/3, no corrective product attempts; frozen candidate unchanged; record stays OPEN pending retrospective; Step 37 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 37 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 38 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/fixture-multi/host/host-completed/host-fault/host-cancel/host-race/host-multi/inspector sources, multi/own/gc/late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression evidence, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready/packet receipts, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step37/retrospective-step37-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 37)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step37 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
