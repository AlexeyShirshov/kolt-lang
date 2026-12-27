#!/usr/bin/env python3
"""Step 36 ACT-open bookkeeping (accepted on recheck at n=1/3 after
evidence round 1; candidate unchanged). Pins accepted CHECK + separate
independence, aligns Step 36 phase DO->ACT, keeps record OPEN pending
the mandatory retrospective (packet ready), preserves counters/
candidate/history and DT_TEXTREL as non-blocking ACT metadata.
No Step 37 opening, no commit, no external refresh here."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step36"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="1bfac8f95ab788ebdbb5db333193346bb4626e38"
PAIR="f3f51c353eb26562318b1b86a74f970578dff5ab31788f345966411d02d87d1b"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step36-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step36.md")
RETRO=sha(STEP+"/retrospective-step36-ready.md")
OBS="3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73"
DOREP="8b3aa7320b1f4119f94cd61efa083b82c5cfb6ba33f7ffa615090c65461d8952"
PKT="efa8971b3278f1c81bc2814425b82892928ecde758f5b0163d4d2a26eb8bb957"
READY="9a3c473d57d83f961f50e3feacf0704117489ee6d79702d57277e7cfc9d7137f"
RREADY="ab401b5f7830ce03261c17be89b1088c99caa20cdf1d9aa88effba888aa5398a"
SCOUT="91265ee24fff60f07ba86d8881a8118f9d99b7663936ac416639c555c37065a4"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step36.md")==OBS
assert sha(STEP+"/compiler/kolt_own_native.py")=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
assert sha(STEP+"/bridge/bridge.c")=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
assert sha(STEP+"/host/Program.cs")=="1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7"
assert sha(STEP+"/fixture-cancel/Reader.cs")=="c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5"
assert sha(STEP+"/check-receipt-step36-ready.md")==READY
assert sha(STEP+"/check-receipt-step36-recheck-ready.md")==RREADY
assert sha(STEP+"/check-packet-step36-pending-attestation.md")==PKT
assert sha(STEP+"/scout-step36-ownership-record-lifetime.md")==SCOUT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep(f"scout observation sha256 {SCOUT}); overlay pdca-dotnet)",
    f"scout observation sha256 {SCOUT}); CHECK accepted on recheck (ses_d46bb17eeffekpW2znXS7KP72q at N=36/r=1/n=1/3 after evidence round 1; 105-TEARDOWN-RACE-1..3 met; DT_TEXTREL confirmed non-blocking, no candidate defect); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
marker="### Step 36\n"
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
CHECK accepted выполнен на recheck (ses_d46bb17eeffekpW2znXS7KP72q; припинен accepted verdict: .pdca/issue-104-105/rv1/step36/check-report-step36-accepted.md, sha256 {ACC}): вердикт `accepted` при N=36/r=1/n=1/3 — принят только срез teardown-race в обоих порядках, #105 целиком не принят; первый CHECK r1 был `not accepted` evidence-only (105-TEARDOWN-RACE-1 met, 105-TEARDOWN-RACE-2 met, 105-TEARDOWN-RACE-3 unverified — сохраняемая ownership-запись не была различена с удержанием ресурса операции; дефект не подтверждён), evidence round 1 `step36-ownership-record-lifetime` на неизменённом кандидате закрыл пробел без перепрогонов и без затраты попытки; 105-TEARDOWN-RACE-1 met (после подтверждённого yield реальный CLR continuation и teardown перекрылись на разных OS-потоках для того же Task/token/frame; оба порядка CancelHost own-resume/own-teardown seed 7 и 0 — 4/4 exit 0; logs/run-own-*.log), 105-TEARDOWN-RACE-2 met (при победе callback та же frame возобновилась напрямую ровно один раз с результатом 42/35 и teardown дождался освобождения права до уничтожения; при победе teardown trampoline отказал до разыменования token: stage 12, claim=0, resume_count=0; logs/run-own-*.log, logs/verify-step36.log:181–196,241–280), 105-TEARDOWN-RACE-3 met (scout установил, что сохраняемая запись содержит только значение указателя и состояние в статическом массиве, не выделяется отдельно для операции и не удерживает её ресурсы; в обоих режимах однократное освобождение GCHandle и token, уничтожение каждой из двух frames на владельце loop и отказ по retired token до выхода; step36-ownership-record-lifetime-round1.md:29–89, logs/run-own-*.log); находка закрыта — предположение об удержании ресурса сохраняемой ownership-записью опровергнуто для замороженного кандидата, дефект реализации не подтверждён; критерии покрывают заявленный срез #105, непротиворечивы и проверяемы, уверенность высокая только для двух проверенных порядков — не общий аудит утечек/реестра и не доказательство ABA или перекрытия с forced GC; верификатор 293/293, сравнения с HEAD/task-start — изменения только под .pdca/; DT_TEXTREL confirmed неблокирующее (link exit 0; переносимость не установлена) — ACT metadata, не дефект кандидата; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step36/check-independence-actual-runs-step36.md (sha256 {IND}) — Executor ses_d46c42e5affeWyKXm1lz4mKQpO pdca-executor opencode-go/muse-ember-1.1#max 137 assistant records, 0 errors vs CHECK ses_d46bb17eeffekpW2znXS7KP72q pdca-check openai/gpt-6.2-sol#high 12 records (initial + evidence recheck), 0 errors vs Scout ses_d46b995daffenkZlvZM2BKJN1e pdca-scout openai/gpt-6-luna#default 7 records, 0 errors; no alternate model/variant or failover in any session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=36/r=1/n=1/3 на recheck после evidence round 1, без corrective product attempts; подтверждённых дефектов кандидата нет). Record остаётся OPEN pending retrospective; пакет retrospective-step36-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 36 scope inputs (без check.md/overlay). DT_TEXTREL сохранён как confirmed неблокирующее ACT metadata (link exit 0; переносимость не установлена). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 37 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector источники, own/gc/late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression свидетельства, scripts/logs/reports incl. CHECK r1+accepted verdict+scout+evidence round1+independence+retrospective+ready/recheck receipts, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step36/logs/{round1-binding-step36.log} → binding-лог раунда 1 (хеши/строки исходников и трасс по сохранённым свидетельствам, без сборок и перепрогонов)"
assert cf_anchor in sec, "changed-files anchor"
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step36/{{check-report-step36-accepted.md, check-independence-actual-runs-step36.md, check-receipt-step36-ready.md, check-receipt-step36-recheck-ready.md}} → припиненные accepted вердикт recheck CHECK (ses_d46bb17eeffekpW2znXS7KP72q) + отдельная actual-run независимость + ready/recheck receipts после аттестаций пар (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step36/{{retrospective-step36-ready.md, build_retro_packet36.py, open_act_status36.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики retro/ACT-open (record OPEN, продукт без изменений)""")
srep("ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации.",
     "ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации. Round1-пара затем ATTESTED primary (sha256 f3f51c35…2d87d1b на обеих копиях, cmp exit 0, 1634559/1634559; mtimes 2026-12-28 01:54:07 +0500 / 01:54:13 +0500; log: logs/external-checkpoint-copy-round1-step36.log); ready recheck receipt check-receipt-step36-recheck-ready.md sha256 ab401b5f…5398a собран packaging-only после аттестации; CHECK recheck (ses_d46bb17eeffekpW2znXS7KP72q) принял шаг 36 — 105-TEARDOWN-RACE-1..3 met на неизменённом кандидате при n=1/3 после evidence round 1 (принят только teardown-race срез: оба порядка владения после подтверждённого yield с перекрытием попыток, callback-win один resume, teardown-win отказ до закрытого состояния, static ownership record без ресурсов операции, GCHandle/token/frames освобождены ровно один раз в обоих режимах; verifier 293/293; DT_TEXTREL confirmed неблокирующее, дефектов кандидата нет); независимость actual-run аттестована отдельно (check-independence-actual-runs-step36.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 37 не открыт и не выбран.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned (ses_d46bb17eeffekpW2znXS7KP72q; step-36 teardown-race slice accepted on recheck at N=36/r=1/n=1/3 after evidence round 1 — accepted only concurrent callback-vs-teardown ownership race resolved safely in BOTH orders after confirmed yield with overlapping attempts (callback-win resumes the same frame exactly once with 42/35 while teardown waits; teardown-win rejects the same actual continuation stage12 before closed-state access with claim=0/resume_count=0; static ownership record is scalar pointer+state accounting holding no operation resource; separately acquired GCHandle/token/frames released exactly once in both modes before exit), #105 whole preserved; first CHECK r1 was not accepted evidence-only with 105-TEARDOWN-RACE-1/2 met and 105-TEARDOWN-RACE-3 unverified (ownership record lifetime undistinguished), evidence round 1 step36-ownership-record-lifetime on the unchanged candidate closed the sole gap without reruns and without spending an attempt; recheck criteria: 105-TEARDOWN-RACE-1 met (real CLR continuation and teardown overlapped on distinct OS threads for the same Task/token/frame after confirmed yield; both orders CancelHost own-resume/own-teardown seeds 7 and 0, 4/4 exit 0), 105-TEARDOWN-RACE-2 met (callback-win frame resumed directly exactly once 42/35, teardown waited for ownership release before destroying; teardown-win trampoline refused before token dereference stage12 claim=0 resume_count=0, gate-entry/refusal-branch static checks logs/verify-step36.log:181-196,241-280), 105-TEARDOWN-RACE-3 met (scout established the retained record holds only pointer value + state in a static array, not allocated per operation and holding none of its resources; both modes exactly-once GCHandle/token release, both frames destroyed on loop owner, retired refusal before exit; step36-ownership-record-lifetime-round1.md:29-89); finding closed, no implementation defect confirmed; criteria cover the claimed #105 slice, non-contradictory and judgeable, high confidence for the two verified orders only (general leak/registry audit, ABA and forced-GC overlap safety not proven; #105 and campaign remain open); HEAD/task-start comparisons confined to .pdca/; DT_TEXTREL confirmed non-blocking (link exit 0, portability not established) as ACT metadata; route CHECK->ACT; actual-run independence pinned separately (Executor ses_d46c42e5affeWyKXm1lz4mKQpO pdca-executor muse-ember-1.1#max 137 records 0 errors vs CHECK ses_d46bb17eeffekpW2znXS7KP72q pdca-check gpt-6.2-sol#high 12 records 0 errors vs Scout ses_d46b995daffenkZlvZM2BKJN1e pdca-scout gpt-6-luna#default 7 records 0 errors, no failover) | step36/check-report-step36-accepted.md (sha256 {ACC}); step36/check-independence-actual-runs-step36.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 36 (accepted teardown-race scope recorded: 105-TEARDOWN-RACE-1..3 met on recheck at n=1/3 after evidence round 1, no corrective product attempts; DT_TEXTREL preserved as confirmed non-blocking ACT metadata only, frozen candidate unchanged; record stays OPEN pending retrospective; Step 36 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 36 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 37 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector sources, own/gc/late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression evidence, scripts/logs/reports incl. CHECK r1+accepted verdict+scout+evidence round1+independence+retrospective+ready/recheck receipts, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step36/retrospective-step36-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 36)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step36 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
